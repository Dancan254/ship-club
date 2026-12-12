import json
import tempfile
import unittest
from pathlib import Path

from scripts.write_verification import build_verification, write_verification


class CiVerificationTest(unittest.TestCase):
    def environment(self, outcomes=("success", "success")):
        checks = [
            {"command": f"check-{index}", "outcome": outcome}
            for index, outcome in enumerate(outcomes, start=1)
        ]
        return {
            "GITHUB_REPOSITORY": "Dancan254/ship-club",
            "GITHUB_SHA": "a" * 40,
            "GITHUB_WORKFLOW": "ci",
            "GITHUB_JOB": "contracts",
            "GITHUB_EVENT_NAME": "pull_request",
            "GITHUB_REF": "refs/pull/12/merge",
            "GITHUB_RUN_ID": "123456789",
            "GITHUB_RUN_ATTEMPT": "1",
            "GITHUB_SERVER_URL": "https://github.com",
            "CHECKS_JSON": json.dumps(checks),
        }

    def test_successful_report_links_the_exact_commit_and_run(self):
        report = build_verification(self.environment())
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["commit_sha"], "a" * 40)
        self.assertEqual(
            report["run_url"],
            "https://github.com/Dancan254/ship-club/actions/runs/123456789",
        )
        self.assertTrue(all(check["status"] == "passed" for check in report["checks"]))

    def test_cancelled_or_skipped_checks_fail_verification(self):
        for outcome in ("failure", "cancelled", "skipped"):
            with self.subTest(outcome=outcome):
                report = build_verification(self.environment(("success", outcome)))
                self.assertEqual(report["status"], "failed")
                self.assertEqual(report["checks"][1]["status"], "failed")
                self.assertEqual(report["checks"][1]["outcome"], outcome)

    def test_empty_checks_are_rejected(self):
        environment = self.environment()
        environment["CHECKS_JSON"] = "[]"
        with self.assertRaisesRegex(ValueError, "at least one check"):
            build_verification(environment)

    def test_written_report_satisfies_the_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = write_verification(self.environment(), directory)
            report = json.loads(Path(destination).read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], "1.0")
            self.assertEqual(Path(destination).name, "ship-club-verification-contracts.json")


if __name__ == "__main__":
    unittest.main()
