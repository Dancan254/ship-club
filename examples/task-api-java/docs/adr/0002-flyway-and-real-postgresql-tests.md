# ADR-0002 — Flyway-owned schema and real PostgreSQL tests

- Status: Accepted
- Date: 2026-12-01

## Context

Persistence and schema ownership are central to this reference. An embedded database or Hibernate-generated test schema would not prove that the PostgreSQL migration, entity mapping, and HTTP behavior work together.

## Decision

Version the `tasks` table in `src/main/resources/db/migration` and configure Hibernate with `ddl-auto=validate`. Declare a digest-pinned PostgreSQL 18 Alpine image as a Spring `@Bean` with `@ServiceConnection`, imported by both the real HTTP integration test and the `spring-boot:test-run` entry point. Let Spring manage the container lifecycle with each application context.

## Consequences

- Tests cover the actual migration, database dialect, persistence mapping, and public HTTP contract.
- Tests and local development use the same database bootstrap path without manual schema setup.
- Docker is required, container startup takes time, and local `test-run` data is intentionally ephemeral.
- Cached test contexts must share the container bean; static JUnit-managed containers could stop before a cached Spring context is closed.
