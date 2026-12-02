# Task API Java example

## What this is

A small persistent task API used as Ship Club's Java greenfield delivery reference. It supports creating, retrieving, and changing the completion state of tasks.

## What it is not

It has no frontend, authentication, deployment configuration, OpenTelemetry, Lombok, or general-purpose task-management UI. Do not modify the sibling Python example while working here.

## Package structure

`com.shipclub.taskapi/`

- `task/`: the task entity, controller, service, repository, not-found exception, and request/response DTOs.
- `shared/exception/`: the global RFC 9457 error mapping.
- `TaskApiJavaApplication`: the production entry point.

Tests use `BaseIntegrationTest` and `IntegrationTestContainers`. PostgreSQL is a Spring bean annotated with `@ServiceConnection`, shared by the application context and stopped with it. `TestTaskApiJavaApplication` reuses the same configuration for `spring-boot:test-run`.

## Commands

Use JDK 25 for every Java command. Docker must be running for tests and the preferred local entry point.

```bash
./mvnw test
./mvnw package
./mvnw spring-boot:test-run
```

`spring-boot:test-run` starts PostgreSQL 18 through Testcontainers and serves HTTP on port 8080. The production `spring-boot:run` entry point expects an external PostgreSQL configuration.

## Engineering rules

- Keep task behavior in the `task` feature slice and cross-cutting HTTP error mapping in `shared.exception`.
- Flyway owns schema changes. Add a versioned migration and keep `spring.jpa.hibernate.ddl-auto=validate`.
- Exercise database-backed API behavior through real HTTP and the PostgreSQL Testcontainers bean. Do not substitute H2 or mock persistence.
- Keep container images pinned and container lifecycles managed by Spring, not static JUnit `@Container` fields.
- Preserve fixed public details for malformed input and unexpected failures. Log unexpected exceptions without exposing their messages to clients.
- Do not add Lombok, OpenTelemetry, or unrelated infrastructure to this focused example.
