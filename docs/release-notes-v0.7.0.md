# Ship Club v0.7.0 (unreleased)

Ship Club becomes a software factory: `ship-club run` takes a specification to a reviewed branch, and agents no longer write their own evidence.

## Added

- `ship-club brief`, `approve`, `run`, `endgame`, and `audit`. See [how the factory works](factory.md).
- Executable `checks`, `lane`, `plan`, `setup`, and `protected_paths` in 1.1 specifications.
- Evidence 1.1, tied to the specification hash and the exact delivered content.
- A benchmark with a plain Claude Code control and hidden acceptance tests.

## Breaking changes

- Self-reported 1.0 evidence can no longer claim `verified`. Archived runs are kept as history.
- High-risk specifications need risk areas, rollout, and rollback. In 1.1 they also need the Strict lane, a plan, and recorded human approval.
- Garden baselines must fail, and the final phase reruns the same command. Proof and learning records are now version 1.1; recreate older local records.
- `garden learn --approve` needs a person at a terminal. `--approved-by` is gone.

## Fixed

- Conformance run records count real rework. They previously always recorded 0, so `rework_loops` in the archived v0.4 and v0.5 records should not be used as a measurement.
