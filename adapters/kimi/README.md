# Kimi Code adapter

The Kimi adapter packages three native skills, two commands, and an independent reviewer. It uses Kimi's existing skill catalog rather than maintaining a parallel skill registry.

## Components

- `ship-feature`: specification, baseline, planning, native skill routing, implementation, evidence, and review.
- `incremental-commit`: explicit-authorization, verified atomic commits.
- `endgame`: final checks and evidence verdict.
- `reviewer`: read-only independent review.
- `/ship-club-kimi:ship` and `/ship-club-kimi:endgame`: plugin commands.

## Install the plugin

The manifest and lifecycle below follow the [official Kimi Code plugin documentation](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/plugins.html). The v0.3 acceptance target is Kimi Code 2.8.1.

From a local Ship Club checkout, enter these commands in Kimi Code:

```text
/plugins install /absolute/path/to/ship-club
/reload
```

At the third-party trust prompt, choose **Trust and install** only after reviewing the source. To install a published release instead, use:

```text
/plugins install https://github.com/Dancan254/ship-club/releases/tag/v0.3.0
/reload
```

Use `/plugins list` to confirm installation and `/plugins info ship-club-kimi` to inspect its manifest and diagnostics. A healthy installation discovers:

- Commands: `/ship-club-kimi:ship` and `/ship-club-kimi:endgame`.
- Skills: `ship-club-kimi:ship-feature`, `ship-club-kimi:incremental-commit`, and `ship-club-kimi:endgame`.
- Agent: `reviewer`, discovered automatically from the plugin without project-level registration.

Run a delivery from the target application repository:

```text
/ship-club-kimi:ship /absolute/path/to/specification.json
```

For complex work, start Kimi with `kimi --plan` or enter Plan mode before invoking the command. Plan approval remains with the user.

Kimi installs plugins per user, not per project. Local installations are copied to `$KIMI_CODE_HOME/plugins/managed/ship-club-kimi/`; changing the original checkout does not change the installed copy.

## Upgrade or remove

To upgrade a local development installation, repeat `/plugins install /absolute/path/to/ship-club` after reviewing the changed source, then run `/reload`. For a published version, install its release URL. Use `/plugins info ship-club-kimi` to confirm the reported version and diagnostics.

To deactivate Ship Club:

```text
/plugins remove ship-club-kimi
/reload
```

Kimi removes the installation record but retains the managed copy and original source files. Ship Club does not modify unrelated global settings, skills, agents, or brand kits during installation, upgrade, or removal. A user, extra, or project agent named `reviewer` shadows the plugin reviewer because those sources have higher precedence; check the active agent list if review discovery is ambiguous.

The conformance runner loads skills and the reviewer directly. It does not replace the interactive installation, upgrade, removal, and installed-command acceptance checks.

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
