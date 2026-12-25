---
name: ship-feature
description: Deliver a specification or natural-language request with proportional planning, verification, independent review where required, and honest evidence
type: prompt
whenToUse: When the user asks to implement a feature or fix using Ship Club
---

Deliver the following specification path or natural-language request using Ship Club's proportional lifecycle:

$ARGUMENTS

Read `${KIMI_SKILL_DIR}/../../../../core/lifecycle.md` and `${KIMI_SKILL_DIR}/../../../../core/definition-of-done.md`. They define the current gates. Never rewrite acceptance criteria to match an implementation, and never invent checks, reviews, commits, or other evidence.

## Load the request

1. Read all applicable `AGENTS.md` files. Repository instructions may require a stricter lane.
2. If the input identifies an existing JSON specification, read it and validate it against `${KIMI_SKILL_DIR}/../../../../core/schemas/specification.schema.json` using the repository validator when available. It must be a 1.1 specification with a lane and executable checks, at least one of which fails before the change.
3. Otherwise treat the input as a natural-language request. Do not create a specification merely because the agent prefers formal artifacts.
4. Inspect `git status`, recent history, relevant source and tests, and established project commands. Preserve all unrelated user changes.

## Select and explain the lane

Choose the least rigorous sufficient lane:

- **Quick:** bounded, understood, reversible, and verifiable with focused checks. No machine-readable specification, structured evidence file, independent review, or formal Endgame is required unless the user or repository asks for one. Bug fixes still require regression coverage.
- **Standard:** new behavior, multiple modules, moderate uncertainty, explicit independent review, or a durable evidence trail. Requires a specification, independent review, structured evidence, and Endgame.
- **Strict:** security, money, sensitive data, compatibility, concurrency, production, migrations, irreversible actions, or other high-impact work. Requires every Standard gate plus human plan approval, risk analysis, rollout, rollback, and explicit human release approval.

An explicit user request for a stricter lane takes priority. Never downgrade mandatory repository or high-risk gates. State the selected lane and reason briefly before implementation.

If the request needs Standard or Strict but no specification exists, invoke `ship-club-kimi:specify` and stop for user review. For Strict work, the user approves the specification and its plan with `ship-club approve` before you edit anything. If Plan mode is active, write the plan to the active plan file and use `ExitPlanMode`; do not enable Plan mode yourself. If approval is impossible in the current interface, report the blocker instead of proceeding.

## Escalate when evidence changes

Move to Standard or Strict when the work reveals ambiguous or expanding scope, multiple modules, public-contract changes, sensitive or high-impact behavior, surprising baseline failures, unclear verification, or findings that invalidate the original assumptions. Preserve checks already performed. Explain the reason, create a specification through `specify` when needed, and complete the additional gates. Never continue as Quick merely to avoid review or evidence.

## Establish the baseline and plan the smallest slice

Run an appropriate focused smoke check before editing when the project is runnable. Distinguish pre-existing failures from new ones. For Standard and Strict, Endgame records the baseline itself from the base commit.

Identify the smallest coherent vertical slice, existing code to reuse, files likely to change, focused and broader verification, and risks. Strict work also identifies threat and failure modes, rollout, and rollback. Complex Standard work uses the host agent's planning workflow when available.

Use the available Skill catalog and specification `skill_preferences` when present. Invoke only relevant native Skills by their exact registered names and respect the avoid list. Do not copy skills, invent unavailable skills, or load unrelated skills. A specialist Skill provides guidance; it is not a commit or completion gate.

## Implement and verify

1. Work on one slice at a time and make the smallest change that satisfies the request.
2. Add or update meaningful tests. A bug fix must demonstrate that regression coverage exercises the original failure.
3. Run focused checks against the actual changes. Fix failures introduced by the slice rather than weakening or deleting checks.
4. Exercise behavior through its real interface where practical.
5. Inspect the final diff and repository status. Remove unrelated or generated changes and update affected documentation.
6. Run the relevant broader suite for Standard and Strict, and any additional Strict risk checks.

Do not run `git commit` unless the user explicitly authorized commits for this work. When authorized and the slice is green, invoke `ship-club-kimi:incremental-commit`. Never push, open a PR, deploy, or publish without a separate explicit request.

## Record only proportional evidence

For Quick, do not create specification or evidence files. The final response reports **Tested** only when relevant checks actually passed, and lists changed files, commands and outcomes, and remaining failures or limitations. Quick never claims Ship Club `verified` status.

For Standard and Strict, never write or edit `<spec-id>.evidence.json`. The factory writes it from commands it ran itself. If you find yourself typing an exit code, stop.

## Hand Standard or Strict work to Endgame

Remove scratch files and confirm the working tree holds only this delivery and the user's own changes. Then invoke `ship-club-kimi:endgame` with the specification path. It runs `${KIMI_SKILL_DIR}/../../../../ship-club endgame`, which observes the baseline in a clean checkout of the base commit, runs the declared checks, sends the complete final diff including untracked files to a separate read-only reviewer process, and records the evidence.

If it blocks, fix the reported causes and run it again. Each blocked round is counted as rework. Never weaken a check, edit the specification, or touch protected paths to get past it. If the reviewer is unavailable, the delivery stays unverified.

For Strict work the command refuses to start without `<spec-id>.approval.json`. Only the user can create it, by running `${KIMI_SKILL_DIR}/../../../../ship-club approve <specification>` in their own terminal. Give them the exact command; never run it for them or simulate a terminal.

Finish with the lane, delivered behavior, factory verdict, commits if any, and remaining limitations. Only a human decides whether to commit, open a PR, release, or deploy.
