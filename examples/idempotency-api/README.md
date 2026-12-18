# Idempotent retry Garden demo

This dependency-free HTTP application demonstrates why runtime proof and durable prevention matter. Two concurrent `POST /operations` requests use the same `Idempotency-Key`.

- `broken` deliberately coordinates both requests past the check-before-create assumption and records two operations. It exists only to reproduce the defect.
- `fixed` serializes check-and-create under one lock, returns the stored response to the retry, and records one operation.
- `tests/test_idempotency.py` permanently exercises both the reproduction and the fixed real HTTP behavior.

Run the baseline and fixed proof directly:

```bash
python3 demo.py broken
python3 demo.py fixed
python3 -m unittest discover -s tests -v
```

Expected observations are `operation_count: 2` for broken mode and `operation_count: 1` for fixed mode, with HTTP statuses `[200, 201]` after the fix.

## Record the complete Garden loop

From this directory, `../..` is the Ship Club checkout:

```bash
../../garden init .
../../garden journey . \
  --id retry-operation \
  --description "Concurrent retries with one idempotency key create one operation"

../../garden prove . \
  --id concurrent-retry \
  --phase baseline \
  --proof-summary "Concurrent retries must not duplicate an operation" \
  --journey retry-operation \
  --command "python3 demo.py broken" \
  --summary "Broken mode reproduced two stored operations"

python3 -m unittest discover -s tests -v

../../garden prove . \
  --id concurrent-retry \
  --phase final \
  --proof-summary "Concurrent retries must not duplicate an operation" \
  --command "python3 demo.py fixed" \
  --summary "Fixed mode returned the stored response and retained one operation"
```

Propose the durable prevention:

```bash
../../garden learn . \
  --id idempotent-retry \
  --lesson "Check-then-create without atomicity duplicates retried operations" \
  --correction "Serialize duplicate keys and return the stored response" \
  --proof concurrent-retry \
  --kind test \
  --artifact tests/test_idempotency.py \
  --prevention-summary "Real concurrent HTTP requests exercise the original defect"
```

Review the proposal. Only after you explicitly approve it, add `--approve --approved-by "Your name" --check "python3 -m unittest discover -s tests -v"` to that command together with `--force` to activate the same record. The human name and approval must be real.

Render and validate the local dashboard:

```bash
../../garden wall .
python3 ../../scripts/validate.py --garden .ship-club/garden
```

Open `.ship-club/garden/wall.html` in a browser. Garden runtime state is ignored by Git. This example proves the demonstrated concurrency case; it does not claim distributed idempotency across processes, durable storage, authentication, or production readiness.
