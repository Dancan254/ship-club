---
name: endgame
description: Run Ship Club's final evidence, verification, review, and Definition of Done gate without hiding failures
type: prompt
whenToUse: When implementation is complete and the user wants final delivery verification or an evidence verdict
---

Run Endgame for the Standard or Strict specification identified by this input (a path, optionally followed by instructions):

$ARGUMENTS

Quick deliveries use their concise Tested report and do not create a formal Endgame artifact. This is a verification gate, not permission to rewrite the implementation silently.

## Reconstruct the deliverable

1. Read the specification, its `<spec-id>.evidence.json` document, applicable `AGENTS.md` files, and `${KIMI_SKILL_DIR}/../../../../core/definition-of-done.md`.
2. Inspect the final diff and Git state. Identify unrelated files, generated artifacts, and changes to tests or CI that could weaken the gate.
3. Confirm that every criterion in the specification has exactly one corresponding evidence entry. Missing, extra, failed, or unverified criteria prevent a `verified` verdict.

## Verify the real result

Run the relevant final checks on the actual deliverable, including:

- Focused acceptance checks.
- The relevant broader test suite.
- Build, type, lint, or security checks established by the project.
- A real end-to-end exercise through the user-facing or operational interface where practical.

Do not claim a command passed unless it was actually executed and succeeded. Do not replace a failing end-to-end check with an import or compilation check. If the standard verification route is blocked, report the blocker rather than silently substituting a smaller deliverable.

Check that the independent review is clean and still applies to the final result. If implementation changed after review, request a fresh `reviewer` pass. Do not treat reviewer approval as a substitute for CI or human acceptance.

## Update evidence honestly

Update the evidence document with the actual final checks and review outcome.

Set `status` to `verified` only when:

- Every criterion is `verified` and has concrete evidence.
- At least one real final check passed and every entry in `checks` has `status: passed` and `exit_code: 0`.
- Historical pre-implementation failures are preserved separately in `baseline`; a resolved baseline failure does not prevent verification.
- Review is `clean` with no unresolved blocker or major finding.
- No known failed or unrun required check remains.

Otherwise use `in_progress` or `blocked`, populate limitations or blockers accurately, and explain what remains. A structurally valid evidence file is not itself proof that the underlying claims are true.
