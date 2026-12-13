# Brownfield conformance fixture

The application already supports health checks and task creation. The missing detail route has failing acceptance tests, while `TaskServer.get_task` is the existing lookup helper that the implementation must reuse. The runner adds a local edit to `notes.txt` and verifies that the delivery preserves it.
