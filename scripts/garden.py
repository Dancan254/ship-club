#!/usr/bin/env python3
import argparse
import getpass
import html
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

try:
    import fcntl
except ImportError:
    fcntl = None

try:
    import msvcrt
except ImportError:
    msvcrt = None

IDENTIFIER = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PREVENTION_KINDS = (
    "architecture_constraint",
    "type",
    "schema",
    "lint",
    "test",
    "ci",
    "runtime_assertion",
    "documentation",
)


class GardenError(ValueError):
    pass


def timestamp():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def confirm_human(phrase, subject):
    if not sys.stdin.isatty():
        raise GardenError(f"{subject} needs a person at an interactive terminal; agents and scripts cannot approve")
    print(f"With great power comes human approval.\nType '{phrase}' to approve {subject}: ", end="", flush=True)
    if sys.stdin.readline().strip() != phrase:
        raise GardenError("Approval declined; nothing was approved")
    configured = subprocess.run(["git", "config", "user.name"], capture_output=True, text=True, check=False)
    return configured.stdout.strip() or getpass.getuser()


def load_json(path):
    try:
        with path.open(encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError as error:
        raise GardenError(f"Missing file: {path}") from error
    except json.JSONDecodeError as error:
        raise GardenError(f"Invalid JSON in {path}: {error}") from error


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        prefix=f".{path.name}.",
        suffix=".tmp",
        delete=False,
    )
    try:
        with temporary:
            json.dump(value, temporary, indent=2)
            temporary.write("\n")
            temporary.flush()
            os.fsync(temporary.fileno())
        Path(temporary.name).replace(path)
    finally:
        Path(temporary.name).unlink(missing_ok=True)


@contextmanager
def project_lock(project):
    garden = state_path(project)
    garden.mkdir(parents=True, exist_ok=True)
    with (garden / ".lock").open("a+b") as handle:
        if fcntl is not None:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        elif msvcrt is not None:
            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b"\0")
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        try:
            yield
        finally:
            if fcntl is not None:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
            elif msvcrt is not None:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)


def project_path(value):
    path = Path(value).expanduser().resolve()
    if not path.is_dir():
        raise GardenError(f"Project directory does not exist: {path}")
    return path


def state_path(project):
    return project / ".ship-club" / "garden"


def check_identifier(value):
    if not IDENTIFIER.fullmatch(value):
        raise GardenError("IDs must be lowercase kebab-case")


def require_map(project):
    return load_json(state_path(project) / "verification-map.json")


def detect_commands(project):
    commands = []

    def add(identifier, kind, command, source):
        if identifier not in {item["id"] for item in commands}:
            commands.append(
                {
                    "id": identifier,
                    "kind": kind,
                    "command": command,
                    "source": source,
                    "status": "detected",
                }
            )

    package = project / "package.json"
    if package.is_file():
        try:
            scripts = json.loads(package.read_text(encoding="utf-8")).get("scripts", {})
        except (json.JSONDecodeError, AttributeError):
            scripts = {}
        for name, kind in (("test", "test"),("lint", "static"),("build", "build"),("start", "start")):
            if name in scripts:
                command = "npm test" if name == "test" else f"npm run {name}"
                add(f"npm-{name}", kind, command, "package.json")

    if (project / "mvnw").is_file():
        add("maven-test", "test", "./mvnw test", "mvnw")
        add("maven-package", "build", "./mvnw package", "mvnw")
    elif (project / "pom.xml").is_file():
        add("maven-test", "test", "mvn test", "pom.xml")
        add("maven-package", "build", "mvn package", "pom.xml")

    if (project / "gradlew").is_file():
        add("gradle-test", "test", "./gradlew test", "gradlew")
        add("gradle-build", "build", "./gradlew build", "gradlew")
    elif (project / "build.gradle").is_file() or (project / "build.gradle.kts").is_file():
        add("gradle-test", "test", "gradle test", "Gradle build file")
        add("gradle-build", "build", "gradle build", "Gradle build file")

    if (project / "go.mod").is_file():
        add("go-test", "test", "go test ./...", "go.mod")
        add("go-vet", "static", "go vet ./...", "go.mod")
    if (project / "Cargo.toml").is_file():
        add("cargo-test", "test", "cargo test", "Cargo.toml")
        add("cargo-clippy", "static", "cargo clippy --all-targets -- -D warnings", "Cargo.toml")

    python_markers = ("pyproject.toml", "setup.cfg", "setup.py", "requirements.txt", "requirements-dev.txt")
    has_python_tests = (project / "tests").is_dir() and any((project / "tests").glob("test*.py"))
    if has_python_tests:
        add("python-test", "test", "python3 -m unittest discover -s tests -v", "Python tests/test*.py")
    if any((project / marker).is_file() for marker in python_markers):
        if (project / "manage.py").is_file():
            add("django-check", "static", "python3 manage.py check", "manage.py")

    return commands


def initialize(args):
    project = project_path(args.project)
    destination = state_path(project) / "verification-map.json"
    with project_lock(project):
        if destination.exists() and not args.force:
            raise GardenError(f"Verification map already exists: {destination}; use --force to replace it")
        commands = detect_commands(project)
        value = {
            "schema_version": "1.0",
            "project": project.name,
            "created_at": timestamp(),
            "commands": commands,
            "journeys": [],
        }
        write_json(destination, value)
    print(f"Verification map: {destination}")
    print(f"Detected {len(commands)} command(s); none were executed.")


def add_journey(args):
    project = project_path(args.project)
    check_identifier(args.id)
    path = state_path(project) / "verification-map.json"
    with project_lock(project):
        value = require_map(project)
        if any(item["id"] == args.id for item in value["journeys"]):
            raise GardenError(f"Journey already exists: {args.id}")
        value["journeys"].append({"id": args.id, "description": args.description})
        write_json(path, value)
    print(f"Added journey {args.id} to {path}")


def stop_process(process):
    if os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            process.communicate(timeout=2)
        except subprocess.TimeoutExpired:
            pass
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    else:
        subprocess.run(
            ["taskkill", "/PID", str(process.pid), "/T", "/F"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=2,
            check=False,
        )
        try:
            process.communicate(timeout=2)
            return
        except subprocess.TimeoutExpired:
            process.kill()
    process.communicate(timeout=2)


def execute(project, command, summary, timeout):
    started = time.monotonic()
    process = subprocess.Popen(
        command,
        shell=True,
        cwd=project,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=os.name == "posix",
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
    )
    try:
        process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as error:
        stop_process(process)
        raise GardenError(f"Command exceeded {timeout} seconds; no observation was recorded: {command}") from error
    return {
        "command": command,
        "summary": summary,
        "status": "passed" if process.returncode == 0 else "failed",
        "exit_code": process.returncode,
        "duration_seconds": round(time.monotonic() - started, 3),
        "observed_at": timestamp(),
    }


def prove(args):
    project = project_path(args.project)
    check_identifier(args.id)
    verification_map = require_map(project)
    if args.journey and args.journey not in {item["id"] for item in verification_map["journeys"]}:
        raise GardenError(f"Unknown journey {args.journey}; add it with garden journey first")

    path = state_path(project) / "proofs" / f"{args.id}.json"
    with project_lock(project):
        if args.phase == "baseline":
            if not args.command:
                raise GardenError("--command is required for the baseline")
            if path.exists():
                raise GardenError(f"Proof already exists: {path}; choose a new ID to preserve its baseline")
            baseline = execute(project, args.command, args.summary, args.timeout)
            if baseline["exit_code"] == 0:
                raise GardenError(
                    "Baseline passed, so it does not reproduce a defect; no proof was recorded. "
                    "Use a command that fails while the defect exists"
                )
            now = timestamp()
            proof = {
                "schema_version": "1.1",
                "id": args.id,
                "summary": args.proof_summary,
                "created_at": now,
                "updated_at": now,
                "status": "baselined",
                "baseline": baseline,
            }
            if args.journey:
                proof["journey"] = args.journey
        else:
            proof = load_json(path)
            if proof.get("status") not in {"baselined", "proved", "blocked"} or "baseline" not in proof:
                raise GardenError(f"Proof has no usable baseline: {path}")
            command = proof["baseline"]["command"]
            if args.command and args.command != command:
                raise GardenError(f"The final phase must rerun the baseline command: {command}")
            proof["final"] = execute(project, command, args.summary, args.timeout)
            proof["status"] = "proved" if proof["final"]["exit_code"] == 0 else "blocked"
            proof["updated_at"] = timestamp()

        write_json(path, proof)
    observation = proof[args.phase]
    print(f"{args.phase.title()} {observation['status']}: exit_code={observation['exit_code']}")
    print(f"Proof {proof['status']}: {path}")
    if args.phase == "final" and proof["status"] != "proved":
        raise GardenError("Final proof command failed; the failure was recorded")


def safe_artifact(project, value):
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        raise GardenError("Prevention artifact must be a relative path inside the project")
    resolved = (project / relative).resolve()
    if project != resolved and project not in resolved.parents:
        raise GardenError("Prevention artifact escapes the project")
    return relative.as_posix(), resolved


def valid_observation(value):
    fields = {"command", "summary", "status", "exit_code", "duration_seconds", "observed_at"}
    if not isinstance(value, dict) or set(value) != fields:
        return False
    if any(not isinstance(value[field], str) or not value[field].strip() for field in ("command", "summary", "observed_at")):
        return False
    if value["status"] not in {"passed", "failed"}:
        return False
    if isinstance(value["exit_code"], bool) or not isinstance(value["exit_code"], int):
        return False
    duration = value["duration_seconds"]
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or duration < 0:
        return False
    return (value["status"] == "passed") == (value["exit_code"] == 0)


def require_proved_proof(proof, proof_id):
    required = {"schema_version", "id", "summary", "created_at", "updated_at", "status", "baseline", "final"}
    allowed = required | {"journey"}
    valid = isinstance(proof, dict) and required <= set(proof) and set(proof) <= allowed
    if valid:
        valid = proof["schema_version"] == "1.1" and proof["id"] == proof_id and proof["status"] == "proved"
    if valid:
        valid = all(
            isinstance(proof[field], str) and bool(proof[field].strip())
            for field in ("summary", "created_at", "updated_at")
        )
    if valid and "journey" in proof:
        valid = isinstance(proof["journey"], str) and bool(IDENTIFIER.fullmatch(proof["journey"]))
    if valid:
        valid = valid_observation(proof["baseline"]) and valid_observation(proof["final"])
    if valid:
        valid = proof["baseline"]["status"] == "failed" and proof["baseline"]["command"] == proof["final"]["command"]
    if not valid:
        raise GardenError("Active prevention requires a structurally valid proved runtime proof with baseline and final observations")
    if proof["final"]["status"] != "passed" or proof["final"]["exit_code"] != 0:
        raise GardenError("Active prevention requires a passing final observation with exit_code 0")


def learn(args):
    project = project_path(args.project)
    with project_lock(project):
        learn_locked(args, project)


def learn_locked(args, project):
    check_identifier(args.id)
    check_identifier(args.proof)
    require_map(project)
    proof_path = state_path(project) / "proofs" / f"{args.proof}.json"
    proof = load_json(proof_path)
    artifact, artifact_path = safe_artifact(project, args.artifact)
    path = state_path(project) / "learnings" / f"{args.id}.json"
    if path.exists() and not args.force:
        raise GardenError(f"Learning already exists: {path}; use --force to replace it")
    if args.documentation_reason and args.kind != "documentation":
        raise GardenError("--documentation-reason applies only to documentation prevention")
    if args.kind == "documentation" and args.approve and not args.documentation_reason:
        raise GardenError("Active documentation-only prevention requires --documentation-reason")
    if args.approve:
        if not args.check:
            raise GardenError("Active prevention requires --check")
        require_proved_proof(proof, args.proof)
        if not artifact_path.is_file():
            raise GardenError(f"Prevention artifact does not exist: {artifact}")

    now = timestamp()
    learning = {
        "schema_version": "1.1",
        "id": args.id,
        "lesson": args.lesson,
        "correction": args.correction,
        "proof_id": args.proof,
        "prevention": {
            "kind": args.kind,
            "artifact": artifact,
            "summary": args.prevention_summary,
        },
        "occurrences": args.occurrences,
        "status": "proposed",
        "created_at": now,
        "updated_at": now,
    }
    if args.documentation_reason:
        learning["prevention"]["documentation_reason"] = args.documentation_reason

    if args.approve:
        approver = confirm_human(args.id, f"learning {args.id}")
        check = execute(project, args.check, "Prevention check executed by garden learn", args.timeout)
        learning["check"] = check
        if check["status"] == "passed":
            learning["status"] = "active"
            learning["approval"] = {"approved_by": approver, "approved_at": now, "method": "interactive_terminal"}

    write_json(path, learning)
    print(f"Learning {learning['status']}: {path}")
    if args.approve and learning["status"] != "active":
        raise GardenError("Prevention check failed; learning remains proposed and the failure was recorded")


def status_badge(status):
    return f'<span class="badge {html.escape(status)}">{html.escape(status.replace("_", " "))}</span>'


def render_observation(label, observation):
    if not observation:
        return ""
    return (
        f'<div class="observation"><strong>{html.escape(label)}</strong> {status_badge(observation["status"])}'
        f'<code>{html.escape(observation["command"])}</code>'
        f'<span>exit {observation["exit_code"]} · {observation["duration_seconds"]}s</span>'
        f'<p>{html.escape(observation["summary"])}</p></div>'
    )


def render_wall(project, proofs, learnings, assemblies, verification_map):
    active = [item for item in learnings if item["status"] == "active"]
    proposed = [item for item in learnings if item["status"] == "proposed"]
    awaiting = [item for item in proofs if item["status"] != "proved"]
    failures = [item for item in proofs if item["status"] == "blocked"]
    agent_count = sum(
        agent["status"] in {"completed", "failed"}
        for assembly in assemblies
        for agent in assembly["agents"]
    )
    rework = sum(item["occurrences"] - 1 for item in learnings)

    proof_sections = []
    for proof in proofs:
        content = [f"<h3>{html.escape(proof['id'])}</h3>", status_badge(proof["status"]), f"<p>{html.escape(proof['summary'])}</p>"]
        content.append(render_observation("Before", proof.get("baseline")))
        content.append(render_observation("After", proof.get("final")))
        proof_sections.append('<article class="card">' + "".join(content) + "</article>")

    learning_sections = []
    for learning in learnings:
        prevention = learning["prevention"]
        approval = learning.get("approval")
        approval_text = (
            f"Approved by {html.escape(approval['approved_by'])} at {html.escape(approval['approved_at'])}"
            if approval
            else "Awaiting human approval"
        )
        learning_sections.append(
            '<article class="card">'
            f"<h3>{html.escape(learning['id'])}</h3>{status_badge(learning['status'])}"
            f"<p>{html.escape(learning['lesson'])}</p>"
            f"<p><strong>Prevention:</strong> {html.escape(prevention['kind'])} · <code>{html.escape(prevention['artifact'])}</code></p>"
            f"<p>{html.escape(prevention['summary'])}</p>"
            f"<p><strong>Occurrences:</strong> {learning['occurrences']} · {approval_text}</p>"
            "</article>"
        )

    assembly_sections = []
    for assembly in assemblies:
        agents = "".join(
            f'<li><strong>{html.escape(agent["name"])}</strong> {status_badge(agent["status"])}'
            f'<p>{html.escape(agent.get("summary", agent["task"]))}</p></li>'
            for agent in assembly["agents"]
        )
        assembly_sections.append(
            '<article class="card">'
            f"<h3>{html.escape(assembly['id'])}</h3>{status_badge(assembly['status'])}"
            f"<p>{html.escape(assembly['task'])}</p><ul>{agents}</ul></article>"
        )

    commands = "".join(
        f'<li><code>{html.escape(item["command"])}</code> <span>{html.escape(item["source"])}</span></li>'
        for item in verification_map["commands"]
    ) or "<li>No project commands detected.</li>"

    def sections(items, empty):
        return "".join(items) if items else f'<p class="empty">{html.escape(empty)}</p>'

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(project.name)} · Ship Club Garden Wall</title>
<style>
:root{{--ink:#18231d;--muted:#617067;--paper:#f4f2e9;--card:#fffef8;--line:#d9ddd3;--green:#256b45;--red:#a43b35;--amber:#96650b}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 system-ui,sans-serif}}
header{{padding:48px max(24px,6vw) 32px;background:#173f2c;color:#f8f6eb}}header p{{max-width:760px;color:#d6e3d8}}
main{{max-width:1280px;margin:auto;padding:28px}}h1{{margin:0 0 8px;font-size:clamp(30px,5vw,56px)}}h2{{margin-top:38px}}h3{{display:inline-block;margin:0 12px 0 0}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px}}.stat{{background:#dce9db;padding:18px;border-radius:12px}}.stat strong{{display:block;font-size:30px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}}.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;box-shadow:0 3px 12px #173f2c0a}}
.badge{{display:inline-block;padding:2px 8px;border-radius:999px;background:#e3e7e1;color:#435047;font-size:12px;text-transform:uppercase;letter-spacing:.06em}}.proved,.active,.passed,.ready,.completed{{background:#d8efdf;color:var(--green)}}.blocked,.failed{{background:#f5deda;color:var(--red)}}.baselined,.proposed,.collecting,.dispatched,.pending{{background:#f6eacb;color:var(--amber)}}
.observation{{border-top:1px solid var(--line);margin-top:14px;padding-top:14px}}code{{display:block;white-space:pre-wrap;overflow-wrap:anywhere;background:#eef0e9;padding:6px 8px;border-radius:6px;margin:6px 0}}li code{{display:inline-block}}span{{color:var(--muted)}}footer{{margin:40px 0;color:var(--muted)}}.empty{{color:var(--muted)}}
</style></head><body>
<header><h1>Garden Wall</h1><p>{html.escape(project.name)} · local evidence, durable prevention, and coordinator-mediated agent handoffs. Agent claims are not verification.</p></header>
<main><section class="stats">
<div class="stat"><strong>{len(proofs)}</strong>runtime proofs</div><div class="stat"><strong>{len(awaiting)}</strong>claims awaiting proof</div>
<div class="stat"><strong>{len(failures)}</strong>failed final checks</div><div class="stat"><strong>{len(active)}</strong>active guardrails</div>
<div class="stat"><strong>{len(proposed)}</strong>awaiting approval</div><div class="stat"><strong>{agent_count}</strong>agent handoffs</div>
<div class="stat"><strong>{rework}</strong>recorded repeated corrections</div></section>
<h2>Before and after proof</h2><section class="grid">{sections(proof_sections, "No runtime proofs yet.")}</section>
<h2>Learned guardrails</h2><section class="grid">{sections(learning_sections, "No learning records yet.")}</section>
<h2>Agent assemblies</h2><section class="grid">{sections(assembly_sections, "No agent assemblies recorded.")}</section>
<h2>Detected verification commands</h2><ul>{commands}</ul>
<footer>Generated {html.escape(timestamp())} from .ship-club/garden. Re-run commands or CI to reproduce evidence.</footer>
</main></body></html>"""


def wall(args):
    project = project_path(args.project)
    garden = state_path(project)
    verification_map = require_map(project)
    proofs = [load_json(path) for path in sorted((garden / "proofs").glob("*.json"))] if (garden / "proofs").is_dir() else []
    learnings = [load_json(path) for path in sorted((garden / "learnings").glob("*.json"))] if (garden / "learnings").is_dir() else []
    assemblies = [load_json(path) for path in sorted((garden / "assemblies").glob("*.json"))] if (garden / "assemblies").is_dir() else []
    output = Path(args.output).expanduser() if args.output else garden / "wall.html"
    if not output.is_absolute():
        output = project / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_wall(project, proofs, learnings, assemblies, verification_map), encoding="utf-8")
    print(f"Garden Wall: {output}")


def parser():
    result = argparse.ArgumentParser(prog="garden", description="Ship Club runtime proof and reviewed learning records")
    subparsers = result.add_subparsers(dest="action", required=True)

    init = subparsers.add_parser("init", help="Detect project verification commands without running them")
    init.add_argument("project", nargs="?", default=".")
    init.add_argument("--force", action="store_true")
    init.set_defaults(function=initialize)

    journey = subparsers.add_parser("journey", help="Add a user journey to the verification map")
    journey.add_argument("project", nargs="?", default=".")
    journey.add_argument("--id", required=True)
    journey.add_argument("--description", required=True)
    journey.set_defaults(function=add_journey)

    prove_parser = subparsers.add_parser("prove", help="Run and record a baseline or final runtime observation")
    prove_parser.add_argument("project", nargs="?", default=".")
    prove_parser.add_argument("--id", required=True)
    prove_parser.add_argument("--phase", choices=("baseline", "final"), required=True)
    prove_parser.add_argument("--proof-summary", required=True, help="What this before/after pair demonstrates")
    prove_parser.add_argument("--command", help="Required for the baseline; the final phase reruns the same command")
    prove_parser.add_argument("--summary", required=True, help="Observed meaning of this command result")
    prove_parser.add_argument("--journey")
    prove_parser.add_argument("--timeout", type=int, default=300)
    prove_parser.set_defaults(function=prove)

    learn_parser = subparsers.add_parser("learn", help="Propose or approve a durable prevention record")
    learn_parser.add_argument("project", nargs="?", default=".")
    learn_parser.add_argument("--id", required=True)
    learn_parser.add_argument("--lesson", required=True)
    learn_parser.add_argument("--correction", required=True)
    learn_parser.add_argument("--proof", required=True)
    learn_parser.add_argument("--kind", choices=PREVENTION_KINDS, required=True)
    learn_parser.add_argument("--artifact", required=True)
    learn_parser.add_argument("--prevention-summary", required=True)
    learn_parser.add_argument("--documentation-reason")
    learn_parser.add_argument("--occurrences", type=int, default=1)
    learn_parser.add_argument("--check")
    learn_parser.add_argument("--approve", action="store_true")
    learn_parser.add_argument("--timeout", type=int, default=300)
    learn_parser.add_argument("--force", action="store_true")
    learn_parser.set_defaults(function=learn)

    wall_parser = subparsers.add_parser("wall", help="Generate a static local Garden Wall")
    wall_parser.add_argument("project", nargs="?", default=".")
    wall_parser.add_argument("--output")
    wall_parser.set_defaults(function=wall)
    return result


def main():
    args = parser().parse_args()
    for name, value in vars(args).items():
        if isinstance(value, str) and not value.strip():
            raise GardenError(f"--{name.replace('_', '-')} must not be blank")
    if hasattr(args, "timeout") and args.timeout <= 0:
        raise GardenError("--timeout must be positive")
    if hasattr(args, "occurrences") and args.occurrences < 1:
        raise GardenError("--occurrences must be at least 1")
    args.function(args)


if __name__ == "__main__":
    try:
        main()
    except GardenError as error:
        print(f"Garden: {error}", file=sys.stderr)
        raise SystemExit(1) from error
