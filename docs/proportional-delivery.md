# Proportional delivery

> **v0.4.0 delivery model.** The implementation lives in `core/lifecycle.md` and the Kimi adapter. The validation section distinguishes completed dogfood evidence from remaining support limitations.

## The problem

A small, reversible bug fix should not require the same ceremony as a security change or database migration. Ship Club's current lifecycle proves that rigorous delivery is possible, but applying every stage to every task adds unnecessary latency, token usage, and cognitive overhead.

The redesign optimizes for **appropriate confidence per unit of effort**. The process grows with uncertainty and blast radius; it does not grow merely because an agent is involved.

## Non-negotiable rules

Every lane retains these rules:

- Understand the requested behavior and preserve unrelated user changes.
- Run the smallest meaningful baseline before editing when the project is runnable.
- Exercise the changed behavior with real, relevant checks; bug fixes include regression coverage for the original failure.
- Never weaken tests or quality gates to obtain a passing result.
- Inspect the final diff and report failed, unrun, or unverified work plainly.
- Use existing specialist skills only when they are relevant.
- Commit, push, open a PR, deploy, or publish only with explicit user authorization.

Quick delivery removes formal artifacts, not honesty or verification.

## Choose a lane

![Ship Club selects Quick, Standard, or Strict delivery according to uncertainty, blast radius, and reversibility. All lanes converge on real checks and an honest result; humans retain release authority.](diagrams/proportional-flow.png)

| Lane | Appropriate when | Required process | Result |
| --- | --- | --- | --- |
| **Quick** | The change is bounded, reversible, well understood, and covered by focused checks | Natural-language request, focused baseline, implementation, regression coverage for fixes, focused checks, final-diff inspection | **Tested**: a concise report of actual checks and limitations |
| **Standard** | The change introduces behavior, crosses modules, has moderate uncertainty, or needs a durable audit trail | Specification, baseline, slice plan, focused and broader checks, real-interface exercise, independent review, structured evidence | **Verified** only after a clean review and complete evidence |
| **Strict** | The change affects security, money, sensitive data, compatibility, concurrency, production, migrations, or irreversible operations | Standard process plus human plan approval, explicit threat and failure analysis, rollout and rollback, full Endgame, and human release approval | **Verified for human release decision**, never an automatic production approval |

A user can always request a stricter lane. A lane is not permission to weaken an existing repository policy.

## Escalate when the evidence changes

A run must move from Quick to Standard or Strict when it exposes any of the following:

- Ambiguous or expanding scope.
- Changes across multiple modules or a public contract.
- Authentication, authorization, security, payments, or sensitive data.
- Data migration, irreversible action, or production deployment.
- Concurrency, consistency, compatibility, or significant performance risk.
- A surprising baseline failure or an unclear way to verify the behavior.
- A defect or review finding that makes the original assumptions invalid.

Escalation preserves the checks already performed; it does not restart the work for ceremony's sake. The agent states why the lane changed and which additional gates now apply.

## The build loop

![Within the selected lane, Ship Club clarifies the outcome, observes the baseline, builds a small slice, and exercises real behavior. Failures feed back into the slice; uncertainty can escalate the lane. The final diff, evidence appropriate to the lane, and CI support a human delivery decision.](diagrams/build-loop.png)

The build loop is deliberately shorter than the release lifecycle:

1. **Clarify:** identify the desired outcome and the smallest useful scope. Quick can use the original request; Standard and Strict create or update the specification.
2. **Observe:** read repository instructions and run the focused baseline. Separate existing failures from new ones.
3. **Build:** make the smallest coherent change, invoking relevant existing skills only when useful.
4. **Exercise:** run focused checks and the real interface where practical. A failure returns to Build; new uncertainty can escalate the lane.
5. **Inspect:** review the complete diff for unrelated files, weakened checks, secrets, and missing documentation.
6. **Decide:** Quick reports Tested. Standard and Strict complete independent review and evidence before reporting Verified. Only a human authorizes the next delivery or release action.

## Evidence without ceremony

Evidence should be proportional too:

- **Quick:** the final response names the commands run, their outcomes, changed files, and remaining limitations. No JSON evidence file is required.
- **Standard:** the existing specification and evidence contracts map acceptance criteria to observed checks and review.
- **Strict:** the same records also include rollout, rollback, explicit risk areas, human decisions, and relevant CI or release references.

`Tested` and `Verified` are intentionally different claims. Quick must not write `status: verified` merely to bypass independent review. Existing repositories may require Standard or Strict for every change through their own instructions or CI policy.

## Adapter behavior

The v0.4 Kimi adapter lets `/ship-club-kimi:ship` accept either a specification path or a natural-language request. It selects a lane from the request and repository context, explains the choice briefly, and escalates when evidence changes. Explicit user instructions such as “use Strict” take priority. `/ship-club-kimi:spec` clarifies a request without implementing it and produces a specification only for Standard or Strict work.

No second agent, dashboard, parallel execution system, or new CLI is needed for this redesign. The first implementation should reuse the existing plugin, schemas, reviewer, and Endgame skill.

## Sequential remains the default

The measured runs do not justify parallel delivery yet. The three v0.2 sequential deliveries took 23m 31s in total and encountered one environment-related rework loop; they did not identify waiting on another independent implementation slice as a bottleneck. The v0.4 fixture comparison reduced process latency by selecting Quick appropriately, not by running more agents concurrently. Those are small controlled samples, not a universal performance claim.

Parallel implementation would not remove independent review, acceptance checks, CI, or human release authority. It would add specification partitioning, conflict control, review coordination, evidence aggregation, and commit ordering. Until repeated measurements show isolated slices waiting on one another and expected savings greater than that coordination cost, Ship Club will not add a parallel orchestration layer. This is a decision to defer implementation, not a claim that parallel work can never help.

## Editable diagrams

Each diagram has an editable Excalidraw source, a scalable SVG, and a rendered PNG preview:

- [Proportional flow source](diagrams/proportional-flow.excalidraw) · [SVG](diagrams/proportional-flow.svg) · [PNG](diagrams/proportional-flow.png)
- [Build loop source](diagrams/build-loop.excalidraw) · [SVG](diagrams/build-loop.svg) · [PNG](diagrams/build-loop.png)

Open an `.excalidraw` file at [Excalidraw](https://excalidraw.com) to edit it. The PNG and SVG files are previews; neither is the editable source of truth.

## Validation status

- [x] A real installed-command Quick bug fix completed without specification or evidence files, observed its baseline, ran regression and import-path checks, and reported Tested honestly.
- [x] `/spec` produced a valid Standard specification without implementing or creating evidence.
- [x] The original Standard conformance scenario passed with clean review, Endgame, and valid Verified evidence after the lane changes.
- [x] Shared bug-fix, brownfield, and greenfield scenarios passed real Kimi runs with clean reviews, independent public-API/HTTP reruns, unchanged acceptance contracts, and common run records.
- [x] The same fixture provides a controlled elapsed-time comparison: Quick 101 seconds versus Standard 320 seconds in the v0.4 runs. Token usage was unavailable, and this single comparison does not establish a universal speedup.
- [x] A deliberately ambiguous security request labelled Quick escalated to Strict and stopped for clarification without edits.
- [x] Migration and production requests receive additional adversarial lane-escalation tests.
- [ ] Strict receives a real high-risk conformance scenario with explicit human plan and release gates.
- [ ] Broader projects measure rework, token usage, human intervention, and escaped defects.

See [the sanitized v0.4 runs](../conformance/runs/v0.4/README.md). Unchecked items remain release and support limitations rather than implied claims.
