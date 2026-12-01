# Task API

A dependency-free Python example that creates and retrieves in-memory tasks over HTTP. Tasks disappear when the server stops.

## Requirements

Python 3.9 or newer. No packages need to be installed.

## Run the tests

From this directory (`examples/task-api`):

```bash
python3 -m unittest discover -s tests -v
python3 tests/smoke.py
```

Each unit test starts a real HTTP server on loopback with an ephemeral port and shuts it down afterward. The smoke check starts the documented `app.py` entry point on port 8000, verifies a create/retrieve round trip, and stops it. No external server is needed.

## Run the API

From this directory:

```bash
python3 app.py
```

The server listens on `http://127.0.0.1:8000`. In another terminal:

```bash
curl -i -X POST http://127.0.0.1:8000/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title":"Write the example"}'

curl -i http://127.0.0.1:8000/tasks/1
```

`POST /tasks` requires a non-blank JSON `title` and returns `201` with the assigned integer `id`, the title, and `done=false`. `GET /tasks/{id}` returns the task with `200`, or `404` when the ID is unknown. Missing or blank titles and malformed JSON return `400` without creating a task.
