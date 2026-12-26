import itertools
import unittest
from collections import Counter

from crops import rotate


def brute_force_possible(counts):
    """Independent oracle: enumerate distinct permutations for small n."""
    items = []
    for name in sorted(counts):
        items.extend([name] * counts[name])
    if len(items) < 2:
        return False
    for perm in set(itertools.permutations(items)):
        if all(perm[i] != perm[(i + 1) % len(perm)] for i in range(len(perm))):
            return True
    return False


class RotateTests(unittest.TestCase):
    def assertValidCircular(self, result, counts):
        self.assertIsInstance(result, list)
        self.assertEqual(Counter(result), Counter({k: v for k, v in counts.items() if v}))
        self.assertEqual(len(result), sum(counts.values()))
        n = len(result)
        self.assertGreaterEqual(n, 2)
        for i in range(n):
            self.assertNotEqual(
                result[i], result[(i + 1) % n], f"adjacent match at {i}: {result}"
            )

    # --- Reported freeze input -------------------------------------------
    def test_freeze_input_four_rye_three_beans_is_impossible(self):
        # Old shuffle-until-valid looped forever here: every rye needs a
        # distinct non-rye neighbour on the cycle, but only 3 beans exist.
        for seed in (0, 1, 42, -7, 10**6):
            with self.subTest(seed=seed):
                with self.assertRaises(ValueError):
                    rotate(seed, {"rye": 4, "beans": 3})

    def test_feasible_same_size_season(self):
        # Same total (7 plots) as the freeze report, but feasible.
        counts = {"rye": 3, "beans": 2, "wheat": 2}
        for seed in range(20):
            with self.subTest(seed=seed):
                self.assertValidCircular(rotate(seed, counts), counts)

    # --- Correctness against a brute-force oracle for small sizes -------
    def test_matches_brute_force_for_small_counts(self):
        names = ["a", "b", "c"]
        configs = []
        # All count triples (including zeros) with total 2..7.
        for total in range(2, 8):
            for a in range(total + 1):
                for b in range(total + 1 - a):
                    c = total - a - b
                    configs.append({"a": a, "b": b, "c": c})
        for counts in configs:
            present = sum(1 for v in counts.values() if v)
            if present == 0:
                continue
            expected = brute_force_possible(counts)
            for seed in (0, 3):
                with self.subTest(counts=counts, seed=seed):
                    if expected:
                        self.assertValidCircular(rotate(seed, counts), counts)
                    else:
                        with self.assertRaises(ValueError):
                            rotate(seed, counts)

    # --- Validity across feasible shapes and seeds -----------------------
    def test_valid_for_various_feasible_counts_and_seeds(self):
        feasible = [
            {"rye": 1, "beans": 1},
            {"rye": 2, "beans": 2},
            {"rye": 6, "beans": 6},
            {"rye": 1, "beans": 1, "wheat": 1},
            {"rye": 4, "beans": 4, "wheat": 4},
            {"rye": 5, "beans": 4, "wheat": 3},
            {"rye": 1, "beans": 5, "wheat": 6},
        ]
        for counts in feasible:
            for seed in range(10):
                with self.subTest(counts=counts, seed=seed):
                    self.assertValidCircular(rotate(seed, counts), counts)

    def test_impossible_counts_raise(self):
        impossible = [
            {"rye": 2},                       # single crop, n=2
            {"rye": 5},                       # single crop
            {"rye": 2, "beans": 0},           # single present crop
            {"rye": 3, "beans": 1},           # majority > n/2
            {"rye": 2, "beans": 1},           # 2 > 1
            {"rye": 7, "beans": 5},           # 7 > 6
            {"rye": 12, "beans": 0, "wheat": 0},
        ]
        for counts in impossible:
            with self.subTest(counts=counts):
                with self.assertRaises(ValueError):
                    rotate(0, counts)

    # --- Determinism ------------------------------------------------------
    def test_repeated_calls_agree(self):
        counts = {"rye": 3, "beans": 3, "wheat": 2}
        first = rotate(99, counts)
        for _ in range(5):
            self.assertEqual(rotate(99, counts), first)

    def test_result_independent_of_dict_order(self):
        a = rotate(7, {"rye": 3, "beans": 2, "wheat": 2})
        b = rotate(7, {"wheat": 2, "rye": 3, "beans": 2})
        self.assertEqual(a, b)

    def test_seed_varies_arrangement(self):
        counts = {"rye": 3, "beans": 3, "wheat": 3}
        results = {tuple(rotate(seed, counts)) for seed in range(20)}
        self.assertGreater(len(results), 1)

    def test_input_not_mutated(self):
        counts = {"rye": 3, "beans": 2, "wheat": 2}
        snapshot = dict(counts)
        rotate(5, counts)
        self.assertEqual(counts, snapshot)

    def test_zero_counts_contribute_nothing(self):
        result = rotate(0, {"rye": 2, "beans": 2, "wheat": 0})
        self.assertNotIn("wheat", result)
        self.assertValidCircular(result, {"rye": 2, "beans": 2, "wheat": 0})

    # --- Domain validation -------------------------------------------------
    def test_invalid_inputs_raise_value_error(self):
        bad_calls = [
            (0, {}),                                            # < 2 plots
            (0, {"rye": 1}),                                    # < 2 plots
            (0, {"rye": 1, "beans": 0}),                        # < 2 plots
            (0, {"rye": 0, "beans": 0}),                        # < 2 plots
            (0, {"rye": 13}),                                   # > 12 plots
            (0, {"rye": 6, "beans": 6, "wheat": 1}),            # 13 plots
            (0, {"a": 1, "b": 1, "c": 1, "d": 1}),              # > 3 names
            (0, {"rye": -1, "beans": 3}),                       # negative
            (0, {"rye": 2.0, "beans": 2}),                      # float count
            (0, {"rye": "2", "beans": 2}),                      # string count
            (0, {"rye": True, "beans": 2}),                     # bool count
            (0, {"rye": None, "beans": 2}),                     # None count
            (0, {"": 2, "beans": 2}),                           # empty name
            (0, {1: 2, "beans": 2}),                            # non-string name
            (0, None),                                          # not a dict
            (0, [("rye", 2)]),                                  # not a dict
            ("0", {"rye": 2, "beans": 2}),                      # string seed
            (1.5, {"rye": 2, "beans": 2}),                      # float seed
            (None, {"rye": 2, "beans": 2}),                     # None seed
            (True, {"rye": 2, "beans": 2}),                     # bool seed
        ]
        for seed, counts in bad_calls:
            with self.subTest(seed=seed, counts=counts):
                with self.assertRaises(ValueError):
                    rotate(seed, counts)


if __name__ == "__main__":
    unittest.main()
