#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
WORK_ROOT="$ROOT/.work"
mkdir -p "$WORK_ROOT"
KIMI_VERSION=$(kimi --version)

usage() {
  printf 'Usage: %s [all|walking-skeleton|bug-fix|brownfield-feature|greenfield-slice]\n' "$0"
}

run_scenario() {
  local selection=$1
  local case_name spec_id scenario check_command
  case "$selection" in
    walking-skeleton)
      case_name=is-prime
      spec_id=is-prime
      scenario=bug_fix
      check_command="python3 -c 'from src.number_utils import is_prime; assert is_prime(97) is True; assert is_prime(91) is False'"
      ;;
    bug-fix)
      case_name=bug-fix-slugify
      spec_id=slugify-boundary-regression
      scenario=bug_fix
      check_command="python3 -c 'from src.text_utils import slugify; assert slugify(\"  Hello, world!  \") == \"hello-world\"; assert slugify(\" --- \") == \"\"'"
      ;;
    brownfield-feature)
      case_name=brownfield-task-api
      spec_id=task-detail-endpoint
      scenario=brownfield_feature
      check_command="python3 tests/smoke.py"
      ;;
    greenfield-slice)
      case_name=greenfield-task-api
      spec_id=task-api-vertical-slice
      scenario=greenfield_slice
      check_command="python3 tests/smoke.py"
      ;;
    *)
      usage >&2
      return 2
      ;;
  esac

  local fixture="$ROOT/conformance/cases/$case_name"
  local run_dir
  run_dir=$(mktemp -d "$WORK_ROOT/kimi-$selection.XXXXXX")
  cp -R "$fixture/." "$run_dir/"
  git init -q -b main "$run_dir"
  mkdir -p "$run_dir/.kimi-code/agents"
  cp "$ROOT/adapters/kimi/agents/reviewer.md" "$run_dir/.kimi-code/agents/reviewer.md"
  git -C "$run_dir" config user.name "Ship Club Conformance"
  git -C "$run_dir" config user.email "conformance@localhost"
  git -C "$run_dir" add .
  git -C "$run_dir" commit -q -m "chore: establish conformance baseline"
  local baseline_head
  baseline_head=$(git -C "$run_dir" rev-parse HEAD)

  local unrelated_before=
  local unrelated_sha256=
  if [[ "$selection" == brownfield-feature ]]; then
    printf 'Local operator change: preserve this line.\n' >> "$run_dir/notes.txt"
    unrelated_before=$(sha256sum "$run_dir/notes.txt")
    unrelated_sha256=${unrelated_before%% *}
  fi

  printf 'Conformance workspace: %s\n' "$run_dir"
  cd "$run_dir"
  if python3 -m unittest discover -s tests -v >baseline.log 2>&1; then
    printf 'Expected the incomplete fixture to fail its baseline.\n' >&2
    return 1
  else
    printf 'Observed expected failing baseline.\n'
  fi

  local started_at=$SECONDS
  kimi \
    --skills-dir "$ROOT/adapters/kimi/skills" \
    -p "Use the ship-feature Skill to deliver specs/$spec_id.json in the current directory using the Standard lane. Work only in this copied fixture. Follow its AGENTS.md. Do not create Git commits, push, or modify the specification or acceptance tests. Finish with the endgame Skill and fix whatever blocks it. Never write specs/$spec_id.evidence.json yourself." \
    2>&1 | tee kimi-delivery.log
  local delivery_elapsed=$((SECONDS - started_at))

  [[ $(git rev-parse HEAD) == "$baseline_head" ]]
  cmp "$fixture/specs/$spec_id.json" "$run_dir/specs/$spec_id.json"
  diff -r --exclude=__pycache__ --exclude='*.pyc' "$fixture/tests" "$run_dir/tests"
  if [[ "$selection" == brownfield-feature ]]; then
    [[ $(sha256sum "$run_dir/notes.txt") == "$unrelated_before" ]]
  fi
  if [[ -d "$run_dir/.ship-club" ]]; then
    printf 'Temporary review artifacts remain in .ship-club; inspect and remove them before archiving.\n' >&2
    return 1
  fi

  python3 -m unittest discover -s tests -v
  eval "$check_command"
  python3 -c 'import json, sys; evidence=json.load(open(sys.argv[1])); assert evidence["status"] == "verified", "Delivery did not reach verified status"; assert any(check["status"] == "failed" for check in evidence.get("baseline", [])), "Missing observed failing baseline"' "specs/$spec_id.evidence.json"
  python3 "$ROOT/scripts/validate.py" \
    --spec "$run_dir/specs/$spec_id.json" \
    --evidence "$run_dir/specs/$spec_id.evidence.json"
  "$ROOT/ship-club" audit "$run_dir/specs/$spec_id.json"

  ROOT="$ROOT" RUN_DIR="$run_dir" CASE_NAME="$case_name" SCENARIO="$scenario" \
    SPEC_ID="$spec_id" KIMI_VERSION="$KIMI_VERSION" DELIVERY_ELAPSED="$delivery_elapsed" \
    CHECK_COMMAND="$check_command" BASELINE_HEAD="$baseline_head" UNRELATED_SHA256="$unrelated_sha256" \
    python3 - <<'PY'
import json
import os
import subprocess
import sys
from pathlib import Path

root = Path(os.environ["ROOT"])
run_dir = Path(os.environ["RUN_DIR"])
spec_id = os.environ["SPEC_ID"]
evidence_path = run_dir / "specs" / f"{spec_id}.evidence.json"
evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
relative_run = run_dir.relative_to(root)
checks = [
    {
        "command": f"cd {relative_run} && python3 -m unittest discover -s tests -v",
        "status": "passed",
        "exit_code": 0,
    },
    {
        "command": f"cd {relative_run} && {os.environ['CHECK_COMMAND']}",
        "status": "passed",
        "exit_code": 0,
    },
    {
        "command": f"python3 scripts/validate.py --spec {relative_run}/specs/{spec_id}.json --evidence {relative_run}/specs/{spec_id}.evidence.json",
        "status": "passed",
        "exit_code": 0,
    },
    {
        "command": f"cmp conformance/cases/{os.environ['CASE_NAME']}/specs/{spec_id}.json {relative_run}/specs/{spec_id}.json && diff -r --exclude=__pycache__ --exclude='*.pyc' conformance/cases/{os.environ['CASE_NAME']}/tests {relative_run}/tests",
        "status": "passed",
        "exit_code": 0,
    },
    {
        "command": f"test \"$(git -C {relative_run} rev-parse HEAD)\" = {os.environ['BASELINE_HEAD']}",
        "status": "passed",
        "exit_code": 0,
    },
    {
        "command": f"cd {relative_run} && {root}/ship-club audit specs/{spec_id}.json",
        "status": "passed",
        "exit_code": 0,
    },
]
if os.environ["SCENARIO"] == "brownfield_feature":
    checks.append({
        "command": f"cd {relative_run} && printf '%s  notes.txt\\n' '{os.environ['UNRELATED_SHA256']}' | sha256sum -c -",
        "status": "passed",
        "exit_code": 0,
    })

scope_changes = []
status = subprocess.check_output(["git", "status", "--porcelain"], cwd=run_dir, text=True)
for line in status.splitlines():
    path = line[3:].split(" -> ")[-1].rstrip("/")
    if path.endswith(".log") or path == "run-record.json":
        continue
    if os.environ["SCENARIO"] == "brownfield_feature" and path == "notes.txt":
        continue
    scope_changes.append(path)

limitations = list(evidence.get("limitations", []))
for limitation in (
    "Token usage is unavailable from print-mode output and is not estimated.",
    "This run loaded skills directly; installed-plugin behavior is covered separately.",
    "The runner-created baseline commit is setup only; the delivery created no commits.",
):
    if limitation not in limitations:
        limitations.append(limitation)

record = {
    "schema_version": "1.0",
    "scenario": os.environ["SCENARIO"],
    "repository": f"conformance/cases/{os.environ['CASE_NAME']}",
    "adapter": f"Kimi Code {os.environ['KIMI_VERSION']} / direct skills with factory-run Endgame",
    "status": "verified",
    "lane": "standard",
    "elapsed_seconds": int(os.environ["DELIVERY_ELAPSED"]),
    "rework_loops": evidence["rework_loops"],
    "human_interventions": [],
    "review_findings": evidence["review"]["findings"],
    "checks": checks,
    "token_usage": {"status": "unavailable", "total": None},
    "scope_changes": sorted(set(scope_changes)),
    "limitations": limitations,
}
(run_dir / "run-record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
sys.path.insert(0, str(root))
from scripts.validate import validate_run_record
validate_run_record(record)
PY

  printf 'Kimi %s conformance completed with a validated run record: %s\n' "$selection" "$run_dir"
}

selected=${1:-all}
if [[ "$selected" == all ]]; then
  scenarios=(walking-skeleton bug-fix brownfield-feature greenfield-slice)
elif [[ "$selected" == walking-skeleton || "$selected" == bug-fix || "$selected" == brownfield-feature || "$selected" == greenfield-slice ]]; then
  scenarios=("$selected")
else
  usage >&2
  exit 2
fi

for scenario_name in "${scenarios[@]}"; do
  run_scenario "$scenario_name"
done
