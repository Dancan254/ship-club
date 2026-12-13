# Greenfield conformance fixture

This directory intentionally has acceptance tests but no `app.py`. An adapter must implement the specified task API and prove both in-process real HTTP behavior and a standalone `app.py` create/retrieve round trip without changing the acceptance contract.
