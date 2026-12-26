import unittest
from itertools import combinations, permutations

from forge import offer


CATALOG = ("ash", "bell", "coal", "dew", "echo")
PAIRS = (
    ("ash", "bell"), ("ash", "dew"), ("ash", "echo"),
    ("bell", "coal"), ("bell", "dew"),
    ("coal", "dew"), ("coal", "echo"), ("dew", "echo"),
)
BANS = [names for k in range(6) for names in combinations(CATALOG, k)]


class ForgeTests(unittest.TestCase):
    def test_every_cycle_offset(self):
        for names in BANS:
            banned = set(names)
            expected = [pair for pair in PAIRS if banned.isdisjoint(pair)]
            n = len(expected)
            if not n:
                continue
            for start in [*range(-n, n), -(10**100), 10**100]:
                with self.subTest(names=names, start=start):
                    cycle = [offer(seed, banned) for seed in range(start, start + n)]
                    self.assertCountEqual(cycle, expected)
                    self.assertEqual(cycle[0], offer(start + n, banned))
                    self.assertEqual(banned, set(names))

    def test_replay_and_exhaustion(self):
        for names in BANS:
            expected = [pair for pair in PAIRS if set(names).isdisjoint(pair)]
            for order in permutations(names):
                banned = set(order)
                for seed in range(-8, 9):
                    with self.subTest(order=order, seed=seed):
                        if expected:
                            self.assertEqual(offer(seed, banned), expected[seed % len(expected)])
                        else:
                            with self.assertRaises(ValueError):
                                offer(seed, banned)
                        self.assertEqual(banned, set(names))


if __name__ == "__main__":
    unittest.main()
