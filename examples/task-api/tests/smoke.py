import http.client
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def request(method, path, payload=None):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {} if body is None else {"Content-Type": "application/json"}
    connection = http.client.HTTPConnection("127.0.0.1", 8000, timeout=5)
    try:
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        return response.status, json.loads(response.read())
    finally:
        connection.close()


def main():
    process = subprocess.Popen(
        [sys.executable, "app.py"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        for _ in range(50):
            if process.poll() is not None:
                raise RuntimeError(process.stdout.read())
            try:
                status, _ = request("GET", "/tasks/999")
                if status == 404:
                    break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Task API did not become ready")

        create_status, created = request("POST", "/tasks", {"title": "Smoke check"})
        get_status, retrieved = request("GET", f"/tasks/{created['id']}")
        assert create_status == 201
        assert get_status == 200
        assert created == {"id": 1, "title": "Smoke check", "done": False}
        assert retrieved == created
        print("Standalone smoke passed: POST 201, GET 200, response round trip matched")
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


if __name__ == "__main__":
    main()
