import argparse
import json
import threading
import urllib.request
from contextlib import contextmanager

from app import IDEMPOTENT, OperationServer


@contextmanager
def running_server(idempotent):
    server = OperationServer(("127.0.0.1", 0), idempotent=idempotent)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server, f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def exercise(mode):
    with running_server(idempotent=mode == "fixed") as (server, base_url):
        start = threading.Barrier(2)
        responses = []
        worker_errors = []
        response_lock = threading.Lock()

        def retry():
            try:
                request = urllib.request.Request(
                    f"{base_url}/operations",
                    data=json.dumps({"task": "charge-once"}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Idempotency-Key": "retry-42"},
                    method="POST",
                )
                start.wait(timeout=5)
                with urllib.request.urlopen(request, timeout=5) as response:
                    status = response.status
                    operation = json.load(response)
                with response_lock:
                    responses.append((status, operation["id"]))
            except Exception as error:
                with response_lock:
                    worker_errors.append(error)

        threads = [threading.Thread(target=retry) for _ in range(2)]
        for thread in threads:
            thread.start()
        timed_out = False
        for thread in threads:
            thread.join(timeout=10)
            timed_out = timed_out or thread.is_alive()
        if timed_out:
            raise RuntimeError("Concurrent retry did not finish")
        if worker_errors:
            raise worker_errors[0]
        if len(responses) != 2:
            raise AssertionError(f"Expected 2 completed responses, observed {len(responses)}")

        statuses = sorted(status for status, _ in responses)
        expected_statuses = [200, 201] if mode == "fixed" else [201, 201]
        if statuses != expected_statuses:
            raise AssertionError(f"Expected statuses {expected_statuses}, observed {statuses}")

        operation_ids = [operation_id for _, operation_id in responses]
        if any(not operation_id for operation_id in operation_ids):
            raise AssertionError("Every response must contain an operation ID")
        expected_id_count = 1 if mode == "fixed" else 2
        if len(set(operation_ids)) != expected_id_count:
            raise AssertionError(
                f"Expected {expected_id_count} distinct operation ID(s), observed {operation_ids}"
            )

        with urllib.request.urlopen(f"{base_url}/operations", timeout=5) as response:
            operations = json.load(response)
        result = {
            "mode": mode,
            "statuses": statuses,
            "operation_count": len(operations),
            "idempotent": len(operations) == 1,
        }
        expected = 1 if mode == "fixed" else 2
        if result["operation_count"] != expected:
            raise AssertionError(f"Expected {expected} operation(s), observed {result['operation_count']}")
        return result


def main():
    parser = argparse.ArgumentParser(description="Exercise duplicate or idempotent concurrent HTTP retries")
    parser.add_argument("mode", choices=("broken", "fixed", "verify"))
    args = parser.parse_args()
    if args.mode != "verify":
        print(json.dumps(exercise(args.mode), sort_keys=True))
        return
    result = exercise("fixed" if IDEMPOTENT else "broken")
    print(json.dumps(result, sort_keys=True))
    if not result["idempotent"]:
        raise SystemExit("Concurrent retries duplicated the operation")


if __name__ == "__main__":
    main()
