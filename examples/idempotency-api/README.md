# Idempotent retry Garden demo

This dependency-free HTTP application demonstrates why runtime proof and durable prevention matter. Two concurrent `POST /operations` requests use the same `Idempotency-Key`.

- `broken` deliberately coordinates exactly two concurrent requests past the check-before-create assumption and records two operations. It exists only to reproduce the defect; a lone broken-mode request is not a supported journey.
- `fixed` serializes check-and-create under one lock, returns the stored body with HTTP 200 to the retry, and records one operation. Reusing the key with a different payload returns HTTP 409.
- `tests/test_idempotency.py` permanently exercises the reproduction, real fixed HTTP behavior, the actual creation lock, payload conflicts, and worker-failure cleanup.

Run the baseline and fixed proof directly:

```bash
python3 demo.py broken
python3 demo.py fixed
python3 -m unittest discover -s tests -v
```

Expected observations are `operation_count: 2` for broken mode and `operation_count: 1` for fixed mode, with HTTP statuses `[200, 201]` after the fix.

## Record the complete Garden loop

`python3 demo.py verify` asserts one operation against whatever `app.py` currently does. Setting `IDEMPOTENT = False` reintroduces the defect, so the same command fails before the fix and passes after it.

Set `SHIP_CLUB_ROOT` to the absolute checkout path; this also works from a copied fixture:

```bash
export SHIP_CLUB_ROOT=/absolute/path/to/ship-club
```

```bash
"$SHIP_CLUB_ROOT/garden" init .
"$SHIP_CLUB_ROOT/garden" journey . \
  --id retry-operation \
  --description "Concurrent retries with one idempotency key create one operation"

sed -i 's/^IDEMPOTENT = True/IDEMPOTENT = False/' app.py
"$SHIP_CLUB_ROOT/garden" prove . \
  --id concurrent-retry \
  --phase baseline \
  --proof-summary "Concurrent retries must not duplicate an operation" \
  --journey retry-operation \
  --command "python3 demo.py verify" \
  --summary "Broken mode reproduced two stored operations"

sed -i 's/^IDEMPOTENT = False/IDEMPOTENT = True/' app.py
python3 -m unittest discover -s tests -v

"$SHIP_CLUB_ROOT/garden" prove . \
  --id concurrent-retry \
  --phase final \
  --proof-summary "Concurrent retries must not duplicate an operation" \
  --summary "The same check now observes one stored operation"
```

Propose the durable prevention:

```bash
"$SHIP_CLUB_ROOT/garden" learn . \
  --id idempotent-retry \
  --lesson "Check-then-create without atomicity duplicates retried operations" \
  --correction "Serialize duplicate keys and return the stored response" \
  --proof concurrent-retry \
  --kind test \
  --artifact tests/test_idempotency.py \
  --prevention-summary "Real HTTP lock-contention coverage fails when mutual exclusion is bypassed"
```

Review the proposal. Only after you explicitly approve it, add `--approve --check "python3 -m unittest discover -s tests -v"` to that command together with `--force` to activate the same record. Run it yourself in a terminal: Garden asks you to type the learning ID and refuses agents and scripts.

Render and validate the local dashboard:

```bash
"$SHIP_CLUB_ROOT/garden" wall .
python3 "$SHIP_CLUB_ROOT/scripts/validate.py" --garden .ship-club/garden
```

Open `.ship-club/garden/wall.html` in a browser. Garden runtime state is ignored by Git. Keys have no expiry and are not scoped per client; different-payload reuse deliberately returns the generic HTTP 409 conflict response. This example proves the demonstrated concurrency case; it does not claim distributed idempotency across processes, durable storage, authentication, or production readiness.
