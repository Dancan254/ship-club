# v0.3 reference evidence

One real Kimi Code 2.8.1 run used `kimi-code/k3.1-pro` and Ship Club's direct skill-loading path to deliver the Java reference application. The calling agent supplied the specification and an independent project reviewer. No commits, pushes, PRs, or remote CI runs were authorized during this local delivery.

| Scenario | Delivery | Elapsed | Processed tokens | Rework loops | Final review |
| --- | --- | ---: | ---: | ---: | --- |
| [Java greenfield reference](java-reference/) | Spring Boot task API with PostgreSQL, real HTTP tests, packaging, Docker, and CI | 42m 59s | 10,684,273 | 2 | Clean after resolving two major findings |

Token totals include the main agent and reviewer usage records, including cache reads. They are not billing amounts or unique-token counts. The run comprised 290,552 uncached/other input tokens, 57,051 output tokens, 10,336,670 cache-read tokens, and zero cache-creation tokens. See [summary.json](summary.json).

## What the run proved

- The `is_prime` walking skeleton is not the only executable Ship Club scenario: a real Spring Boot 4.2 and Java 25 application now demonstrates a larger greenfield vertical slice.
- PostgreSQL persistence, Flyway migration, strict JSON types, ProblemDetail errors, and real random-port HTTP behavior were exercised together.
- The documented `spring-boot:test-run` entry point passed live create, retrieve, patch, not-found, and invalid-input requests.
- Maven tests and packaging, a digest-pinned non-root Docker build, existing Python checks, and Ship Club's 20 contract tests passed.
- Independent review initially found boolean coercion and mutable container-image tags. Both were fixed and the final result was re-reviewed clean.

## Run contents

The [Java reference directory](java-reference/) contains:

- `specification.json`: scope, non-goals, constraints, and acceptance criteria.
- `evidence.json`: sanitized observed baseline, final checks, skills, review, and limitations.
- `run-record.json`: elapsed time, usage, rework, findings, checks, and changed paths.

Raw model sessions, logs, credentials, review traces, and live-response artifacts are intentionally excluded. Published references point to reproducible source, tests, and documented commands. Evidence consistency alone is not proof; rerun the checks and use CI and human acceptance as release gates.

## Boundaries

- This run loaded Ship Club skills and the reviewer directly. It does **not** prove interactive plugin installation, upgrade, removal, or installed-command delivery.
- Remote CI and PR evidence did not exist at the time of this local run and must be linked only after a real published run.
- The Java application requires JDK 25 and Docker. It has no authentication, frontend, production deployment, Lombok, or OpenTelemetry.
- One 43-minute reference run is useful for exposing workflow and implementation defects, not for claiming universal reliability or productivity improvements.
- Java reference support does not constitute a second coding-agent adapter.

## Remote publication evidence

After the local run, [PR #11](https://github.com/Dancan254/ship-club/pull/11) supplied the first real v0.3 pull-request path. Its [initial GitHub Actions run](https://github.com/Dancan254/ship-club/actions/runs/46883772083) passed both `contracts` and `java-task-api`. These remote results supplement rather than rewrite the historical local run record.

## Next gates

A clean source copy with no carried-over build output passed 20 contract tests, six Python tests plus smoke, and all 15 Java tests. A separate reviewer covering the complete v0.3 diff returned CLEAN.

Complete the [interactive acceptance guide](../../../docs/acceptance.md), then obtain final release and clean GitHub-clone evidence when authorized. Track naming and launch status in [launch readiness](../../../docs/launch-readiness.md).
