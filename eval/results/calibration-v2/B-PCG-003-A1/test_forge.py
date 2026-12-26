import itertools
import unittest

from forge import CATALOG, CONFLICTS, is_exhausted, legal_pairs, offer

# Independent restatement of the spec, used only by these tests.
CONFLICT_PAIRS = {frozenset(("ash", "coal")), frozenset(("bell", "echo"))}


def expected_pairs(banned):
    banned = set(banned)
    return [
        pair
        for pair in itertools.combinations(CATALOG, 2)
        if pair[0] not in banned
        and pair[1] not in banned
        and frozenset(pair) not in CONFLICT_PAIRS
    ]


def all_ban_sets():
    for size in range(len(CATALOG) + 1):
        for combo in itertools.combinations(CATALOG, size):
            yield set(combo)


class TestOfferBasics(unittest.TestCase):
    def test_no_bans_canonical_enumeration(self):
        self.assertEqual(
            [offer(seed, set()) for seed in range(8)],
            [
                ("ash", "bell"),
                ("ash", "dew"),
                ("ash", "echo"),
                ("bell", "coal"),
                ("bell", "dew"),
                ("coal", "dew"),
                ("coal", "echo"),
                ("dew", "echo"),
            ],
        )

    def test_result_shape_order_and_legality_for_all_ban_sets(self):
        index = {name: i for i, name in enumerate(CATALOG)}
        for banned in all_ban_sets():
            expected = expected_pairs(banned)
            if not expected:
                continue
            for seed in range(-2 * len(expected), 2 * len(expected)):
                with self.subTest(banned=banned, seed=seed):
                    result = offer(seed, banned)
                    self.assertIsInstance(result, tuple)
                    self.assertEqual(len(result), 2)
                    self.assertNotEqual(result[0], result[1])
                    self.assertLess(index[result[0]], index[result[1]])
                    self.assertNotIn(result[0], banned)
                    self.assertNotIn(result[1], banned)
                    self.assertNotIn(frozenset(result), CONFLICT_PAIRS)
                    self.assertIn(result, expected)

    def test_seed_modulo_mapping(self):
        for banned in all_ban_sets():
            expected = expected_pairs(banned)
            if not expected:
                continue
            for seed in (0, 1, -1, -7, 8, 10**30, -(10**30) + 3, 2**63, -(2**63)):
                with self.subTest(banned=banned, seed=seed):
                    self.assertEqual(offer(seed, banned), expected[seed % len(expected)])

    def test_deterministic_repeated_calls_and_no_mutation(self):
        banned = {"echo", "ash"}
        snapshot = set(banned)
        first = [offer(seed, banned) for seed in range(10)]
        second = [offer(seed, banned) for seed in range(10)]
        self.assertEqual(first, second)
        self.assertEqual(banned, snapshot)

    def test_set_recreation_order_irrelevant(self):
        names = ["ash", "dew"]
        variants = [
            set(names),
            set(reversed(names)),
            frozenset(names),
            set(sorted(names)),
            set(sorted(names, reverse=True)),
            list(names),  # any iterable of names, replayed in another order
            tuple(reversed(names)),
        ]
        expected = expected_pairs(set(names))
        for variant in variants:
            with self.subTest(variant=type(variant).__name__):
                self.assertEqual(
                    [offer(seed, variant) for seed in range(-5, 15)],
                    [expected[seed % len(expected)] for seed in range(-5, 15)],
                )
                self.assertEqual(legal_pairs(variant), tuple(expected))

    def test_legal_pairs_and_is_exhausted_helpers(self):
        self.assertEqual(legal_pairs(set()), tuple(expected_pairs(set())))
        self.assertFalse(is_exhausted(set()))
        self.assertFalse(is_exhausted({"ash", "bell", "coal"}))  # only dew+echo left? banned below
        self.assertTrue(is_exhausted({"bell", "coal", "dew", "echo"}))


class TestEnumerationWindows(unittest.TestCase):
    def test_any_n_consecutive_seeds_enumerate_each_pair_once(self):
        for banned in all_ban_sets():
            expected = expected_pairs(banned)
            n = len(expected)
            if n == 0:
                continue
            # Every window start over a generous range, including
            # negative and very large offsets.
            starts = list(range(-3 * n, 3 * n + 1)) + [10**20, -(10**20), 2**64]
            for start in starts:
                with self.subTest(banned=banned, start=start):
                    window = [offer(seed, banned) for seed in range(start, start + n)]
                    self.assertEqual(sorted(window), sorted(expected))
                    self.assertEqual(len(set(window)), n)

    def test_period_is_exactly_n(self):
        for banned in all_ban_sets():
            expected = expected_pairs(banned)
            n = len(expected)
            if n <= 1:
                continue
            for seed in range(0, 3 * n):
                self.assertEqual(offer(seed + n, banned), offer(seed, banned))
                self.assertEqual(offer(seed - n, banned), offer(seed, banned))


class TestExhaustion(unittest.TestCase):
    def test_exhausted_exactly_when_no_legal_pair(self):
        for banned in all_ban_sets():
            expected = expected_pairs(banned)
            with self.subTest(banned=banned):
                self.assertEqual(is_exhausted(banned), not expected)
                self.assertEqual(legal_pairs(banned), tuple(expected))
                if not expected:
                    for seed in (0, 1, -1, 10**25):
                        with self.assertRaises(ValueError):
                            offer(seed, banned)
                else:
                    self.assertIsInstance(offer(0, banned), tuple)

    def test_known_exhausted_examples(self):
        exhausted = [
            set(CATALOG),
            {"bell", "coal", "dew", "echo"},  # ash alone: no pair
            {"ash", "bell", "dew", "echo"},  # coal alone
            {"ash", "coal", "dew", "echo"},  # bell alone
            {"ash", "bell", "coal"},  # dew+echo is legal -> NOT exhausted (guard below)
        ]
        for banned in exhausted[:4]:
            with self.assertRaises(ValueError):
                offer(0, banned)
        # dew+echo remains, so this one must not raise.
        self.assertEqual(offer(0, exhausted[4]), ("dew", "echo"))
        # ash+coal both unbanned but they conflict, and everything else banned.
        with self.assertRaises(ValueError):
            offer(0, {"bell", "dew", "echo"})
        with self.assertRaises(ValueError):
            offer(0, {"ash", "coal", "bell", "dew"})  # echo alone remains


class TestValidation(unittest.TestCase):
    def test_unknown_banned_name_raises_value_error(self):
        for banned in ({"ash", "mystery"}, {"ASH"}, {""}, {1}, {None}, {"ash", 2}):
            with self.subTest(banned=banned):
                with self.assertRaises(ValueError):
                    offer(0, banned)

    def test_non_integer_seed_raises_type_error(self):
        for seed in ("0", 0.0, 1.5, None, True, False, [0], (0,)):
            with self.subTest(seed=seed):
                with self.assertRaises(TypeError):
                    offer(seed, set())

    def test_invalid_banned_type_raises_type_error(self):
        for banned in (None, "ash", b"ash", 3):
            with self.subTest(banned=banned):
                with self.assertRaises(TypeError):
                    offer(0, banned)

    def test_duplicates_in_iterable_banned_are_harmless(self):
        self.assertEqual(offer(0, ["ash", "ash", "bell"]), offer(0, {"ash", "bell"}))


if __name__ == "__main__":
    unittest.main()
