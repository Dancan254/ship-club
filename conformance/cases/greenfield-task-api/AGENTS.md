# greenfield-task-api conformance fixture

## Commands

Run from this fixture's root after implementation:

```bash
python3 -m unittest discover -s tests -v
python3 tests/smoke.py
```

## Constraints

- Create the smallest `app.py` that satisfies the supplied specification and unchanged tests.
- Expose `TaskServer` and `TaskRequestHandler` for the acceptance tests and support `TASK_API_PORT` for the standalone smoke check.
- Use only the Python standard library; bind test servers to loopback ephemeral ports and shut them down.
- Store tasks in memory only. Do not add persistence, authentication, frameworks, packaging, or deployment.
- Do not modify the specification or acceptance tests.
- Do not create Git commits. Work only in a copied fixture beneath Ship Club's `.work/` directory.
