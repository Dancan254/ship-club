# Agent adapter contract

An adapter maps the portable Ship Club lifecycle to a specific coding agent. Native features should be preferred, but missing convenience features cannot lower the quality contract.

## Required capabilities

Every supported adapter must be able to:

1. Load a Ship Club specification and repository instructions.
2. Inspect the existing implementation and establish a verification baseline.
3. Produce an implementation plan tied to acceptance criteria.
4. Discover and invoke relevant existing skills, or explicitly report that skill invocation is unavailable.
5. Implement small coherent slices without silently expanding scope.
6. Run real project checks and capture their outcomes.
7. Preserve human approval for Git mutations, publishing, deployment, and other high-impact actions.
8. Obtain a fresh independent review or mark review as unavailable rather than simulating it.
9. Leave evidence to `ship-club endgame`; the delivering agent never writes or edits it.
10. Pass the shared conformance scenarios before support is advertised.

## Optional native capabilities

Adapters may use native planning modes, persistent goals, hooks, plugins, MCP servers, background tasks, worktrees, and multi-agent coordination. These are implementation details, not portable promises.

If a capability is absent, the adapter should use a safe documented fallback. For example, a separate read-only reviewer process can replace native subagent review. No fallback may invent evidence or bypass required CI.

## Skill routing

Skills are specialist capabilities owned by their authors and users. Adapters should:

- Discover skills through the host's native catalog.
- Select the minimum relevant skills using their descriptions, trigger guidance, task needs, and optional project preferences.
- Invoke skills without copying their contents into Ship Club.
- Supply the current specification, repository constraints, and slice scope.
- Record which skills were used and why.
- Verify the resulting behavior independently of the skill's own claims.

Skill invocation does not imply a commit, stage completion, or acceptance. Existing skills need no Ship Club-specific return API.

## Support levels

- **Experimental:** The adapter exists but has not completed a real conformance run.
- **Supported:** The current adapter version passes all required conformance scenarios and documents its limitations.
- **Portable core only:** A third party can load the contracts and workflows, but no native integration or support is claimed.
