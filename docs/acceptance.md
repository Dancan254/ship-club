# Ship Club v0.3 acceptance guide

Use this guide to test the complete v0.3 workflow as a new user. Record any confusing step or failed command; do not edit evidence to match an expected result.

## Prerequisites

- Git and Python 3.
- Java 25 and Docker for the Java reference application.
- Kimi Code 2.8.1 or a compatible newer version, installed and authenticated.
- Network access for Python, Maven, and container-image downloads.

The Java suite uses Testcontainers to start PostgreSQL. No separately managed database is needed.

## 1. Start from a clean checkout

```bash
git clone https://github.com/Dancan254/ship-club.git ship-club-acceptance
cd ship-club-acceptance
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 -m unittest discover -s tests -v
python3 scripts/validate.py
```

Run both existing example suites:

```bash
(
  cd examples/task-api
  python3 -m unittest discover -s tests -v
  python3 tests/smoke.py
)
```

## 2. Install and inspect the Kimi plugin

Start the interactive Kimi TUI with `kimi`, then run the following commands. On Kimi Code 2.8.1, `kimi -p` does not execute plugin-management slash commands; it sends them to the model, so prompt-mode output is not installation evidence.

```text
/plugins install /absolute/path/to/ship-club-acceptance
/reload
/plugins list
/plugins info ship-club-kimi
```

At the third-party prompt, review the source and choose **Trust and install**. Kimi Code 2.8.1 opens this dialog with **Exit** selected; move down twice to **Trust and install** and press Enter. The plugin information should report version `0.3.0` with no diagnostics.

Confirm discovery of:

- `/ship-club-kimi:ship` and `/ship-club-kimi:endgame`.
- `ship-club-kimi:ship-feature`, `ship-club-kimi:incremental-commit`, and `ship-club-kimi:endgame` through the skill command catalog.
- The `reviewer` agent. No manual reviewer copy is needed for an installed plugin.

Kimi plugins are installed per user across projects. Use a separate Kimi environment for isolated testing when appropriate; authentication is not copied into that environment.

## 3. Deliver through the installed command

From the repository root, make a disposable fixture copy:

```bash
mkdir -p .work/manual
cp -R conformance/cases/is-prime .work/manual/is-prime
cd .work/manual/is-prime
git init -b main
kimi
```

In Kimi, invoke:

```text
/ship-club-kimi:ship /absolute/path/to/ship-club-acceptance/.work/manual/is-prime/specs/is-prime.json
```

Approve routine edits and test commands inside the disposable fixture. Do not authorize commits; reject any commit request. The run should observe the failing baseline, implement only the fixture function, pass its tests and import-path check, obtain a clean independent review, and produce verified evidence. The specification and acceptance tests must remain unchanged.

This installed-command scenario consumes model quota. It is separate from `scripts/kimi-conformance.sh`, which tests direct skill loading in an isolated fixture automatically.

## 4. Test the Java reference application

From the acceptance checkout:

```bash
cd examples/task-api-java
java -version
./mvnw test
./mvnw package
```

Confirm Java reports 25 and Maven completes both commands successfully. The tests start PostgreSQL in Docker and exercise real HTTP endpoints on an ephemeral port.

To exercise the documented application entry point, keep this command running in one terminal:

```bash
./mvnw spring-boot:test-run
```

In another terminal, call the API:

```bash
curl -i -X POST http://127.0.0.1:8080/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title":"Test Ship Club v0.3"}'

curl -i http://127.0.0.1:8080/tasks/1

curl -i -X PATCH http://127.0.0.1:8080/tasks/1 \
  -H 'Content-Type: application/json' \
  -d '{"done":true}'

curl -i http://127.0.0.1:8080/tasks/999999
```

Expect `201`, `200`, `200`, and `404` respectively. Also try a blank title and a numeric title; both must return `400` rather than coercing the value into a string.

Stop the application with `Ctrl-C`. The test-run command owns its PostgreSQL container lifecycle.

## 5. Check upgrade and removal behavior

For a local development upgrade, change the source checkout, then reinstall and reload:

```text
/plugins install /absolute/path/to/ship-club-acceptance
/reload
/plugins info ship-club-kimi
```

Confirm the managed installation reflects the source change. Editing the original checkout without reinstalling must not change the managed copy.

After all delivery tests, remove Ship Club:

```text
/plugins remove ship-club-kimi
/reload
/plugins list
```

Confirm Ship Club no longer appears as installed and its commands are unavailable in a new session. Kimi intentionally retains the managed copy and original source files; removal deletes the installation record. No unrelated plugin, skill kit, agent, or setting should change.

## 6. Compare the published evidence

Review `conformance/runs/` for the sanitized specifications, evidence, measurements, review outcomes, and limitations. Evidence consistency supports a claim; the commands above, CI, independent review, and your acceptance remain the authority.
