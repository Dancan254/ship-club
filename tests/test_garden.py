import json
import subprocess
import sys
import tempfile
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

    def garden(self, *arguments, expected=0):
        result = subprocess.run(
            [sys.executable, str(ROOT / "garden"), *arguments],
            cwd=self.project,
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
            "python3 -c \"print('operations=2')\"",
            "--summary",
            "The baseline measured two operations.",
        )

    def final(self):
        self.garden(
            "prove",
            str(self.project),
            "--id",
            "retry-proof",
            "--phase",
            "final",
            "--proof-summary",
            "Concurrent retries must not duplicate an operation.",
            "--command",
            "python3 -m unittest discover -s tests -v",
            "--summary",
            "The final concurrency check passed.",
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
        self.assertEqual(proof["baseline"]["exit_code"], 0)
        self.assertEqual(proof["final"]["exit_code"], 0)
        counts = validate.validate_garden_state(self.project / ".ship-club/garden")
        self.assertEqual(counts["proofs"], 1)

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
            "--command",
            "python3 -c \"import sys; sys.exit(7)\"",
            "--summary",
            "The final behavior still failed.",
            expected=1,
        )
        proof = json.loads(
            (self.project / ".ship-club/garden/proofs/retry-proof.json").read_text(encoding="utf-8")
        )
        self.assertEqual(proof["status"], "blocked")
        self.assertEqual(proof["final"]["exit_code"], 7)
        validate.validate_garden_state(self.project / ".ship-club/garden")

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
            "--approve",
        )
        self.garden(*arguments, expected=1)
        self.garden(*arguments, "--approved-by", "Test Human")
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
        self.garden(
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
            "--approve",
            "--approved-by",
            "Test Human",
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
        self.garden(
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
            "--approve",
            "--approved-by",
            "Test Human",
            expected=1,
        )

    def test_wall_escapes_content_and_shows_approval(self):
        self.initialize()
        self.baseline()
        self.final()
        self.garden(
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
            "--approve",
            "--approved-by",
            "Test Human",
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
                {"name": "reviewer", "task": "Assess risks.", "status": "completed", "summary": "Reviewed."}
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


if __name__ == "__main__":
    unittest.main()
