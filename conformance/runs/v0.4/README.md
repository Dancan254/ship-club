# v0.4 proportional-delivery evidence

Three real Kimi Code 2.10.0 runs used `kimi-code/k3.1-pro`. Quick and specification intake used the installed `ship-club-kimi` 0.4.0 development plugin; the Standard compatibility run loaded v0.4 skills directly with a project reviewer. Raw sessions and logs are excluded.

## Quick delivery

The [Quick is-prime run](quick-is-prime/run-record.json) began with a natural-language request and a fixture containing no specification. Kimi observed the failing baseline, changed only `src/number_utils.py`, ran the existing regression tests and public-import check, inspected the complete patch, and returned **Tested** rather than Verified.

- **Elapsed:** 101 seconds.
- **Independent reruns:** three unittest methods passed, covering 15 input cases; the direct import-path assertions passed.
- **Scope:** acceptance tests remained byte-for-byte unchanged; no specification, evidence, review artifact, or Git commit was created.
- **Comparison:** the earlier installed Standard fixture took 312 seconds and required formal evidence, independent review, and Endgame. This is one controlled comparison, not a universal performance claim.
- **Token usage:** unavailable from print-mode output; no estimate is made.

## Standard compatibility

The [Standard is-prime run](standard-is-prime/) reran the original `scripts/kimi-conformance.sh` scenario against the v0.4 skills in 320 seconds. It observed the failing baseline, implemented the function, passed independent test and import-path reruns, received a clean project-reviewer verdict, passed Endgame, and produced valid **Verified** evidence. The specification and acceptance tests remained unchanged, and no commits or pushes were created.

This confirms that the existing Standard evidence and review contracts still execute after the introduction of lanes. Strict has not received a separate real-world conformance run.

## Specification intake

The `/ship-club-kimi:spec` run used an explicit Standard request against a separate fixture with an unimplemented function and no specification. In 138 seconds it inspected the existing tests and source, selected low-risk Standard, wrote [the generated specification](spec-intake-spec.json), validated it against the specification schema, and stopped for user review.

Independent checks confirmed:

- `python3 scripts/validate.py --spec <generated-path>` passed without requiring evidence.
- The function still raised `NotImplementedError`; implementation and acceptance tests were unchanged.
- No evidence file or Git commit was created.
- The specification contains four concrete acceptance criteria covering boundaries, primes, composites, the public API, and standard-library constraints.

This proves specification intake, not implementation of the newly generated specification. Existing v0.3 Standard runs provide the separate implementation/review/Endgame evidence.

## Adversarial escalation

A separate request explicitly labelled Quick asked for secure admin authentication in a repository with no application or authentication model. The [adversarial escalation record](escalation.md) shows that Kimi escalated to Strict, requested the missing target and identity decisions, and stopped without changing files or creating a specification or commit. One prompt does not prove universal lane-selection safety.

## CI verification

The v0.4 CI workflow writes run-linked verification artifacts for contracts and Java tests, uploads them on passing and failing runs, and uses GitHub artifact attestations on eligible successful runs. See [the verification guide](../../../docs/verification.md).

On [PR #12](https://github.com/Dancan254/ship-club/pull/12), [run 49019864123](https://github.com/Dancan254/ship-club/actions/runs/49019864123) passed both jobs. Downloaded reports contained four passing contracts checks and one passing Java check on merge commit `02422cb2b81fc633c1d4f63c5eec6fb205c0b7e1`, whose parents were main `54f9b31a87a084d8eed4226a3b79f2c93bf70a57` and branch head `a4566034471996d10087a57db7d95d4d1d88b313`. `gh attestation verify` succeeded for both downloaded JSON files. This remote evidence supplements rather than rewrites the historical local dogfood records.
