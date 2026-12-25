#!/usr/bin/env python3
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SPECIFICATION_SCHEMA_PATH = ROOT / "core/schemas/specification.schema.json"
EVIDENCE_SCHEMA_PATH = ROOT / "core/schemas/evidence.schema.json"
RUN_RECORD_SCHEMA_PATH = ROOT / "core/schemas/run-record.schema.json"
VERIFICATION_SCHEMA_PATH = ROOT / "core/schemas/verification.schema.json"
VERIFICATION_MAP_SCHEMA_PATH = ROOT / "core/schemas/verification-map.schema.json"
PROOF_SCHEMA_PATH = ROOT / "core/schemas/proof.schema.json"
LEARNING_SCHEMA_PATH = ROOT / "core/schemas/learning.schema.json"
ASSEMBLY_SCHEMA_PATH = ROOT / "core/schemas/assembly.schema.json"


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


def validate_observation(observation, description):
    if observation["status"] == "passed" and observation["exit_code"] != 0:
        raise ContractError(f"Passed {description} lacks exit_code 0")
    if observation["status"] == "failed" and observation["exit_code"] == 0:
        raise ContractError(f"Failed {description} cannot have exit_code 0")


def require_unique(items, description):
    if len(items) != len(set(items)):
        raise ContractError(f"Duplicate {description}")


def validate_specification(specification, schema=None):
    schema = schema or load_json(SPECIFICATION_SCHEMA_PATH)
    validate_schema(specification, schema)
    criterion_ids = [item["id"] for item in specification["acceptance_criteria"]]
    require_unique(criterion_ids, "acceptance criterion ids")

    risk = specification.get("risk", {})
    strict = specification.get("lane") == "strict"
    if risk.get("level") == "high" or strict:
        missing = [field for field in ("areas", "rollout", "rollback") if not risk.get(field)]
        if missing:
            raise ContractError(f"High-risk work requires risk fields: {', '.join(missing)}")
    if specification["schema_version"] == "1.0":
        return

    if risk["level"] == "high" and not strict:
        raise ContractError("High-risk work must use the strict lane")
    if strict and not specification.get("plan"):
        raise ContractError("Strict work requires an implementation plan for human approval")
    checks = specification["checks"]
    require_unique([check["id"] for check in checks], "check ids")
    covered = {criterion for check in checks for criterion in check["criteria"]}
    if covered != set(criterion_ids):
        raise ContractError(
            f"Checks must cover exactly the acceptance criteria; missing={sorted(set(criterion_ids) - covered)}, "
            f"unknown={sorted(covered - set(criterion_ids))}"
        )
    if not any(check["baseline"] == "fail" for check in checks):
        raise ContractError("At least one check must fail at baseline; otherwise nothing proves the change")


def specification_digest(specification):
    canonical = json.dumps(specification, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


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
    if specification["schema_version"] == "1.0":
        return
    if evidence["schema_version"] == "1.0":
        if evidence["status"] == "verified":
            raise ContractError("Self-reported evidence cannot be verified; run ship-club endgame")
        return

    digest = specification_digest(specification)
    if evidence["spec_sha256"] != digest:
        raise ContractError("Evidence was recorded for a different version of the specification")
    if evidence["lane"] != specification["lane"]:
        raise ContractError("Evidence lane does not match the specification")
    if evidence["status"] != "verified":
        return
    declared = [(check["id"], check["command"]) for check in specification["checks"]]
    for phase in ("baseline", "checks"):
        if [(check.get("id"), check["command"]) for check in evidence[phase]] != declared:
            raise ContractError(f"Evidence {phase} does not match the checks declared in the specification")
    for declared_check, observed in zip(specification["checks"], evidence["baseline"]):
        if observed["status"] != {"fail": "failed", "pass": "passed"}[declared_check["baseline"]]:
            raise ContractError(f"Baseline did not {declared_check['baseline']}: {declared_check['id']}")
    if not evidence["review"].get("reviewer"):
        raise ContractError("Verified evidence must name its reviewer")
    if specification["lane"] == "strict" and "approval" not in evidence:
        raise ContractError("Strict evidence requires human approval of the specification")
    if "approval" in evidence and (
        evidence["approval"]["spec_sha256"] != digest or evidence["approval"]["spec_id"] != specification["id"]
    ):
        raise ContractError("Approval was given for a different version of the specification")


def validate_run_record(record, schema=None):
    schema = schema or load_json(RUN_RECORD_SCHEMA_PATH)
    validate_schema(record, schema)
    require_unique(record["scope_changes"], "run-record scope paths")

    token_usage = record["token_usage"]
    if token_usage["status"] == "recorded":
        detail_fields = ("input_other", "output", "input_cache_read", "input_cache_creation")
        if token_usage["total"] is None or any(
            field not in token_usage for field in detail_fields
        ):
            raise ContractError("Recorded token usage requires a total and usage details")
        if token_usage["total"] != sum(token_usage[field] for field in detail_fields):
            raise ContractError("Recorded token total does not match its usage details")
    if token_usage["status"] == "unavailable" and token_usage["total"] is not None:
        raise ContractError("Unavailable token usage cannot include a total")

    lane = record.get("lane")
    if lane == "quick" and record["status"] != "tested":
        raise ContractError("Quick run records must use tested status")
    if lane in ("standard", "strict") and record["status"] == "tested":
        raise ContractError("Standard and Strict run records cannot use tested status")

    if record["status"] in ("tested", "verified"):
        if not record["checks"]:
            raise ContractError("Successful run record requires checks")
        if any(
            check["status"] != "passed" or check["exit_code"] != 0
            for check in record["checks"]
        ):
            raise ContractError("Successful run record contains a check that did not pass")


def validate_run_summary(summary, records):
    if not records:
        raise ContractError("Run summary requires run records")

    def counts(field):
        values = [record[field] for record in records]
        return {value: values.count(value) for value in sorted(set(values))}

    elapsed_total = sum(record["elapsed_seconds"] for record in records)
    expected = {
        "runs": len(records),
        "scenarios": counts("scenario"),
        "statuses": counts("status"),
        "elapsed_seconds": {
            "total": elapsed_total,
            "mean": round(elapsed_total / len(records), 1),
        },
        "token_usage": {
            "recorded_runs": sum(
                record["token_usage"]["status"] == "recorded" for record in records
            ),
            "input_other": sum(
                record["token_usage"].get("input_other", 0) for record in records
            ),
            "output": sum(record["token_usage"].get("output", 0) for record in records),
            "input_cache_read": sum(
                record["token_usage"].get("input_cache_read", 0) for record in records
            ),
            "input_cache_creation": sum(
                record["token_usage"].get("input_cache_creation", 0)
                for record in records
            ),
            "total_including_cache_reads": sum(
                record["token_usage"]["total"] or 0 for record in records
            ),
        },
        "rework_loops": sum(record["rework_loops"] for record in records),
        "human_interventions": sum(
            len(record["human_interventions"]) for record in records
        ),
        "review_findings": sum(len(record["review_findings"]) for record in records),
    }
    if summary != expected:
        raise ContractError("Run summary does not match its run records")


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


def validate_skill_resources(path):
    text = path.read_text(encoding="utf-8")
    for match in re.finditer(r"\$\{KIMI_SKILL_DIR\}/([^`\s\"']+)", text):
        resource = (path.parent / match.group(1)).resolve()
        if ROOT not in resource.parents or not resource.is_file():
            raise ContractError(f"{path}: unresolved skill resource {match.group(1)}")


def validate_plugin():
    manifest = load_json(ROOT / "kimi.plugin.json")
    for field in ("name", "version", "description", "skills", "agents", "commands"):
        if field not in manifest:
            raise ContractError(f"Plugin manifest is missing {field}")

    if not re.fullmatch(r"[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*(@[A-Za-z0-9_-]+)?", manifest["name"]):
        raise ContractError("Plugin name does not match Kimi Code's documented identifier format")
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", manifest["version"]):
        raise ContractError("Plugin version must be an unqualified semantic version")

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
        validate_skill_resources(path)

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


def validate_claude_resources(path):
    plugin_root = ROOT
    text = path.read_text(encoding="utf-8")
    for match in re.finditer(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^`\s\"']+)", text):
        resource = (plugin_root / match.group(1)).resolve()
        if ROOT not in resource.parents or not resource.is_file():
            raise ContractError(f"{path}: unresolved Claude plugin resource {match.group(1)}")


def validate_claude_plugin():
    plugin_root = ROOT
    component_root = ROOT / "adapters/claude"
    manifest = load_json(plugin_root / ".claude-plugin/plugin.json")
    for field in ("name", "version", "description", "author"):
        if field not in manifest:
            raise ContractError(f"Claude plugin manifest is missing {field}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", manifest["name"]):
        raise ContractError("Claude plugin name must be kebab-case")
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", manifest["version"]):
        raise ContractError("Claude plugin version must be an unqualified semantic version")

    skill_paths = sorted((component_root / "skills").glob("*/SKILL.md"))
    if not skill_paths:
        raise ContractError("Claude plugin has no skills")
    for path in skill_paths:
        metadata = parse_frontmatter(path)
        for field in ("name", "description"):
            if not metadata.get(field):
                raise ContractError(f"{path}: missing {field}")
        if metadata["name"] != path.parent.name:
            raise ContractError(f"{path}: skill name must match its directory")
        validate_claude_resources(path)

    agent_paths = sorted((component_root / "agents").glob("*.md"))
    if not agent_paths:
        raise ContractError("Claude plugin has no agents")
    for path in agent_paths:
        metadata = parse_frontmatter(path)
        for field in ("name", "description", "tools"):
            if not metadata.get(field):
                raise ContractError(f"{path}: missing {field}")

    command_paths = sorted((component_root / "commands").glob("*.md"))
    if not command_paths:
        raise ContractError("Claude plugin has no commands")
    for path in command_paths:
        if not parse_frontmatter(path).get("description"):
            raise ContractError(f"{path}: missing description")

    marketplace = load_json(ROOT / ".claude-plugin/marketplace.json")
    entries = [entry for entry in marketplace["plugins"] if entry["name"] == manifest["name"]]
    if len(entries) != 1:
        raise ContractError("Claude marketplace must contain exactly one Ship Club plugin entry")
    source = entries[0]["source"]
    if not isinstance(source, str) or not source.startswith("./"):
        raise ContractError("Claude marketplace plugin source must be a ./ relative path")
    source_path = (ROOT / source).resolve()
    if source_path != plugin_root.resolve():
        raise ContractError("Claude marketplace plugin source does not match the adapter directory")

    return len(skill_paths), len(agent_paths), len(command_paths)


def validate_claw_skills():
    skill_paths = sorted((ROOT / "adapters/claw").glob("*/SKILL.md"))
    if not skill_paths:
        raise ContractError("Kimi Claw portable skills are missing")
    for path in skill_paths:
        metadata = parse_frontmatter(path)
        for field in ("name", "description"):
            if not metadata.get(field):
                raise ContractError(f"{path}: missing {field}")
        if metadata["name"] != path.parent.name:
            raise ContractError(f"{path}: skill name must match its directory")
    return len(skill_paths)


def validate_garden_state(garden_dir):
    garden_dir = garden_dir.resolve()
    if garden_dir.name != "garden" or garden_dir.parent.name != ".ship-club":
        raise ContractError("Garden state must be a project's .ship-club/garden directory")
    project = garden_dir.parent.parent
    verification_map_path = garden_dir / "verification-map.json"
    verification_map = load_json(verification_map_path)
    validate_schema(verification_map, load_json(VERIFICATION_MAP_SCHEMA_PATH))
    require_unique([item["id"] for item in verification_map["commands"]], "verification command ids")
    require_unique([item["id"] for item in verification_map["journeys"]], "journey ids")

    proofs = {}
    proof_schema = load_json(PROOF_SCHEMA_PATH)
    for path in sorted((garden_dir / "proofs").glob("*.json")):
        proof = load_json(path)
        validate_schema(proof, proof_schema)
        if path.stem != proof["id"]:
            raise ContractError(f"Proof filename does not match its id: {path}")
        validate_observation(proof["baseline"], f"baseline observation: {path}")
        if "final" in proof:
            validate_observation(proof["final"], f"final observation: {path}")
        if proof["baseline"]["exit_code"] == 0:
            raise ContractError(f"Baseline must reproduce the defect by failing: {path}")
        if "final" in proof and proof["final"]["command"] != proof["baseline"]["command"]:
            raise ContractError(f"Final observation must rerun the baseline command: {path}")
        if proof["status"] == "proved" and (
            "final" not in proof or proof["final"]["exit_code"] != 0
        ):
            raise ContractError(f"Proved runtime record lacks a passing final observation: {path}")
        if proof["status"] == "baselined" and "final" in proof:
            raise ContractError(f"Baselined runtime record cannot contain a final observation: {path}")
        if proof["status"] == "blocked" and (
            "final" not in proof or proof["final"]["exit_code"] == 0
        ):
            raise ContractError(f"Blocked runtime record requires a failing final observation: {path}")
        proofs[proof["id"]] = proof

    journey_ids = {item["id"] for item in verification_map["journeys"]}
    for proof in proofs.values():
        if "journey" in proof and proof["journey"] not in journey_ids:
            raise ContractError(f"Proof references an unknown journey: {proof['id']}")
    for journey in verification_map["journeys"]:
        if "proof_id" in journey and journey["proof_id"] not in proofs:
            raise ContractError(f"Journey references an unknown proof: {journey['id']}")

    learning_schema = load_json(LEARNING_SCHEMA_PATH)
    learning_count = 0
    for path in sorted((garden_dir / "learnings").glob("*.json")):
        learning = load_json(path)
        validate_schema(learning, learning_schema)
        if path.stem != learning["id"]:
            raise ContractError(f"Learning filename does not match its id: {path}")
        if "check" in learning:
            validate_observation(learning["check"], f"learning check: {path}")
        if learning["status"] == "active":
            if learning["proof_id"] not in proofs or proofs[learning["proof_id"]]["status"] != "proved":
                raise ContractError(f"Active learning lacks a proved runtime proof: {path}")
            if "approval" not in learning:
                raise ContractError(f"Active learning lacks human approval: {path}")
            if learning.get("check", {}).get("status") != "passed" or learning["check"].get("exit_code") != 0:
                raise ContractError(f"Active learning lacks a passing prevention check: {path}")
            artifact = Path(learning["prevention"]["artifact"])
            resolved = (project / artifact).resolve()
            if artifact.is_absolute() or ".." in artifact.parts or project not in resolved.parents or not resolved.is_file():
                raise ContractError(f"Active learning artifact is not a project file: {path}")
            if learning["prevention"]["kind"] == "documentation" and not learning["prevention"].get("documentation_reason"):
                raise ContractError(f"Active documentation learning lacks a reason: {path}")
        elif "approval" in learning:
            raise ContractError(f"Proposed learning cannot contain approval: {path}")
        learning_count += 1

    assembly_schema = load_json(ASSEMBLY_SCHEMA_PATH)
    assembly_count = 0
    for path in sorted((garden_dir / "assemblies").glob("*.json")):
        assembly = load_json(path)
        validate_schema(assembly, assembly_schema)
        if path.stem != assembly["id"]:
            raise ContractError(f"Assembly filename does not match its id: {path}")
        require_unique([agent["name"] for agent in assembly["agents"]], "assembly agent names")
        for agent in assembly["agents"]:
            if agent["status"] in {"completed", "failed"} and not agent.get("summary"):
                raise ContractError(f"{agent['status']} agent handoff lacks a summary: {path}")
        unsettled = {"pending", "dispatched"}
        settled = [agent for agent in assembly["agents"] if agent["status"] not in unsettled]
        if assembly["status"] == "collecting" and len(settled) == len(assembly["agents"]):
            raise ContractError(f"Collecting assembly has no unsettled agents: {path}")
        if assembly["status"] in {"ready", "blocked"} and len(settled) != len(assembly["agents"]):
            raise ContractError(f"Settled assembly still has pending or dispatched agents: {path}")
        if assembly["status"] == "ready" and not any(agent["status"] == "completed" for agent in assembly["agents"]):
            raise ContractError(f"Ready assembly has no completed handoff: {path}")
        assembly_count += 1

    return {
        "verification_maps": 1,
        "proofs": len(proofs),
        "learnings": learning_count,
        "assemblies": assembly_count,
    }


def validate_repository():
    specification_schema = load_json(SPECIFICATION_SCHEMA_PATH)
    evidence_schema = load_json(EVIDENCE_SCHEMA_PATH)
    run_record_schema = load_json(RUN_RECORD_SCHEMA_PATH)
    verification_schema = load_json(VERIFICATION_SCHEMA_PATH)
    Draft202012Validator.check_schema(specification_schema)
    Draft202012Validator.check_schema(evidence_schema)
    Draft202012Validator.check_schema(run_record_schema)
    Draft202012Validator.check_schema(verification_schema)
    for schema_path in (
        VERIFICATION_MAP_SCHEMA_PATH,
        PROOF_SCHEMA_PATH,
        LEARNING_SCHEMA_PATH,
        ASSEMBLY_SCHEMA_PATH,
    ):
        Draft202012Validator.check_schema(load_json(schema_path))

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

    run_record_count = 0
    for version_dir in sorted(ROOT.glob("conformance/runs/*")):
        if not version_dir.is_dir():
            continue
        run_records = []
        for run_dir in sorted(version_dir.iterdir()):
            if not run_dir.is_dir():
                continue
            run_record = load_json(run_dir / "run-record.json")
            validate_run_record(run_record, run_record_schema)
            specification_path = run_dir / "specification.json"
            if specification_path.exists():
                specification = load_json(specification_path)
                evidence = load_json(run_dir / "evidence.json")
                validate_specification(specification, specification_schema)
                validate_evidence(evidence, evidence_schema)
                validate_pair(specification, evidence)
            elif run_record.get("lane") != "quick":
                raise ContractError(f"Non-Quick run lacks specification: {run_dir}")
            run_records.append(run_record)
        validate_run_summary(load_json(version_dir / "summary.json"), run_records)
        run_record_count += len(run_records)

    kimi_counts = validate_plugin()
    claude_counts = validate_claude_plugin()
    claw_skill_count = validate_claw_skills()
    skill_count, agent_count, command_count = (
        kimi + claude for kimi, claude in zip(kimi_counts, claude_counts)
    )
    return {
        "specifications": len(specification_paths),
        "evidence": evidence_count,
        "run_records": run_record_count,
        "skills": skill_count,
        "agents": agent_count,
        "commands": command_count,
        "claw_skills": claw_skill_count,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate Ship Club contracts and adapter structure")
    parser.add_argument("--spec", type=Path, help="Validate one specification and its evidence")
    parser.add_argument("--evidence", type=Path, help="Evidence paired with --spec")
    parser.add_argument("--garden", type=Path, help="Validate a project's .ship-club/garden state")
    args = parser.parse_args()

    if args.evidence and not args.spec:
        parser.error("--evidence requires --spec")
    if args.garden and (args.spec or args.evidence):
        parser.error("--garden cannot be combined with --spec or --evidence")

    if args.garden:
        counts = validate_garden_state(args.garden)
        print("Garden validation passed: " + ", ".join(f"{key}={value}" for key, value in counts.items()))
        return

    if args.spec:
        specification = load_json(args.spec)
        validate_specification(specification)
        evidence_path = args.evidence or args.spec.with_name(
            f"{specification['id']}.evidence.json"
        )
        if args.evidence or evidence_path.exists():
            evidence = load_json(evidence_path)
            validate_evidence(evidence)
            validate_pair(specification, evidence)
            if evidence["schema_version"] == "1.0" and evidence["status"] == "verified":
                raise ContractError("Self-reported 1.0 evidence cannot be verified; run ship-club endgame")
            print(f"Valid specification and evidence: {args.spec}")
            if evidence["status"] == "verified":
                print("Consistent, not reproduced. Rerun the recorded checks with: ship-club audit")
        else:
            print(f"Valid specification: {args.spec}")
        return

    counts = validate_repository()
    print("Ship Club validation passed: " + ", ".join(f"{key}={value}" for key, value in counts.items()))


if __name__ == "__main__":
    try:
        main()
    except (ContractError, FileNotFoundError, json.JSONDecodeError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
