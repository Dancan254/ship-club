# Ship Club contributor instructions

## Purpose

Ship Club is an open, agent-native software delivery framework. The Kimi Code adapter is the first implementation. Do not claim support for another agent until its adapter passes the conformance workflow.

## Project shape

- `core/` contains portable lifecycle rules and JSON contracts, including the CI verification schema.
- `adapters/kimi/` contains the Kimi Code plugin, proportional-delivery skills, commands, and reviewer agent.
- `adapters/claude/` contains the Claude Code plugin, skills, commands, and read-only reviewer subagent.
- `adapters/claw/` contains the portable Garden Skill and Kimi Claw setup guide; native plugin and subagent support are not claimed.
- `.claude-plugin/` contains the Claude plugin manifest and native marketplace catalog; the plugin package root is the repository root so installed skills can reach `core/`.
- `conformance/cases/` contains intentionally incomplete walking-skeleton, bug-fix, brownfield, and greenfield fixtures used to exercise adapters.
- `conformance/runs/` contains sanitized historical dogfood specifications, evidence, and measurements.
- `examples/task-api/` contains the dependency-free Python greenfield example.
- `examples/task-api-java/` contains the Spring Boot, PostgreSQL, and Testcontainers reference; follow its nested `AGENTS.md`.
- `examples/idempotency-api/` contains the real HTTP concurrency reproduction, fixed behavior, and Garden demo.
- `garden` and `scripts/garden.py` provide the local proof, learning, and static Garden Wall CLI.
- `docs/acceptance.md` is the v0.4 clean-checkout human acceptance path; `docs/acceptance-v0.6.md` covers Garden, native assembly, and Kimi Claw acceptance; `docs/acceptance-results-v0.6.md` records sanitized observed host results.
- `docs/proportional-delivery.md` explains Quick, Standard, and Strict; `docs/verification.md` documents CI artifacts and attestations.
- `docs/garden.md` documents runtime proof, reviewed learning, agent assembly, and the local Garden Wall.
- `docs/diagrams/` contains SVG diagrams and rendered PNG previews.
- `scripts/validate.py` validates contracts, examples, run records, skill resources, and plugin structure.
- `scripts/write_verification.py` generates schema-validated CI run reports; generated reports are artifacts, not committed source.
- `tests/` contains project tests. Conformance fixtures are not part of the default unit test run.

## Commands

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate.py
python3 scripts/validate.py --garden /path/to/project/.ship-club/garden
scripts/kimi-conformance.sh
scripts/claude-conformance.sh
(cd examples/idempotency-api && python3 -m unittest discover -s tests -v)
(cd examples/task-api-java && ./mvnw test)
```

The Java example requires JDK 25 and Docker. The conformance scripts use the locally configured Kimi or Claude account, make real model calls, and write only beneath `.work/`; with no argument each runs all four scenarios, or pass `walking-skeleton`, `bug-fix`, `brownfield-feature`, or `greenfield-slice`. Run them explicitly; they are not part of the unit test suite.

## Engineering rules

- Keep the core workflow small. Do not add a CLI, dashboard, hosted service, or second adapter without evidence that the current workflow needs it.
- Use the native capabilities of each agent behind the portable delivery contract.
- Existing skills remain independent. Invoke them on demand rather than copying their contents or loading every skill.
- Garden baselines and final observations must come from real command executions. Learning activation requires specific human approval, a proved final observation, a project-local artifact, and a passing prevention check.
- `Agents, assemble` is an explicit advisory delegation request. Use the actual native agent catalog, record real handoffs, keep one coherent implementation writer, and never treat consensus as evidence. Quick does not assemble automatically.
- Apply proportional rigor: Quick reports Tested and creates no formal artifacts; Standard and Strict require specifications, independent review, evidence, and Endgame before claiming Verified.
- Escalate a lane when uncertainty or blast radius grows; repository policy and explicit user requests may require stricter gates.
- A skill invocation is not itself a delivery milestone. Commits represent coherent, verified behavior.
- Never invent test results, review verdicts, commits, or other delivery evidence.
- Evidence consistency is not evidence authenticity. CI and reproducible commands remain authoritative.
- Do not weaken tests or quality gates to make a conformance run pass.
- Conformance fixtures intentionally start incomplete. Modify copies under `.work/`, not the source fixtures, during adapter runs.
- Do not commit, push, create PRs, deploy, or change production systems unless the user explicitly asks.
- When changing plugin files, check them against the current official Kimi Code or Claude Code documentation for the affected adapter.

## Contract changes

Version contract-breaking changes deliberately. Update schemas, examples, validators, tests, and relevant documentation together. Keep fixtures free of credentials and sensitive data.
