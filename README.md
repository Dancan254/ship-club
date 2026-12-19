# Ship Club

**First rule: no unverified releases.**

[![CI](https://github.com/Dancan254/ship-club/actions/workflows/ci.yml/badge.svg)](https://github.com/Dancan254/ship-club/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Ship Club is an open, agent-native software delivery framework. It applies proportional rigor to a natural-language request or specification: focused checks for small fixes, independent review and evidence for larger changes, and explicit human approval for high-risk releases.

> **Ship Club: No Way Slop**
>
> From specification to verified release, one increment at a time.

The **Kimi Code adapter is the first implementation**, and **Claude Code is the second native adapter**. Other agents can use the portable contracts, but Ship Club does not claim native support for them until their adapters pass the same conformance workflow.

## What Ship Club does

- Selects **Quick**, **Standard**, or **Strict** according to uncertainty, reversibility, and blast radius.
- Accepts natural language for Quick and offers `/ship-club-kimi:spec` or `/ship-club:spec` to create a reviewed specification for Standard or Strict.
- Establishes the existing test baseline before changing code and requires regression coverage for bug fixes.
- Uses the skills already installed in the host agent; no skill rewrites or duplicate registry.
- Escalates to stronger gates when evidence changes instead of forcing work to remain in its original lane.
- Creates an atomic commit only after relevant verification and explicit user authorization.
- Requires independent, read-only review, structured evidence, and **Endgame** before Standard or Strict can claim **Verified**.
- Produces run-linked CI verification artifacts with signed provenance on eligible successful GitHub Actions runs.

Ship Club coordinates delivery; it does not replace tests, CI, code review, or human approval.

## Status

**v0.6.0 is the current release.** It adds Garden runtime proof, reviewed learning, a static Garden Wall, coordinator-mediated agent assembly, and a portable Kimi Claw Garden Skill. Ship Club is an evidence-first delivery toolkit, not a production-ready software factory. The **0.6.1 development candidate** fixes complete Kimi Skill argument forwarding and has passed interactive plugin acceptance; it is not yet released.

| Proven | Not yet proven |
| --- | --- |
| 66 contract, adapter, Garden, and CI-verification tests plus structural validation | Production use and production deployment |
| Real before/after Garden CLI proof plus schema-valid all-agent assemblies on Kimi Code 2.10.1 and Claude Code 2.1.352 | Automatic Agent-to-Claw sync |
| Interactive Kimi 0.6.1 plugin installation, Garden Wall, local upgrade, removal, restoration, and quoted multiword command forwarding | Unquoted multiword Kimi TUI slash-command forwarding |
| Real Kimi Quick, specification-intake, Standard, and shared bug-fix/brownfield/greenfield runs | A complete high-risk Strict implementation and production rollout |
| Quick installed-command delivery in 101 seconds without formal artifacts | Adapters beyond Kimi Code and Claude Code |
| Real Claude walking-skeleton, bug-fix, brownfield, and greenfield runs plus installed-command intake | External adoption and broader workloads |

The successful fixture runs implemented `is_prime`, independently reran its tests and import-path smoke check, and confirmed that the acceptance tests were unchanged. The v0.2 dogfood runs added a real application bug fix, a bounded brownfield endpoint, and a greenfield HTTP slice. The v0.3 runs added the [Java/Spring Boot reference](examples/task-api-java/README.md) with PostgreSQL, real HTTP integration tests, packaging, Docker, and CI, plus an installed-command Standard fixture delivery. The v0.4 Quick run used a natural-language request and produced no specification or evidence file. Repeatable v0.4 bug-fix, brownfield, and greenfield runs then passed with clean reviews, unchanged acceptance contracts, real public-API/HTTP checks, and no delivery commits. Four final v0.5 Claude runs also reached Verified with native reviewer-subagent proof, real behavioral reruns, and persistent installation/command acceptance. See the [conformance details](conformance/README.md), [v0.2 evidence pack](conformance/runs/v0.2/README.md), [v0.3 evidence](conformance/runs/v0.3/README.md), [v0.4 proportional-delivery evidence](conformance/runs/v0.4/README.md), [v0.5 Claude evidence](conformance/runs/v0.5/README.md), and [interactive plugin acceptance](conformance/runs/v0.3/plugin-acceptance.md).

It is not yet a hosted platform, dashboard, autonomous deployment system, or multi-agent-framework product. Agent-generated evidence records claims and observations; reproducible checks, CI, and human judgment remain authoritative.

## Evidence you can inspect

A shortened excerpt from the [installed Standard `is-prime` evidence](conformance/runs/v0.3/plugin-is-prime/evidence.json):

```json
{
  "spec_id": "is-prime",
  "status": "verified",
  "checks": [
    {
      "command": "python3 -m unittest discover -s tests -v",
      "status": "passed",
      "exit_code": 0
    }
  ],
  "review": {
    "status": "clean",
    "findings": []
  }
}
```

Quick deliberately returns a concise Tested report instead of creating this file. For remote verification, CI writes a separate artifact tied to the exact commit and run, then signs it on eligible successful runs. See [CI verification and attestation](docs/verification.md).

### Measured cost

| Scenario | Elapsed | Processed tokens |
| --- | ---: | ---: |
| v0.3 Java/Spring Boot reference | 42m 59s | 10,684,273, including 10,336,670 cache reads |
| v0.3 installed Standard `is-prime` fixture | 5m 12s | Unavailable from the interactive session |
| v0.4 direct Standard `is-prime` compatibility run | 5m 20s | Unavailable from the conformance output |
| v0.4 shared Standard `slugify` bug fix | 9m 35s | Unavailable from the conformance output |
| v0.4 shared Standard brownfield task API | 11m 34s | Unavailable from the conformance output |
| v0.4 shared Standard greenfield task API | 9m 57s | Unavailable from the conformance output |
| v0.4 installed Quick `is-prime` fixture | 1m 41s | Unavailable from the print-mode output |
| v0.5 Claude walking skeleton | 1m 40s | 917,832, including 849,015 cache reads |
| v0.5 Claude shared `slugify` bug fix | 1m 21s | 659,584, including 600,666 cache reads |
| v0.5 Claude shared brownfield task API | 4m 12s | 2,078,323, including 1,977,742 cache reads |
| v0.5 Claude shared greenfield task API | 2m 28s | 1,048,558, including 974,532 cache reads |

Processed tokens are not billing amounts or unique-token counts. The Java and Claude figures include the main agent, reviewer subagents, and cache reads. Do not use the 24-minute mean of the two v0.3 runs as the cost of a small fix: it combines a complete Java service with the fixture. See the [v0.3 measurements](conformance/runs/v0.3/README.md) and [v0.5 Claude measurements](conformance/runs/v0.5/README.md).

## Why

Coding agents can produce plausible code quickly. Delivery still fails when requirements are vague, changes are too large, existing utilities are duplicated, tests are weakened, or “done” is accepted without evidence.

Ship Club supplies proportional delivery discipline:

![Ship Club workflow: a request selects Quick, Standard, or Strict according to uncertainty, reversibility, and blast radius. Every lane ends with real checks, an honest result, and a human delivery decision.](docs/diagrams/proportional-flow.png)

- **Quick** reports **Tested** after focused checks and diff inspection; it does not create formal artifacts or claim Verified.
- **Standard** adds a specification, broader checks, independent review, structured evidence, and Endgame.
- **Strict** adds human plan approval, risk analysis, rollout and rollback, and explicit release approval.

Read the [proportional delivery contract](docs/proportional-delivery.md) or inspect the [detailed build loop](docs/diagrams/build-loop.png).

## Repository layout

```text
core/                    Portable lifecycle, quality gates, and JSON Schemas
adapters/kimi/           Native Kimi skills, commands, and reviewer
adapters/claude/         Native Claude plugin, skills, commands, and reviewer
adapters/claw/           Portable Garden Skill and Kimi Claw setup guide
.claude-plugin/          Claude plugin and marketplace manifests
garden                   Local proof, learning, and static Garden Wall CLI
conformance/cases/       Intentionally incomplete adapter fixtures
scripts/                 Validation and real Kimi/Claude conformance runners
tests/                   Ship Club's own contract tests
examples/task-api/       Dependency-free Python greenfield HTTP example
examples/task-api-java/  Spring Boot, PostgreSQL, and Testcontainers reference
examples/idempotency-api/ Real concurrent HTTP retry reproduction and Garden demo
kimi.plugin.json         Kimi plugin manifest
```

## Quick start with Kimi Code

Prerequisites: Git, Python 3, and [Kimi Code](https://www.kimi.com/code) installed and authenticated. `jsonschema` is required for Garden/assembly schema validation and Ship Club's own validation and tests; the Garden CLI itself uses only the Python standard library. The Java reference additionally requires JDK 25 and Docker.

For a guided clean-checkout test of the development workflow, including Quick, specification intake, Standard delivery, the Java application, upgrade, and removal, use the [v0.4 acceptance guide](docs/acceptance.md).

### 1. Clone the repository

```bash
git clone --branch v0.6.0 https://github.com/Dancan254/ship-club.git
cd ship-club
```

### 2. Install the plugin

From Kimi Code:

```text
/plugins install https://github.com/Dancan254/ship-club/releases/tag/v0.6.0
/reload
```

For a development checkout, use `/plugins install /absolute/path/to/ship-club` instead. The automated conformance runner exercises the same skills and reviewer directly. Interactive installation, discovery, upgrade, removal, and installed-command delivery are covered separately by the [acceptance guide](docs/acceptance.md) and [verified v0.3 lifecycle record](conformance/runs/v0.3/plugin-acceptance.md).

Interactive acceptance also passed for the 0.6.1 development candidate, including Garden Wall generation and plugin removal/restoration; see the [v0.6 acceptance results](docs/acceptance-results-v0.6.md). When a Kimi TUI slash command has multiple arguments, quote the complete argument string:

```text
/ship-club-kimi:garden "wall /absolute/path/to/project"
```

The quoted form passed. In the tested host, the unquoted multiword command form dropped the path; native 0.6.1 Skill invocation without quotes did preserve the complete string.

### 3. Choose the delivery input

For a bounded, reversible fix, use a natural-language request directly. For new behavior or high-risk work, ask Ship Club to clarify the request and create a specification without implementing it:

```text
/ship-club-kimi:spec Add a paginated GET /tasks endpoint. Use Standard.
```

Review or edit the generated specification before delivery. A specification defines the problem, outcome, non-goals, constraints, acceptance criteria with concrete verification methods, and risk. Strict also requires rollout and rollback.

To validate a specification before evidence exists:

```bash
python3 scripts/validate.py --spec /absolute/path/to/specification.json
```

### 4. Deliver the request

Run Kimi from the target application repository. For complex work, start in Plan mode:

```bash
kimi --plan
```

Then invoke `/ship` with either the specification path or a natural-language request:

```text
/ship-club-kimi:ship /absolute/path/to/specification.json
```

```text
/ship-club-kimi:ship Use Quick. Fix the incorrect is_prime result without changing its public import path.
```

The adapter selects the least rigorous sufficient lane and escalates if the evidence changes.

The workflow uses the current repository's instructions and existing native skills. It does not push, open PRs, deploy, or create Git commits unless those actions are explicitly authorized.

For a Standard or Strict final verification pass, run:

```text
/ship-club-kimi:endgame /absolute/path/to/specification.json
```

## Quick start with Claude Code

The Claude adapter is included in v0.6.0. Prerequisites are Git, Python 3, and [Claude Code](https://code.claude.com/docs/en/cli-reference) installed and authenticated.

Install from the Ship Club marketplace inside Claude Code:

```text
/plugin install ship-club --marketplace Dancan254/ship-club
```

The local-path installation was verified in v0.5; the remote GitHub marketplace path remains unverified until exercised after merge.

For a local checkout, use `claude plugin install ship-club --marketplace /absolute/path/to/ship-club`. To load the adapter for one session without changing installed-plugin settings:

```bash
claude --plugin-dir /absolute/path/to/ship-club
```

Then specify or deliver:

```text
/ship-club:spec Add a paginated GET /tasks endpoint. Use Standard.
/ship-club:ship /absolute/path/to/specification.json
/ship-club:endgame /absolute/path/to/specification.json
```

For a bounded fix, `/ship-club:ship Use Quick. Fix ...` returns **Tested** without formal artifacts. Standard and Strict use the native `ship-club:reviewer` read-only subagent. See the [Claude adapter guide](adapters/claude/README.md) for validation, upgrade, removal, security, and limitations.

## Garden: prove, prevent, remember

Garden turns a correction into **verified behavior plus a durable guardrail**, without requiring formal artifacts for every Quick task:

```text
Reproduce → Change → Prove → Prevent → Remember
```

Run the complete local concurrency example:

```bash
cd examples/idempotency-api
python3 demo.py broken  # two operations from concurrent retries
python3 demo.py fixed   # one operation; HTTP statuses 200 and 201
python3 -m unittest discover -s tests -v
```

From any target repository, initialize a verification map and record real before/after commands:

```bash
/path/to/ship-club/garden init .
/path/to/ship-club/garden journey . \
  --id retry-operation --description "Concurrent retries create one operation"
/path/to/ship-club/garden prove . --id concurrent-retry --phase baseline \
  --proof-summary "Retries must not duplicate work" --journey retry-operation \
  --command "python3 demo.py broken" --summary "Two operations observed"
# Make and test the smallest fix, then use --phase final with the final real command.
```

`garden learn` proposes a durable constraint. Activation requires specific human approval, a proved runtime record, a project-local artifact, and a passing prevention check. `garden wall` generates a local static HTML view of proof, failures, agent handoffs, approvals, and guardrails. See the [Garden guide](docs/garden.md) for complete commands and validation, or follow the [v0.6 acceptance checklist](docs/acceptance-v0.6.md).

Native agent assembly is explicit:

```text
/ship-club-kimi:assemble Assess this concurrency fix
/ship-club:assemble Assess this concurrency fix
```

The coordinator addresses every delegatable agent exposed by that host when no names are supplied, records actual handoffs, and synthesizes disagreements without treating consensus as proof. Implementation returns to the normal lane with one coherent writer. Controlled all-agent runs passed on both native hosts with schema-valid records; see the [v0.6 acceptance results](docs/acceptance-results-v0.6.md).

For Kimi Claw, install the [portable Garden Skill](adapters/claw/README.md) through the hosted Claw Skills manager. A host-local installation and real invocation passed; Agent-to-Claw sync did not appear in the acceptance environment. Claw support is Skill-based; native Ship Club plugin commands and `assemble` are not claimed there.

## Bring your own skills

Ship Club uses Kimi's native skill catalog and selects the minimum relevant skills for the current slice. Existing skills need no Ship Club wrapper or return API.

For example, a Spring Boot delivery can route to installed skills such as:

- `development-skills:spring-scaffold` for a genuinely new service.
- `development-skills:api-design` for REST and OpenAPI conventions.
- `development-skills:spring-data-jpa` for persistence.
- `development-skills:spring-security` for JWT resource-server security.
- `development-skills:spring-testing` for test work.
- `development-skills:devops-scaffold` for Docker and CI.
- `development-skills:security-hardening` for supply-chain and security checks.

These are examples, not dependencies. A slice that needs no specialist skill proceeds without one. A skill invocation is not a commit or completion gate; Ship Club still inspects and verifies the resulting behavior.

## How this differs

Ship Club overlaps with other agentic delivery tools; it does not claim to replace them or win a feature-count comparison.

| Project | Primary emphasis | Ship Club's distinct focus |
| --- | --- | --- |
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Specifications as the central workflow artifact, with planning and task generation across multiple agents | Proportional execution, a formal evidence contract, independent delivery review, and run-linked CI verification. Ship Club provides native Kimi Code and Claude Code adapters with shared conformance fixtures. |
| [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD) | An extensive AI-driven development lifecycle with specialist roles and workflows that scale to the work | A small delivery-control layer centered on acceptance evidence, escalation, and human release authority rather than a simulated product team. |
| [Superpowers](https://github.com/obra/superpowers) | A composable skills framework and software-development methodology for coding agents | Reusing existing specialist skills while adding portable evidence contracts, conformance records, and CI-produced verification artifacts. |

These are positioning differences, not benchmark results. Teams can combine specification, skill, and orchestration tools when their responsibilities are clear.

## Validate the project

Python 3 and `jsonschema` are required for the repository validator and tests.

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 -m unittest discover -s tests -v
python3 scripts/validate.py
(cd examples/task-api && python3 -m unittest discover -s tests -v && python3 tests/smoke.py)
```

With JDK 25 and Docker available, test and package the Java reference:

```bash
cd examples/task-api-java
./mvnw test
./mvnw package
```

See the [Java reference README](examples/task-api-java/README.md) for the PostgreSQL-backed `spring-boot:test-run` entry point and real `curl` requests.

## Run the real adapter conformance scenarios

With Kimi Code or Claude Code installed and authenticated, run all four shared scenarios:

```bash
scripts/kimi-conformance.sh
scripts/claude-conformance.sh
```

Or select one while developing an adapter:

```bash
scripts/kimi-conformance.sh bug-fix
scripts/kimi-conformance.sh brownfield-feature
scripts/kimi-conformance.sh greenfield-slice
scripts/claude-conformance.sh bug-fix
scripts/claude-conformance.sh brownfield-feature
scripts/claude-conformance.sh greenfield-slice
```

For each scenario, the runners:

1. Copy its intentionally failing fixture beneath `.work/`.
2. Initialize an isolated Git root and setup-only baseline commit, then load the adapter's independent reviewer.
3. Observe the expected failing baseline and, for brownfield, add an unrelated local edit.
4. Make a real Standard-lane delivery using the native Ship Club skills.
5. Run implementation, independent review, and Endgame.
6. Confirm that the specification and complete acceptance-test directory remained byte-for-byte unchanged and delivery `HEAD` did not move.
7. Independently rerun unit tests and the public-API or real standalone HTTP check.
8. Require a verified status and observed failing baseline, validate the specification/evidence pair, and write a schema-validated common run record.

The Claude runner loads the native plugin for one session, requires Claude's result metadata to report a real `ship-club:reviewer` subagent, and records reported token usage including cached input and subagents. The Kimi runner marks token totals unavailable when print mode does not expose them.

See the [conformance guide](conformance/README.md) for the scenario matrix and measurement semantics. Every run consumes the configured agent account's model quota. Non-interactive runs can edit files and execute shell commands; the runners therefore operate only on disposable fixture copies. Do not run them against a real application or an untrusted repository.

## Support matrix

| Component | Status |
| --- | --- |
| Portable specification contract | Walking skeleton |
| Portable evidence contract | Walking skeleton |
| CI verification contract | Passing artifacts and attestations verified on PR #12; failed-artifact upload and unsigned failure behavior verified on unmerged PR #13 |
| Kimi Code skills and reviewer | Quick, Standard, specification intake, escalation, shared conformance, and interactive lifecycle evidence; production use pending |
| Claude Code skills and reviewer | Native plugin 0.6.0; four shared Standard runs, real reviewer-subagent checks, and persistent installation/command intake from 0.5.0; Garden and assembly added in development and production use pending |
| Garden CLI and Wall | Real before/after command records, approval-gated learning, schema validation, and static local HTML verified; hosted service not included |
| Kimi Claw | Portable Garden Skill installed in the hosted OpenClaw catalog and invoked; automatic Agent-to-Claw sync not observed, local/desktop/third-party variants unsupported, and no native plugin or assemble support claimed |
| Other coding agents | Portable core only; no native support claimed beyond Kimi Code and Claude Code |
| Parallel Tower missions | Not part of the current workflow |
| Hosted UI or control plane | Not planned until the workflow proves a need |

## Security and human control

- Treat third-party skills, plugins, MCP servers, and repository agent overrides as trusted configuration and review them before use.
- Keep manual approval for high-risk tools and unfamiliar repositories.
- Hooks, if added later, are lightweight guardrails rather than a sole security barrier.
- CI and branch protection are the hard merge gates.
- Humans retain approval for ambiguous scope, publishing, production deployment, and irreversible actions.
- Never put credentials, session traces, or sensitive repository content in specifications or evidence documents.

## Roadmap

- [x] Prove the walking skeleton with a real Kimi conformance run.
- [x] Verify interactive plugin installation and upgrades.
- [x] Dogfood bug fixes, brownfield features, and greenfield vertical slices.
- [x] Measure rework, review findings, human interventions, time, and token usage where available.
- [x] Deliver a Java/Spring Boot reference with persistence, real HTTP tests, packaging, Docker, and CI configuration.
- [x] Package and verify clean installation and upgrades.
- [x] Launch with the complete reference application and real PR evidence.
- [x] Add proportional Quick, Standard, and Strict delivery with escalation.
- [x] Add specification intake and CI verification artifacts with signed provenance support.
- [x] Add shared bug-fix, brownfield, and greenfield conformance scenarios with common run records.
- [x] Add one second native agent adapter and pass the shared suite: Claude Code 0.5.0, with four final Verified runs and installation acceptance.
- [x] Add executable Garden before/after proof, human-approved prevention records, schema validation, and a static local Garden Wall.
- [x] Add explicit coordinator-mediated `assemble` workflows for all host-exposed native agents, with recorded handoffs and no consensus-as-evidence shortcut.
- [x] Add a real concurrent HTTP idempotency example and portable Kimi Claw Garden Skill.
- [x] Exercise a real all-agent native assembly on both Kimi Code and Claude Code with schema-valid handoffs and unchanged source files.
- [x] Install and invoke the portable Garden Skill in Kimi-hosted Claw through its OpenClaw Skills catalog.
- [x] Exercise interactive Kimi plugin installation, Garden Wall generation, local upgrade, removal, restoration, and quoted multiword command forwarding on the 0.6.1 candidate.
- [ ] Exercise automatic Agent-to-Claw sync during host acceptance.
- [ ] Recheck unquoted multiword Kimi TUI slash-command forwarding if host behavior changes; the quoted form is currently required.
- [x] Decide whether measurements justify parallel delivery: deferred because no measured bottleneck justifies its coordination cost.
- [ ] Reconsider optional parallel work only if future sequential measurements demonstrate a suitable bottleneck.

## Independence

Ship Club is an independent community project created by a Kimi Ambassador. It is not an official Kimi or Moonshot AI product, and no official endorsement is implied.

## License

MIT. See [LICENSE](LICENSE).
