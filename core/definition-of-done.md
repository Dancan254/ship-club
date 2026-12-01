# Definition of Done

A change is done only when all applicable statements are true:

- Every acceptance criterion maps to observed verification evidence.
- Focused checks and the relevant broader suite pass on the final deliverable.
- The changed behavior has been exercised through its real interface where practical: API, browser, CLI, consumer, or job.
- Bug fixes include regression coverage that exercises the original failure.
- No test, coverage rule, lint rule, security check, or CI trigger was weakened to obtain a passing result.
- The final diff contains no unrelated cleanup, speculative abstraction, generated artifact, secret, or unnecessary dependency.
- Existing project conventions and reusable implementations were considered before new ones were introduced.
- Documentation affected by the behavior was updated.
- Independent review completed and all blocking or major findings were addressed.
- Risky changes include credible rollout and rollback considerations.
- Any unverified behavior, pre-existing failure, or remaining limitation is stated plainly.

A model saying "done" is not evidence. A successful import or compilation alone is not end-to-end verification. A valid evidence document proves structural completeness only; reproducible checks and CI establish confidence in its contents.
