# v0.5 repository verification

These are sanitized observations from local verification of the Claude adapter patch. They are not CI artifacts, signed attestations, or production evidence. Commands were run from the repository root unless a subdirectory is shown.

## Repository contracts and adapters

| Command | Exit | Observed result |
| --- | ---: | --- |
| `python3 -m unittest discover -s tests -v` | 0 | 43 tests ran; all passed |
| `python3 scripts/validate.py` | 0 | Passed with `specifications=4, evidence=4, run_records=14, skills=8, agents=2, commands=6` |
| `bash -n scripts/claude-conformance.sh` | 0 | Shell syntax accepted |
| `git diff --check` | 0 | No whitespace errors |
| `claude plugin validate --strict .claude-plugin/plugin.json` | 0 | Validation passed; four skills, three commands, and one reviewer discovered |
| `claude plugin validate --strict .claude-plugin/marketplace.json` | 0 | Validation passed |

Claude's plugin-directory inspection also prints an optional missing-icon recommendation. It does not fail strict manifest or marketplace validation. No icon is claimed or required for the current community distribution.

## Python example

Run from `examples/task-api/`:

| Command | Exit | Observed result |
| --- | ---: | --- |
| `python3 -m unittest discover -s tests -v` | 0 | Six tests passed, including real loopback HTTP requests |
| `python3 tests/smoke.py` | 0 | Standalone server passed POST 201, GET 200, and response round-trip checks |

## Java reference

Run from `examples/task-api-java/` with Docker available:

| Command | Exit | Observed result |
| --- | ---: | --- |
| `./mvnw test` | 0 | 15 tests ran with zero failures, errors, or skipped tests; Testcontainers exercised PostgreSQL-backed HTTP behavior |
| `./mvnw package` | 0 | `BUILD SUCCESS`; Spring Boot executable JAR created at `target/task-api-java-0.0.1-SNAPSHOT.jar` |

Maven emitted metadata-download warnings for optional external Flyway community repositories. The required dependencies resolved, and both commanded builds completed successfully.

## Claude installation and removal

The following local-marketplace command installed `ship-club@ship-club` version 0.5.0 at user scope:

```bash
claude plugin install ship-club --marketplace /home/champez/ship-club --scope user
```

The installed cache contained `core/lifecycle.md` and the Claude skill files. A fresh Claude process invoked `/ship-club:spec` without `--plugin-dir`; it selected Quick, identified that `is_prime` was an unimplemented stub rather than an incorrect result, created no specification or evidence artifact, and did not implement the function.

Removal commands both exited 0:

```bash
claude plugin uninstall ship-club@ship-club
claude plugin marketplace remove ship-club
```

After removal, Ship Club was absent and the original 19 plugin entries and five unrelated marketplaces remained. The remote GitHub marketplace path was not tested before merge.

## Independent review history

- The first read-only Claude review returned `changes_requested`, identifying the runner-cleanup gate difference. The gate was restored and the affected brownfield/greenfield records were replaced with new passing runs.
- A later Claude re-review returned API status 429 reporting its five-hour usage limit; it was not counted as review evidence.
- A fresh read-only Kimi reviewer inspected the complete patch and confirmed the gate correction. It requested this repository-verification record and narrower scratch-guard wording.
- The resumed read-only Kimi re-review returned `clean`, with no unresolved blocker or major findings. It confirmed both requested corrections and retained the documented limits around local evidence, remote installation, production readiness, and Strict rollout.
