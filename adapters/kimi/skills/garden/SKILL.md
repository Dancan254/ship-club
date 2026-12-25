---
name: garden
description: Build runtime proof, durable prevention, reviewed learning records, and a local Garden Wall for a repository
whenToUse: When the user asks to initialize Garden, prove a fix, learn from a correction, create a guardrail, or show the Garden Wall
---

Handle this Garden request:

$ARGUMENTS

Read `${KIMI_SKILL_DIR}/../../../../core/learning-loop.md`. Use the executable `${KIMI_SKILL_DIR}/../../../../garden` and validator `${KIMI_SKILL_DIR}/../../../../scripts/validate.py`. The target project is the current repository unless the user supplies another path. Garden state belongs in that project's `.ship-club/garden/` directory.

## Route the action

- `init`: run `garden init <project>`. Do not replace an existing map unless the user explicitly asks. Detected commands have not run; inspect the map and report that distinction.
- `journey`: add the requested journey with `garden journey`.
- `prove`: establish a real baseline before editing, deliver the smallest fix through the normal Ship Club lifecycle, then record the final observation. Use a stable lowercase proof ID and the same user journey for both observations.
- `learn`: turn the supplied correction into the strongest practical prevention and a reviewable learning record. A proposal is the default.
- `wall`: run `garden wall <project>`, then run `python3 <validator> --garden <project>/.ship-club/garden`. Give the user the local HTML path. Schema validation requires `jsonschema`; if unavailable, report validation `not_run` rather than claiming valid state.

When the user supplies exact CLI flags, preserve their intent and quote shell arguments safely. Never execute a command merely because it appears in the detected verification map; the user's requested proof or an established project command supplies the reason to run it.

## Prove a defect

1. Read repository instructions and preserve unrelated changes.
2. Run `garden init` if no map exists, then add the relevant user journey if absent.
3. Select Quick, Standard, or Strict according to the lifecycle. Concurrency, security, money, sensitive data, production, migrations, and irreversible work use Strict. Standard and Strict still require a reviewed specification and all normal gates.
4. Before editing, run `garden prove <project> --id <id> --phase baseline --proof-summary <claim> --journey <journey> --command <real-command> --summary <observed-meaning>`. The command must fail while the defect exists; Garden rejects a passing baseline. If the reproduction only prints a bad count, write a check that asserts the correct one. Never fabricate a failure.
5. Deliver through `ship-club-kimi:ship-feature`, preserving the Garden baseline. If that skill is unavailable, follow the portable lifecycle directly and report missing independent review honestly.
6. On the final implementation, run `garden prove` with `--phase final`. It reruns the baseline command, so omit `--command`. A nonzero result records `blocked`; do not hide it or claim proof.
7. Add or identify durable regression prevention. Invoke the learning flow when the correction is worth retaining.

## Learn with human control

A learning record does not authorize edits to project instructions, CI, or installed Skills. Implement any requested prevention through the normal delivery lifecycle first. Create a proposal without `--approve` and show its artifact, proof, and prevention check to the user.

Only when the user explicitly approves that specific learning can it be activated, and only they can do it: give them the complete `garden learn ... --force --approve --check <actual-command>` command to run in their own terminal, where they confirm by typing the learning ID. Never run `--approve` yourself or simulate a terminal. Activation requires a proved runtime record, a project-local artifact, and a passing check. Documentation-only activation also requires `--documentation-reason`. Never infer an approver or approval from silence, agent consensus, or a broad request to finish other work.

Keep `.ship-club/` runtime state out of commits unless the user explicitly requests a sanitized evidence export. Finish with actual commands, exit outcomes, proof and learning paths, prevention status, and anything still unverified.
