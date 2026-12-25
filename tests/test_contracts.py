import copy
import io
import re
import subprocess
import unittest
from pathlib import Path
from unittest import mock

from scripts import validate

ROOT = Path(__file__).resolve().parents[1]


class ContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.specification = validate.load_json(
            ROOT / "conformance/cases/is-prime/specs/is-prime.json"
        )
        cls.evidence = validate.load_json(
            ROOT / "conformance/cases/is-prime/specs/is-prime.evidence.json"
        )

    def verified_evidence(self):
        evidence = copy.deepcopy(self.evidence)
        evidence["status"] = "verified"
        evidence.pop("limitations")
        for criterion in evidence["criteria"]:
            criterion["status"] = "verified"
            criterion["evidence"] = [
                {
                    "type": "test",
                    "summary": "Observed the relevant acceptance check pass.",
                }
            ]
        evidence["checks"] = [
            {
                "command": "python3 -m unittest discover -s tests -v",
                "status": "passed",
                "exit_code": 0,
            }
        ]
        evidence["review"] = {"status": "clean", "findings": []}
        return evidence

    def test_repository_contracts_and_plugin_are_valid(self):
        counts = validate.validate_repository()
        self.assertGreaterEqual(counts["specifications"], 1)
        self.assertGreaterEqual(counts["skills"], 4)
        self.assertGreaterEqual(counts["agents"], 1)
        self.assertGreaterEqual(counts["commands"], 3)
        self.assertGreaterEqual(counts["run_records"], 3)

    def test_verified_run_record_requires_passing_checks(self):
        record = validate.load_json(
            ROOT / "conformance/runs/v0.2/bug-fix/run-record.json"
        )
        record["checks"][0]["status"] = "failed"
        record["checks"][0]["exit_code"] = 1
        with self.assertRaisesRegex(validate.ContractError, "did not pass"):
            validate.validate_run_record(record)

    def test_quick_run_cannot_claim_verified_status(self):
        record = validate.load_json(
            ROOT / "conformance/runs/v0.4/quick-is-prime/run-record.json"
        )
        validate.validate_run_record(record)
        record["status"] = "verified"
        with self.assertRaisesRegex(validate.ContractError, "must use tested"):
            validate.validate_run_record(record)

    def test_run_record_preserves_review_finding_locations(self):
        record = validate.load_json(
            ROOT / "conformance/runs/v0.4/bug-fix-slugify/run-record.json"
        )
        record["review_findings"] = [
            {
                "severity": "minor",
                "summary": "A bounded issue remains documented.",
                "location": "src/example.py:12",
            }
        ]
        validate.validate_run_record(record)

    def test_conformance_runner_does_not_write_bytecode_into_the_source_checkout(self):
        runner = (ROOT / "scripts/kimi-conformance.sh").read_text(encoding="utf-8")
        self.assertIn("export PYTHONDONTWRITEBYTECODE=1", runner)

    def test_run_record_token_total_must_match_usage_details(self):
        record = validate.load_json(
            ROOT / "conformance/runs/v0.2/bug-fix/run-record.json"
        )
        record["token_usage"]["total"] -= 1
        with self.assertRaisesRegex(validate.ContractError, "does not match"):
            validate.validate_run_record(record)

    def test_run_summary_must_match_run_records(self):
        run_dir = ROOT / "conformance/runs/v0.2"
        records = [
            validate.load_json(path / "run-record.json")
            for path in (
                run_dir / "bug-fix",
                run_dir / "brownfield-feature",
                run_dir / "greenfield-slice",
            )
        ]
        summary = validate.load_json(run_dir / "summary.json")
        summary["runs"] += 1
        with self.assertRaisesRegex(validate.ContractError, "does not match"):
            validate.validate_run_summary(summary, records)

    def test_reviewer_has_no_shell_or_mutation_tools(self):
        reviewer = (ROOT / "adapters/kimi/agents/reviewer.md").read_text(encoding="utf-8")
        frontmatter = reviewer.split("---", 2)[1]
        for tool in ("Bash", "Write", "Edit"):
            self.assertNotIn(f"  - {tool}\n", frontmatter)

    def test_review_receives_the_complete_diff_without_shell_access(self):
        reviewer = (ROOT / "adapters/kimi/agents/reviewer.md").read_text(encoding="utf-8")
        self.assertIn("return `not_run`", reviewer)

    def test_skill_resources_resolve_from_the_supported_placeholder(self):
        skill = ROOT / "adapters/kimi/skills/ship-feature/SKILL.md"
        validate.validate_skill_resources(skill)
        with mock.patch.object(validate.Path, "is_file", return_value=False):
            with self.assertRaisesRegex(validate.ContractError, "unresolved skill resource"):
                validate.validate_skill_resources(skill)

    def test_quick_lane_does_not_claim_formal_verification(self):
        workflow = (
            ROOT / "adapters/kimi/skills/ship-feature/SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("**Quick:**", workflow)
        self.assertIn("Quick never claims Ship Club `verified` status", workflow)
        self.assertIn("Bug fixes still require regression coverage", workflow)

    def test_spec_command_delays_implementation_until_review(self):
        command = (ROOT / "adapters/kimi/commands/spec.md").read_text(encoding="utf-8")
        specify = (
            ROOT / "adapters/kimi/skills/specify/SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("ship-club-kimi:specify", command)
        self.assertIn("Do not implement", command)
        self.assertIn("Ask the user to resolve material ambiguity", specify)
        self.assertIn("before invoking `ship-feature`", specify)

    def test_kimi_skills_preserve_complete_argument_strings(self):
        for name in (
            "specify",
            "ship-feature",
            "incremental-commit",
            "endgame",
            "garden",
            "assemble",
        ):
            with self.subTest(skill=name):
                skill = (ROOT / "adapters/kimi/skills" / name / "SKILL.md").read_text(encoding="utf-8")
                frontmatter = skill.split("---", 2)[1]
                self.assertIn("$ARGUMENTS", skill)
                self.assertNotIn("\narguments:\n", frontmatter)

    def test_ci_actions_are_pinned_to_full_commit_shas(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        actions = re.findall(r"uses:\s*([^\s]+)", workflow)
        self.assertGreaterEqual(len(actions), 5)
        for action in actions:
            with self.subTest(action=action):
                self.assertRegex(action, r"^[^@]+@[0-9a-f]{40}$")
        self.assertIn("actions/attest@", workflow)
        self.assertIn("ship-club-verification-contracts.json", workflow)
        self.assertIn("ship-club-verification-java-task-api.json", workflow)

    def test_plugin_rejects_an_invalid_kimi_identifier(self):
        original = validate.load_json(ROOT / "kimi.plugin.json")
        original["name"] = "ship club"
        with mock.patch.object(validate, "load_json", return_value=original):
            with self.assertRaisesRegex(validate.ContractError, "identifier format"):
                validate.validate_plugin()

    def test_plugin_rejects_a_non_semantic_version(self):
        original = validate.load_json(ROOT / "kimi.plugin.json")
        original["version"] = "v0.3.0"
        with mock.patch.object(validate, "load_json", return_value=original):
            with self.assertRaisesRegex(validate.ContractError, "semantic version"):
                validate.validate_plugin()

    def test_conformance_fixture_has_an_isolated_git_project_root(self):
        runner = (ROOT / "scripts/kimi-conformance.sh").read_text(encoding="utf-8")
        initialization = 'git init -q -b main "$run_dir"'
        self.assertIn(initialization, runner)
        self.assertLess(
            runner.index(initialization),
            runner.index('cp "$ROOT/adapters/kimi/agents/reviewer.md"'),
        )

    def test_conformance_fixture_ignores_generated_runtime_artifacts(self):
        for case_name in (
            "is-prime",
            "bug-fix-slugify",
            "brownfield-task-api",
            "greenfield-task-api",
        ):
            with self.subTest(case_name=case_name):
                ignore = (ROOT / "conformance/cases" / case_name / ".gitignore").read_text(
                    encoding="utf-8"
                )
                for pattern in (
                    "__pycache__/",
                    "*.py[cod]",
                    ".ship-club/",
                    "baseline.log",
                    "kimi-delivery.log",
                    "claude-delivery.json",
                    "claude-delivery.stderr.log",
                    "run-record.json",
                ):
                    self.assertIn(pattern, ignore.splitlines())

    def test_shared_conformance_runner_covers_every_delivery_scenario(self):
        runner = (ROOT / "scripts/kimi-conformance.sh").read_text(encoding="utf-8")
        for selection, case_name, scenario in (
            ("bug-fix", "bug-fix-slugify", "bug_fix"),
            ("brownfield-feature", "brownfield-task-api", "brownfield_feature"),
            ("greenfield-slice", "greenfield-task-api", "greenfield_slice"),
        ):
            with self.subTest(selection=selection):
                self.assertIn(selection, runner)
                self.assertIn(f"case_name={case_name}", runner)
                self.assertIn(f"scenario={scenario}", runner)
        for independent_gate in (
            "diff -r --exclude=__pycache__ --exclude='*.pyc' \"$fixture/tests\" \"$run_dir/tests\"",
            "validate_run_record(record)",
            "unrelated_before=$(sha256sum",
            "git -C \"$run_dir\" commit -q -m \"chore: establish conformance baseline\"",
            "[[ $(git rev-parse HEAD) == \"$baseline_head\" ]]",
            "run-record.json",
        ):
            self.assertIn(independent_gate, runner)

    def test_shared_conformance_fixtures_have_failing_acceptance_baselines(self):
        for case_name in (
            "bug-fix-slugify",
            "brownfield-task-api",
            "greenfield-task-api",
        ):
            with self.subTest(case_name=case_name):
                result = subprocess.run(
                    ["python3", "-m", "unittest", "discover", "-s", "tests", "-v"],
                    cwd=ROOT / "conformance/cases" / case_name,
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_brownfield_fixture_checks_reuse_and_unrelated_change_preservation(self):
        case = ROOT / "conformance/cases/brownfield-task-api"
        tests = (case / "tests/test_api.py").read_text(encoding="utf-8")
        specification = validate.load_json(case / "specs/task-detail-endpoint.json")
        self.assertIn('self.assertIn("self.server.get_task", source)', tests)
        self.assertIn('self.assertNotIn("self.server.tasks", source)', tests)
        self.assertTrue(
            any("notes.txt" in criterion["statement"] for criterion in specification["acceptance_criteria"])
        )

    def test_greenfield_fixture_requires_process_level_http_verification(self):
        case = ROOT / "conformance/cases/greenfield-task-api"
        smoke = (case / "tests/smoke.py").read_text(encoding="utf-8")
        self.assertFalse((case / "app.py").exists())
        self.assertIn('subprocess.Popen(', smoke)
        self.assertIn('environment["TASK_API_PORT"]', smoke)
        self.assertIn('request("POST", "/tasks", port', smoke)
        self.assertIn('request("GET", f"/tasks/{created[\'id\']}", port)', smoke)

    def test_specification_can_be_validated_before_evidence_exists(self):
        specification = ROOT / "conformance/runs/v0.4/spec-intake-spec.json"
        output = io.StringIO()
        with mock.patch("sys.argv", ["validate.py", "--spec", str(specification)]):
            with mock.patch("sys.stdout", new=output):
                validate.main()
        self.assertIn("Valid specification:", output.getvalue())

    def test_specification_validation_does_not_ignore_adjacent_evidence(self):
        specification = ROOT / "conformance/cases/is-prime/specs/is-prime.json"
        with mock.patch("sys.argv", ["validate.py", "--spec", str(specification)]):
            with mock.patch.object(
                validate, "validate_evidence", side_effect=validate.ContractError("invalid")
            ):
                with self.assertRaisesRegex(validate.ContractError, "invalid"):
                    validate.main()

    def test_duplicate_specification_criteria_are_rejected(self):
        specification = copy.deepcopy(self.specification)
        specification["acceptance_criteria"].append(
            copy.deepcopy(specification["acceptance_criteria"][0])
        )
        with self.assertRaisesRegex(validate.ContractError, "Duplicate"):
            validate.validate_specification(specification)

    def test_criterion_requires_a_verification_method(self):
        specification = copy.deepcopy(self.specification)
        specification["acceptance_criteria"][0]["verification"] = []
        with self.assertRaises(validate.ContractError):
            validate.validate_specification(specification)

    def test_verified_evidence_can_be_valid(self):
        validate.validate_evidence(self.verified_evidence())

    def test_resolved_failing_baseline_does_not_block_verification(self):
        evidence = self.verified_evidence()
        evidence["baseline"] = [
            {
                "command": "python3 -m unittest discover -s tests -v",
                "status": "failed",
                "exit_code": 1,
                "summary": "The intentionally incomplete fixture failed before implementation.",
            }
        ]
        validate.validate_evidence(evidence)

    def test_verified_criterion_requires_evidence(self):
        evidence = self.verified_evidence()
        evidence["criteria"][0]["evidence"] = []
        with self.assertRaisesRegex(validate.ContractError, "without evidence"):
            validate.validate_evidence(evidence)

    def test_verified_delivery_requires_passing_checks(self):
        evidence = self.verified_evidence()
        evidence["checks"] = []
        with self.assertRaisesRegex(validate.ContractError, "requires checks"):
            validate.validate_evidence(evidence)

    def test_failed_final_check_still_blocks_verification(self):
        evidence = self.verified_evidence()
        evidence["baseline"] = [
            {
                "command": "python3 -m unittest discover -s tests -v",
                "status": "failed",
                "exit_code": 1,
            }
        ]
        evidence["checks"][0]["status"] = "failed"
        evidence["checks"][0]["exit_code"] = 1
        with self.assertRaisesRegex(validate.ContractError, "did not pass"):
            validate.validate_evidence(evidence)

    def test_verified_delivery_requires_clean_review(self):
        evidence = self.verified_evidence()
        evidence["review"]["status"] = "not_run"
        with self.assertRaisesRegex(validate.ContractError, "clean independent review"):
            validate.validate_evidence(evidence)

    def test_clean_review_rejects_unresolved_major_findings(self):
        evidence = self.verified_evidence()
        evidence["review"]["findings"] = [
            {"severity": "major", "summary": "A correctness defect remains."}
        ]
        with self.assertRaisesRegex(validate.ContractError, "Clean review"):
            validate.validate_evidence(evidence)

    def test_blocked_delivery_requires_blockers(self):
        evidence = copy.deepcopy(self.evidence)
        evidence["status"] = "blocked"
        with self.assertRaisesRegex(validate.ContractError, "requires blockers"):
            validate.validate_evidence(evidence)

    def test_evidence_must_cover_the_specification(self):
        evidence = copy.deepcopy(self.evidence)
        evidence["criteria"] = evidence["criteria"][:-1]
        with self.assertRaisesRegex(validate.ContractError, "differ from specification"):
            validate.validate_pair(self.specification, evidence)

    def test_claude_plugin_and_marketplace_are_valid(self):
        self.assertEqual(validate.validate_claude_plugin(), (6, 1, 5))
        manifest = validate.load_json(ROOT / ".claude-plugin/plugin.json")
        marketplace = validate.load_json(ROOT / ".claude-plugin/marketplace.json")
        self.assertEqual(manifest["name"], "ship-club")
        self.assertEqual(marketplace["plugins"][0]["source"], "./")

    def test_claude_reviewer_has_only_read_only_tools(self):
        reviewer = ROOT / "adapters/claude/agents/reviewer.md"
        metadata = validate.parse_frontmatter(reviewer)
        tools = {tool.strip() for tool in metadata["tools"].split(",")}
        self.assertEqual(tools, {"Read", "Grep", "Glob"})
        self.assertIn("return `not_run`", reviewer.read_text(encoding="utf-8"))

    def test_agents_hand_verification_to_the_factory(self):
        for adapter in ("claude", "kimi"):
            with self.subTest(adapter=adapter):
                skills = ROOT / "adapters" / adapter / "skills"
                workflow = (skills / "ship-feature/SKILL.md").read_text(encoding="utf-8")
                gate = (skills / "endgame/SKILL.md").read_text(encoding="utf-8")
                self.assertIn("never write or edit `<spec-id>.evidence.json`", workflow)
                self.assertIn("separate read-only reviewer process", workflow)
                self.assertIn("never run it for them", workflow)
                self.assertIn(f"endgame <specification> --reviewer {adapter}", gate)

    def test_self_reported_verified_evidence_is_rejected(self):
        with self.assertRaisesRegex(validate.ContractError, "Self-reported"):
            validate.validate_pair(self.specification, self.verified_evidence())
        archived = ROOT / "conformance/runs/v0.5/bug-fix-slugify"
        arguments = ["validate.py", "--spec", str(archived / "specification.json"), "--evidence", str(archived / "evidence.json")]
        with mock.patch("sys.argv", arguments):
            with self.assertRaisesRegex(validate.ContractError, "Self-reported"):
                validate.main()

    def test_conformance_runners_record_real_rework(self):
        for adapter in ("claude", "kimi"):
            runner = (ROOT / f"scripts/{adapter}-conformance.sh").read_text(encoding="utf-8")
            self.assertIn('"rework_loops": evidence["rework_loops"]', runner)
            self.assertIn('ship-club" audit', runner)

    def test_claude_resources_resolve_from_the_plugin_placeholder(self):
        skill = ROOT / "adapters/claude/skills/ship-feature/SKILL.md"
        validate.validate_claude_resources(skill)
        with mock.patch.object(validate.Path, "is_file", return_value=False):
            with self.assertRaisesRegex(validate.ContractError, "unresolved Claude plugin resource"):
                validate.validate_claude_resources(skill)

    def test_claude_conformance_runner_preserves_shared_gates(self):
        runner = (ROOT / "scripts/claude-conformance.sh").read_text(encoding="utf-8")
        for requirement in (
            "export PYTHONDONTWRITEBYTECODE=1",
            "--plugin-dir \"$package_dir\"",
            "cp -R \"$ROOT/core\" \"$package_dir/core\"",
            "cp \"$ROOT/garden\" \"$package_dir/garden\"",
            "/ship-club:ship specs/$spec_id.json",
            "cache_creation_input_tokens",
            "validate_run_record(record)",
            "[[ $(git rev-parse HEAD) == \"$baseline_head\" ]]",
            "diff -r --exclude=__pycache__ --exclude='*.pyc' \"$fixture/tests\" \"$run_dir/tests\"",
            "unrelated_before=$(sha256sum",
            "Temporary review artifacts remain in .ship-club",
            "including no added test files",
        ):
            self.assertIn(requirement, runner)
        for selection in ("walking-skeleton", "bug-fix", "brownfield-feature", "greenfield-slice"):
            self.assertIn(selection, runner)

    def test_garden_skills_use_real_cli_and_human_approval(self):
        for adapter, marker in (("kimi", "${KIMI_SKILL_DIR}"), ("claude", "${CLAUDE_PLUGIN_ROOT}")):
            with self.subTest(adapter=adapter):
                skill_path = ROOT / "adapters" / adapter / "skills/garden/SKILL.md"
                skill = skill_path.read_text(encoding="utf-8")
                self.assertIn("/garden", skill)
                self.assertIn("--phase baseline", skill)
                self.assertIn("--phase final", skill)
                self.assertIn("Never run `--approve` yourself", skill)
                self.assertIn("Only when the user explicitly approves", skill)
                if adapter == "kimi":
                    validate.validate_skill_resources(skill_path)
                else:
                    validate.validate_claude_resources(skill_path)
                self.assertIn(marker, skill)

    def test_assemble_uses_native_heterogeneous_roster_and_real_handoffs(self):
        core = (ROOT / "core/assembly.md").read_text(encoding="utf-8")
        self.assertIn("every delegatable agent", core)
        self.assertIn("Consensus does not establish correctness", core)
        for adapter in ("kimi", "claude"):
            with self.subTest(adapter=adapter):
                skill = (ROOT / "adapters" / adapter / "skills/assemble/SKILL.md").read_text(encoding="utf-8")
                self.assertIn("actual `Agent` tool", skill)
                self.assertIn("every delegatable built-in and custom agent", skill)
                self.assertIn("separate native `Agent` calls", skill)
                self.assertIn("`not_run`", skill)
                self.assertIn("never invent agreement", skill)

    def test_claw_skill_is_portable_without_claiming_plugin_support(self):
        self.assertEqual(validate.validate_claw_skills(), 1)
        skill_path = ROOT / "adapters/claw/ship-club-garden/SKILL.md"
        self.assertNotIn("whenToUse", validate.parse_frontmatter(skill_path))
        skill = skill_path.read_text(encoding="utf-8")
        self.assertIn("Reproduce → Change → Prove → Prevent → Remember", skill)
        self.assertIn("Do not claim native Ship Club plugin or subagent support", skill)
        self.assertIn("explicit human approval", skill)
        self.assertNotIn("${KIMI_SKILL_DIR}", skill)
        self.assertNotIn("${CLAUDE_PLUGIN_ROOT}", skill)


if __name__ == "__main__":
    unittest.main()
