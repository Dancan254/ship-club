# Ship Club v0.6 Garden acceptance guide

Use this guide against a local development checkout. It supplements the [v0.4 lifecycle acceptance](acceptance.md); it does not replace the Standard, Strict, Java, or shared adapter checks.

## 1. Verify the complete local deliverable

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate.py
(
  cd examples/idempotency-api
  python3 -m unittest discover -s tests -v
  python3 demo.py broken
  python3 demo.py fixed
)
```

Expect all repository tests to pass, broken mode to report `operation_count: 2`, and fixed mode to report `operation_count: 1` with statuses `[200, 201]`.

## 2. Exercise the Garden loop without changing the example

Copy the example into an ignored workspace:

```bash
mkdir -p .work/manual
cp -R examples/idempotency-api .work/manual/garden
cd .work/manual/garden
../../../garden init .
../../../garden journey . --id retry-operation \
  --description "Concurrent retries create one operation"
```

Record the real baseline and final behavior:

```bash
../../../garden prove . --id concurrent-retry --phase baseline \
  --proof-summary "Concurrent retries must not duplicate an operation" \
  --journey retry-operation --command "python3 demo.py broken" \
  --summary "Broken mode reproduced two stored operations"

../../../garden prove . --id concurrent-retry --phase final \
  --proof-summary "Concurrent retries must not duplicate an operation" \
  --command "python3 demo.py fixed" \
  --summary "Fixed mode retained one operation and returned statuses 200/201"
```

Inspect `.ship-club/garden/proofs/concurrent-retry.json`. Both exit codes must be zero and status must be `proved`. The passing baseline is meaningful because its real output demonstrates two operations.

Create a proposal:

```bash
../../../garden learn . --id idempotent-retry \
  --lesson "Check-then-create without atomicity duplicates retried operations" \
  --correction "Serialize duplicate keys and return the stored response" \
  --proof concurrent-retry --kind test --artifact tests/test_idempotency.py \
  --prevention-summary "Real concurrent HTTP requests exercise the original defect"
```

Confirm status is `proposed` and no approval exists. If you personally approve this specific learning, activate it with your own name:

```bash
../../../garden learn . --id idempotent-retry \
  --lesson "Check-then-create without atomicity duplicates retried operations" \
  --correction "Serialize duplicate keys and return the stored response" \
  --proof concurrent-retry --kind test --artifact tests/test_idempotency.py \
  --prevention-summary "Real concurrent HTTP requests exercise the original defect" \
  --check "python3 -m unittest discover -s tests -v" \
  --approve --approved-by "Your real name" --force
```

Then render and validate:

```bash
../../../garden wall .
python3 ../../../scripts/validate.py --garden .ship-club/garden
```

Open `.ship-club/garden/wall.html`. Confirm it shows the before/after proof, correct approval state, prevention artifact, and no raw session data. Do not commit `.ship-club/`.

## 3. Verify installed plugin discovery

Reinstall and reload the local plugin, then inspect its information.

Kimi Code:

```text
/plugins install /absolute/path/to/ship-club
/reload
/plugins info ship-club-kimi
```

Expect version `0.6.0` and no diagnostics. Confirm `/ship-club-kimi:garden` and `/ship-club-kimi:assemble` appear alongside the original three commands. Invoke `/ship-club-kimi:garden wall` from the disposable example and confirm it returns the actual HTML path and validator result.

Claude Code:

```bash
claude plugin validate --strict /absolute/path/to/ship-club/.claude-plugin/plugin.json
claude plugin validate --strict /absolute/path/to/ship-club/.claude-plugin/marketplace.json
claude plugin install ship-club --marketplace /absolute/path/to/ship-club --scope user
```

Restart or reload Claude Code as prompted. Confirm `/ship-club:garden` and `/ship-club:assemble` appear and run the same wall command from the disposable example.

## 4. Exercise a real agent assembly

This consumes model quota because every available agent has an independent context. Review your installed custom agents before proceeding; their configured tool permissions remain in force.

From a disposable repository, invoke:

```text
/ship-club-kimi:assemble Assess the idempotency demonstration. Advisory round only; do not implement.
```

or:

```text
/ship-club:assemble Assess the idempotency demonstration. Advisory round only; do not implement.
```

Confirm that:

- the roster matches the agents actually exposed by that host, including the Ship Club reviewer;
- every real dispatch returns to the coordinator and unavailable agents are not reported as successful;
- `.ship-club/garden/assemblies/<id>.json` contains actual summaries and limitations;
- the final synthesis distinguishes agreement, disagreement, and claims requiring evidence;
- no implementation, commit, publishing, or deployment occurs during the advisory-only request;
- `garden wall` and Garden schema validation include the settled assembly.

Naming two or three agents first is a useful lower-cost smoke test. The no-names all-agent behavior still needs its own explicit run.

## 5. Exercise Kimi Claw

Follow `adapters/claw/README.md` using the official Kimi web Agent and Claw Skills interfaces. Sync `ship-club-garden`, invoke it against a disposable copy of the idempotency example, and confirm honest baseline/final reporting.

If Claw has the Ship Club checkout, also verify the CLI records and Garden Wall. If it does not, the Skill must not claim those files exist. Do not expect `/ship-club-kimi:*` plugin commands or native all-agent assembly in Claw; those are not part of the portable Skill support claim.

Record actual host versions, observations, limitations, and costs separately. Do not convert this checklist into passing evidence without performing the steps.
