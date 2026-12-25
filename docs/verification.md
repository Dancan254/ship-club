# CI verification artifacts

Ship Club separates local delivery evidence from CI-produced verification. The committed evidence records what `ship-club` observed on the machine that ran it, and `ship-club audit` can reproduce it; the CI artifact records what GitHub Actions actually ran on a specific commit.

## What CI produces

Both CI jobs write a JSON document using `core/schemas/verification.schema.json`. Each document contains:

- Repository and exact 40-character commit SHA.
- Workflow, job, event, ref, run ID, attempt, and run URL.
- Every registered command and its GitHub Actions outcome.
- `passed` only when every registered outcome is `success`; failed, cancelled, and skipped checks produce `failed`.

The contracts artifact covers the root tests, repository validation, both Kimi and Claude runner shell syntax checks, Python example tests plus real HTTP smoke, and the idempotency example's tests plus broken/fixed real HTTP observations. The Java artifact covers `./mvnw test` on JDK 25 with Testcontainers.

Artifacts are uploaded for passing and failing runs and retained for 30 days. Their generated filenames are ignored by Git; do not commit them into the source deliverable.

This failure path was exercised remotely on [unmerged draft PR #13](https://github.com/Dancan254/ship-club/pull/13), [run 49098717051](https://github.com/Dancan254/ship-club/actions/runs/49098717051). All four real contracts checks passed before a separate intentional test step failed. The uploaded contracts report recorded those four passes and the intentional failure with overall `status: failed`; the Java report recorded its passing test independently. The failed report's attestation step was skipped, and `gh attestation verify` found no attestation for its digest. The draft was closed without merging, so the intentional failure is not part of the product or its release history.

## Verify a report

Download the contracts report for a run:

```bash
gh run download <run-id> \
  --repo Dancan254/ship-club \
  --name ship-club-verification-contracts-<run-id>
```

The Java artifact is named `ship-club-verification-java-task-api-<run-id>`.

Read `ship-club-verification-contracts.json`, confirm that `commit_sha` matches the deliverable, and follow `run_url` to inspect the real logs. On `pull_request` runs, GitHub normally tests the temporary PR merge commit rather than the branch head; `ref` identifies the pull request, and the merge commit's parents include the base and branch head. The report is useful even without an attestation because its claims link to the producing run, but the run link alone does not cryptographically authenticate the local JSON copy.

## Verify provenance

On successful non-fork runs, CI uses `actions/attest` to create a signed SLSA build-provenance attestation for each verification JSON file. Verify the downloaded file with:

```bash
gh attestation verify ship-club-verification-contracts.json \
  --repo Dancan254/ship-club
```

Use the Java filename when verifying that artifact. Fork pull requests do not receive signing permissions, so their unsigned reports remain available but attestation is skipped. A missing attestation must not be represented as verified provenance.

An attestation authenticates the artifact's origin and integrity. It does not prove that the selected tests were sufficient, that an independent review occurred, or that the software is production-ready. Those remain separate Ship Club gates.

## Avoid self-referential evidence

A source commit cannot contain its own final SHA and future CI result without changing the commit. Ship Club therefore keeps the CI report in the run's artifacts rather than editing a committed evidence file after the fact. Link the resulting run or artifact from a PR, release, or external delivery record when needed.
