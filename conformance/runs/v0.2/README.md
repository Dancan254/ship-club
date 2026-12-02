# v0.2 dogfood evidence

Three real Kimi Code 2.8.1 runs used the Ship Club workflow with `kimi-code/k3.1-pro`. The calling agent independently reran the final checks. No commits, pushes, PRs, or remote CI runs were authorized, so these results are local dogfood evidence rather than proof of production readiness.

| Scenario | Delivery | Elapsed | Processed tokens | Rework loops | Review |
| --- | --- | ---: | ---: | ---: | --- |
| [Bug fix](bug-fix/) | Preserve every field during a Premier Zone player update | 9m 30s | 1,948,826 | 1 | Clean |
| [Brownfield feature](brownfield-feature/) | Add an exact-name player endpoint to Premier Zone | 7m 45s | 1,452,776 | 0 | Clean |
| [Greenfield slice](greenfield-slice/) | Create and retrieve tasks through a real HTTP API | 6m 16s | 993,327 | 0 | Clean |
| **Total / mean** | **3 verified runs** | **23m 31s total; 7m 50s mean** | **4,394,929** | **1** | **0 findings** |

Token totals are the sum of Kimi usage records for the main agent and reviewers, including cache reads. They are not billing amounts or counts of unique tokens. The three runs comprise 292,293 uncached/other input tokens, 53,009 output tokens, 4,049,627 cache-read tokens, and zero cache-creation tokens. See [summary.json](summary.json).

No human interventions occurred during the agent runs. The operator selected the scenarios, prepared specifications, registered the reviewer, and independently reran checks; that setup work is outside the measured agent elapsed time. The single rework loop selected JDK 21 after the existing Premier Zone Lombok setup failed test recompilation under default JDK 27.

Final-review hardening added a replayable standalone smoke check and aggregate-summary validation. The three dogfood run records retain their original elapsed time, token usage, and scope; those post-run improvements are not retroactively counted as dogfood work.

## Run contents

Each scenario directory contains:

- `specification.json`: scope, non-goals, constraints, and acceptance criteria.
- `evidence.json`: observed baseline, final checks, review, and limitations.
- `run-record.json`: elapsed time, usage, rework, interventions, findings, and changed paths.

Run records use [run-record.schema.json](../../../core/schemas/run-record.schema.json). Repository validation checks every specification/evidence pair and run record. Raw model sessions, logs, credentials, and review traces are intentionally excluded.

## Observed limitations

- Premier Zone's existing full-context test logs a non-fatal PostgreSQL connection warning. The brownfield endpoint test used real controller and service objects with only the repository mocked; it did not exercise a live database-backed request.
- The greenfield task API intentionally stores tasks in memory and loses them on restart. Its six tests and an additional standalone smoke check made real loopback HTTP requests.

## Post-run publication

The local dogfood runs did not include commits or remote CI. Afterward, the reviewed Premier Zone bug-fix and brownfield changes were published together as [`ad11c0c`](https://github.com/Dancan254/premier-zone/commit/ad11c0c1b5a3e70a1cfe912c16f8db3083cbd12e), and Ship Club v0.2 was published as [`581551a`](https://github.com/Dancan254/ship-club/commit/581551adf7f7fc8104cadf26ea6eaa0a85263a26). Ship Club's [publication CI run](https://github.com/Dancan254/ship-club/actions/runs/46726544731) passed. No dogfood pull requests were created; do not represent these direct commits as PR-based delivery evidence.
- Three controlled runs are enough to expose workflow issues, not enough to support broad productivity claims or universal reliability claims.

## Next decisions

Use these results to prioritize installation verification and repeatable packaging. Do not add parallel execution merely because it is possible; v0.2 found no evidence that parallel work is needed yet.
