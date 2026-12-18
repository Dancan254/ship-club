# Claude Code adapter

The v0.6 development adapter packages six native skills, five user commands, and an independent reviewer subagent. It uses Claude Code's existing skill and agent catalogs rather than maintaining parallel registries.

**Support status:** supported for the documented contract after four final shared conformance runs and persistent installation acceptance. Production readiness and complete high-risk Strict rollout remain unproven.

## Components

- `specify`: lane selection, clarification, and reviewed specifications for Standard or Strict.
- `ship-feature`: proportional baseline, planning, native skill routing, implementation, verification, evidence, and review.
- `incremental-commit`: explicit-authorization atomic commits after relevant verification.
- `endgame`: final checks and evidence verdict for Standard and Strict.
- `garden`: runtime before/after proof, human-approved learning, and the static Garden Wall.
- `assemble`: explicit all-agent advisory rounds through native heterogeneous delegation and recorded handoffs.
- `ship-club:reviewer`: independent review restricted to `Read`, `Grep`, and `Glob`.
- `/ship-club:spec`, `/ship-club:ship`, `/ship-club:endgame`, `/ship-club:garden`, and `/ship-club:assemble`: user-invoked commands.

The manifest and component layout follow the [official Claude Code plugin documentation](https://code.claude.com/docs/en/plugins/overview). The plugin and marketplace manifests live in the repository-root `.claude-plugin/` directory, so an installed package includes the portable `core/` contracts. Skills use `${CLAUDE_PLUGIN_ROOT}` to load those contracts without duplicating them.

## Install the plugin

Prerequisites: Git, Python 3, and Claude Code installed and authenticated. The conformance evidence for this adapter uses Claude Code 2.1.346. `jsonschema` is required for Garden/assembly schema validation and Ship Club's own validation and tests; the Garden CLI itself uses only the Python standard library.

From Claude Code, install from the Ship Club marketplace:

```text
/plugin install ship-club --marketplace Dancan254/ship-club
```

The remote GitHub marketplace path is documented for the merged repository but was not exercised in the v0.5 local acceptance run. The local-path installation below was tested end to end.

For a local development checkout:

```bash
claude plugin install ship-club \
  --marketplace /absolute/path/to/ship-club \
  --scope user
```

Restart Claude Code or reload plugins when prompted. Confirm that `/ship-club:ship` appears in the command catalog. The plugin has no hooks, MCP servers, background monitors, or executable installation scripts.

To validate the source before installation:

```bash
claude plugin validate --strict /absolute/path/to/ship-club/.claude-plugin/plugin.json
claude plugin validate --strict /absolute/path/to/ship-club/.claude-plugin/marketplace.json
```

For one session without changing installed-plugin settings:

```bash
claude --plugin-dir /absolute/path/to/ship-club
```

## Specify or deliver

Create a Standard or Strict specification without implementing it:

```text
/ship-club:spec Add a paginated GET /tasks endpoint. Use Standard.
```

Review or edit the generated specification, then deliver its path:

```text
/ship-club:ship /absolute/path/to/specification.json
```

For a bounded, reversible fix, use natural language and Quick:

```text
/ship-club:ship Use Quick. Fix the incorrect is_prime result without changing its public import path.
```

Quick reports **Tested** after focused checks and final-diff inspection. It does not create a specification, structured evidence file, independent review, or formal Endgame unless the user or repository requires them. Standard and Strict require those formal gates before claiming **Verified**. Any lane escalates when evidence reveals greater uncertainty or blast radius.

For complex work, start Claude with `claude --permission-mode plan` or enter Plan mode before invoking the command. Strict always requires human plan approval before implementation. Plan approval remains with the user.

For a final Standard or Strict verification pass:

```text
/ship-club:endgame /absolute/path/to/specification.json
```

Use `/ship-club:garden init`, `prove`, `learn`, or `wall` for the local learning loop. Garden activates prevention only after specific human approval and a passing check. Use `/ship-club:assemble <task>` to request an advisory round from every native agent exposed by the current Claude session. The coordinator records real handoffs and does not treat consensus as verification. A controlled no-names Claude 2.1.352 run completed all seven exposed agent types with valid handoffs, and the installed `/ship-club:garden wall` command passed. See [the acceptance results](../../docs/acceptance-results-v0.6.md).

## Existing skills

Ship Club discovers and invokes relevant native skills on demand. It does not copy, rewrite, or eagerly load them. Optional `skill_preferences.prefer` and `skill_preferences.avoid` entries in a specification can guide selection, but verification remains independent of any skill's own claims.

Claude's available skills can differ from Kimi's. An adapter run must use the skills actually registered in that Claude session and record which were used; it must not invent an equivalent skill when none exists.

## Independent review

Standard and Strict use the native Agent tool with `subagent_type` set to `ship-club:reviewer`. The calling agent supplies the complete final patch, including untracked files, either inline or as a readable temporary diff. The reviewer has no shell or mutation tools. If no real reviewer run occurs, evidence must use `not_run` and the delivery cannot become Verified.

## Upgrade or remove

Update the marketplace and plugin through `/plugin`, or reinstall from the selected marketplace source. Review changed source before upgrading. For a local checkout, updating the original files does not by itself prove that the installed copy changed.

Remove the plugin with:

```bash
claude plugin uninstall ship-club@ship-club
```

Remove the marketplace separately if no other plugin from it is needed:

```bash
claude plugin marketplace remove ship-club
```

Uninstalling Ship Club must not remove unrelated plugins, skills, agents, or settings.

## Run the real conformance scenarios

From a Ship Club checkout with Claude authenticated:

```bash
scripts/claude-conformance.sh
```

Or select one scenario:

```bash
scripts/claude-conformance.sh walking-skeleton
scripts/claude-conformance.sh bug-fix
scripts/claude-conformance.sh brownfield-feature
scripts/claude-conformance.sh greenfield-slice
```

Each run stages the complete installable plugin beneath `.work/`, copies an intentionally incomplete fixture beside that package, creates a setup-only baseline commit, observes the failing baseline, and invokes `/ship-club:ship` through the native plugin. Keeping the fixture outside the loaded plugin package also prevents delivery writes from modifying the plugin under test. The runner then independently:

1. Requires a successful Claude result and a reported `ship-club:reviewer` subagent run.
2. Requires delivery `HEAD` to remain unchanged.
3. Compares the specification and complete acceptance-test directory with the source fixture.
4. Verifies the brownfield `notes.txt` edit byte-for-byte.
5. Reruns unit tests and the public-API or real standalone HTTP behavior.
6. Requires Verified evidence and a clean review, validates both contracts, and writes a common run record.
7. Records Claude's reported input, output, cache-read, and cache-creation token totals without treating them as billing amounts.
8. Requires inline review patches and probes with no `.ship-club/` scratch directory in conformance, preserves the complete acceptance-test directory including no added files, fails if `.ship-club/` remains, and records any other delivery paths in `scope_changes`.

## Security and limitations

- Review the plugin and marketplace before installation. Like any coding plugin, its instructions influence tools that run with your permissions.
- The conformance runner uses `acceptEdits`, pre-approves unrestricted `Bash` and the listed read/write/review tools within Claude's directory limits, and sets `--permission-prompts none`; it does not use `bypassPermissions`. This is not a sandbox or command allowlist. Run it only in the supplied isolated fixtures, never against an untrusted repository or real application.
- Non-interactive Claude skips the workspace-trust dialog. The runner trusts only the known fixture and explicitly exposes Ship Club's core contracts and validator as additional directories.
- The installable package currently contains the full repository, including the Java example, historical evidence, Kimi adapter, and scripts, because the repository root is the plugin package root. This preserves shared resources but has a larger install footprint; no slim distribution archive is provided yet.
- Raw Claude output remains beneath ignored `.work/` directories. Published evidence is sanitized and does not include session transcripts or credentials.
- Evidence updates use file tools and validators run as standalone commands. Scratch files stay inside the fixture so a delivery does not need to modify `/tmp` or other external paths.
- Passing controlled fixtures does not prove production readiness, universal reliability, or safe autonomous deployment.
- Claude-reported token usage includes cached input and subagent activity. It is neither a unique-token count nor a billing statement.
