---
name: ship-feature
description: Deliver a specification or natural-language request with proportional planning, verification, independent review where required, and honest evidence
argument-hint: "[specification path or request]"
---

Deliver the following specification path or natural-language request using Ship Club's proportional lifecycle:

$ARGUMENTS

Read `${CLAUDE_PLUGIN_ROOT}/core/lifecycle.md` and `${CLAUDE_PLUGIN_ROOT}/core/definition-of-done.md`. They define the current gates. Never rewrite acceptance criteria to match an implementation, and never invent checks, reviews, commits, or other evidence.

## Load the request

1. Read all applicable `AGENTS.md` and `CLAUDE.md` files. Repository instructions may require a stricter lane.
2. If the input identifies an existing JSON specification, read it and validate it against `${CLAUDE_PLUGIN_ROOT}/core/schemas/specification.schema.json` using the repository validator when available. Confirm it has an id, problem, outcome, and acceptance criteria with concrete verification methods.
3. Otherwise treat the input as a natural-language request. Do not create a specification merely because the agent prefers formal artifacts.
4. Inspect `git status`, recent history, relevant source and tests, and established project commands. Preserve all unrelated user changes.

## Select and explain the lane

Choose the least rigorous sufficient lane:

- **Quick:** bounded, understood, reversible, and verifiable with focused checks. No machine-readable specification, structured evidence file, independent review, or formal Endgame is required unless the user or repository asks for one. Bug fixes still require regression coverage.
- **Standard:** new behavior, multiple modules, moderate uncertainty, explicit independent review, or a durable evidence trail. Requires a specification, independent review, structured evidence, and Endgame.
- **Strict:** security, money, sensitive data, compatibility, concurrency, production, migrations, irreversible actions, or other high-impact work. Requires every Standard gate plus human plan approval, risk analysis, rollout, rollback, and explicit human release approval.

An explicit user request for a stricter lane takes priority. Never downgrade mandatory repository or high-risk gates. State the selected lane and reason briefly before implementation.

If the request needs Standard or Strict but no specification exists, invoke `ship-club:specify` and stop for user review. For Strict work, obtain human approval of the implementation plan before editing. If Plan mode is active, present the plan and use `ExitPlanMode`; do not enable Plan mode yourself. If approval is impossible in the current interface, report the blocker instead of proceeding.

## Escalate when evidence changes

Move to Standard or Strict when the work reveals ambiguous or expanding scope, multiple modules, public-contract changes, sensitive or high-impact behavior, surprising baseline failures, unclear verification, or findings that invalidate the original assumptions. Preserve checks already performed. Explain the reason, create a specification through `specify` when needed, and complete the additional gates. Never continue as Quick merely to avoid review or evidence.

## Establish the baseline and plan the smallest slice

Run an appropriate focused smoke check before editing when the project is runnable. Distinguish pre-existing failures from new ones. For Standard and Strict, record baseline observations in the evidence document.

Identify the smallest coherent vertical slice, existing code to reuse, files likely to change, focused and broader verification, and risks. Strict work also identifies threat and failure modes, rollout, and rollback. Complex Standard work uses Claude Code's native planning workflow when available.

Use the available skill catalog and specification `skill_preferences` when present. Invoke only relevant native skills by their exact registered names through the Skill tool and respect the avoid list. Do not copy skills, invent unavailable skills, or load unrelated skills. A specialist skill provides guidance; it is not a commit or completion gate.

## Implement and verify

1. Work on one slice at a time and make the smallest change that satisfies the request.
2. Add or update meaningful tests. A bug fix must demonstrate that regression coverage exercises the original failure.
3. Run focused checks against the actual changes. Fix failures introduced by the slice rather than weakening or deleting checks.
4. Exercise behavior through its real interface where practical.
5. Inspect the final diff and repository status. Remove unrelated or generated changes and update affected documentation.
6. Run the relevant broader suite for Standard and Strict, and any additional Strict risk checks.

Do not run `git commit` unless the user explicitly authorized commits for this work. When authorized and the slice is green, invoke `ship-club:incremental-commit`. Never push, open a PR, deploy, or publish without a separate explicit request.

## Record only proportional evidence

For Quick, do not create specification or evidence files. The final response reports **Tested** only when relevant checks actually passed, and lists changed files, commands and outcomes, and remaining failures or limitations. Quick never claims Ship Club `verified` status.

For Standard and Strict, create or update `<spec-id>.evidence.json` beside the specification using `${CLAUDE_PLUGIN_ROOT}/core/schemas/evidence.schema.json`:

- Use `in_progress` while work or verification remains, `blocked` with real blockers, and `verified` only after every gate passes.
- Record actual baseline and final commands, exit codes, criteria, skills, commits, review, and limitations.
- Keep historical baseline failures separate from final checks.
- Record commits only after reading their real SHAs.
- Use file-editing tools for evidence instead of shell heredocs. Keep scratch files inside the fixture's `.ship-club/` directory, not `/tmp` or another external location.
- Run schema validators as standalone commands without chaining evidence writes, cleanup, or unrelated actions into the same shell invocation.

## Review and finish Standard or Strict work

Prepare the complete final diff for Ship Club's changes, including untracked files and excluding unrelated pre-existing changes. Include the actual patch text in the Agent delegation prompt. If it is too large, write it to `.ship-club/reviews/<spec-id>-<review-round>.diff` and give the reviewer its absolute readable path. Never commit this temporary artifact; regenerate it for each round and remove it after the final review.

Request an independent review through the Agent tool with `subagent_type` set to `ship-club:reviewer`. Give it the specification path, evidence path, and complete patch or artifact path. Do not ask the reviewer to run Git or substitute a changed-file list for the patch. The reviewer must not edit files. If it is unavailable, record review as `not_run`; the delivery cannot become verified.

Resolve valid blocking and major findings, rerun affected checks, and obtain a fresh review of the changed result. Then invoke `ship-club:endgame` with the specification path.

Finish with the lane, delivered behavior, actual verification, commits if any, review outcome when applicable, and remaining limitations. Only a human decides whether to commit, open a PR, release, or deploy.
