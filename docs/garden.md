# Garden: proof, prevention, and agent assembly

Garden extends Ship Club with a local learning loop:

```text
Reproduce → Change → Prove → Prevent → Remember
```

It does not replace the proportional lifecycle. Quick remains lightweight; use Garden when runtime before/after evidence, a durable correction, an agent advisory round, or a local evidence report is useful.

## Install and prerequisites

The `garden` executable is included in the Ship Club checkout and requires Python 3 with no additional CLI runtime package. Garden and assembly schema validation additionally requires `jsonschema`, as do Ship Club's repository tests. Kimi and Claude plugin commands load the same executable and validator from their installed package; if `jsonschema` is unavailable, validation must be reported `not_run`.

## 1. Map verification

From the target repository:

```bash
/path/to/ship-club/garden init .
```

This creates `.ship-club/garden/verification-map.json`. It detects common npm, Maven, Gradle, Go, Cargo, and Python commands but **does not execute them**. Review commands before use. Add a critical user journey:

```bash
/path/to/ship-club/garden journey . \
  --id retry-operation \
  --description "Concurrent retries create one operation"
```

No detection covers every framework or user journey. Edit the reviewed map when the project needs explicit start, runtime, browser, consumer, or job commands.

## 2. Prove before and after

Record a baseline before editing:

```bash
/path/to/ship-club/garden prove . \
  --id concurrent-retry \
  --phase baseline \
  --proof-summary "Concurrent retries must not duplicate an operation" \
  --journey retry-operation \
  --command "python3 demo.py verify" \
  --summary "Two stored operations were observed"
```

The baseline must fail. Garden refuses a command that already passes, because it does not reproduce anything. To prove a wrong count, assert the right one.

After the smallest fix and its normal Ship Club checks, record final behavior. Garden reruns the baseline command, so a different command cannot stand in for it:

```bash
/path/to/ship-club/garden prove . \
  --id concurrent-retry \
  --phase final \
  --proof-summary "Concurrent retries must not duplicate an operation" \
  --summary "The same check now observes one stored operation"
```

The final command's zero exit and the existing baseline produce `proved`. A nonzero exit produces `blocked` and a nonzero Garden exit while preserving the record. Baselines cannot be silently overwritten. Commands run with stdin closed and a configurable timeout; a timeout is reported without inventing an exit code.

## 3. Propose and activate learning

Create a proposal after the prevention artifact exists:

```bash
/path/to/ship-club/garden learn . \
  --id idempotent-retry \
  --lesson "Check-then-create without atomicity duplicates retried operations" \
  --correction "Serialize duplicate keys and return the stored response" \
  --proof concurrent-retry \
  --kind test \
  --artifact tests/test_idempotency.py \
  --prevention-summary "Real concurrent HTTP requests exercise the original defect"
```

Prefer architecture, types, schemas, lint, static analysis, CI, or runtime assertions when they prevent the broken assumption more directly than a test. Documentation-only learning requires a written reason for activation.

Activation is a separate, explicit human decision:

```bash
/path/to/ship-club/garden learn . \
  --id idempotent-retry \
  --lesson "Check-then-create without atomicity duplicates retried operations" \
  --correction "Serialize duplicate keys and return the stored response" \
  --proof concurrent-retry \
  --kind test \
  --artifact tests/test_idempotency.py \
  --prevention-summary "Real concurrent HTTP requests exercise the original defect" \
  --check "python3 -m unittest discover -s tests -v" \
  --approve --force
```

Activation requires all of the following:

- a person confirming the specific learning by typing its ID at an interactive terminal; agents and scripts are refused, and the name comes from Git configuration;
- a `proved` linked runtime record;
- an artifact inside the target project;
- a passing executable prevention check.

A failed check leaves the learning `proposed` without approval. `--occurrences N` records repeated corrections so the wall can expose rework; it is self-reported context, not automatically measured telemetry.

## 4. Open the Garden Wall

```bash
/path/to/ship-club/garden wall .
python3 /path/to/ship-club/scripts/validate.py --garden .ship-club/garden
```

Open `.ship-club/garden/wall.html` locally. The static report shows:

- agent assembly handoffs and completion states;
- baselined or blocked claims awaiting proof;
- before/after commands, exit codes, and observations;
- final verification failures;
- proposed and active guardrails;
- human approval identities and timestamps;
- recorded repeated corrections.

It starts no server and loads no external JavaScript, font, or analytics. All displayed text is HTML-escaped. The wall is a view over local records, not independent authentication of their claims.

## Agents, assemble

In Kimi Code:

```text
/ship-club-kimi:assemble Assess the safest idempotency design for this service
```

In Claude Code:

```text
/ship-club:assemble Assess the safest idempotency design for this service
```

The phrase “Agents, assemble” also maps to the native assemble Skill. With no names supplied, the coordinator addresses every delegatable built-in and custom agent exposed by that host session. With names, it uses exactly those available agents and records unavailable ones as `not_run`.

The initial round is advisory and coordinator-mediated:

```text
User → Coordinator → available agents
                    ↘ Ship Club reviewer
     ← synthesized findings and disagreements ← actual handoffs
```

Agents return to the coordinator; they do not enter an unbounded peer chat. The coordinator can resume a specific agent for clarification. Every outcome is recorded under `.ship-club/garden/assemblies/`. Agreements and disagreements remain claims until executable checks resolve them.

The advisory prompt forbids edits and state-changing commands, but custom agent profiles retain their host-configured permissions. Ship Club does not pretend to make an unknown mutating profile read-only. After the round, implementation uses the normal lane and minimum relevant agents with one coherent writer—not a free-for-all worktree merge. Controlled all-agent runs passed on Kimi Code 2.10.1 and Claude Code 2.1.352 with schema-valid records and unchanged source hashes; see the [acceptance results](acceptance-results-v0.6.md).

## Kimi Claw

The portable Skill is `adapters/claw/ship-club-garden/SKILL.md`. Install it through the supported Kimi-hosted Claw Skills manager using **Customize → Create with Kimi**, then invoke `/ship-club-garden` or name it in a concrete proof request. See the [Claw setup guide](../adapters/claw/README.md).

A hosted Claw acceptance run installed the Skill in its OpenClaw catalog, loaded it through `/ship-club-garden`, and completed a named verification-map request without inventing CLI records or a Wall. Agent-to-Claw sync did not make the Skill appear after refresh, so the verified installation route is host-local rather than sync.

Official documentation supports custom Skills on Kimi-hosted Claw surfaces, but says Skill entry points are unavailable in third-party OpenClaw, local Claw, and desktop Claw. Ship Club does not claim support for those variants or for Kimi Code plugin commands and arbitrary native subagent catalogs in Claw.

References: [Use Skills in Agent Mode](https://www.kimi.com/en/help/plugins-and-skills/use-skills-in-agent) and [Use Skills in Kimi Claw](https://www.kimi.com/en/help/plugins-and-skills/use-skills-in-claw).

## Complete concurrency example

[`examples/idempotency-api`](../examples/idempotency-api/README.md) contains a dependency-free HTTP server, a deterministic broken mode, fixed idempotent behavior, permanent concurrency tests, and copyable Garden commands. Its final proof is intentionally narrow: one in-process concurrency case, not distributed idempotency, durable storage, authentication, or production readiness.

## State and publication

`.ship-club/` is ignored by Ship Club and its example fixtures. Keep runtime state local. Export only sanitized records when a user explicitly requests durable evidence; never publish raw prompts, session traces, credentials, or sensitive command output.
