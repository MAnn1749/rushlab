import unittest
from rush import generate, simulate, compare


class RushTests(unittest.TestCase):
    def test_fifo(self):
        orders = [(0, 4), (0, 2), (1, 5), (2, 1)]
        self.assertEqual(simulate(orders, 2), [0, 0, 1, 2])

    def test_idle_reset(self):
        self.assertEqual(simulate([(0, 2), (10, 1)], 1), [0, 0])

    def test_percentile_and_boundary(self):
        row, = compare([[(0, 1)]*20], [1], 3)
        self.assertEqual(row, (1, 20, 9.5, 18, 20))

    def test_same_seed(self):
        self.assertEqual(list(generate(72, 90, 1)), list(generate(72, 90, 1)))

    def test_extra_capacity(self):
        for seed in range(30):
            orders = list(generate(90, 60, seed))
            self.assertTrue(all(a >= b for a, b in zip(simulate(orders, 2), simulate(orders, 3))))

    def test_invalid(self):
        for orders in [[(1, 2), (0, 2)], [(0, -1)], [(0, float("nan"))]]:
            with self.assertRaises(ValueError):
                simulate(orders, 1)
        with self.assertRaises(ValueError):
            list(compare([[]], [1], 3))
