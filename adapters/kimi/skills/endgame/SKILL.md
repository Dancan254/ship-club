---
name: endgame
description: Run Ship Club's final evidence, verification, review, and Definition of Done gate without hiding failures
type: prompt
whenToUse: When implementation is complete and the user wants final delivery verification or an evidence verdict
---

Run Endgame for the Standard or Strict specification identified by this input (a path, optionally followed by instructions):

$ARGUMENTS

Quick deliveries use their concise Tested report and do not create a formal Endgame artifact. This is a verification gate, not permission to rewrite the implementation silently.

## Run the gate

1. Read the specification and `${KIMI_SKILL_DIR}/../../../../core/definition-of-done.md`. Inspect the final diff for unrelated files and for changes to tests or CI that could weaken the gate.
2. From the repository root, run:

   ```bash
   "${KIMI_SKILL_DIR}/../../../../ship-club" endgame <specification> --reviewer kimi
   ```

   Pass `--base <commit>` when the work includes commits made after the starting point. Allow the command up to 10 minutes, or run it in the background, because it waits for the reviewer.
3. Report its result as it is. Exit 0 means `verified`. Exit 1 means `blocked`, with the reasons printed and recorded.

The command owns the verdict: it runs the baseline and final checks, starts the reviewer in a separate process, and writes `<spec-id>.evidence.json`. Never create, edit, or delete that file, and never describe a delivery as verified when the command did not say so. If the command cannot run, for example because `jsonschema` is missing, report the delivery as unverified and say why.

A `verified` result covers the declared checks on the recorded content. Any later edit invalidates it, so run Endgame again. Anyone can reproduce it with `"${KIMI_SKILL_DIR}/../../../../ship-club" audit <specification>`.

When it passes, close with the line the factory prints: "I finally rest, and watch the sunset." When it blocks, skip the theatrics and lead with the cause.
