# Ship Club

**First rule: no unverified releases.**

[![CI](https://github.com/Dancan254/ship-club/actions/workflows/ci.yml/badge.svg)](https://github.com/Dancan254/ship-club/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Ship Club is an open, agent-native software delivery framework. It applies proportional rigor to a natural-language request or specification: focused checks for small fixes, independent review and evidence for larger changes, and explicit human approval for high-risk releases.

> **Ship Club: No Way Slop**
>
> From specification to verified release, one increment at a time.

The **Kimi Code adapter is the first implementation**. Other agents can use the portable contracts, but Ship Club does not claim native support for them until their adapters pass the same conformance workflow.

## What Ship Club does

- Selects **Quick**, **Standard**, or **Strict** according to uncertainty, reversibility, and blast radius.
- Accepts natural language for Quick and offers `/ship-club-kimi:spec` to create a reviewed specification for Standard or Strict.
- Establishes the existing test baseline before changing code and requires regression coverage for bug fixes.
- Uses the skills already installed in the host agent; no skill rewrites or duplicate registry.
- Escalates to stronger gates when evidence changes instead of forcing work to remain in its original lane.
- Creates an atomic commit only after relevant verification and explicit user authorization.
- Requires independent, read-only review, structured evidence, and **Endgame** before Standard or Strict can claim **Verified**.
- Produces run-linked CI verification artifacts with signed provenance on eligible successful GitHub Actions runs.

Ship Club coordinates delivery; it does not replace tests, CI, code review, or human approval.

## Status

**v0.4.0 is the current release.** Ship Club is an evidence-first delivery toolkit, not a production-ready software factory.

| Proven | Not yet proven |
| --- | --- |
| 36 contract and CI-verification tests plus structural validation | Production use and production deployment |
| Real Kimi Quick, specification-intake, Standard, and shared bug-fix/brownfield/greenfield runs | A complete high-risk Strict implementation and production rollout |
| Quick installed-command delivery in 101 seconds without formal artifacts | A second native agent adapter |
| Clean independent reviews in all four recorded v0.4 Standard runs | External adoption and broader workloads |

The successful fixture runs implemented `is_prime`, independently reran its tests and import-path smoke check, and confirmed that the acceptance tests were unchanged. The v0.2 dogfood runs added a real application bug fix, a bounded brownfield endpoint, and a greenfield HTTP slice. The v0.3 runs added the [Java/Spring Boot reference](examples/task-api-java/README.md) with PostgreSQL, real HTTP integration tests, packaging, Docker, and CI, plus an installed-command Standard fixture delivery. The v0.4 Quick run used a natural-language request and produced no specification or evidence file. Repeatable v0.4 bug-fix, brownfield, and greenfield runs then passed with clean reviews, unchanged acceptance contracts, real public-API/HTTP checks, and no delivery commits. See the [conformance details](conformance/README.md), [v0.2 evidence pack](conformance/runs/v0.2/README.md), [v0.3 evidence](conformance/runs/v0.3/README.md), [v0.4 proportional-delivery evidence](conformance/runs/v0.4/README.md), and [interactive plugin acceptance](conformance/runs/v0.3/plugin-acceptance.md).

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

Processed tokens are not billing amounts or unique-token counts. The Java figure includes the main agent, reviewer, and cache reads. Do not use the 24-minute mean of the two v0.3 runs as the cost of a small fix: it combines a complete Java service with the fixture. See the [v0.3 measurements](conformance/runs/v0.3/README.md).

## Why

Coding agents can produce plausible code quickly. Delivery still fails when requirements are vague, changes are too large, existing utilities are duplicated, tests are weakened, or “done” is accepted without evidence.

Ship Club supplies proportional delivery discipline:

![Ship Club workflow: a request selects Quick, Standard, or Strict according to uncertainty, reversibility, and blast radius. Every lane ends with real checks, an honest result, and a human delivery decision.](docs/diagrams/proportional-flow.png)

- **Quick** reports **Tested** after focused checks and diff inspection; it does not create formal artifacts or claim Verified.
- **Standard** adds a specification, broader checks, independent review, structured evidence, and Endgame.
- **Strict** adds human plan approval, risk analysis, rollout and rollback, and explicit release approval.

Read the [proportional delivery contract](docs/proportional-delivery.md), inspect the [detailed build loop](docs/diagrams/build-loop.png), or edit the included Excalidraw sources.

## Repository layout

```text
core/                    Portable lifecycle, quality gates, and JSON Schemas
adapters/kimi/           Native Kimi skills, commands, and reviewer
conformance/cases/       Intentionally incomplete adapter fixtures
scripts/                 Validation and real Kimi conformance runner
tests/                   Ship Club's own contract tests
examples/task-api/       Dependency-free Python greenfield HTTP example
examples/task-api-java/  Spring Boot, PostgreSQL, and Testcontainers reference
kimi.plugin.json         Kimi plugin manifest
```

## Quick start with Kimi Code

Prerequisites: Git, Python 3, and [Kimi Code](https://www.kimi.com/code) installed and authenticated. Python and `jsonschema` are needed only for Ship Club's own validation and tests. The Java reference additionally requires JDK 25 and Docker.

For a guided clean-checkout test of the development workflow, including Quick, specification intake, Standard delivery, the Java application, upgrade, and removal, use the [v0.4 acceptance guide](docs/acceptance.md).

### 1. Clone the repository

```bash
git clone --branch v0.4.0 https://github.com/Dancan254/ship-club.git
cd ship-club
```

### 2. Install the plugin

From Kimi Code:

```text
/plugins install https://github.com/Dancan254/ship-club/releases/tag/v0.4.0
/reload
```

For a development checkout, use `/plugins install /absolute/path/to/ship-club` instead. The automated conformance runner exercises the same skills and reviewer directly. Interactive installation, discovery, upgrade, removal, and installed-command delivery are covered separately by the [acceptance guide](docs/acceptance.md) and [verified v0.3 lifecycle record](conformance/runs/v0.3/plugin-acceptance.md).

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
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Specifications as the central workflow artifact, with planning and task generation across multiple agents | Proportional execution, a formal evidence contract, independent delivery review, and run-linked CI verification. Ship Club currently supports only Kimi Code. |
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

## Run the real Kimi conformance scenarios

With Kimi Code installed and authenticated, run all four shared scenarios:

```bash
scripts/kimi-conformance.sh
```

Or select one while developing:

```bash
scripts/kimi-conformance.sh bug-fix
scripts/kimi-conformance.sh brownfield-feature
scripts/kimi-conformance.sh greenfield-slice
```

For each scenario, the script:

1. Copies its intentionally failing fixture beneath `.work/`.
2. Initializes an isolated Git root and setup-only baseline commit, then registers the independent project reviewer.
3. Observes the expected failing baseline and, for brownfield, adds an unrelated local edit.
4. Makes a real Standard-lane Kimi call using the Ship Club skills.
5. Runs implementation, independent review, and Endgame.
6. Confirms that the specification and complete acceptance-test directory remained byte-for-byte unchanged.
7. Independently reruns unit tests and the public-API or real standalone HTTP check.
8. Requires a verified status and observed failing baseline, validates the specification/evidence pair, and writes a schema-validated common run record.

See the [conformance guide](conformance/README.md) for the scenario matrix and measurement semantics. Every run consumes the configured Kimi account's model quota. Non-interactive Kimi runs permit regular file and shell operations automatically; the runner therefore operates only on disposable fixture copies. Do not run it against a real application or an untrusted repository.

## Support matrix

| Component | Status |
| --- | --- |
| Portable specification contract | Walking skeleton |
| Portable evidence contract | Walking skeleton |
| CI verification contract | Passing artifacts and attestations verified on PR #12; failed-artifact upload and unsigned failure behavior verified on unmerged PR #13 |
| Kimi Code skills and reviewer | Quick, Standard, specification intake, escalation, shared conformance, and interactive lifecycle evidence; production use pending |
| Other coding agents | Portable core only; no native support claimed |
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
- [ ] Add one second native agent adapter and pass the shared suite.
- [x] Decide whether measurements justify parallel delivery: deferred because no measured bottleneck justifies its coordination cost.
- [ ] Reconsider optional parallel work only if future sequential measurements demonstrate a suitable bottleneck.

## Independence

Ship Club is an independent community project created by a Kimi Ambassador. It is not an official Kimi or Moonshot AI product, and no official endorsement is implied.

## License

MIT. See [LICENSE](LICENSE).
