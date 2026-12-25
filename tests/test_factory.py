import copy
import json
import os
import pty
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import factory, validate

ROOT = Path(__file__).resolve().parents[1]
CLEAN = {"verdict": "clean", "findings": []}
REJECTED = {"verdict": "clean", "findings": [{"severity": "major", "summary": "Wrong answer for zero.", "location": "answer.txt:1"}]}
FAKE_CLAUDE = """#!/usr/bin/env python3
import json, os, pathlib, sys
state = pathlib.Path(os.environ["FAKE_STATE"])
script = json.loads(state.read_text())
role = "review" if "--json-schema" in sys.argv else "build"
step = script[role].pop(0) if len(script[role]) > 1 else script[role][0]
script["calls"].append({"role": role, "prompt": sys.stdin.read(), "argv": sys.argv[1:]})
state.write_text(json.dumps(script))
if role == "build" and isinstance(step, dict):
    print(json.dumps(step))
elif role == "build":
    exec(step)
    print(json.dumps({"is_error": False, "result": "done", "total_cost_usd": 0.5}))
else:
    print(json.dumps({"is_error": False, "result": "", "structured_output": step, "total_cost_usd": 0.25}))
"""
WRITE_GOOD = "pathlib.Path('answer.txt').write_text('42\\n')"
WRITE_BAD = "pathlib.Path('answer.txt').write_text('41\\n')"


class FactoryTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.project = self.root / "project"
        self.project.mkdir()
        binaries = self.root / "bin"
        binaries.mkdir()
        (binaries / "claude").write_text(FAKE_CLAUDE, encoding="utf-8")
        (binaries / "claude").chmod(0o755)
        self.state = self.root / "state.json"
        self.environment = {
            **os.environ,
            "PATH": f"{binaries}{os.pathsep}{os.environ['PATH']}",
            "FAKE_STATE": str(self.state),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
        }
        self.script([WRITE_GOOD], [CLEAN])
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Test Human")
        self.git("config", "user.email", "test@localhost")
        (self.project / "tests").mkdir()
        (self.project / "tests/accept.txt").write_text("42\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "base")
        self.write_spec()

    def git(self, *arguments):
        result = subprocess.run(["git", *arguments], cwd=self.project, capture_output=True, text=True, env=self.environment)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def script(self, builds, reviews):
        self.state.write_text(json.dumps({"build": builds, "review": reviews, "calls": []}), encoding="utf-8")

    def calls(self, role):
        return [call for call in json.loads(self.state.read_text(encoding="utf-8"))["calls"] if call["role"] == role]

    def write_spec(self, **changes):
        self.spec = {
            "schema_version": "1.1",
            "id": "answer",
            "title": "Answer the question",
            "problem": "There is no answer.",
            "outcome": "The answer is 42.",
            "lane": "standard",
            "acceptance_criteria": [{"id": "AC-1", "statement": "The answer is 42.", "verification": ["Read it."]}],
            "checks": [
                {"id": "answer", "command": "cmp answer.txt tests/accept.txt", "criteria": ["AC-1"], "baseline": "fail"}
            ],
            "protected_paths": ["tests"],
            "risk": {"level": "low"},
            **changes,
        }
        path = self.project / "specs/answer.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(self.spec), encoding="utf-8")

    def strict_spec(self):
        self.write_spec(
            lane="strict", plan=["Write the answer."],
            risk={"level": "high", "areas": ["money"], "rollout": "Ship it.", "rollback": "Remove it."},
        )

    def factory(self, *arguments, expected=0, stdin=subprocess.DEVNULL):
        result = subprocess.run(
            [sys.executable, str(ROOT / "ship-club"), *arguments],
            cwd=self.project, capture_output=True, text=True, env=self.environment, stdin=stdin, timeout=60,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def at_terminal(self, answer, *arguments, expected=0):
        controller, terminal = pty.openpty()
        try:
            os.write(controller, f"{answer}\n".encode())
            return self.factory(*arguments, expected=expected, stdin=terminal)
        finally:
            os.close(controller)
            os.close(terminal)

    def worktree_evidence(self):
        return json.loads(
            (self.project / ".ship-club/worktrees/answer/specs/answer.evidence.json").read_text(encoding="utf-8")
        )

    def committed_evidence(self):
        return json.loads(self.git("show", "ship-club/answer:specs/answer.evidence.json"))

    def test_run_commits_verified_work_on_its_own_branch(self):
        base = self.git("rev-parse", "HEAD")
        result = self.factory("run", "specs/answer.json")
        self.assertIn("watch the sunset", result.stdout)
        self.assertEqual(self.git("rev-parse", "main"), base)
        self.assertEqual(self.git("show", "ship-club/answer:answer.txt"), "42")
        evidence = self.committed_evidence()
        self.assertEqual(evidence["status"], "verified")
        self.assertEqual(evidence["rework_loops"], 0)
        self.assertEqual([item["status"] for item in evidence["baseline"] + evidence["checks"]], ["failed", "passed"])
        self.assertFalse((self.project / ".ship-club/worktrees/answer").exists())

    def test_baseline_artifacts_cannot_satisfy_delivery_checks(self):
        self.script([""], [CLEAN])
        self.write_spec(checks=[
            {"id": "answer", "command": "test -f answer.txt", "criteria": ["AC-1"], "baseline": "fail"},
            {"id": "artifact", "command": "printf '42\\n' > answer.txt", "criteria": ["AC-1"], "baseline": "pass"},
        ])
        self.factory("run", "specs/answer.json", "--max-rework", "0", expected=1)
        evidence = self.worktree_evidence()
        self.assertEqual(evidence["status"], "blocked")
        self.assertEqual(evidence["checks"], [])
        self.assertIn("Nothing changed since the base commit", evidence["blockers"])
        self.assertEqual(self.calls("review"), [])

    def test_delivery_checkout_repeats_setup_after_baseline(self):
        (self.project / "generated.txt").write_text("old\n", encoding="utf-8")
        (self.project / "tests/generated.txt").write_text("new\n", encoding="utf-8")
        self.git("add", "generated.txt", "tests/generated.txt")
        self.git("commit", "-q", "-m", "track generated setup output")
        self.write_spec(
            setup="printf 'new\\n' > generated.txt",
            checks=[
                self.spec["checks"][0],
                {"id": "generated", "command": "cmp generated.txt tests/generated.txt", "criteria": ["AC-1"], "baseline": "pass"},
            ],
        )
        self.factory("run", "specs/answer.json")
        self.assertEqual(self.git("show", "ship-club/answer:generated.txt"), "new")

    def test_commit_hook_cannot_replace_verified_evidence(self):
        hook = self.project / ".git/hooks/pre-commit"
        hook.write_text(
            "#!/bin/sh\nprintf '{\"status\":\"verified\"}\\n' > specs/answer.evidence.json\n"
            "git add specs/answer.evidence.json\n",
            encoding="utf-8",
        )
        hook.chmod(0o755)
        result = self.factory("run", "specs/answer.json", expected=1)
        self.assertIn("changed the verified evidence", result.stderr)

    def test_failed_agent_call_reports_its_cost(self):
        self.script([{"is_error": True, "result": "stopped", "total_cost_usd": 0.4}], [CLEAN])
        result = self.factory("run", "specs/answer.json", expected=1)
        self.assertIn("$0.40", result.stdout)
        self.assertIn("stopped", result.stderr)

    def test_failed_check_is_sent_back_and_counted(self):
        self.script([WRITE_BAD, WRITE_GOOD], [CLEAN])
        self.factory("run", "specs/answer.json")
        self.assertEqual(self.committed_evidence()["rework_loops"], 1)
        self.assertIn("Check answer failed with exit code 1", self.calls("build")[1]["prompt"])
        self.assertEqual(len(self.calls("review")), 1)

    def test_major_finding_forces_rework_even_when_the_reviewer_says_clean(self):
        self.script([WRITE_GOOD], [REJECTED, CLEAN])
        self.factory("run", "specs/answer.json")
        self.assertEqual(self.committed_evidence()["rework_loops"], 1)
        self.assertIn("Wrong answer for zero.", self.calls("build")[1]["prompt"])

    def test_exhausted_rework_blocks_and_keeps_the_worktree(self):
        self.script([WRITE_BAD], [CLEAN])
        result = self.factory("run", "specs/answer.json", "--max-rework", "1", expected=1)
        self.assertIn("doesn't feel so good", result.stdout)
        evidence = self.worktree_evidence()
        self.assertEqual((evidence["status"], evidence["rework_loops"]), ("blocked", 1))
        self.assertIn("git branch -D ship-club/answer", self.factory("run", "specs/answer.json", expected=1).stderr)

    def test_budget_stops_the_line(self):
        self.script([WRITE_BAD], [CLEAN])
        self.factory("run", "specs/answer.json", "--budget-usd", "0.5", expected=1)
        self.assertIn("Budget", self.worktree_evidence()["blockers"][0])
        self.assertEqual(len(self.calls("build")), 1)

    def test_agent_cannot_change_protected_paths(self):
        self.script(["pathlib.Path('answer.txt').write_text('1'); pathlib.Path('tests/accept.txt').write_text('1')"], [CLEAN])
        self.factory("run", "specs/answer.json", "--max-rework", "0", expected=1)
        self.assertIn("Protected paths changed: tests/accept.txt", self.worktree_evidence()["blockers"][0])

    def test_agent_cannot_commit_or_rewrite_the_specification(self):
        for build, blocker in (
            (f"{WRITE_GOOD}; os.system('git add . && git commit -qm sneaky')", "moved HEAD"),
            ("pathlib.Path('specs/answer.json').write_text('{}')", "changed the specification"),
        ):
            with self.subTest(blocker=blocker):
                self.script([build], [CLEAN])
                self.factory("run", "specs/answer.json", expected=1)
                self.assertIn(blocker, self.worktree_evidence()["blockers"][0])
                self.git("worktree", "remove", "--force", ".ship-club/worktrees/answer")
                self.git("branch", "-D", "ship-club/answer")

    def test_hidden_state_directory_never_reaches_the_commit(self):
        self.script([f"{WRITE_GOOD}; pathlib.Path('.ship-club').mkdir(); pathlib.Path('.ship-club/smuggled').write_text('x')"], [CLEAN])
        self.factory("run", "specs/answer.json")
        self.assertNotIn("smuggled", self.git("ls-tree", "-r", "--name-only", "ship-club/answer"))

    def test_check_that_already_passes_blocks_before_any_agent_runs(self):
        self.write_spec(checks=[{"id": "nothing", "command": "true", "criteria": ["AC-1"], "baseline": "fail"}])
        self.factory("run", "specs/answer.json", expected=1)
        self.assertIn("should fail before the change", self.worktree_evidence()["blockers"][0])
        self.assertEqual(self.calls("build"), [])

    def test_strict_needs_a_person_and_an_unchanged_specification(self):
        self.strict_spec()
        self.assertIn("needs human approval", self.factory("run", "specs/answer.json", expected=1).stderr)
        self.assertIn("agents and scripts cannot approve", self.factory("approve", "specs/answer.json", expected=1).stderr)
        self.at_terminal("yes", "approve", "specs/answer.json", expected=1)
        self.at_terminal("answer", "approve", "specs/answer.json")
        self.factory("run", "specs/answer.json")
        self.assertEqual(self.committed_evidence()["approval"]["approved_by"], "Test Human")
        self.spec["outcome"] = "The answer is now something else."
        (self.project / "specs/answer.json").write_text(json.dumps(self.spec), encoding="utf-8")
        self.assertIn("changed after it was approved", self.factory("run", "specs/answer.json", expected=1).stderr)

    def test_strict_endgame_cannot_approve_existing_edits_retroactively(self):
        self.strict_spec()
        (self.project / "answer.txt").write_text("42\n", encoding="utf-8")
        result = self.at_terminal("answer", "approve", "specs/answer.json", expected=1)
        self.assertIn("before editing", result.stderr)
        (self.project / "answer.txt").unlink()
        self.at_terminal("answer", "approve", "specs/answer.json")
        (self.project / "answer.txt").write_text("42\n", encoding="utf-8")
        self.factory("endgame", "specs/answer.json")
        evidence = json.loads((self.project / "specs/answer.evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(evidence["status"], "verified")
        self.assertEqual(evidence["approval"]["base_sha"], self.git("rev-parse", "HEAD"))

    def test_endgame_judges_uncommitted_work_and_counts_retries(self):
        (self.project / "answer.txt").write_text("41\n", encoding="utf-8")
        self.factory("endgame", "specs/answer.json", expected=1)
        (self.project / "answer.txt").write_text("42\n", encoding="utf-8")
        self.factory("endgame", "specs/answer.json")
        evidence = json.loads((self.project / "specs/answer.evidence.json").read_text(encoding="utf-8"))
        self.assertEqual((evidence["status"], evidence["rework_loops"]), ("verified", 1))
        self.factory("audit", "specs/answer.json")

    def test_reviewer_is_a_read_only_process_that_receives_the_patch(self):
        self.factory("run", "specs/answer.json")
        call = self.calls("review")[0]
        self.assertEqual(call["argv"][call["argv"].index("--tools") + 1], "Read,Grep,Glob")
        self.assertIn("+42", call["prompt"])

    def test_audit_works_when_the_project_ignores_the_state_directory(self):
        (self.project / ".gitignore").write_text(".ship-club/\n", encoding="utf-8")
        self.git("add", ".gitignore")
        self.git("commit", "-q", "-m", "ignore state")
        (self.project / ".ship-club/garden").mkdir(parents=True)
        (self.project / ".ship-club/garden/note").write_text("local", encoding="utf-8")
        (self.project / "answer.txt").write_text("42\n", encoding="utf-8")
        self.factory("endgame", "specs/answer.json")
        self.factory("audit", "specs/answer.json")

    def test_audit_prepares_a_clean_delivery_checkout(self):
        (self.project / ".gitignore").write_text(".deps/\n", encoding="utf-8")
        self.git("add", ".gitignore")
        self.git("commit", "-q", "-m", "ignore setup dependencies")
        self.write_spec(
            setup="mkdir -p .deps && printf '42\\n' > .deps/answer",
            checks=[
                self.spec["checks"][0],
                {"id": "dependency", "command": "cmp .deps/answer tests/accept.txt", "criteria": ["AC-1"], "baseline": "pass"},
            ],
        )
        self.factory("run", "specs/answer.json")
        (self.project / "specs/answer.json").unlink()
        self.git("switch", "-q", "ship-club/answer")
        self.assertFalse((self.project / ".deps/answer").exists())
        self.assertIn("Reproduced", self.factory("audit", "specs/answer.json").stdout)
        self.assertEqual((self.project / ".deps/answer").read_text(encoding="utf-8"), "42\n")

    def test_forged_evidence_fails_the_audit(self):
        self.factory("run", "specs/answer.json")
        genuine = self.committed_evidence()
        forged = copy.deepcopy(genuine)
        path = self.project / "specs/answer.evidence.json"
        path.write_text(json.dumps(forged), encoding="utf-8")
        self.assertIn("is not the content that was verified", self.factory("audit", "specs/answer.json", expected=1).stderr)
        tree = self.factory("audit", "specs/answer.json", expected=1).stderr.split("This checkout (")[1].split(")")[0]
        forged["tree_sha"] = tree
        path.write_text(json.dumps(forged), encoding="utf-8")
        self.assertIn("did not reproduce", self.factory("audit", "specs/answer.json", expected=1).stderr)

    def test_genuine_evidence_reproduces_from_the_branch(self):
        self.factory("run", "specs/answer.json")
        (self.project / "specs/answer.json").unlink()
        self.git("switch", "-q", "ship-club/answer")
        self.assertIn("Reproduced", self.factory("audit", "specs/answer.json").stdout)

    def test_audit_rejects_checks_that_change_the_verified_checkout(self):
        self.write_spec(checks=[{
            "id": "answer",
            "command": "cmp answer.txt tests/accept.txt && if [ -f mutate ]; then printf '41\\n' > answer.txt; fi",
            "criteria": ["AC-1"],
            "baseline": "fail",
        }])
        self.factory("run", "specs/answer.json")
        (self.project / "specs/answer.json").unlink()
        self.git("switch", "-q", "ship-club/answer")
        (self.project / ".git/info/exclude").write_text("mutate\n", encoding="utf-8")
        (self.project / "mutate").write_text("change the source during audit\n", encoding="utf-8")
        result = self.factory("audit", "specs/answer.json", expected=1)
        self.assertIn("checks changed source files", result.stderr)
        self.assertEqual((self.project / "answer.txt").read_text(encoding="utf-8"), "41\n")

    def test_validator_rejects_evidence_that_does_not_match_the_specification(self):
        self.factory("run", "specs/answer.json")
        genuine = self.committed_evidence()
        validate.validate_pair(self.spec, genuine)
        for change, message in (
            (lambda item: item["checks"][0].update(command="true"), "does not match the checks declared"),
            (lambda item: item["baseline"][0].update(status="passed", exit_code=0), "Baseline did not fail"),
            (lambda item: item.update(spec_sha256="0" * 64), "different version"),
            (lambda item: item["review"].pop("reviewer"), "name its reviewer"),
        ):
            with self.subTest(message=message):
                evidence = copy.deepcopy(genuine)
                change(evidence)
                with self.assertRaisesRegex(validate.ContractError, message):
                    validate.validate_pair(self.spec, evidence)

    def test_specification_gates(self):
        validate.validate_specification(self.spec)
        for changes, message in (
            ({"risk": {"level": "high"}}, "requires risk fields"),
            ({"risk": {"level": "high", "areas": ["money"], "rollout": "a", "rollback": "b"}}, "strict lane"),
            ({"lane": "strict", "risk": {"level": "high", "areas": ["money"], "rollout": "a", "rollback": "b"}}, "plan"),
            ({"checks": [{**self.spec["checks"][0], "baseline": "pass"}]}, "must fail at baseline"),
            ({"checks": [{**self.spec["checks"][0], "criteria": ["AC-9"]}]}, "cover exactly"),
        ):
            with self.subTest(message=message):
                with self.assertRaisesRegex(validate.ContractError, message):
                    validate.validate_specification({**self.spec, **changes})

    def test_benchmark_gives_both_arms_the_same_request_and_hides_acceptance(self):
        case = ROOT / "conformance/benchmark/reservations"
        specification = validate.load_json(case / "specs/stock-reservations.json")
        validate.validate_specification(specification)
        self.assertIn(specification["problem"], (case / "ISSUE.md").read_text(encoding="utf-8"))
        self.assertEqual([path.name for path in case.glob("project/**/test_*.py")], ["test_inventory.py"])

    def test_plain_mode_drops_the_quotes(self):
        self.environment["SHIP_CLUB_PLAIN"] = "1"
        output = self.factory("run", "specs/answer.json").stdout
        self.assertNotIn("sunset", output)
        self.assertIn("[verified]", output)

    def test_agent_json_is_found_inside_prose(self):
        self.assertEqual(factory.parse_json_object('Here {not json} it is: {"a": {"b": 1}} done'), {"a": {"b": 1}})
        with self.assertRaises(factory.FactoryError):
            factory.parse_json_object("nothing here")

    def test_timeout_is_reported(self):
        with mock.patch.object(factory, "stop_process", wraps=factory.stop_process) as stop:
            with self.assertRaisesRegex(factory.FactoryError, "Exceeded 1 seconds"):
                factory.run_process("sleep 20", self.project, 1)
        stop.assert_called_once()


if __name__ == "__main__":
    unittest.main()
