# Delivery lifecycle

Ship Club applies the least rigorous process that can verify the requested behavior safely. Complexity, uncertainty, and blast radius determine the lane; an agent does not need the same ceremony for every task.

## Non-negotiable rules

Every lane preserves unrelated user changes, establishes a meaningful baseline when practical, exercises real behavior, and reports failed or unrun checks. Bug fixes require regression coverage. No lane may weaken tests or quality gates, hide failures, invent evidence, or authorize a commit, push, PR, release, or deployment without the user's explicit request.

Repository instructions and CI policy may require stricter gates. A user can always request a stricter lane.

## Delivery lanes

| Lane | Appropriate scope | Required artifacts and gates | Completion claim |
| --- | --- | --- | --- |
| **Quick** | Bounded, understood, reversible, and covered by focused checks | Natural-language request, focused baseline, regression coverage for fixes, relevant checks, final-diff inspection | **Tested** with actual commands and limitations |
| **Standard** | New behavior, multiple modules, moderate uncertainty, independent review, or durable evidence | Specification, slice plan, focused and broader checks, real-interface exercise, independent review, structured evidence, Endgame | **Verified** after every gate passes |
| **Strict** | Security, money, sensitive data, compatibility, concurrency, production, migrations, irreversible or other high-impact work | Every Standard gate plus human plan approval, risk analysis, rollout, rollback, and explicit human release approval | **Verified for a human release decision**, never automatic deployment |

Quick removes formal artifacts, not verification. It must not produce a `verified` evidence status to bypass review. Standard and Strict preserve the existing specification and evidence contracts.

## 1. Clarify and select a lane

For Quick, clarify the natural-language request and smallest useful outcome without creating a specification. For Standard and Strict, create or read a machine-readable specification with a problem, desired outcome, non-goals, constraints, acceptance criteria, and concrete verification methods.

**Gate:** Material ambiguity is resolved. Standard and Strict specifications are reviewed by the requester. Strict also has a plan approved by a person through `ship-club approve` before editing; changing the specification invalidates that approval.

## 2. Escalate when evidence changes

Move to a stricter lane when the work reveals expanding scope, multiple modules, public-contract changes, sensitive or high-impact behavior, surprising baseline failures, unclear verification, or findings that invalidate the original assumptions.

**Gate:** The agent explains the escalation, preserves checks already run, and adds the missing specification, review, evidence, or human-approval gates rather than continuing with an inappropriate lane.

## 3. Establish the baseline

Inspect repository instructions, Git state, recent history, existing implementation, and established test commands. Run a focused smoke check before editing when the project is runnable. Preserve unrelated user changes.

**Gate:** Pre-existing failures are distinguished from failures introduced by the change. For Standard and Strict, the factory runs the declared checks on the base commit; at least one must fail there.

## 4. Plan the smallest coherent slice

Identify reuse opportunities, relevant specialist skills, likely files, and the checks that demonstrate the outcome. Standard uses acceptance criteria as slice boundaries. Strict also identifies threat and failure modes, rollout, and rollback.

**Gate:** The selected work is the smallest coherent scope that satisfies the request. Complex or high-risk work receives human plan approval.

## 5. Implement and verify

Work on one slice at a time. Invoke only relevant existing skills through the host adapter. Add or update tests appropriate to the change, run focused checks, and exercise the real behavior where practical. Standard and Strict also run relevant broader checks; Strict runs additional risk-specific checks. Bug fixes require regression coverage. When the Garden loop is requested or a correction should become durable, record real before/after behavior and prefer an executable prevention mechanism over documentation.

**Gate:** Relevant evidence exists for the slice. Red or unrun checks are reported, never hidden. A bug fix's regression check exercises the original failure.

## 6. Inspect and commit when authorized

Inspect the complete diff and repository status. Remove unrelated edits, generated output, secrets, and unnecessary dependencies. A commit contains one coherent behavior and its relevant tests and documentation.

**Gate:** The user has authorized Git commits, the slice is verified to the level required by its lane, and the proposed message describes the actual behavior. Commits are never required merely because a skill was invoked.

## 7. Review according to the lane

Quick inspects the final diff and reports **Tested** only after relevant checks pass. It does not require independent review unless requested or mandated.

For Standard and Strict, a fresh reviewer compares the specification, complete final diff, and evidence. `ship-club endgame` starts the reviewer in a separate read-only process and supplies the patch, including untracked files. The reviewer does not edit the implementation.

**Gate:** For a `verified` claim, independent review is clean and blocking or major findings are resolved with affected checks rerun. Agent review supplements rather than replaces CI and human judgment.

## 8. Run Endgame for Standard and Strict

Endgame verifies the complete deliverable: all criteria, broader relevant tests, build and static checks, real end-to-end behavior, final diff, documentation, rollout, and rollback where relevant.

`ship-club endgame` runs the declared checks and writes the evidence. The delivering agent never does.

**Gate:** The evidence contract is complete and consistent, every required check passed, the final review is clean, and anything unverified is explicit. Quick uses its concise final report instead of formal Endgame.

## 9. Reproduce and release

When remote evidence is required, CI executes the relevant commands on the exact deliverable commit and produces a run-linked verification artifact. Committing a self-reported CI URL into the same commit is not a substitute: the verification artifact belongs to the CI run and may carry a GitHub attestation.

Prepare a reviewable PR or release artifact only when requested. Production deployment, public publishing, irreversible migrations, and other high-impact actions require explicit human approval. Capture lessons without duplicate progress logs or documentation sprawl.
