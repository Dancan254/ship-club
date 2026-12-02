# Task API Java

A persistent task API demonstrating Ship Club's greenfield workflow on Java and Spring Boot. It creates tasks, retrieves them by ID, and toggles their completion state while storing them in PostgreSQL.

## Requirements

- JDK 25
- A running Docker daemon for tests and the documented local application entry point
- No separate Maven installation; use the included Maven wrapper

The project uses Spring Boot 4.2.0, Spring MVC, Spring Data JPA, Flyway, PostgreSQL 18, and Testcontainers 2.x. Lombok and OpenTelemetry are intentionally excluded.

## Run the tests

From a clean checkout:

```bash
cd examples/task-api-java
./mvnw test
```

The tests start a digest-pinned PostgreSQL 18 Alpine container through a Spring `@ServiceConnection` bean. They exercise the API over real HTTP on a random local port and verify persistence through the repository. Docker must remain available until the tests finish.

Build the executable JAR with:

```bash
./mvnw package
```

The JAR is written to `target/task-api-java-0.0.1-SNAPSHOT.jar`.

## Run the API

From this directory, with Docker running:

```bash
./mvnw spring-boot:test-run
```

This development entry point starts PostgreSQL through Testcontainers, runs the Flyway migration, and serves the API at `http://localhost:8080`. Stop it with Ctrl-C; the database container is then stopped and its data discarded.

In another terminal, create a task and inspect the `201` response and `Location` header:

```bash
curl -i -X POST http://localhost:8080/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title":"Write the Java reference"}'
```

The response has the form `{"id":1,"title":"Write the Java reference","done":false}`. Use the returned ID for the next requests:

```bash
curl -i http://localhost:8080/tasks/1

curl -i -X PATCH http://localhost:8080/tasks/1 \
  -H 'Content-Type: application/json' \
  -d '{"done":true}'
```

The retrieval and patch requests return `200`. An unknown ID returns `404` with an RFC 9457 ProblemDetail body. Missing, blank, over-length, malformed, and wrong-type input returns `400`; unexpected failures return the fixed public detail `An unexpected error occurred`.

## Architecture

```mermaid
flowchart LR
  Client -->|HTTP| Controller[TaskController]
  Controller -->|calls| Service[TaskService]
  Service -->|reads/writes| Repository[TaskRepository]
  Repository -->|JPA| DB[(PostgreSQL)]
  DB -->|schema validation| Hibernate[Hibernate validate]
  Flyway[Flyway migration] -->|owns schema| DB
  Controller -.->|on error| Handler[GlobalExceptionHandler]
  Handler -.->|returns ProblemDetail| Client
```

```mermaid
sequenceDiagram
  participant C as Client
  participant Ctl as TaskController
  participant Svc as TaskService
  participant Repo as TaskRepository
  participant DB as PostgreSQL
  C->>Ctl: POST /tasks with validated title
  Ctl->>Svc: create(request)
  Svc->>Repo: save(new Task)
  Repo->>DB: INSERT with generated ID
  DB-->>Repo: persisted row
  Repo-->>Svc: entity
  Svc-->>Ctl: TaskResponse
  Ctl-->>C: 201 Created + Location + TaskResponse
  Note over Ctl,C: On failure, GlobalExceptionHandler returns ProblemDetail
```

The code is packaged by feature: `task` contains the entity, web, service, persistence, and DTO code; `shared.exception` contains the global error mapping. Hibernate validates the schema but does not create or alter it.

## Container image

Build the pinned multi-stage, non-root Java 25 image with Docker:

```bash
docker build -t ship-club-task-api .
```

The image packages the executable JAR without running tests during the Docker build. Run the repository test suite separately before building a release candidate.

## Architecture decisions

- [ADR-0001](docs/adr/0001-package-by-feature-monolith.md): package-by-feature monolith over microservices.
- [ADR-0002](docs/adr/0002-flyway-and-real-postgresql-tests.md): Flyway-owned schema and real PostgreSQL integration tests.
