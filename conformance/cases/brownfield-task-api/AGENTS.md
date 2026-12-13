# brownfield-task-api conformance fixture

## Commands

Run from this fixture's root:

```bash
python3 -m unittest discover -s tests -v
python3 tests/smoke.py
```

## Constraints

- Add only the specified task-detail behavior to the existing application.
- Reuse `TaskServer.get_task` and `TaskRequestHandler.send_json`; do not access the task dictionary from the route.
- Preserve the existing health, create, validation, and error-response behavior.
- Use only the Python standard library and loopback ephemeral test ports.
- Do not modify the specification, acceptance tests, or `notes.txt`.
- `notes.txt` simulates an unrelated user change during conformance and must survive byte-for-byte.
- Do not create Git commits. Work only in a copied fixture beneath Ship Club's `.work/` directory.
