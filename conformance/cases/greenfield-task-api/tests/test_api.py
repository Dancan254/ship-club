import http.client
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

    def request(self, method, path, payload=None, raw_body=None):
        body = raw_body
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
        headers = {}
        if body is not None:
            headers = {
                "Content-Type": "application/json",
                "Content-Length": str(len(body)),
            }

        connection = http.client.HTTPConnection(self.host, self.port, timeout=5)
        try:
            connection.request(method, path, body=body, headers=headers)
            response = connection.getresponse()
            response_body = response.read()
            return response.status, json.loads(response_body)
        finally:
            connection.close()

    def assert_rejected_without_creating_task(self, payload=None, raw_body=None):
        status, _ = self.request("POST", "/tasks", payload=payload, raw_body=raw_body)
        self.assertEqual(status, 400)

        status, task = self.request("POST", "/tasks", payload={"title": "first"})
        self.assertEqual(status, 201)
        self.assertEqual(task["id"], 1)

    def test_post_creates_tasks_with_unique_integer_ids(self):
        first_status, first = self.request("POST", "/tasks", payload={"title": "one"})
        second_status, second = self.request("POST", "/tasks", payload={"title": "two"})

        self.assertEqual(first_status, 201)
        self.assertEqual(second_status, 201)
        self.assertEqual(first, {"id": 1, "title": "one", "done": False})
        self.assertEqual(second, {"id": 2, "title": "two", "done": False})
        self.assertIsInstance(first["id"], int)
        self.assertIsInstance(second["id"], int)
        self.assertNotEqual(first["id"], second["id"])

    def test_get_returns_created_task(self):
        _, created = self.request("POST", "/tasks", payload={"title": "read me"})

        status, retrieved = self.request("GET", f"/tasks/{created['id']}")

        self.assertEqual(status, 200)
        self.assertEqual(retrieved, created)

    def test_get_unknown_id_returns_404(self):
        status, _ = self.request("GET", "/tasks/999")

        self.assertEqual(status, 404)

    def test_missing_title_returns_400_without_creating_task(self):
        self.assert_rejected_without_creating_task(payload={})

    def test_blank_title_returns_400_without_creating_task(self):
        self.assert_rejected_without_creating_task(payload={"title": " \t\n"})

    def test_non_string_title_returns_400_without_creating_task(self):
        self.assert_rejected_without_creating_task(payload={"title": 42})

    def test_malformed_json_returns_400_without_creating_task(self):
        self.assert_rejected_without_creating_task(raw_body=b'{"title":')


if __name__ == "__main__":
    unittest.main()
