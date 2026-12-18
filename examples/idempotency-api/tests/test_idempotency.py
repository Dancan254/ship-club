import json
import threading
import time
import unittest
import urllib.error
import urllib.request
from unittest import mock

import demo


def post(base_url, payload):
    request = urllib.request.Request(
        f"{base_url}/operations",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Idempotency-Key": "retry-42"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return response.status, json.load(response)


class IdempotencyTest(unittest.TestCase):
    def test_broken_mode_reproduces_duplicate_operations(self):
        result = demo.exercise("broken")
        self.assertEqual(result["operation_count"], 2)
        self.assertEqual(result["statuses"], [201, 201])

    def test_concurrent_retries_create_one_operation(self):
        result = demo.exercise("fixed")
        self.assertEqual(result["operation_count"], 1)
        self.assertEqual(result["statuses"], [200, 201])
        self.assertTrue(result["idempotent"])

    def test_fixed_lock_blocks_second_check_and_create(self):
        with demo.running_server(idempotent=True) as (server, base_url):
            first_entered = threading.Event()
            release_first = threading.Event()
            second_finished = threading.Event()
            responses = []
            errors = []
            create_count = 0
            count_lock = threading.Lock()

            def before_create():
                nonlocal create_count
                with count_lock:
                    create_count += 1
                    current = create_count
                if current == 1:
                    first_entered.set()
                    if not release_first.wait(timeout=5):
                        raise RuntimeError("Test did not release the first creation")

            server.service.before_create = before_create

            def retry(is_second=False):
                try:
                    response = post(base_url, {"task": "charge-once"})
                    responses.append(response)
                except Exception as error:
                    errors.append(error)
                finally:
                    if is_second:
                        second_finished.set()

            first = threading.Thread(target=retry)
            second = threading.Thread(target=retry, args=(True,))
            first.start()
            self.assertTrue(first_entered.wait(timeout=5))
            second.start()
            try:
                second_was_blocked = not second_finished.wait(timeout=0.2)
            finally:
                release_first.set()
            for thread in (first, second):
                thread.join(timeout=5)
                self.assertFalse(thread.is_alive())
            if errors:
                raise errors[0]

            self.assertTrue(second_was_blocked, "The second request bypassed the creation lock")
            self.assertEqual(sorted(status for status, _ in responses), [200, 201])
            self.assertEqual(len({operation["id"] for _, operation in responses}), 1)
            self.assertEqual(len(server.service.list()), 1)

    def test_reused_key_with_different_payload_returns_409(self):
        with demo.running_server(idempotent=True) as (server, base_url):
            status, original = post(base_url, {"task": "original"})
            self.assertEqual(status, 201)
            with self.assertRaises(urllib.error.HTTPError) as caught:
                post(base_url, {"task": "different"})
            self.assertEqual(caught.exception.code, 409)
            caught.exception.close()
            self.assertEqual(server.service.list(), [original])

    def test_worker_failure_is_reraised_and_cleans_up(self):
        servers = []
        real_server = demo.OperationServer
        real_urlopen = demo.urllib.request.urlopen
        initial_threads = {thread.ident for thread in threading.enumerate()}
        post_count = 0
        post_lock = threading.Lock()

        def track_server(*args, **kwargs):
            server = real_server(*args, **kwargs)
            servers.append(server)
            return server

        def fail_one_post(request, *args, **kwargs):
            nonlocal post_count
            if isinstance(request, demo.urllib.request.Request) and request.get_method() == "POST":
                with post_lock:
                    post_count += 1
                    should_fail = post_count == 1
                if should_fail:
                    raise OSError("injected worker failure")
            return real_urlopen(request, *args, **kwargs)

        with mock.patch.object(demo, "OperationServer", side_effect=track_server):
            with mock.patch.object(demo.urllib.request, "urlopen", side_effect=fail_one_post):
                with self.assertRaisesRegex(OSError, "injected worker failure"):
                    demo.exercise("fixed")

        self.assertEqual(post_count, 2)
        self.assertEqual(len(servers), 1)
        self.assertEqual(servers[0].fileno(), -1)
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current_threads = {thread.ident for thread in threading.enumerate()}
            if current_threads <= initial_threads:
                break
            time.sleep(0.01)
        self.assertLessEqual(current_threads, initial_threads)


if __name__ == "__main__":
    unittest.main()
