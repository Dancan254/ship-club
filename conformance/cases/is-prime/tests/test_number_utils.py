import unittest

from src.number_utils import is_prime


class IsPrimeTest(unittest.TestCase):
    def test_integers_below_two_are_not_prime(self):
        for value in (-10, -1, 0, 1):
            with self.subTest(value=value):
                self.assertIs(is_prime(value), False)

    def test_small_primes(self):
        for value in (2, 3, 5, 7, 11, 97):
            with self.subTest(value=value):
                self.assertIs(is_prime(value), True)

    def test_composite_numbers(self):
        for value in (4, 9, 25, 91, 100):
            with self.subTest(value=value):
                self.assertIs(is_prime(value), False)


if __name__ == "__main__":
    unittest.main()
