# v0.3 reference evidence

Two real Kimi Code 2.8.1 runs used `kimi-code/k3.1-pro`. The Java reference used Ship Club's direct skill-loading path and an independent project reviewer; no commits, pushes, PRs, or remote CI runs were authorized during that local delivery. The second run used the installed `ship-club-kimi` 0.3.0 plugin and its automatically discovered reviewer to deliver the `is-prime` fixture without commits.

| Scenario | Delivery | Elapsed | Processed tokens | Rework loops | Final review |
| --- | --- | ---: | ---: | ---: | --- |
| [Java greenfield reference](java-reference/) | Spring Boot task API with PostgreSQL, real HTTP tests, packaging, Docker, and CI | 42m 59s | 10,684,273 | 2 | Clean after resolving two major findings |
| [Installed-plugin bug fix](plugin-is-prime/) | `/ship-club-kimi:ship` delivered the bounded `is_prime` implementation | 5m 12s | Unavailable | 0 | Clean |

Java token totals include the main agent and reviewer usage records, including cache reads. They are not billing amounts or unique-token counts. That run comprised 290,552 uncached/other input tokens, 57,051 output tokens, 10,336,670 cache-read tokens, and zero cache-creation tokens. The interactive run's token usage is unavailable and is not estimated. See [summary.json](summary.json).

## What the run proved

- The `is_prime` walking skeleton is not the only executable Ship Club scenario: a real Spring Boot 4.2 and Java 25 application now demonstrates a larger greenfield vertical slice.
- PostgreSQL persistence, Flyway migration, strict JSON types, ProblemDetail errors, and real random-port HTTP behavior were exercised together.
- The documented `spring-boot:test-run` entry point passed live create, retrieve, patch, not-found, and invalid-input requests.
- Maven tests and packaging, a digest-pinned non-root Docker build, existing Python checks, and Ship Club's 20 contract tests passed.
- Independent review initially found boolean coercion and mutable container-image tags. Both were fixed and the final result was re-reviewed clean.
- Interactive installation, both commands, all three skills, automatic reviewer discovery, managed-copy upgrade, removal, and a clean installed-command delivery passed on Kimi Code 2.8.1; see [plugin acceptance](plugin-acceptance.md).

## Run contents

The [Java reference directory](java-reference/) contains:

- `specification.json`: scope, non-goals, constraints, and acceptance criteria.
- `evidence.json`: sanitized observed baseline, final checks, skills, review, and limitations.
- `run-record.json`: elapsed time, usage, rework, findings, checks, and changed paths.

The [installed-plugin directory](plugin-is-prime/) contains the same three sanitized record types for the `is-prime` delivery. [Plugin acceptance](plugin-acceptance.md) records the interactive lifecycle outcomes and tested commands without terminal traces.

Raw model sessions, logs, credentials, review traces, and live-response artifacts are intentionally excluded. Published references point to reproducible source, tests, and documented commands. Evidence consistency alone is not proof; rerun the checks and use CI and human acceptance as release gates.

## Boundaries

- The Java run loaded Ship Club skills and the reviewer directly. Interactive plugin gates were a separate run and are recorded in [plugin acceptance](plugin-acceptance.md), not attributed to the Java run.
- Remote CI and PR evidence did not exist at the time of this local run and must be linked only after a real published run.
- The Java application requires JDK 25 and Docker. It has no authentication, frontend, production deployment, Lombok, or OpenTelemetry.
- One 43-minute reference run is useful for exposing workflow and implementation defects, not for claiming universal reliability or productivity improvements.
- Java reference support does not constitute a second coding-agent adapter.

## Remote publication evidence

After the local run, [PR #11](https://github.com/Dancan254/ship-club/pull/11) supplied the first real v0.3 pull-request path. Its [initial GitHub Actions run](https://github.com/Dancan254/ship-club/actions/runs/46883772083) passed both `contracts` and `java-task-api`. These remote results supplement rather than rewrite the historical local run record.

## Final acceptance

A clean source copy with no carried-over build output passed 20 contract tests, six Python tests plus smoke, and all 15 Java tests. A separate reviewer covering the complete v0.3 diff returned CLEAN. A fresh GitHub clone then passed the same automated suites and Maven packaging.

The [interactive acceptance guide](../../../docs/acceptance.md) is complete for the local plugin path. Release and naming status are recorded in [launch readiness](../../../docs/launch-readiness.md).
