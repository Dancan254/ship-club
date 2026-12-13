import json
import os
from pathlib import Path

from jsonschema import Draft202012Validator, validate

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "core/schemas/verification.schema.json"
OUTCOMES = {"success", "failure", "cancelled", "skipped"}


def build_verification(environ):
    required = (
        "GITHUB_REPOSITORY",
        "GITHUB_SHA",
        "GITHUB_WORKFLOW",
        "GITHUB_JOB",
        "GITHUB_EVENT_NAME",
        "GITHUB_REF",
        "GITHUB_RUN_ID",
        "GITHUB_RUN_ATTEMPT",
        "GITHUB_SERVER_URL",
        "CHECKS_JSON",
    )
    missing = [name for name in required if not environ.get(name)]
    if missing:
        raise ValueError(f"Missing verification environment: {', '.join(missing)}")

    raw_checks = json.loads(environ["CHECKS_JSON"])
    if not isinstance(raw_checks, list) or not raw_checks:
        raise ValueError("CHECKS_JSON must contain at least one check")

    checks = []
    for item in raw_checks:
        command = item.get("command", "").strip()
        outcome = item.get("outcome")
        if not command or outcome not in OUTCOMES:
            raise ValueError("Every verification check needs a command and valid outcome")
        checks.append({
            "command": command,
            "status": "passed" if outcome == "success" else "failed",
            "outcome": outcome,
        })

    return {
        "schema_version": "1.0",
        "source": "github_actions",
        "repository": environ["GITHUB_REPOSITORY"],
        "commit_sha": environ["GITHUB_SHA"],
        "workflow": environ["GITHUB_WORKFLOW"],
        "job": environ["GITHUB_JOB"],
        "event_name": environ["GITHUB_EVENT_NAME"],
        "ref": environ["GITHUB_REF"],
        "run_id": environ["GITHUB_RUN_ID"],
        "run_attempt": environ["GITHUB_RUN_ATTEMPT"],
        "run_url": f"{environ['GITHUB_SERVER_URL']}/{environ['GITHUB_REPOSITORY']}/actions/runs/{environ['GITHUB_RUN_ID']}",
        "status": "passed" if all(item["outcome"] == "success" for item in raw_checks) else "failed",
        "checks": checks,
    }


def write_verification(environ, directory):
    report = build_verification(environ)
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validate(report, schema)
    destination = Path(directory) / f"ship-club-verification-{report['job']}.json"
    destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return destination


def main():
    destination = write_verification(os.environ, Path.cwd())
    report = json.loads(destination.read_text(encoding="utf-8"))
    print(f"Wrote {destination} with status {report['status']}")


if __name__ == "__main__":
    main()
