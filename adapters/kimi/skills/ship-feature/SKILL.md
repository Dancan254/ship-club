---
name: ship-feature
description: Deliver a Ship Club specification through planning, small verified slices, native skill routing, independent review, and explicit evidence
type: prompt
whenToUse: When the user asks to implement a feature or fix using a Ship Club specification
arguments:
  - spec_path
---

Deliver the specification at `$spec_path` using the Ship Club lifecycle. The specification is the scope authority; do not rewrite its acceptance criteria to match the implementation.

## Load and validate

1. Read the specification, all applicable `AGENTS.md` files, and the portable contracts referenced by this skill:
   - `${KIMI_SKILL_DIR}/../../../../core/lifecycle.md`
   - `${KIMI_SKILL_DIR}/../../../../core/definition-of-done.md`
2. Confirm that the specification has an id, problem, outcome, and acceptance criteria with concrete verification methods. Report material ambiguity before implementing.
3. Inspect `git status`, recent Git history, relevant source files, existing tests, and the project's established commands. Preserve all unrelated user changes.
4. Establish a baseline with an appropriate smoke check when the project is runnable. Separate pre-existing failures from new ones.

## Plan the slices

Decompose the work into the smallest coherent vertical slices. For each slice, identify:

- Acceptance criteria covered.
- Existing code to reuse.
- Files likely to change.
- Focused and broader verification.
- Risks, rollout, and rollback where applicable.
- Specialist skills that may help.

If Plan mode is active, write the implementation plan to the active plan file and use `ExitPlanMode`. Do not attempt to enable Plan mode yourself.

## Route existing skills

Use the available Skill catalog and the specification's `skill_preferences`, when present. Invoke the minimum relevant native Skills by their exact registered names. Respect the `avoid` list. Do not copy skill contents, invent unavailable skills, or load unrelated skills.

A skill is only specialist guidance. You remain responsible for repository conventions, scope, integration, and verification. Record each skill used and the reason in the evidence document. If no specialist skill is relevant, proceed without one.

## Implement each slice

1. Work on one slice at a time.
2. Add or update meaningful tests. For a bug fix, demonstrate that the regression test exercises the original failure before relying on it.
3. Make the smallest coherent implementation that satisfies the criteria.
4. Run focused checks against the actual changes. Fix failures introduced by the slice rather than weakening or deleting checks.
5. Exercise the behavior through its real interface where practical.
6. Inspect the diff and repository status. Remove unrelated or generated changes.

Do not run `git commit` unless the user explicitly authorized commits for this work. When authorized and the slice is green, invoke `incremental-commit` (or `ship-club-kimi:incremental-commit` when loaded through the plugin). Never push, open a PR, deploy, or publish without a separate explicit request.

## Record evidence as work proceeds

Create or update an evidence document named `<spec-id>.evidence.json` beside the specification. Follow `${KIMI_SKILL_DIR}/../../../../core/schemas/evidence.schema.json`.

- Use `in_progress` while work or verification remains.
- Use `blocked` when a real blocker prevents completion, and populate `blockers`.
- Record only commands actually run and their actual outcomes.
- Record pre-implementation smoke checks in the optional `baseline` array. Historical baseline failures may remain there when resolved; the final `checks` array contains the current delivery checks.
- Mark criteria verified only with concrete observed evidence.
- Record commits only after reading their real SHAs from Git.
- Record limitations and pre-existing failures explicitly.

Never invent evidence to satisfy the schema.

## Review and finish

After the final slice, prepare the complete final diff for Ship Club's changes, including untracked files and excluding unrelated pre-existing changes. Include the actual patch text in the delegation prompt. If the patch is too large for the prompt, write it to `.ship-club/reviews/<spec-id>-<review-round>.diff` and give the reviewer its absolute readable path. Treat this artifact as temporary: never commit it, regenerate it for each review round, and remove it after the final review.

Request an independent review from the `reviewer` agent. Give it the specification path, evidence path, and either the complete patch or its artifact path. Do not ask the reviewer to run Git, and do not substitute a changed-file list or diff summary for the patch. The reviewer must not edit files. If no independent reviewer is available, record `not_run`; do not simulate a separate review or claim the delivery is verified.

Resolve valid blocking and major findings, rerun affected checks, and obtain a fresh review of the changed result using a newly generated diff. Then invoke `endgame` (or `ship-club-kimi:endgame` when loaded through the plugin) with the specification path.

Finish with a concise report of delivered behavior, real verification, commits if any, review outcome, and remaining limitations.
