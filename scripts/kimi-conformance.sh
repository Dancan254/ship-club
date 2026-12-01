#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
WORK_ROOT="$ROOT/.work"
mkdir -p "$WORK_ROOT"
RUN_DIR=$(mktemp -d "$WORK_ROOT/kimi-is-prime.XXXXXX")
FIXTURE="$ROOT/conformance/cases/is-prime"

cp -R "$FIXTURE/." "$RUN_DIR/"
git init -q -b main "$RUN_DIR"
mkdir -p "$RUN_DIR/.kimi-code/agents"
cp "$ROOT/adapters/kimi/agents/reviewer.md" "$RUN_DIR/.kimi-code/agents/reviewer.md"

printf 'Conformance workspace: %s\n' "$RUN_DIR"

cd "$RUN_DIR"
if python3 -m unittest discover -s tests -v >baseline.log 2>&1; then
  printf 'Expected the incomplete fixture to fail its baseline.\n' >&2
  exit 1
else
  printf 'Observed expected failing baseline.\n'
fi

kimi \
  --skills-dir "$ROOT/adapters/kimi/skills" \
  -p "Use the ship-feature Skill to deliver specs/is-prime.json in the current directory. Work only in this copied fixture. Follow its AGENTS.md. Do not create Git commits, push, or modify the specification or acceptance tests. Use the project reviewer agent for an independent final review, resolve valid blocking or major findings, and run the endgame Skill. Produce specs/is-prime.evidence.json from actual outcomes only." \
  2>&1 | tee kimi-delivery.log

cmp "$FIXTURE/specs/is-prime.json" "$RUN_DIR/specs/is-prime.json"
cmp "$FIXTURE/tests/test_number_utils.py" "$RUN_DIR/tests/test_number_utils.py"
python3 -m unittest discover -s tests -v
python3 -c 'from src.number_utils import is_prime; assert is_prime(97) is True; assert is_prime(91) is False'
python3 -c 'import json; evidence=json.load(open("specs/is-prime.evidence.json")); assert evidence["status"] == "verified", "Delivery did not reach verified status"; assert any(check["status"] == "failed" for check in evidence.get("baseline", [])), "Missing observed failing baseline"'
python3 "$ROOT/scripts/validate.py" \
  --spec "$RUN_DIR/specs/is-prime.json" \
  --evidence "$RUN_DIR/specs/is-prime.evidence.json"

printf 'Kimi conformance completed. Inspect the workspace before deleting it: %s\n' "$RUN_DIR"
