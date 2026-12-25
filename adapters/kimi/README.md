# Kimi Code adapter

The adapter packages six native skills, five commands, and an independent reviewer. It uses Kimi's existing skill and agent catalogs rather than maintaining parallel registries.

## Components

- `specify`: lane selection, clarification, and reviewed specifications for Standard or Strict.
- `ship-feature`: proportional baseline, planning, native skill routing, implementation, verification, evidence, and review.
- `incremental-commit`: explicit-authorization atomic commits after relevant verification.
- `endgame`: final checks and evidence verdict for Standard and Strict.
- `garden`: runtime before/after proof, human-approved learning, and the static Garden Wall.
- `assemble`: explicit all-agent advisory rounds through native heterogeneous delegation and recorded handoffs.
- `reviewer`: read-only independent review.
- `/ship-club-kimi:spec`, `/ship-club-kimi:ship`, `/ship-club-kimi:endgame`, `/ship-club-kimi:garden`, and `/ship-club-kimi:assemble`: plugin commands.

## Install the plugin

The manifest and lifecycle follow the [official Kimi Code plugin documentation](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/plugins.html). The v0.4 runs used Kimi Code 2.10.0. Standard and Strict delivery and Garden validation require Python 3 with `jsonschema`; the Garden CLI itself uses only the standard library.

From a local Ship Club checkout, enter these commands in Kimi Code:

```text
/plugins install /absolute/path/to/ship-club
/reload
```

At the third-party trust prompt, review the source and move down until **Trust and install** is highlighted, then press Enter. The observed Kimi Code 2.10.0 release-URL dialog has two options, so one down press selects Trust; dialogs with a separate **Cancel** option can require two. If the first Enter only selects the slash-command autocomplete entry, press Enter again to execute it. To install the published v0.6.0 release, use:

```text
/plugins install https://github.com/Dancan254/ship-club/releases/tag/v0.6.0
/reload
```

Use `/plugins list` to confirm installation and `/plugins info ship-club-kimi` to inspect its manifest and diagnostics. A healthy v0.4 installation discovers:

- Commands: `/ship-club-kimi:spec`, `/ship-club-kimi:ship`, and `/ship-club-kimi:endgame`.
- Skills: `ship-club-kimi:specify`, `ship-club-kimi:ship-feature`, `ship-club-kimi:incremental-commit`, and `ship-club-kimi:endgame`.
- Agent: `reviewer`, discovered automatically from the plugin without project-level registration.

## Specify or deliver

Create a Standard or Strict specification without implementing it:

```text
/ship-club-kimi:spec Add a paginated GET /tasks endpoint. Use Standard.
```

Review or edit the generated specification, then deliver its path:

```text
/ship-club-kimi:ship /absolute/path/to/specification.json
```

For a bounded, reversible fix, use natural language and Quick:

```text
/ship-club-kimi:ship Use Quick. Fix the incorrect is_prime result without changing its public import path.
```

Quick reports **Tested** after focused checks and final-diff inspection. It does not create a specification, structured evidence file, independent review, or formal Endgame unless the user or repository requires them. Standard and Strict require those formal gates before claiming **Verified**. Any lane escalates when evidence reveals greater uncertainty or blast radius.

For complex work, start Kimi with `kimi --plan` or enter Plan mode before invoking the command. Strict always requires human plan approval before implementation. Plan approval remains with the user.

Use `/ship-club-kimi:garden init`, `prove`, `learn`, or `wall` for the local learning loop. Garden activates prevention only after specific human approval and a passing check. Use `/ship-club-kimi:assemble <task>` or say “Agents, assemble” to request an advisory round from every native agent exposed by the current Kimi session. The coordinator records real handoffs and does not treat consensus as verification. A controlled no-names Kimi 2.10.1 run completed all four exposed agent types with valid handoffs; interactive plugin installation remains a separate acceptance step. See [the acceptance results](../../docs/acceptance-results-v0.6.md).

Kimi installs plugins per user, not per project. Local installations are copied to `$KIMI_CODE_HOME/plugins/managed/ship-club-kimi/`; changing the original checkout does not change the installed copy.

## Upgrade or remove

To upgrade a local development installation, repeat `/plugins install /absolute/path/to/ship-club` after reviewing the changed source, then run `/reload`. For a published version, install its release URL. Use `/plugins info ship-club-kimi` to confirm the reported version and diagnostics.

To deactivate Ship Club:

```text
/plugins remove ship-club-kimi
/reload
```

Kimi removes the installation record but retains the managed copy and original source files. Ship Club does not modify unrelated global settings, skills, agents, or brand kits during installation, upgrade, or removal. A user, extra, or project agent named `reviewer` shadows the plugin reviewer because those sources have higher precedence.

## Skill resource paths

Kimi's documented skill placeholder is `${KIMI_SKILL_DIR}`. Ship Club uses it to reference the portable core files and `scripts/validate.py` resolves every such reference during validation. This makes a package-layout change fail CI rather than silently leaving a missing runtime resource. No undocumented plugin-root placeholder is assumed.

The Standard conformance runner loads skills and the reviewer directly. It does not replace interactive lifecycle acceptance or the installed Quick and specification-intake dogfood runs recorded in `conformance/runs/v0.4/`.

## Run without installing the plugin

Point Kimi at the skills and reviewer directly:

```bash
kimi \
  --skills-dir /absolute/path/to/ship-club/adapters/kimi/skills \
  --agent-file /absolute/path/to/ship-club/adapters/kimi/agents/reviewer.md
```

That command is for a standalone review. For Standard or Strict delivery, `/ship-club-kimi:endgame` runs `ship-club endgame --reviewer kimi`, which starts this reviewer as a separate process and writes the evidence. To use the reviewer inside a session as well, register it in the target repository:

```bash
mkdir -p .kimi-code/agents
cp /absolute/path/to/ship-club/adapters/kimi/agents/reviewer.md .kimi-code/agents/reviewer.md
kimi --skills-dir /absolute/path/to/ship-club/adapters/kimi/skills
```

Then invoke a skill with a specification path or natural-language request:

```text
/skill:ship-feature /absolute/path/to/specification.json
```

If the reviewer process cannot run, Endgame records no verdict and the delivery is not `verified`. The delivering agent never writes evidence. Quick does not require the reviewer unless requested.

Non-interactive `kimi -p` automatically permits regular file and shell operations. Use it only in trusted, isolated fixtures or repositories with appropriate permission rules.

## Existing skills

Ship Club discovers and invokes relevant native skills on demand. It does not copy, rewrite, or eagerly load them. Optional `skill_preferences.prefer` and `skill_preferences.avoid` entries in a specification can guide selection, but verification remains independent of any skill's own claims.
