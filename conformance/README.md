# Adapter conformance

Conformance scenarios prove that an adapter can execute the delivery contract with real tools. A valid evidence file alone is insufficient.

Every supported adapter must demonstrate:

1. The walking skeleton with specification loading, bounded implementation, independent review, and evidence.
2. A bug fix with a preserved failing regression baseline.
3. A brownfield feature with existing-helper reuse and preservation of an unrelated local edit.
4. A greenfield vertical slice with real in-process and standalone HTTP verification.

## Shared deterministic fixtures

| Selection | Source fixture | Scenario | Independent behavioral check |
| --- | --- | --- | --- |
| `walking-skeleton` | `is-prime` | Walking-skeleton implementation | Public `is_prime` import and calls |
| `bug-fix` | `bug-fix-slugify` | Existing boundary-separator defect | Public `slugify` import and regression calls |
| `brownfield-feature` | `brownfield-task-api` | Add a detail route to an existing API | Real `app.py` process, existing routes, helper reuse, and unchanged `notes.txt` |
| `greenfield-slice` | `greenfield-task-api` | Implement a new task API | Real in-process HTTP tests and standalone create/retrieve round trip |

The source fixtures intentionally fail their acceptance baselines. Their specifications, tests, and placeholder evidence are contracts, not expected outputs to copy into a delivery. Run only copies beneath `.work/`; never edit the source fixtures to make a run pass.

Run all four scenarios for an adapter explicitly:

```bash
scripts/kimi-conformance.sh
scripts/claude-conformance.sh
```

Run one scenario while developing an adapter:

```bash
scripts/kimi-conformance.sh bug-fix
scripts/kimi-conformance.sh brownfield-feature
scripts/kimi-conformance.sh greenfield-slice
scripts/claude-conformance.sh bug-fix
scripts/claude-conformance.sh brownfield-feature
scripts/claude-conformance.sh greenfield-slice
```

The runners use the configured agent account and model quota. They are not part of the default no-quota unit suite. For each scenario they:

1. Copy the fixture, create an isolated Git root and setup-only baseline commit, and load the adapter. The delivery must leave `HEAD` unchanged.
2. Observe the expected failing baseline. The brownfield setup also appends a simulated unrelated user edit after the baseline commit.
3. Make a real non-interactive Standard-lane delivery using Ship Club's native skills.
4. Independently confirm that the specification and complete tests directory are byte-for-byte unchanged.
5. Rerun unit tests and the scenario's public-API or real HTTP check.
6. Require factory-written evidence with a failing baseline, a clean review, and Verified status, validate the pair, and reproduce it with `ship-club audit`.
7. Write and validate a `run-record.json` using the common [run-record schema](../core/schemas/run-record.schema.json).

The Kimi runner loads skills directly. The Claude runner loads the native plugin for one session. Both reject a leftover `.ship-club/` directory, and in both the review comes from the separate process that `ship-club endgame` starts. Neither accepts an evidence-only claim without independent behavioral reruns.

Elapsed time covers the agent delivery call, not fixture preparation or independent verification. `rework_loops` counts the times Endgame blocked the delivery before it passed. Records archived before v0.7 always contain 0 there and say nothing about rework. Kimi token totals are marked unavailable when print mode does not expose them. Claude runs record reported input, output, cache-read, and cache-creation usage, for the building session, excluding the reviewer process; those totals are not billing amounts or unique-token counts. Raw sessions and logs remain in the ignored `.work/` directory and are not publication evidence by themselves.

The root unit suite checks fixture shape, runner coverage, plugin structure, and expected failing baselines without invoking a model. Historical sanitized results are in [v0.2](runs/v0.2/README.md), [v0.3](runs/v0.3/README.md), [v0.4](runs/v0.4/README.md), and [v0.5](runs/v0.5/README.md). The [interactive lifecycle record](runs/v0.3/plugin-acceptance.md) separately covers Kimi installation, discovery, upgrade, and removal.

To compare the factory with plain Claude Code, see the [benchmark](benchmark/README.md).

Passing controlled fixtures does not establish production readiness or universal reliability. Every adapter must run the same scenarios without lowering these gates before native support can be claimed.
