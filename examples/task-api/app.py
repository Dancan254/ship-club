import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock


class TaskServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, server_address, handler_class):
        super().__init__(server_address, handler_class)
        self.tasks = {}
        self.next_id = 1
        self.tasks_lock = Lock()

    def create_task(self, title):
        with self.tasks_lock:
            task = {"id": self.next_id, "title": title, "done": False}
            self.tasks[self.next_id] = task
            self.next_id += 1
            return task

    def get_task(self, task_id):
        with self.tasks_lock:
            return self.tasks.get(task_id)


class TaskRequestHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/tasks":
            self.send_json(404, {"error": "Not found"})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length < 0:
                raise ValueError
            payload = json.loads(self.rfile.read(content_length))
        except (ValueError, UnicodeDecodeError):
            self.send_json(400, {"error": "Malformed JSON"})
            return

        title = payload.get("title") if isinstance(payload, dict) else None
        if not isinstance(title, str) or not title.strip():
            self.send_json(400, {"error": "A non-blank title is required"})
            return

        self.send_json(201, self.server.create_task(title))

    def do_GET(self):
        task_id = self.path.removeprefix("/tasks/")
        if self.path == "/tasks/" or not task_id.isdecimal():
            self.send_json(404, {"error": "Not found"})
            return

        task = self.server.get_task(int(task_id))
        if task is None:
            self.send_json(404, {"error": "Not found"})
            return

        self.send_json(200, task)

    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("TASK_API_PORT", "8000"))
    with TaskServer(("127.0.0.1", port), TaskRequestHandler) as server:
        print(f"Task API listening on http://127.0.0.1:{server.server_address[1]}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
