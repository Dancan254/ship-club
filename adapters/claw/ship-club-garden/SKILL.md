---
name: ship-club-garden
description: Reproduce defects, prove runtime behavior, and turn corrections into human-approved durable guardrails
whenToUse: When the user asks to prove a software fix, learn from a correction, add regression prevention, or create a Garden verification map
---

Apply the loop **Reproduce → Change → Prove → Prevent → Remember** to the user's software task. Do not claim native Ship Club plugin or subagent support in Kimi Claw. This Skill provides the portable workflow; use the CLI when a Ship Club checkout is available.

## Verification map

Inspect repository instructions and identify how to start the application, run tests and static checks, exercise important user journeys, and collect runtime evidence. Detection is not verification: do not claim a command passed until you actually run it.

If the `garden` executable from the Ship Club repository is available, run `garden init <project>` to create `.ship-club/garden/verification-map.json`. Otherwise present the map in your response and say that no CLI record was created.

## Prove

1. Preserve unrelated user work and establish a baseline before editing. For a defect, reproduce it or record a measurable incorrect result. A passing command can still show a bad count or measurement; never fabricate a failure.
2. Make the smallest coherent change. Add regression coverage for bug fixes and preserve existing checks.
3. Exercise the actual application through its API, browser, CLI, consumer, or job where practical. Compilation alone is insufficient.
4. With the CLI available, record real before and after commands using `garden prove --phase baseline` and `garden prove --phase final`. A final nonzero exit is `blocked`, not proof. Without the CLI, report actual commands and exit outcomes without claiming a persisted proof record.
5. State remaining limitations plainly. Agent assertions and agreement are not executable evidence.

Concurrency, security, money, sensitive data, production, migrations, and irreversible changes require human plan approval before editing and explicit human release approval later.

## Prevent and remember

Prefer the strongest practical constraint: architecture, type, or schema; then lint, static analysis, CI, or runtime assertion; then an automated test. Use documentation only when executable prevention is impractical and explain why.

Do not silently change project instructions, CI, or Skills. Propose the correction and prevention first. Only explicit human approval of that specific learning permits activation. With the CLI, use `garden learn` without `--approve` for a proposal. After approval, supply `--approve`, the human-supplied `--approved-by` name, and a real `--check`. Activation requires a proved final observation, a project-local artifact, and a passing check.

## Garden Wall

When a Ship Club checkout and recorded state are available, run `garden wall <project>` to generate the local HTML report. Do not claim a dashboard exists if the CLI was unavailable. Keep secrets and raw session traces out of records and never commit generated `.ship-club/` state without an explicit sanitized-export request.
