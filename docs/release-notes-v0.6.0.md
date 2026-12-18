# Ship Club v0.6.0

Ship Club v0.6.0 adds an evidence-preserving learning loop and explicit native agent coordination without changing the proportional Quick, Standard, and Strict delivery contract.

## Highlights

- **Garden verification map:** detect common project commands without executing them and record important user journeys.
- **Runtime proof:** preserve actual baseline/final commands, exit codes, durations, summaries, and failures. Per-project locking and process-tree cleanup protect concurrent runs and timeouts.
- **Reviewed learning:** propose durable architecture, type, schema, lint, CI, runtime, test, or documented prevention. Activation requires specific human approval, a proved runtime record, a project-local artifact, and a passing prevention check.
- **Garden Wall:** generate an escaped, static local HTML report for proofs, failures, agent handoffs, approvals, guardrails, and repeated corrections. No server or external frontend dependency is added.
- **Agents, assemble:** Kimi Code and Claude Code can address every native agent exposed by the current host, record real agent IDs and handoffs, and return a coordinator-mediated synthesis. Agreement is not verification.
- **Kimi Claw:** a standard-frontmatter portable Garden Skill installs into the hosted OpenClaw catalog and supports honest no-CLI verification guidance.
- **Concurrency example:** real HTTP requests reproduce duplicate operations, prove process-local idempotent retries, exercise actual lock contention, reject different-payload reuse, and verify worker-failure cleanup.

## Verification

- 65 root contract, adapter, Garden, security, concurrency, and CI-verification tests passed.
- Repository contract validation and both native runner syntax checks passed.
- Five idempotency example tests and both broken/fixed real HTTP observations passed.
- The documented clean-copy Garden init, baseline, final proof, proposal, wall, and schema-validation workflow passed.
- Independent read-only reviews covered the CLI/contracts, native adapters, and example/documentation. All blocker and major findings were resolved and re-reviewed clean.
- A no-names Kimi Code 2.10.1 assembly completed `plan`, `coder`, `explore`, and `reviewer` handoffs with a valid assembly record.
- A no-names Claude Code 2.1.352 assembly completed all seven exposed agent types with a valid assembly record. An earlier permission-denied write attempt is retained in the acceptance record rather than counted as success.
- The installed Claude `/ship-club:garden wall` command generated and validated a real local report.
- Kimi-hosted Claw installed and invoked `ship-club-garden`; its packaging-compatible frontmatter was also validated on the host.
- GitHub Actions runs on the exact release candidate provide separate run-linked contracts and Java verification artifacts. See the PR and verification guide for those artifacts and attestations.

See [the sanitized v0.6 acceptance results](acceptance-results-v0.6.md) for host details and limitations.

## Upgrade

Kimi Code:

```text
/plugins install https://github.com/Dancan254/ship-club/releases/tag/v0.6.0
/reload
```

Claude Code:

```text
/plugin install ship-club --marketplace Dancan254/ship-club
```

For Kimi Claw, follow `adapters/claw/README.md` using the hosted Claw Skills manager.

## Limits

- Interactive Kimi plugin installation, discovery, upgrade, and removal remain separate TUI acceptance steps; the native Kimi assembly Skill itself passed.
- Automatic Agent-to-Claw Skill sync was not observed. Host-local Claw installation and invocation passed; local, desktop, and third-party OpenClaw variants are not supported by this release's claim.
- Production readiness, a complete high-risk Strict production rollout, autonomous deployment, and reliability across larger repositories remain unproven.
- The concurrency example is process-local and in-memory, not a distributed idempotency or exactly-once side-effect guarantee.
