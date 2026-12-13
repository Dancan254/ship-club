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

Run all four Kimi scenarios explicitly:

```bash
scripts/kimi-conformance.sh
```

Run one scenario while developing an adapter:

```bash
scripts/kimi-conformance.sh bug-fix
scripts/kimi-conformance.sh brownfield-feature
scripts/kimi-conformance.sh greenfield-slice
```

The runner uses the configured Kimi account and model quota. It is not part of the default no-quota unit suite. For each scenario it:

1. Copies the fixture, creates an isolated Git root and setup-only baseline commit, and registers the project reviewer. The delivery must leave `HEAD` unchanged.
2. Observes the expected failing baseline. The brownfield setup also appends a simulated unrelated user edit after the baseline commit.
3. Makes a real non-interactive Standard-lane Kimi delivery using the Ship Club skills.
4. Independently confirms that the specification and complete tests directory are byte-for-byte unchanged.
5. Reruns unit tests and the scenario's public-API or real HTTP check.
6. Requires observed failing-baseline evidence, a clean review, and Verified status, then validates the specification/evidence pair.
7. Writes and validates a `run-record.json` using the common [run-record schema](../core/schemas/run-record.schema.json).

Elapsed time covers the Kimi delivery call, not fixture preparation or independent verification. `rework_loops` counts runner-driven review rework, not private model reasoning or ordinary implementation iterations. Token totals are marked unavailable when print mode does not expose them; the runner does not estimate them. Raw sessions and logs remain in the ignored `.work/` directory and are not publication evidence by themselves.

The root unit suite checks fixture shape, runner coverage, and expected failing baselines without invoking a model. Historical sanitized results are in [v0.2](runs/v0.2/README.md), [v0.3](runs/v0.3/README.md), and [v0.4](runs/v0.4/README.md). The [interactive lifecycle record](runs/v0.3/plugin-acceptance.md) separately covers installation, discovery, upgrade, and removal.

Passing controlled fixtures does not establish production readiness or universal reliability. A second adapter must run the same scenarios without lowering these gates before native support can be claimed.
