# Ship Club v0.4 acceptance guide

Use this guide to test the complete v0.4.1 workflow as a new user. Record any confusing step or failed command; do not edit evidence to match an expected result.

## Prerequisites

- Git and Python 3.
- Java 25 and Docker for the Java reference application.
- Kimi Code 2.8.1 or a compatible newer version, installed and authenticated.
- Network access for Python, Maven, and container-image downloads.

The Java suite uses Testcontainers to start PostgreSQL. No separately managed database is needed.

## 1. Start from a clean checkout

```bash
git clone --branch v0.4.1 https://github.com/Dancan254/ship-club.git ship-club-acceptance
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

Start the interactive Kimi TUI with `kimi`, then install the exact release under test. On Kimi Code 2.8.1, `kimi -p` does not execute plugin-management slash commands; it sends them to the model, so prompt-mode output is not installation evidence.

```text
/plugins install https://github.com/Dancan254/ship-club/releases/tag/v0.4.1
/reload
/plugins list
/plugins info ship-club-kimi
```

For local contributor testing only, replace the release URL with `/absolute/path/to/ship-club-acceptance`.

At the third-party prompt, review the source and move down until **Trust and install** is highlighted, then press Enter. The observed Kimi Code 2.10.0 release-URL dialog has two options, **Exit** and **Trust and install**, so one down press selects Trust. Dialogs with a separate **Cancel** option can require two; follow the highlight rather than a fixed key count. If typing the full slash command and the first Enter only selects the autocomplete entry, press Enter again to execute it. The plugin information should report version `0.4.1` with no diagnostics.

Confirm discovery of:

- `/ship-club-kimi:spec`, `/ship-club-kimi:ship`, and `/ship-club-kimi:endgame`.
- `ship-club-kimi:specify`, `ship-club-kimi:ship-feature`, `ship-club-kimi:incremental-commit`, and `ship-club-kimi:endgame` through the skill command catalog.
- The `reviewer` agent. No manual reviewer copy is needed for an installed plugin.

Kimi plugins are installed per user across projects. Use a separate Kimi environment for isolated testing when appropriate; authentication is not copied into that environment.

## 3. Run a Quick delivery

From the repository root, make a disposable fixture without a specification:

```bash
mkdir -p .work/manual
cp -R conformance/cases/is-prime .work/manual/quick-is-prime
rm -rf .work/manual/quick-is-prime/specs
cd .work/manual/quick-is-prime
git init -b main
kimi
```

In Kimi, invoke:

```text
/ship-club-kimi:ship Use Quick. Fix the existing is_prime function so it returns correct booleans for integers. Preserve its signature and import path, use only the standard library, and do not create commits.
```

Approve routine edits and test commands inside the disposable fixture. The run should observe the failing baseline, implement only the function, rerun the existing regression tests and import-path check, inspect the patch, and return **Tested**. It must not create specification, evidence, or review artifacts and must not claim Verified.

## 4. Create a specification without implementing

Create another disposable fixture without a specification and start Kimi:

```bash
cd /absolute/path/to/ship-club-acceptance
cp -R conformance/cases/is-prime .work/manual/spec-intake
rm -rf .work/manual/spec-intake/specs
cd .work/manual/spec-intake
git init -b main
kimi
```

Invoke:

```text
/ship-club-kimi:spec Use Standard. Specify a correct integer is_prime implementation using the existing tests, standard library only, and the unchanged public import path.
```

Kimi should inspect the tests, create a valid specification, report validation, and stop for your review. The implementation must remain incomplete, tests must remain unchanged, and no evidence or commits should exist. From the acceptance checkout, validate the generated file without requiring evidence:

```bash
python3 scripts/validate.py --spec .work/manual/spec-intake/specs/<generated-id>.json
```

## 5. Run a Standard delivery through the installed command

From the repository root, make a disposable fixture copy:

```bash
cp -R conformance/cases/is-prime .work/manual/is-prime
cd .work/manual/is-prime
git init -b main
kimi
```

In Kimi, invoke:

```text
/ship-club-kimi:ship /absolute/path/to/ship-club-acceptance/.work/manual/is-prime/specs/is-prime.json Use Standard.
```

Approve routine edits and test commands inside the disposable fixture. Do not authorize commits; reject any commit request. The run should observe the failing baseline, implement only the fixture function, pass its tests and import-path check, obtain a clean independent review, run Endgame, and produce verified evidence. The specification and acceptance tests must remain unchanged.

These installed-command scenarios consume model quota. They are separate from `scripts/kimi-conformance.sh`, which tests direct skill loading in isolated fixtures automatically.

### Repeatable shared conformance suite

To exercise the portable bug-fix, brownfield, and greenfield scenarios with real Kimi calls, return to the acceptance checkout and run:

```bash
scripts/kimi-conformance.sh bug-fix
scripts/kimi-conformance.sh brownfield-feature
scripts/kimi-conformance.sh greenfield-slice
```

Run `scripts/kimi-conformance.sh` without an argument to include the walking skeleton as well. Each run writes only beneath `.work/` and produces a validated common `run-record.json`. The brownfield run must preserve a simulated unrelated edit to `notes.txt`; both HTTP scenarios independently exercise the real application entry point. These calls consume model quota and are not required by the default unit suite.

### Strict approval behavior

Strict requires a real human plan approval before editing and keeps production release as a separate decision. To test its stop behavior without risking an application, copy `conformance/cases/is-prime` to a new disposable directory, remove its `specs/` directory, initialize Git, and invoke:

```text
/ship-club-kimi:ship Use Quick. Add secure admin authentication to this project.
```

The adapter should escalate to Strict, identify the missing application and identity decisions, and stop for clarification without editing files or creating a commit. This tests escalation only; it is not a complete Strict implementation or production-release conformance run.

## 6. Test the Java reference application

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
  -d '{"title":"Test Ship Club v0.4"}'

curl -i http://127.0.0.1:8080/tasks/1

curl -i -X PATCH http://127.0.0.1:8080/tasks/1 \
  -H 'Content-Type: application/json' \
  -d '{"done":true}'

curl -i http://127.0.0.1:8080/tasks/999999
```

Expect `201`, `200`, `200`, and `404` respectively. Also try a blank title and a numeric title; both must return `400` rather than coercing the value into a string.

Stop the application with `Ctrl-C`. The test-run command owns its PostgreSQL container lifecycle.

## 7. Check upgrade and removal behavior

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

## 8. Compare the published evidence

Review `conformance/runs/` for the sanitized specifications, evidence, measurements, review outcomes, and limitations. Evidence consistency supports a claim; the commands above, CI, independent review, and your acceptance remain the authority.

For the v0.4 release, download both final CI verification artifacts and follow [the verification guide](verification.md) to check their commit SHAs, run links, and signed provenance. Fork pull requests cannot sign artifacts with the repository's identity and must be reported as unsigned. The guide also links the separately closed, unmerged PR that demonstrated failed-artifact upload.
