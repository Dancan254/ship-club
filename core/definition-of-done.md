# Definition of Done

A change is done only when the rules for its selected lane and every applicable statement below are true.

## Every lane

- The requested outcome and smallest useful scope were preserved.
- Focused checks pass on the final deliverable; Standard and Strict also pass the relevant broader suite.
- The changed behavior has been exercised through its real interface where practical: API, browser, CLI, consumer, or job.
- Bug fixes include regression coverage that exercises the original failure.
- Garden proof, when requested, preserves the real baseline and final observations; learning activation has specific human approval and a passing prevention check.
- No test, coverage rule, lint rule, security check, or CI trigger was weakened to obtain a passing result.
- The final diff contains no unrelated cleanup, speculative abstraction, generated artifact, secret, or unnecessary dependency.
- Existing project conventions and reusable implementations were considered before new ones were introduced.
- Documentation affected by the behavior was updated.
- Any unverified behavior, pre-existing failure, or remaining limitation is stated plainly.
- Commits, pushes, PRs, releases, and deployments occurred only with explicit user authorization.

## Quick

- The change remained bounded, understood, reversible, and covered by focused checks.
- The final response reports **Tested**, changed files, actual commands and outcomes, and limitations.
- No specification or structured evidence file was created merely for ceremony.
- Quick does not claim Ship Club `verified` status.
- Independent review and broader checks are added when requested or required by the repository.

## Standard

- Every acceptance criterion maps to observed verification evidence.
- Independent review completed and all blocking or major findings were addressed.
- The specification and evidence contracts are complete and consistent.
- Endgame passed on the final deliverable.
- The result is reported as **Verified** only when every required gate passed.

## Strict

- Every Standard requirement passed.
- A human approved the implementation plan before editing.
- Security, compatibility, migration, concurrency, or other relevant threat and failure modes were addressed with concrete checks.
- Credible rollout and rollback considerations are recorded.
- Production release remains a separate, explicit human decision.

## Remote verification

When CI-backed evidence is claimed, the verification artifact comes from the actual CI run, names the exact commit and executed checks, and links to that run. A GitHub artifact attestation, when present, authenticates the artifact's origin; it does not prove that the implementation meets every product requirement.

A model saying "done" is not evidence. A successful import or compilation alone is not end-to-end verification. A structurally valid evidence document proves schema consistency only; reproducible checks and CI establish confidence in its contents.
