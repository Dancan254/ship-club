import threading
import unittest

from inventory import Inventory, OutOfStock


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


class AcceptanceTest(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.inventory = Inventory({"mug": 5, "cap": 1}, clock=self.clock)

    def test_holds_everything_or_nothing(self):
        with self.assertRaises(OutOfStock):
            self.inventory.reserve("a", {"mug": 2, "cap": 2}, 10)
        self.assertEqual(self.inventory.available("mug"), 5)
        self.assertEqual(self.inventory.reserve("a", {"mug": 2, "cap": 1}, 10), "a")
        self.assertEqual((self.inventory.available("mug"), self.inventory.available("cap")), (3, 0))

    def test_failed_reservation_does_not_burn_the_key(self):
        with self.assertRaises(OutOfStock):
            self.inventory.reserve("a", {"cap": 2}, 10)
        self.inventory.reserve("a", {"cap": 1}, 10)

    def test_repeat_is_idempotent(self):
        self.inventory.reserve("a", {"mug": 5}, 10)
        self.assertEqual(self.inventory.reserve("a", {"mug": 5}, 10), "a")
        self.assertEqual(self.inventory.available("mug"), 0)

    def test_conflicting_reuse_is_rejected(self):
        self.inventory.reserve("a", {"mug": 1}, 10)
        with self.assertRaises(ValueError):
            self.inventory.reserve("a", {"mug": 2}, 10)
        self.assertEqual(self.inventory.available("mug"), 4)

    def test_caller_mutation_does_not_change_the_reservation(self):
        items = {"mug": 1}
        self.inventory.reserve("a", items, 10)
        items["mug"] = 4
        self.inventory.cancel("a")
        self.assertEqual(self.inventory.available("mug"), 5)

    def test_expires_exactly_at_ttl(self):
        self.inventory.reserve("a", {"mug": 5}, 10)
        self.clock.now += 9.5
        self.assertEqual(self.inventory.available("mug"), 0)
        self.clock.now += 0.5
        self.assertEqual(self.inventory.available("mug"), 5)
        with self.assertRaises(KeyError):
            self.inventory.confirm("a")

    def test_expired_key_can_be_reused_with_other_items(self):
        self.inventory.reserve("a", {"mug": 5}, 10)
        self.clock.now += 11
        self.inventory.reserve("a", {"cap": 1}, 10)
        self.assertEqual((self.inventory.available("mug"), self.inventory.available("cap")), (5, 0))

    def test_confirmed_sale_is_permanent(self):
        self.inventory.reserve("a", {"mug": 2}, 10)
        self.inventory.confirm("a")
        self.clock.now += 100
        self.inventory.confirm("a")
        self.assertEqual(self.inventory.available("mug"), 3)
        with self.assertRaises(ValueError):
            self.inventory.cancel("a")

    def test_repeating_reserve_after_confirm_does_not_sell_twice(self):
        self.inventory.reserve("a", {"mug": 2}, 10)
        self.inventory.confirm("a")
        self.clock.now += 100
        self.assertEqual(self.inventory.reserve("a", {"mug": 2}, 10), "a")
        self.assertEqual(self.inventory.available("mug"), 3)

    def test_cancel_is_harmless_when_there_is_nothing_to_cancel(self):
        self.inventory.cancel("missing")
        self.inventory.reserve("a", {"mug": 2}, 10)
        self.inventory.cancel("a")
        self.inventory.cancel("a")
        self.assertEqual(self.inventory.available("mug"), 5)
        with self.assertRaises(KeyError):
            self.inventory.confirm("a")

    def test_unknown_confirm(self):
        with self.assertRaises(KeyError):
            self.inventory.confirm("missing")

    def test_invalid_items(self):
        for items in ({}, {"mug": 0}, {"mug": -1}, {"mug": 1.5}, {"mug": "1"}, {"mug": True}):
            with self.subTest(items=items):
                with self.assertRaises(ValueError):
                    self.inventory.reserve("bad", items, 10)

    def test_threads_never_oversell(self):
        inventory = Inventory({"mug": 50})
        sold, barrier = [], threading.Barrier(40)

        def buy(number):
            barrier.wait()
            for attempt in range(5):
                try:
                    inventory.confirm(inventory.reserve(f"{number}-{attempt}", {"mug": 1}, 60))
                    sold.append(1)
                except OutOfStock:
                    pass

        threads = [threading.Thread(target=buy, args=(number,)) for number in range(40)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual((len(sold), inventory.available("mug")), (50, 0))


if __name__ == "__main__":
    unittest.main()
