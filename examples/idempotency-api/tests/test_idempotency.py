import unittest

from demo import exercise


class IdempotencyTest(unittest.TestCase):
    def test_broken_mode_reproduces_duplicate_operations(self):
        result = exercise("broken")
        self.assertEqual(result["operation_count"], 2)
        self.assertEqual(result["statuses"], [201, 201])

    def test_concurrent_retries_create_one_operation(self):
        result = exercise("fixed")
        self.assertEqual(result["operation_count"], 1)
        self.assertEqual(result["statuses"], [200, 201])
        self.assertTrue(result["idempotent"])


if __name__ == "__main__":
    unittest.main()
