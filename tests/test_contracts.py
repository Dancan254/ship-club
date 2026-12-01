import copy
import unittest
from pathlib import Path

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
        self.assertGreaterEqual(counts["skills"], 3)
        self.assertGreaterEqual(counts["agents"], 1)

    def test_reviewer_has_no_shell_or_mutation_tools(self):
        reviewer = (ROOT / "adapters/kimi/agents/reviewer.md").read_text(encoding="utf-8")
        frontmatter = reviewer.split("---", 2)[1]
        for tool in ("Bash", "Write", "Edit"):
            self.assertNotIn(f"  - {tool}\n", frontmatter)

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


if __name__ == "__main__":
    unittest.main()
