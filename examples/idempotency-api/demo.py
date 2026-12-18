import argparse
import json
import threading
import urllib.request
from contextlib import contextmanager

from app import OperationServer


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
        statuses = []
        status_lock = threading.Lock()

        def retry():
            request = urllib.request.Request(
                f"{base_url}/operations",
                data=json.dumps({"task": "charge-once"}).encode("utf-8"),
                headers={"Content-Type": "application/json", "Idempotency-Key": "retry-42"},
                method="POST",
            )
            start.wait(timeout=5)
            with urllib.request.urlopen(request, timeout=5) as response:
                status = response.status
                json.load(response)
            with status_lock:
                statuses.append(status)

        threads = [threading.Thread(target=retry) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=10)
            if thread.is_alive():
                raise RuntimeError("Concurrent retry did not finish")

        with urllib.request.urlopen(f"{base_url}/operations", timeout=5) as response:
            operations = json.load(response)
        result = {
            "mode": mode,
            "statuses": sorted(statuses),
            "operation_count": len(operations),
            "idempotent": len(operations) == 1,
        }
        expected = 1 if mode == "fixed" else 2
        if result["operation_count"] != expected:
            raise AssertionError(f"Expected {expected} operation(s), observed {result['operation_count']}")
        return result


def main():
    parser = argparse.ArgumentParser(description="Exercise duplicate or idempotent concurrent HTTP retries")
    parser.add_argument("mode", choices=("broken", "fixed"))
    args = parser.parse_args()
    print(json.dumps(exercise(args.mode), sort_keys=True))


if __name__ == "__main__":
    main()
