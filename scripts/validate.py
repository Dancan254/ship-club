#!/usr/bin/env python3
import argparse
import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SPECIFICATION_SCHEMA_PATH = ROOT / "core/schemas/specification.schema.json"
EVIDENCE_SCHEMA_PATH = ROOT / "core/schemas/evidence.schema.json"


class ContractError(ValueError):
    pass


def load_json(path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def validate_schema(instance, schema):
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema).iter_errors(instance),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        messages = []
        for error in errors:
            location = ".".join(str(part) for part in error.absolute_path) or "<root>"
            messages.append(f"{location}: {error.message}")
        raise ContractError("\n".join(messages))


def require_unique(items, description):
    if len(items) != len(set(items)):
        raise ContractError(f"Duplicate {description}")


def validate_specification(specification, schema=None):
    schema = schema or load_json(SPECIFICATION_SCHEMA_PATH)
    validate_schema(specification, schema)
    criterion_ids = [item["id"] for item in specification["acceptance_criteria"]]
    require_unique(criterion_ids, "acceptance criterion ids")


def validate_evidence(evidence, schema=None):
    schema = schema or load_json(EVIDENCE_SCHEMA_PATH)
    validate_schema(evidence, schema)

    criteria = evidence["criteria"]
    require_unique([item["id"] for item in criteria], "evidence criterion ids")

    for criterion in criteria:
        if criterion["status"] == "verified" and not criterion["evidence"]:
            raise ContractError(f"{criterion['id']} is verified without evidence")

    for check in [*evidence.get("baseline", []), *evidence["checks"]]:
        if check["status"] == "passed" and check.get("exit_code") != 0:
            raise ContractError(f"Passed check lacks exit_code 0: {check['command']}")
        if check["status"] == "failed" and check.get("exit_code") == 0:
            raise ContractError(f"Failed check cannot have exit_code 0: {check['command']}")

    review = evidence["review"]
    blocking_findings = [
        finding
        for finding in review["findings"]
        if finding["severity"] in {"blocker", "major"}
    ]
    if review["status"] == "clean" and blocking_findings:
        raise ContractError("Clean review contains blocker or major findings")
    if review["status"] == "changes_requested" and not review["findings"]:
        raise ContractError("changes_requested review has no findings")
    if evidence["status"] == "blocked" and not evidence.get("blockers"):
        raise ContractError("Blocked evidence requires blockers")

    if evidence["status"] == "verified":
        if not criteria or any(item["status"] != "verified" for item in criteria):
            raise ContractError("Verified delivery has unverified criteria")
        if not evidence["checks"]:
            raise ContractError("Verified delivery requires checks")
        if any(check["status"] != "passed" for check in evidence["checks"]):
            raise ContractError("Verified delivery contains a check that did not pass")
        if review["status"] != "clean":
            raise ContractError("Verified delivery requires a clean independent review")


def validate_pair(specification, evidence):
    if evidence["spec_id"] != specification["id"]:
        raise ContractError("Evidence spec_id does not match the specification id")

    expected = {item["id"] for item in specification["acceptance_criteria"]}
    actual = {item["id"] for item in evidence["criteria"]}
    if expected != actual:
        raise ContractError(
            f"Evidence criteria differ from specification; missing={sorted(expected - actual)}, "
            f"extra={sorted(actual - expected)}"
        )


def parse_frontmatter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ContractError(f"{path}: missing frontmatter")
    try:
        frontmatter = text.split("---", 2)[1]
    except IndexError as error:
        raise ContractError(f"{path}: unterminated frontmatter") from error

    values = {}
    for line in frontmatter.splitlines():
        match = re.match(r"^([A-Za-z][A-Za-z0-9_]*):\s*(.*)$", line)
        if match:
            values[match.group(1)] = match.group(2).strip()
    return values


def validate_relative_directory(root, value, field):
    if not isinstance(value, str) or not value.startswith("./"):
        raise ContractError(f"Plugin {field} must be a ./ relative path")
    path = (root / value).resolve()
    if ROOT not in path.parents or not path.is_dir():
        raise ContractError(f"Plugin {field} does not identify a directory inside the project")
    return path


def validate_plugin():
    manifest = load_json(ROOT / "kimi.plugin.json")
    for field in ("name", "version", "description", "skills", "agents", "commands"):
        if field not in manifest:
            raise ContractError(f"Plugin manifest is missing {field}")

    skills_dir = validate_relative_directory(ROOT, manifest["skills"], "skills")
    agents_dir = validate_relative_directory(ROOT, manifest["agents"], "agents")
    commands_dir = validate_relative_directory(ROOT, manifest["commands"], "commands")

    skill_paths = sorted(skills_dir.glob("*/SKILL.md"))
    if not skill_paths:
        raise ContractError("Plugin has no skills")
    for path in skill_paths:
        metadata = parse_frontmatter(path)
        for field in ("name", "description"):
            if not metadata.get(field):
                raise ContractError(f"{path}: missing {field}")
        if metadata["name"] != path.parent.name:
            raise ContractError(f"{path}: skill name must match its directory")

    agent_paths = sorted(agents_dir.glob("*.md"))
    if not agent_paths:
        raise ContractError("Plugin has no agents")
    for path in agent_paths:
        metadata = parse_frontmatter(path)
        if not metadata.get("description"):
            raise ContractError(f"{path}: missing description")

    command_paths = sorted(commands_dir.glob("*.md"))
    if not command_paths:
        raise ContractError("Plugin has no commands")
    for path in command_paths:
        if not parse_frontmatter(path).get("description"):
            raise ContractError(f"{path}: missing description")

    return len(skill_paths), len(agent_paths), len(command_paths)


def validate_repository():
    specification_schema = load_json(SPECIFICATION_SCHEMA_PATH)
    evidence_schema = load_json(EVIDENCE_SCHEMA_PATH)
    Draft202012Validator.check_schema(specification_schema)
    Draft202012Validator.check_schema(evidence_schema)

    specification_paths = sorted(ROOT.glob("conformance/cases/*/specs/*.json"))
    specification_paths = [
        path for path in specification_paths if not path.name.endswith(".evidence.json")
    ]
    if not specification_paths:
        raise ContractError("No conformance specifications found")

    evidence_count = 0
    for specification_path in specification_paths:
        specification = load_json(specification_path)
        validate_specification(specification, specification_schema)
        evidence_path = specification_path.with_name(
            f"{specification['id']}.evidence.json"
        )
        if not evidence_path.exists():
            raise ContractError(f"Missing evidence document: {evidence_path}")
        evidence = load_json(evidence_path)
        validate_evidence(evidence, evidence_schema)
        validate_pair(specification, evidence)
        evidence_count += 1

    skill_count, agent_count, command_count = validate_plugin()
    return {
        "specifications": len(specification_paths),
        "evidence": evidence_count,
        "skills": skill_count,
        "agents": agent_count,
        "commands": command_count,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate Ship Club contracts and adapter structure")
    parser.add_argument("--spec", type=Path, help="Validate one specification and its evidence")
    parser.add_argument("--evidence", type=Path, help="Evidence paired with --spec")
    args = parser.parse_args()

    if args.evidence and not args.spec:
        parser.error("--evidence requires --spec")

    if args.spec:
        specification = load_json(args.spec)
        validate_specification(specification)
        evidence_path = args.evidence or args.spec.with_name(
            f"{specification['id']}.evidence.json"
        )
        evidence = load_json(evidence_path)
        validate_evidence(evidence)
        validate_pair(specification, evidence)
        print(f"Valid specification and evidence: {args.spec}")
        return

    counts = validate_repository()
    print("Ship Club validation passed: " + ", ".join(f"{key}={value}" for key, value in counts.items()))


if __name__ == "__main__":
    try:
        main()
    except (ContractError, FileNotFoundError, json.JSONDecodeError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
