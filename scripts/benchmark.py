#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "conformance/benchmark"


def prepare(case, arm):
    work = ROOT / ".work"
    work.mkdir(exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix=f"benchmark-{case.name}-{arm}.", dir=work)) / "project"
    shutil.copytree(case / "project", directory, ignore=shutil.ignore_patterns("__pycache__"))
    for command in (
        ["git", "init", "-q", "-b", "main"],
        ["git", "config", "user.name", "Ship Club Benchmark"],
        ["git", "config", "user.email", "benchmark@localhost"],
        ["git", "add", "."],
        ["git", "commit", "-q", "-m", "chore: establish benchmark baseline"],
    ):
        subprocess.run(command, cwd=directory, check=True)
    return directory


def run_control(case, directory, budget):
    prompt = (case / "ISSUE.md").read_text(encoding="utf-8") + (
        "\nImplement this in the current directory with tests in tests/test_reservations.py. Do not commit."
    )
    result = subprocess.run(
        [
            "claude", "-p", "--output-format", "json", "--no-session-persistence", "--permission-prompts", "none",
            "--permission-mode", "acceptEdits", "--allowedTools", "Bash,Read,Edit,Write,Glob,Grep,Skill",
            "--max-budget-usd", str(budget),
        ],
        input=prompt, cwd=directory, capture_output=True, text=True, check=False,
    )
    report = json.loads(result.stdout)
    return {"finished": not report.get("is_error"), "cost_usd": report.get("total_cost_usd"), "rework_loops": None}


def run_factory(case, directory, budget):
    source = next((case / "specs").glob("*.json"))
    (directory / "specs").mkdir()
    specification = directory / "specs" / source.name
    shutil.copyfile(source, specification)
    result = subprocess.run(
        [str(ROOT / "ship-club"), "run", str(specification), "--budget-usd", str(budget)],
        cwd=directory, capture_output=True, text=True, check=False,
    )
    print(result.stdout + result.stderr)
    cost = re.search(r"\d+s, \$([\d.]+), (\d+) rework", result.stdout)
    if result.returncode == 0:
        specification.unlink()
        subprocess.run(["git", "switch", "-q", f"ship-club/{source.stem}"], cwd=directory, check=True)
    return {
        "finished": result.returncode == 0,
        "cost_usd": float(cost[1]) if cost else None,
        "rework_loops": int(cost[2]) if cost else None,
    }


def score(case, directory):
    # The agents never see these tests; they are copied in only after delivery.
    hidden = directory / "hidden_acceptance.py"
    shutil.copyfile(next((case / "acceptance").glob("test_*.py")), hidden)
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "-v", "hidden_acceptance"],
        cwd=directory, capture_output=True, text=True, timeout=120, check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    total = re.search(r"Ran (\d+) test", result.stderr)
    failed = sorted(set(re.findall(r"^(?:FAIL|ERROR): (\w+)", result.stderr, re.MULTILINE)))
    return {"hidden_tests": int(total[1]) if total else 0, "escaped_defects": failed}


def main():
    parser = argparse.ArgumentParser(description="Compare plain Claude Code with the factory on hidden acceptance tests")
    parser.add_argument("arm", choices=("control", "factory"))
    parser.add_argument("--case", default="reservations")
    parser.add_argument("--budget-usd", type=float, default=5.0)
    args = parser.parse_args()
    case = CASES / args.case
    directory = prepare(case, args.arm)
    started = time.monotonic()
    outcome = {"control": run_control, "factory": run_factory}[args.arm](case, directory, args.budget_usd)
    elapsed = round(time.monotonic() - started)
    print(json.dumps({
        "case": args.case, "arm": args.arm, **outcome, "elapsed_seconds": elapsed,
        **score(case, directory), "directory": str(directory),
    }, indent=2))


if __name__ == "__main__":
    main()
