#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
WORK_ROOT="$ROOT/.work"
mkdir -p "$WORK_ROOT"
CLAUDE_VERSION=$(claude --version)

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
  local package_dir
  package_dir=$(mktemp -d "$WORK_ROOT/claude-plugin.XXXXXX")
  mkdir -p "$package_dir/adapters"
  cp -R "$ROOT/core" "$package_dir/core"
  cp -R "$ROOT/scripts" "$package_dir/scripts"
  cp "$ROOT/garden" "$package_dir/garden"
  cp -R "$ROOT/adapters/claude" "$package_dir/adapters/claude"
  cp -R "$ROOT/.claude-plugin" "$package_dir/.claude-plugin"
  local run_dir
  run_dir=$(mktemp -d "$WORK_ROOT/claude-$selection.XXXXXX")
  cp -R "$fixture/." "$run_dir/"
  git init -q -b main "$run_dir"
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

  claude plugin validate --strict "$package_dir/.claude-plugin/plugin.json" >/dev/null
  local started_at=$SECONDS
  claude \
    --plugin-dir "$package_dir" \
    --add-dir "$package_dir/core" "$package_dir/scripts" \
    --permission-mode acceptEdits \
    --permission-prompts none \
    --allowedTools "Bash,Read,Edit,Write,Glob,Grep,Agent,Skill" \
    --output-format json \
    --no-session-persistence \
    -p "/ship-club:ship specs/$spec_id.json Use the Standard lane. Work only in this copied fixture. Follow its AGENTS.md. Do not create Git commits or push. Keep the specification and complete acceptance-test directory unchanged, including no added test files. Provide the complete review patch inline and do not create .ship-club or other scratch files; use inline commands for supplemental probes. Use the native ship-club:reviewer subagent for an independent final review, resolve valid blocking or major findings, and run the ship-club:endgame skill. Produce specs/$spec_id.evidence.json from actual outcomes only." \
    >claude-delivery.json 2>claude-delivery.stderr.log
  local delivery_elapsed=$((SECONDS - started_at))

  python3 - <<'PY'
import json

with open("claude-delivery.json", encoding="utf-8") as handle:
    result = json.load(handle)
assert result.get("is_error") is False, result.get("result", "Claude delivery failed")
assert result.get("subtype") == "success", result.get("subtype")
reviewers = [
    name for name in result.get("subagent_stats", {}).get("by_type", {})
    if name == "ship-club:reviewer"
]
assert reviewers, "Claude did not report an independent Ship Club reviewer subagent"
print(result.get("result", ""))
PY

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

  ROOT="$ROOT" RUN_DIR="$run_dir" CASE_NAME="$case_name" SCENARIO="$scenario" \
    SPEC_ID="$spec_id" CLAUDE_VERSION="$CLAUDE_VERSION" DELIVERY_ELAPSED="$delivery_elapsed" \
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
delivery = json.loads((run_dir / "claude-delivery.json").read_text(encoding="utf-8"))
usage = delivery["usage"]
token_usage = {
    "status": "recorded",
    "input_other": usage["input_tokens"],
    "output": usage["output_tokens"],
    "input_cache_read": usage["cache_read_input_tokens"],
    "input_cache_creation": usage["cache_creation_input_tokens"],
}
token_usage["total"] = sum(value for key, value in token_usage.items() if key != "status")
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
        "command": f"cd {relative_run} && python3 -c 'import json; r=json.load(open(\"claude-delivery.json\")); assert r[\"is_error\"] is False; assert \"ship-club:reviewer\" in r[\"subagent_stats\"][\"by_type\"]'",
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
    if path.endswith(".log") or path in {"claude-delivery.json", "run-record.json"}:
        continue
    if os.environ["SCENARIO"] == "brownfield_feature" and path == "notes.txt":
        continue
    scope_changes.append(path)

limitations = list(evidence.get("limitations", []))
for limitation in (
    "Token usage is Claude Code's reported aggregate, including cache reads and subagents; it is not a billing amount or unique-token count.",
    "This run loaded the native plugin for one session; persistent marketplace installation is covered separately.",
    "The runner-created baseline commit is setup only; the delivery created no commits.",
):
    if limitation not in limitations:
        limitations.append(limitation)

record = {
    "schema_version": "1.0",
    "scenario": os.environ["SCENARIO"],
    "repository": f"conformance/cases/{os.environ['CASE_NAME']}",
    "adapter": f"Claude Code {os.environ['CLAUDE_VERSION']} / native plugin with reviewer subagent",
    "status": "verified",
    "lane": "standard",
    "elapsed_seconds": int(os.environ["DELIVERY_ELAPSED"]),
    "rework_loops": 0,
    "human_interventions": [],
    "review_findings": evidence["review"]["findings"],
    "checks": checks,
    "token_usage": token_usage,
    "scope_changes": sorted(set(scope_changes)),
    "limitations": limitations,
}
(run_dir / "run-record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
sys.path.insert(0, str(root))
from scripts.validate import validate_run_record
validate_run_record(record)
PY

  printf 'Claude %s conformance completed with a validated run record: %s\n' "$selection" "$run_dir"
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
