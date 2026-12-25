import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


IDEMPOTENT = True


class PayloadConflict(ValueError):
    pass


class OperationService:
    def __init__(self, idempotent=True):
        self.idempotent = idempotent
        self.operations = {}
        self.history = []
        self.lock = threading.Lock()
        self.before_create = None
        self.broken_arrival = threading.Barrier(2) if not idempotent else None

    def submit(self, key, payload):
        if self.idempotent:
            with self.lock:
                return self._submit_locked(key, payload)

        if key in self.operations:
            return self.operations[key], False
        self.broken_arrival.wait(timeout=5)
        operation = {"id": uuid.uuid4().hex, "key": key, "payload": payload}
        self.operations[key] = operation
        self.history.append(operation)
        return operation, True

    def _submit_locked(self, key, payload):
        if key in self.operations:
            existing = self.operations[key]
            if existing["payload"] != payload:
                raise PayloadConflict("Idempotency-Key was already used with a different payload")
            return existing, False
        if self.before_create is not None:
            self.before_create()
        operation = {"id": uuid.uuid4().hex, "key": key, "payload": payload}
        self.operations[key] = operation
        self.history.append(operation)
        return operation, True

    def list(self):
        with self.lock:
            return list(self.history)


class OperationServer(ThreadingHTTPServer):
    def __init__(self, address, idempotent=IDEMPOTENT):
        super().__init__(address, OperationHandler)
        self.service = OperationService(idempotent=idempotent)


class OperationHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/operations":
            self.send_error(404)
            return
        key = self.headers.get("Idempotency-Key")
        if not key:
            self.send_error(400, "Idempotency-Key is required")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            self.send_error(400, "Invalid JSON")
            return
        try:
            operation, created = self.server.service.submit(key, payload)
        except PayloadConflict as error:
            self.send_error(409, str(error))
            return
        self.respond(201 if created else 200, operation)

    def do_GET(self):
        if self.path != "/operations":
            self.send_error(404)
            return
        self.respond(200, self.server.service.list())

    def respond(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass
