---
name: specify
description: Turn a natural-language request into an appropriately rigorous Ship Club delivery input, with a reviewed specification for Standard or Strict work
type: prompt
whenToUse: When the user wants to define a feature, fix, or delivery specification before implementation
---

Turn the following request into a Ship Club delivery input without implementing it:

$ARGUMENTS

## Inspect before writing

1. Read applicable `AGENTS.md` files and `${KIMI_SKILL_DIR}/../../../../core/lifecycle.md`.
2. Inspect the relevant repository structure and existing conventions with read-only operations. Do not modify implementation or tests.
3. Read `${KIMI_SKILL_DIR}/../../../../core/schemas/specification.schema.json` when a specification is needed.
4. Identify the desired outcome, material ambiguity, blast radius, reversibility, and available verification methods.

## Select the least rigorous sufficient lane

- **Quick:** bounded, understood, reversible, and verifiable with focused checks. Bug fixes still require regression coverage. Do not create a specification or evidence file. Return the clarified request and recommend delivering it with `ship-feature`. Do not start implementation.
- **Standard:** new behavior, multiple modules, moderate uncertainty, explicit review, or a durable evidence trail. Create a specification with risk level `low` or `medium` as appropriate.
- **Strict:** security, money, sensitive data, compatibility, concurrency, production, migrations, irreversible actions, or other high-impact work. Use risk level `high`, identify risk areas, and require rollout and rollback considerations.

An explicit user lane choice takes priority, but never downgrade a repository-mandated or high-risk gate. Explain the selected lane in one or two sentences.

## Produce Standard or Strict specifications

1. Ask the user to resolve material ambiguity before writing the specification. Do not invent product decisions.
2. Use a concise kebab-case id and write `specs/<id>.json` unless the repository has an established specification location.
3. Include the problem, outcome, non-goals, constraints, concrete acceptance criteria, verification methods, and risk. Each criterion must be independently checkable. Use `schema_version` 1.1 with a `lane` and `checks`: real commands, run from the repository root, that together cover every criterion. Mark a check `"baseline": "fail"` when it exercises the new behavior; at least one must. Mark regression suites `"pass"`. List human-owned acceptance tests that must not change in `protected_paths`, and add `setup` if a fresh checkout needs dependencies. Strict also needs a `plan`.
4. Preserve existing files and user changes. Do not create an evidence document, run implementation, or commit anything.
5. Validate the result with the repository validator when available. Otherwise check it against the schema with the available JSON Schema tooling; if none is available, report validation as unrun rather than claiming it passed.
6. Present the lane, specification path, validation result, and any assumptions. Ask the user to review or edit the specification before invoking `ship-feature`.

A specification is a delivery contract, not a prompt to expand scope. Keep it as small as the requested behavior permits.
