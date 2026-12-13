import http.client
import inspect
import json
import threading
import unittest

from app import TaskRequestHandler, TaskServer


class TaskAPITest(unittest.TestCase):
    def setUp(self):
        self.server = TaskServer(("127.0.0.1", 0), TaskRequestHandler)
        self.server_thread = threading.Thread(target=self.server.serve_forever)
        self.server_thread.start()
        self.host, self.port = self.server.server_address

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.server_thread.join()

    def request(self, method, path, payload=None):
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {} if body is None else {
            "Content-Type": "application/json",
            "Content-Length": str(len(body)),
        }
        connection = http.client.HTTPConnection(self.host, self.port, timeout=5)
        try:
            connection.request(method, path, body=body, headers=headers)
            response = connection.getresponse()
            return response.status, json.loads(response.read())
        finally:
            connection.close()

    def test_existing_health_and_create_routes_remain_available(self):
        health_status, health = self.request("GET", "/health")
        create_status, created = self.request("POST", "/tasks", {"title": "existing"})

        self.assertEqual(health_status, 200)
        self.assertEqual(health, {"status": "healthy"})
        self.assertEqual(create_status, 201)
        self.assertEqual(created, {"id": 1, "title": "existing", "done": False})

    def test_get_returns_created_task(self):
        _, created = self.request("POST", "/tasks", {"title": "read me"})

        status, retrieved = self.request("GET", f"/tasks/{created['id']}")

        self.assertEqual(status, 200)
        self.assertEqual(retrieved, created)

    def test_get_unknown_or_invalid_id_returns_404(self):
        self.assertEqual(self.request("GET", "/tasks/999")[0], 404)
        self.assertEqual(self.request("GET", "/tasks/not-a-number")[0], 404)

    def test_detail_route_reuses_the_existing_lookup_helper(self):
        source = inspect.getsource(TaskRequestHandler.do_GET)
        self.assertIn("self.server.get_task", source)
        self.assertNotIn("self.server.tasks", source)


if __name__ == "__main__":
    unittest.main()
