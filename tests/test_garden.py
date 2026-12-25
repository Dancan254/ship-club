import json
import os
import pty
import shlex
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from scripts import validate

ROOT = Path(__file__).resolve().parents[1]


class GardenTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.project = Path(self.temporary.name)
        (self.project / "pyproject.toml").write_text("[project]\nname='garden-test'\n", encoding="utf-8")
        (self.project / "tests").mkdir()
        (self.project / "tests/test_guardrail.py").write_text(
            "import unittest\n\nclass GuardrailTest(unittest.TestCase):\n    def test_guardrail(self):\n        self.assertTrue(True)\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temporary.cleanup()

    def approve(self, *arguments, expected=0, answer=None):
        controller, terminal = pty.openpty()
        try:
            os.write(controller, f"{answer or arguments[arguments.index('--id') + 1]}\n".encode())
            return self.garden(*arguments, "--approve", expected=expected, stdin=terminal)
        finally:
            os.close(controller)
            os.close(terminal)

    def garden(self, *arguments, expected=0, stdin=subprocess.DEVNULL):
        result = subprocess.run(
            [sys.executable, str(ROOT / "garden"), *arguments],
            cwd=self.project,
            env={**os.environ, "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "user.name", "GIT_CONFIG_VALUE_0": "Test Human"},
            stdin=stdin,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def initialize(self):
        self.garden("init", str(self.project))
        self.garden(
            "journey",
            str(self.project),
            "--id",
            "retry-operation",
            "--description",
            "Concurrent retries create one operation.",
        )

    def baseline(self):
        self.garden(
            "prove",
            str(self.project),
            "--id",
            "retry-proof",
            "--phase",
            "baseline",
            "--proof-summary",
            "Concurrent retries must not duplicate an operation.",
            "--journey",
            "retry-operation",
            "--command",
            "test -f fixed",
            "--summary",
            "The baseline measured two operations.",
        )

    def final(self):
        (self.project / "fixed").touch()
        self.garden(
            "prove",
            str(self.project),
            "--id",
            "retry-proof",
            "--phase",
            "final",
            "--proof-summary",
            "Concurrent retries must not duplicate an operation.",
            "--summary",
            "The final concurrency check passed.",
        )

    def activation_arguments(self, proof="retry-proof"):
        return (
            "learn",
            str(self.project),
            "--id",
            "idempotent-retry",
            "--lesson",
            "Retries need an idempotency constraint.",
            "--correction",
            "Serialize duplicate keys and return the stored response.",
            "--proof",
            proof,
            "--kind",
            "test",
            "--artifact",
            "tests/test_guardrail.py",
            "--prevention-summary",
            "The regression suite exercises concurrent retries.",
            "--check",
            "true",
        )

    def test_init_detects_but_does_not_execute_commands(self):
        result = self.garden("init", str(self.project))
        verification_map = json.loads(
            (self.project / ".ship-club/garden/verification-map.json").read_text(encoding="utf-8")
        )
        self.assertIn("none were executed", result.stdout)
        self.assertEqual(verification_map["commands"][0]["status"], "detected")
        self.assertEqual(verification_map["journeys"], [])
        self.assertFalse((self.project / "tests/__pycache__").exists())

    def test_init_detects_plain_python_tests_without_a_manifest(self):
        (self.project / "pyproject.toml").unlink()
        self.garden("init", str(self.project))
        verification_map = json.loads(
            (self.project / ".ship-club/garden/verification-map.json").read_text(encoding="utf-8")
        )
        self.assertEqual(verification_map["commands"][0]["id"], "python-test")
        self.assertEqual(verification_map["commands"][0]["source"], "Python tests/test*.py")

    def test_before_after_proof_is_real_and_schema_valid(self):
        self.initialize()
        self.baseline()
        self.final()
        proof = json.loads(
            (self.project / ".ship-club/garden/proofs/retry-proof.json").read_text(encoding="utf-8")
        )
        self.assertEqual(proof["status"], "proved")
        self.assertEqual(proof["baseline"]["exit_code"], 1)
        self.assertEqual(proof["final"]["command"], proof["baseline"]["command"])
        self.assertEqual(proof["final"]["exit_code"], 0)
        counts = validate.validate_garden_state(self.project / ".ship-club/garden")
        self.assertEqual(counts["proofs"], 1)

    def test_passing_baseline_is_not_a_reproduction(self):
        self.initialize()
        result = self.garden(
            "prove", str(self.project), "--id", "nothing", "--phase", "baseline",
            "--proof-summary", "Nothing.", "--command", "true", "--summary", "Nothing.", expected=1,
        )
        self.assertIn("does not reproduce a defect", result.stderr)
        self.assertFalse((self.project / ".ship-club/garden/proofs/nothing.json").exists())

    def test_final_phase_cannot_switch_commands(self):
        self.initialize()
        self.baseline()
        result = self.garden(
            "prove", str(self.project), "--id", "retry-proof", "--phase", "final",
            "--proof-summary", "Swapped.", "--command", "true", "--summary", "Swapped.", expected=1,
        )
        self.assertIn("must rerun the baseline command", result.stderr)

    def test_failed_final_check_is_preserved_as_blocked(self):
        self.initialize()
        self.baseline()
        self.garden(
            "prove",
            str(self.project),
            "--id",
            "retry-proof",
            "--phase",
            "final",
            "--proof-summary",
            "The retry behavior must be proved.",
            "--summary",
            "The final behavior still failed.",
            expected=1,
        )
        proof = json.loads(
            (self.project / ".ship-club/garden/proofs/retry-proof.json").read_text(encoding="utf-8")
        )
        self.assertEqual(proof["status"], "blocked")
        self.assertEqual(proof["final"]["exit_code"], 1)
        validate.validate_garden_state(self.project / ".ship-club/garden")

    @unittest.skipUnless(os.name == "posix", "process-group regression test requires POSIX")
    def test_timeout_kills_descendants_before_they_can_write_again(self):
        self.garden("init", str(self.project))
        marker = self.project / "writer.log"
        pid_file = self.project / "writer.pids"
        writer = (
            "import signal, sys, time\n"
            "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
            "end = time.monotonic() + 30\n"
            "while time.monotonic() < end:\n"
            "    with open(sys.argv[1], 'a', encoding='utf-8') as handle:\n"
            "        handle.write('tick\\n')\n"
            "    time.sleep(0.05)\n"
        )
        parent = (
            "import os, subprocess, sys, time\n"
            f"pid_path = {str(pid_file)!r}\n"
            f"writer = {writer!r}\n"
            f"marker = {str(marker)!r}\n"
            "with open(pid_path, 'w', encoding='utf-8') as handle:\n"
            "    handle.write(str(os.getpid()) + '\\n')\n"
            "child = subprocess.Popen([sys.executable, '-c', writer, marker], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
            "with open(pid_path, 'a', encoding='utf-8') as handle:\n"
            "    handle.write(str(child.pid) + '\\n')\n"
            "time.sleep(30)\n"
        )
        command = f"{shlex.quote(sys.executable)} -c {shlex.quote(parent)}"
        pids = []
        try:
            result = self.garden(
                "prove",
                str(self.project),
                "--id",
                "timeout-proof",
                "--phase",
                "baseline",
                "--proof-summary",
                "A timeout must stop the complete command tree.",
                "--command",
                command,
                "--summary",
                "No observation should be recorded.",
                "--timeout",
                "1",
                expected=1,
            )
            self.assertIn("Command exceeded 1 seconds", result.stderr)
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                if pid_file.exists() and len(pid_file.read_text(encoding="utf-8").splitlines()) == 2:
                    break
                time.sleep(0.02)
            pids = [int(value) for value in pid_file.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(pids), 2)
            before = marker.read_bytes() if marker.exists() else b""
            time.sleep(0.4)
            after = marker.read_bytes() if marker.exists() else b""
            self.assertEqual(after, before, "a descendant continued writing after the timeout")
            self.assertFalse((self.project / ".ship-club/garden/proofs/timeout-proof.json").exists())
        finally:
            if not pids and pid_file.exists():
                pids = [int(value) for value in pid_file.read_text(encoding="utf-8").splitlines()]
            for pid in pids:
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass

    def test_baseline_cannot_be_silently_replaced(self):
        self.initialize()
        self.baseline()
        self.garden(
            "prove",
            str(self.project),
            "--id",
            "retry-proof",
            "--phase",
            "baseline",
            "--proof-summary",
            "Attempted replacement.",
            "--command",
            "true",
            "--summary",
            "Replacement must not happen.",
            expected=1,
        )

    def test_concurrent_baselines_cannot_replace_each_other(self):
        self.initialize()
        command = [
            sys.executable,
            str(ROOT / "garden"),
            "prove",
            str(self.project),
            "--id",
            "retry-proof",
            "--phase",
            "baseline",
            "--proof-summary",
            "Concurrent retries must not duplicate an operation.",
            "--journey",
            "retry-operation",
            "--command",
            "python3 -c \"import sys, time; time.sleep(0.3); sys.exit(1)\"",
        ]
        processes = [
            subprocess.Popen(
                [*command, "--summary", summary],
                cwd=self.project,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            for summary in ("First baseline.", "Second baseline.")
        ]
        results = [process.communicate(timeout=30)[0] for process in processes]
        returncodes = [process.returncode for process in processes]
        self.assertEqual(sorted(returncodes), [0, 1], "\n".join(results))
        proof = json.loads(
            (self.project / ".ship-club/garden/proofs/retry-proof.json").read_text(encoding="utf-8")
        )
        self.assertIn(proof["baseline"]["summary"], {"First baseline.", "Second baseline."})
        self.assertEqual(proof["status"], "baselined")
        validate.validate_garden_state(self.project / ".ship-club/garden")

    def test_concurrent_journey_additions_are_not_lost(self):
        self.garden("init", str(self.project))
        processes = [
            subprocess.Popen(
                [
                    sys.executable,
                    str(ROOT / "garden"),
                    "journey",
                    str(self.project),
                    "--id",
                    f"journey-{number}",
                    "--description",
                    f"Journey {number}.",
                ],
                cwd=self.project,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            for number in range(6)
        ]
        results = [process.communicate(timeout=30)[0] for process in processes]
        self.assertTrue(all(process.returncode == 0 for process in processes), "\n".join(results))
        garden = self.project / ".ship-club/garden"
        verification_map = json.loads((garden / "verification-map.json").read_text(encoding="utf-8"))
        self.assertEqual(
            {journey["id"] for journey in verification_map["journeys"]},
            {f"journey-{number}" for number in range(6)},
        )
        self.assertEqual(list(garden.rglob("*.tmp")), [])
        validate.validate_garden_state(garden)

    def test_learning_rejects_malformed_proofs(self):
        self.initialize()
        self.baseline()
        self.final()
        path = self.project / ".ship-club/garden/proofs/retry-proof.json"
        valid_proof = json.loads(path.read_text(encoding="utf-8"))
        malformed = [
            {"status": "proved"},
            {**valid_proof, "baseline": {"status": "passed"}},
            {**valid_proof, "final": {**valid_proof["final"], "status": "failed"}},
            {**valid_proof, "final": {**valid_proof["final"], "exit_code": 1}},
        ]
        for proof in malformed:
            with self.subTest(proof=proof):
                path.write_text(json.dumps(proof), encoding="utf-8")
                result = self.approve(*self.activation_arguments(), expected=1)
                self.assertIn("structurally valid proved runtime proof", result.stderr)
                self.assertFalse((self.project / ".ship-club/garden/learnings/idempotent-retry.json").exists())

    def test_learning_rejects_proof_id_traversal(self):
        self.initialize()
        result = self.approve(*self.activation_arguments("../retry-proof"), expected=1)
        self.assertIn("IDs must be lowercase kebab-case", result.stderr)
        self.assertFalse((self.project / ".ship-club/garden/learnings").exists())

    def test_blank_required_strings_are_rejected_before_execution_or_writing(self):
        self.garden("init", str(self.project))
        arguments = [
            "prove",
            str(self.project),
            "--id",
            "blank-input",
            "--phase",
            "baseline",
            "--proof-summary",
            "A real proof summary.",
            "--command",
            "touch command-executed",
            "--summary",
            "A real observation summary.",
        ]
        for option in ("--command", "--summary", "--proof-summary"):
            with self.subTest(option=option):
                values = arguments.copy()
                values[values.index(option) + 1] = " \t "
                result = self.garden(*values, expected=1)
                self.assertIn("must not be blank", result.stderr)
                self.assertFalse((self.project / "command-executed").exists())
                self.assertFalse((self.project / ".ship-club/garden/proofs/blank-input.json").exists())

    def test_learning_requires_human_approval_and_a_passing_check(self):
        self.initialize()
        self.baseline()
        self.final()
        arguments = (
            "learn",
            str(self.project),
            "--id",
            "idempotent-retry",
            "--lesson",
            "Retries need an idempotency constraint.",
            "--correction",
            "Serialize duplicate keys and return the stored response.",
            "--proof",
            "retry-proof",
            "--kind",
            "test",
            "--artifact",
            "tests/test_guardrail.py",
            "--prevention-summary",
            "The regression suite exercises concurrent retries.",
            "--check",
            "python3 -m unittest discover -s tests -v",
        )
        refused = self.garden(*arguments, "--approve", expected=1)
        self.assertIn("agents and scripts cannot approve", refused.stderr)
        self.approve(*arguments, expected=1, answer="yes")
        self.approve(*arguments)
        counts = validate.validate_garden_state(self.project / ".ship-club/garden")
        self.assertEqual(counts["learnings"], 1)
        learning = json.loads(
            (self.project / ".ship-club/garden/learnings/idempotent-retry.json").read_text(encoding="utf-8")
        )
        self.assertEqual(learning["status"], "active")
        self.assertEqual(learning["approval"]["approved_by"], "Test Human")

    def test_failed_prevention_check_remains_proposed(self):
        self.initialize()
        self.baseline()
        self.final()
        self.approve(
            "learn",
            str(self.project),
            "--id",
            "failed-guardrail",
            "--lesson",
            "A failing check cannot activate prevention.",
            "--correction",
            "Keep the proposal unapproved.",
            "--proof",
            "retry-proof",
            "--kind",
            "test",
            "--artifact",
            "tests/test_guardrail.py",
            "--prevention-summary",
            "The proposed check is currently broken.",
            "--check",
            "false",
            expected=1,
        )
        learning = json.loads(
            (self.project / ".ship-club/garden/learnings/failed-guardrail.json").read_text(encoding="utf-8")
        )
        self.assertEqual(learning["status"], "proposed")
        self.assertNotIn("approval", learning)
        validate.validate_garden_state(self.project / ".ship-club/garden")

    def test_active_artifact_must_stay_inside_project(self):
        self.initialize()
        self.baseline()
        self.final()
        self.approve(
            "learn",
            str(self.project),
            "--id",
            "escaping-artifact",
            "--lesson",
            "An external artifact is not portable prevention.",
            "--correction",
            "Keep the guardrail in the repository.",
            "--proof",
            "retry-proof",
            "--kind",
            "test",
            "--artifact",
            "../outside.py",
            "--prevention-summary",
            "This must be rejected.",
            "--check",
            "true",
            expected=1,
        )

    def test_validation_enforces_observation_status_and_exit_code(self):
        self.initialize()
        self.baseline()
        self.final()
        garden = self.project / ".ship-club/garden"
        proof_path = garden / "proofs/retry-proof.json"
        proof = json.loads(proof_path.read_text(encoding="utf-8"))
        original = json.loads(json.dumps(proof))
        for phase, status, exit_code, message in (
            ("baseline", "failed", 0, "Failed baseline observation"),
            ("final", "passed", 1, "Passed final observation"),
        ):
            with self.subTest(phase=phase):
                proof = json.loads(json.dumps(original))
                proof[phase]["status"] = status
                proof[phase]["exit_code"] = exit_code
                proof_path.write_text(json.dumps(proof), encoding="utf-8")
                with self.assertRaisesRegex(validate.ContractError, message):
                    validate.validate_garden_state(garden)
        proof_path.write_text(json.dumps(original), encoding="utf-8")

        self.approve(*self.activation_arguments())
        learning_path = garden / "learnings/idempotent-retry.json"
        learning = json.loads(learning_path.read_text(encoding="utf-8"))
        for status, exit_code, message in (
            ("failed", 0, "Failed learning check"),
            ("passed", 1, "Passed learning check"),
        ):
            with self.subTest(check_status=status, check_exit_code=exit_code):
                learning["check"]["status"] = status
                learning["check"]["exit_code"] = exit_code
                learning_path.write_text(json.dumps(learning), encoding="utf-8")
                with self.assertRaisesRegex(validate.ContractError, message):
                    validate.validate_garden_state(garden)

    def test_validation_checks_bidirectional_journey_references(self):
        self.initialize()
        self.baseline()
        garden = self.project / ".ship-club/garden"
        proof_path = garden / "proofs/retry-proof.json"
        proof = json.loads(proof_path.read_text(encoding="utf-8"))
        proof["journey"] = "missing-journey"
        proof_path.write_text(json.dumps(proof), encoding="utf-8")
        with self.assertRaisesRegex(validate.ContractError, "unknown journey"):
            validate.validate_garden_state(garden)

        proof["journey"] = "retry-operation"
        proof_path.write_text(json.dumps(proof), encoding="utf-8")
        map_path = garden / "verification-map.json"
        verification_map = json.loads(map_path.read_text(encoding="utf-8"))
        verification_map["journeys"][0]["proof_id"] = "missing-proof"
        map_path.write_text(json.dumps(verification_map), encoding="utf-8")
        with self.assertRaisesRegex(validate.ContractError, "unknown proof"):
            validate.validate_garden_state(garden)

    def test_wall_counts_only_settled_agent_handoffs(self):
        self.garden("init", str(self.project))
        garden = self.project / ".ship-club/garden"
        (garden / "assemblies").mkdir(parents=True)
        assembly = {
            "schema_version": "1.0",
            "id": "design-round",
            "task": "Assess the retry defect.",
            "mode": "all",
            "created_at": "2026-12-18T00:00:00Z",
            "updated_at": "2026-12-18T00:00:00Z",
            "status": "collecting",
            "agents": [
                {"name": "pending", "task": "Wait.", "status": "pending"},
                {"name": "not-run", "task": "Unavailable.", "status": "not_run"},
                {"name": "completed", "task": "Review.", "status": "completed", "summary": "Reviewed."},
                {"name": "failed", "task": "Test.", "status": "failed", "summary": "Failed."},
            ],
        }
        (garden / "assemblies/design-round.json").write_text(json.dumps(assembly), encoding="utf-8")
        self.garden("wall", str(self.project))
        wall = (garden / "wall.html").read_text(encoding="utf-8")
        self.assertIn("<strong>2</strong>agent handoffs", wall)

    def test_wall_escapes_content_and_shows_approval(self):
        self.initialize()
        self.baseline()
        self.final()
        self.approve(
            "learn",
            str(self.project),
            "--id",
            "escaped-learning",
            "--lesson",
            "A <script>alert(1)</script> string must stay text.",
            "--correction",
            "Escape generated HTML.",
            "--proof",
            "retry-proof",
            "--kind",
            "test",
            "--artifact",
            "tests/test_guardrail.py",
            "--prevention-summary",
            "The real test passes.",
            "--check",
            "python3 -m unittest discover -s tests -v",
        )
        self.garden("wall", str(self.project))
        wall = (self.project / ".ship-club/garden/wall.html").read_text(encoding="utf-8")
        self.assertNotIn("<script>alert(1)</script>", wall)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", wall)
        self.assertIn("Approved by Test Human", wall)
        self.assertIn("Before", wall)
        self.assertIn("After", wall)

    def test_assembly_handoffs_are_validated(self):
        self.initialize()
        garden = self.project / ".ship-club/garden"
        assembly = {
            "schema_version": "1.0",
            "id": "design-round",
            "task": "Assess the retry defect.",
            "mode": "all",
            "created_at": "2026-12-18T00:00:00Z",
            "updated_at": "2026-12-18T00:00:00Z",
            "status": "ready",
            "agents": [
                {
                    "agent_id": "native-reviewer-1",
                    "name": "reviewer",
                    "task": "Assess risks.",
                    "status": "completed",
                    "summary": "Reviewed.",
                }
            ],
        }
        (garden / "assemblies").mkdir(parents=True)
        path = garden / "assemblies/design-round.json"
        path.write_text(json.dumps(assembly), encoding="utf-8")
        self.assertEqual(validate.validate_garden_state(garden)["assemblies"], 1)
        del assembly["agents"][0]["summary"]
        path.write_text(json.dumps(assembly), encoding="utf-8")
        with self.assertRaisesRegex(validate.ContractError, "lacks a summary"):
            validate.validate_garden_state(garden)
        assembly["agents"][0]["summary"] = "Reviewed."
        assembly["agents"][0]["agent_id"] = " \t "
        path.write_text(json.dumps(assembly), encoding="utf-8")
        with self.assertRaises(validate.ContractError):
            validate.validate_garden_state(garden)


if __name__ == "__main__":
    unittest.main()
