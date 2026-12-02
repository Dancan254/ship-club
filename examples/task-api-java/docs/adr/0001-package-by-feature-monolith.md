# ADR-0001 — Package-by-feature monolith over microservices

- Status: Accepted
- Date: 2026-12-01

## Context

The example has one small domain and is intended to make Ship Club's Java delivery workflow easy to understand. Independent deployment and distributed communication would add operational cost without supporting an acceptance criterion.

## Decision

Ship one Spring Boot application. Keep the task entity, controller, service, repository, and DTOs in `com.shipclub.taskapi.task`; keep only cross-cutting HTTP error mapping in `shared.exception`. DTOs cross the web boundary instead of exposing the JPA entity directly.

## Consequences

- The complete vertical slice is easy to navigate, test, package, and roll back.
- The feature boundary makes future extraction possible without requiring it now.
- Boundary discipline is conventional; no module-enforcement tool is included in this focused example.
