# Kimi Code adapter

The Kimi adapter packages three native skills, two commands, and an independent reviewer. It uses Kimi's existing skill catalog rather than maintaining a parallel skill registry.

## Components

- `ship-feature`: specification, baseline, planning, native skill routing, implementation, evidence, and review.
- `incremental-commit`: explicit-authorization, verified atomic commits.
- `endgame`: final checks and evidence verdict.
- `reviewer`: read-only independent review.
- `/ship-club-kimi:ship` and `/ship-club-kimi:endgame`: plugin commands.

## Install the development plugin

From a local Ship Club checkout, enter these commands in Kimi Code:

```text
/plugins install /absolute/path/to/ship-club
/reload
```

Then run:

```text
/ship-club-kimi:ship /absolute/path/to/specification.json
```

For complex work, start Kimi with `kimi --plan` or enter Plan mode before invoking the command. Plan approval remains with the user.

The conformance runner loads skills and the reviewer directly. It does not exercise interactive plugin installation; perform that as a separate manual acceptance step before announcing a plugin release.

## Run without installing the plugin

Point Kimi at the skills and reviewer directly:

```bash
kimi \
  --skills-dir /absolute/path/to/ship-club/adapters/kimi/skills \
  --agent-file /absolute/path/to/ship-club/adapters/kimi/agents/reviewer.md
```

That command selects the reviewer as the main agent and is intended for a standalone review. For normal delivery with independent review, register the reviewer in the target repository and start Kimi with the skills directory:

```bash
mkdir -p .kimi-code/agents
cp /absolute/path/to/ship-club/adapters/kimi/agents/reviewer.md .kimi-code/agents/reviewer.md
kimi --skills-dir /absolute/path/to/ship-club/adapters/kimi/skills
```

Then invoke:

```text
/skill:ship-feature /absolute/path/to/specification.json
```

Without an available independent reviewer, the workflow records review as `not_run` and cannot produce a `verified` delivery.

Non-interactive `kimi -p` automatically permits regular file and shell operations. Use it only in trusted, isolated fixtures or repositories with appropriate permission rules.

## Existing skills

Ship Club discovers and invokes relevant native skills on demand. It does not copy, rewrite, or eagerly load them. Optional `skill_preferences.prefer` and `skill_preferences.avoid` entries in a specification can guide selection, but verification remains independent of any skill's own claims.
