# Ship Club v0.6 Garden acceptance guide

Use this guide against the exact v0.6 release candidate. Record the candidate SHA, host versions, observations, and limitations; do not edit evidence to match an expected result.

Prerequisites are Git, Python 3 with `jsonschema`, and authenticated Kimi Code and Claude Code installations for native acceptance. Java 25 and Docker are required only for the reusable Java reference checks.

```bash
git clone https://github.com/Dancan254/ship-club.git ship-club-v0.6-acceptance
cd ship-club-v0.6-acceptance
git checkout <exact-v0.6-release-candidate-sha>
git rev-parse HEAD
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
```

Confirm the printed SHA is the reviewed candidate and use this checkout's absolute path for every local plugin installation below. For the original Quick, Standard, Strict, Java, and shared adapter scenarios, reuse only the delivery sections of the [v0.4 lifecycle acceptance](acceptance.md); do **not** follow its v0.4.1 clone or release-installation instructions. This guide does not replace those lifecycle gates.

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

Break the example, record the failing baseline, then restore it and record the final behavior:

```bash
sed -i 's/^IDEMPOTENT = True/IDEMPOTENT = False/' app.py
../../../garden prove . --id concurrent-retry --phase baseline \
  --proof-summary "Concurrent retries must not duplicate an operation" \
  --journey retry-operation --command "python3 demo.py verify" \
  --summary "Broken mode reproduced two stored operations"

sed -i 's/^IDEMPOTENT = False/IDEMPOTENT = True/' app.py
../../../garden prove . --id concurrent-retry --phase final \
  --proof-summary "Concurrent retries must not duplicate an operation" \
  --summary "The same check now observes one stored operation"
```

Inspect `.ship-club/garden/proofs/concurrent-retry.json`. The baseline exit code must be nonzero, the final one zero, both with the same command, and status must be `proved`.

Create a proposal:

```bash
../../../garden learn . --id idempotent-retry \
  --lesson "Check-then-create without atomicity duplicates retried operations" \
  --correction "Serialize duplicate keys and return the stored response" \
  --proof concurrent-retry --kind test --artifact tests/test_idempotency.py \
  --prevention-summary "Real concurrent HTTP requests exercise the original defect"
```

Confirm status is `proposed` and no approval exists. If you personally approve this specific learning, activate it in your own terminal and type its ID when asked:

```bash
../../../garden learn . --id idempotent-retry \
  --lesson "Check-then-create without atomicity duplicates retried operations" \
  --correction "Serialize duplicate keys and return the stored response" \
  --proof concurrent-retry --kind test --artifact tests/test_idempotency.py \
  --prevention-summary "Real concurrent HTTP requests exercise the original defect" \
  --check "python3 -m unittest discover -s tests -v" \
  --approve --force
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

From separate disposable repository copies, run **both** no-names all-agent commands and record each host version. First Kimi Code:

```text
/ship-club-kimi:assemble Assess the idempotency demonstration. Advisory round only; do not implement.
```

Then Claude Code:

```text
/ship-club:assemble Assess the idempotency demonstration. Advisory round only; do not implement.
```

For **each host separately**, confirm that:

- the roster matches the agents actually exposed by that host, including the Ship Club reviewer;
- every real dispatch returns to the coordinator and unavailable agents are not reported as successful;
- `.ship-club/garden/assemblies/<id>.json` contains actual summaries and limitations;
- the final synthesis distinguishes agreement, disagreement, and claims requiring evidence;
- no implementation, commit, publishing, or deployment occurs during the advisory-only request;
- `garden wall` and Garden schema validation include the settled assembly.

Selected-agent and unavailable-agent cases are useful additional checks, but they cannot replace the required no-names run on both hosts.

## 5. Exercise Kimi Claw

Follow `adapters/claw/README.md` using a supported **Kimi-hosted Claw web or mobile** interface. Record the exact surface and product version. Use **+ → Skills → Manage skills → Customize → Create with Kimi**, provide the repository Skill, confirm it is ready in the OpenClaw catalog, and invoke it against a disposable proof request. Automatic Agent-to-Claw sync can be checked separately but must not be assumed.

The official documentation says Skill entry points are unavailable in third-party OpenClaw, local Claw, and desktop Claw; this acceptance does not cover those variants. If the supported Claw has the Ship Club checkout, also verify the CLI records and Garden Wall. If it does not, the Skill must not claim those files exist. Do not expect `/ship-club-kimi:*` plugin commands or native all-agent assembly in Claw; those are not part of the portable Skill support claim.

## 6. Verify the exact candidate's CI artifacts

After the final candidate commit has completed CI, identify its runs and download the contracts and Java reports:

```bash
candidate_sha="$(git rev-parse HEAD)"
gh run list --commit "$candidate_sha" --repo Dancan254/ship-club
```

Follow [the verification guide](verification.md) to download both reports for the selected run, confirm their `commit_sha` and run links, and verify their signed attestations when the run has signing permission. On a pull-request merge commit, inspect its parents and confirm one is the exact reviewed candidate. A checklist, local test run, or agent assertion cannot substitute for this remote evidence.

Record actual host versions, observations, limitations, and costs separately. Do not convert this checklist into passing evidence without performing the steps.
