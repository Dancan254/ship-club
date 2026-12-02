# Ship Club

**First rule: no unverified releases.**

[![CI](https://github.com/Dancan254/ship-club/actions/workflows/ci.yml/badge.svg)](https://github.com/Dancan254/ship-club/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Ship Club is an open, agent-native software delivery framework. It turns a specification into small implementation slices, real verification, atomic commits when authorized, independent review, and an explicit release gate.

> **Ship Club: No Way Slop**
>
> From specification to verified release, one increment at a time.

The **Kimi Code adapter is the first implementation**. Other agents can use the portable contracts, but Ship Club does not claim native support for them until their adapters pass the same conformance workflow.

## What Ship Club does

- Turns a feature request into a machine-readable specification with testable acceptance criteria.
- Establishes the existing test baseline before changing code.
- Uses the skills already installed in the host agent; no skill rewrites or duplicate registry.
- Implements and verifies one coherent slice at a time.
- Creates an atomic commit only after verification and explicit user authorization.
- Requires an independent, read-only review before a delivery can be marked verified.
- Finishes with **Endgame**: final checks, explicit limitations, and evidence for every acceptance criterion.

Ship Club coordinates delivery; it does not replace tests, CI, code review, or human approval.

## Status

This repository contains **v0.3.0**, an evidence-first delivery toolkit, not a production-ready software factory.

| Proven | Not yet proven |
| --- | --- |
| 20 contract tests and structural validation | Production use and production deployment |
| Real Kimi conformance plus local bug-fix, brownfield, and greenfield runs | Incremental commits across broader workloads |
| Interactive installation, discovery, upgrade, removal, and installed-command delivery | A second native agent adapter |
| Clean independent reviews and verified evidence in all dogfood runs | External adoption and broader workloads |

The successful fixture runs implemented `is_prime`, independently reran its tests and import-path smoke check, and confirmed that the specification and acceptance tests were unchanged. The v0.2 dogfood runs added a real application bug fix, a bounded brownfield endpoint, and a greenfield HTTP slice. The v0.3 runs added the [Java/Spring Boot reference](examples/task-api-java/README.md) with PostgreSQL, real HTTP integration tests, packaging, Docker, and CI, plus an installed-command fixture delivery. See the [conformance details](conformance/README.md), [v0.2 evidence pack](conformance/runs/v0.2/README.md), [v0.3 evidence](conformance/runs/v0.3/README.md), and [interactive plugin acceptance](conformance/runs/v0.3/plugin-acceptance.md).

It is not yet a hosted platform, dashboard, autonomous deployment system, or multi-agent-framework product. Agent-generated evidence records claims and observations; reproducible checks, CI, and human judgment remain authoritative.

## Why

Coding agents can produce plausible code quickly. Delivery still fails when requirements are vague, changes are too large, existing utilities are duplicated, tests are weakened, or “done” is accepted without evidence.

Ship Club supplies the missing delivery discipline:

```text
Specify
   │
   ▼
Baseline → Plan → Select existing skills → Implement one slice
   │                                             │
   │                                             ▼
   │                                    Focused verification
   │                                             │
   │                                             ▼
   │                              Authorized atomic commit (optional)
   │                                             │
   └─────────────────────────────────────────────┘
                                                 │
                                                 ▼
                                   Independent review → Endgame
                                                 │
                                                 ▼
                                      CI and human acceptance
```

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

For a guided clean-checkout test of the complete workflow, including installation, an installed-command delivery, the Java application, upgrade, and removal, use the [v0.3 acceptance guide](docs/acceptance.md).

### 1. Clone the repository

```bash
git clone https://github.com/Dancan254/ship-club.git
cd ship-club
```

### 2. Install the plugin

From Kimi Code, using the absolute path to this checkout:

```text
/plugins install /absolute/path/to/ship-club
/reload
```

The automated conformance runner exercises the same skills and reviewer directly. Interactive installation, discovery, upgrade, removal, and installed-command delivery are covered separately by the [acceptance guide](docs/acceptance.md) and [verified v0.3 lifecycle record](conformance/runs/v0.3/plugin-acceptance.md).

### 3. Create a specification

Copy the structure in `conformance/cases/is-prime/specs/is-prime.json` or validate against `core/schemas/specification.schema.json`.

A specification defines:

- The problem and desired outcome.
- Non-goals and constraints.
- Acceptance criteria with concrete verification methods.
- Risk, rollout, and rollback where applicable.
- Optional preferred or avoided skills.

### 4. Deliver the specification

Run Kimi from the target application repository. For complex work, start in Plan mode:

```bash
kimi --plan
```

Then invoke:

```text
/ship-club-kimi:ship /absolute/path/to/specification.json
```

The workflow uses the current repository's instructions and existing native skills. It does not push, open PRs, deploy, or create Git commits unless those actions are explicitly authorized.

For a final verification pass, run:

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

## Run the real Kimi conformance scenario

With Kimi Code installed and authenticated:

```bash
scripts/kimi-conformance.sh
```

The script:

1. Copies the incomplete `is-prime` fixture beneath `.work/`.
2. Initializes an isolated Git root and registers the independent project reviewer.
3. Observes the expected failing baseline.
4. Makes a real Kimi call using the Ship Club skills.
5. Runs implementation, review, and Endgame.
6. Confirms that the specification and acceptance tests remained byte-for-byte unchanged.
7. Independently reruns unit and end-to-end checks.
8. Requires a verified status and an observed failing baseline, then validates the specification/evidence pair.

This consumes the configured Kimi account's model quota. Non-interactive Kimi runs permit regular file and shell operations automatically; the runner therefore operates only on a disposable fixture copy. Do not run it against a real application or an untrusted repository.

## Support matrix

| Component | Status |
| --- | --- |
| Portable specification contract | Walking skeleton |
| Portable evidence contract | Walking skeleton |
| Kimi Code skills and reviewer | Local conformance, five dogfood scenarios, and interactive lifecycle passed; production use pending |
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
- [ ] Launch with the complete reference application and real PR evidence.
- [ ] Add one second adapter and a shared conformance suite.
- [ ] Add optional parallel work only after the sequential workflow is reliable.

## Independence

Ship Club is an independent community project created by a Kimi Ambassador. It is not an official Kimi or Moonshot AI product, and no official endorsement is implied.

## License

MIT. See [LICENSE](LICENSE).
