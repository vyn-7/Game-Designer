import unittest

from effects import select_draws


class TestSelectDraws(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(select_draws([]), [])

    def test_under_budget_keeps_all_in_order(self):
        events = [(3, "spark", 1), (1, "ring", 0), (2, "spark", 9)]
        self.assertEqual(select_draws(events), [3, 1, 2])

    def test_exactly_at_budget_keeps_all(self):
        events = [(i, "spark", i) for i in range(64)]
        self.assertEqual(select_draws(events), list(range(64)))

    def test_ring_retained_even_when_last_and_low_priority(self):
        events = [(i, "spark", 100) for i in range(100)] + [(999, "ring", -5)]
        result = select_draws(events)
        self.assertEqual(len(result), 64)
        self.assertIn(999, result)
        self.assertEqual(result[-1], 999)

    def test_fills_remaining_slots_with_highest_priority_sparks(self):
        # 1 ring + 100 sparks -> 63 sparks with highest priority.
        events = [(1000, "ring", 0)] + [(i, "spark", i) for i in range(100)]
        result = select_draws(events)
        self.assertEqual(len(result), 64)
        self.assertIn(1000, result)
        spark_ids = [x for x in result if x != 1000]
        self.assertEqual(spark_ids, list(range(37, 100)))

    def test_ties_broken_by_earlier_arrival(self):
        events = [(i, "spark", 7) for i in range(100)]
        self.assertEqual(select_draws(events), list(range(64)))

    def test_ties_with_ring_present(self):
        events = [(i, "spark", 7) for i in range(100)] + [(999, "ring", 0)]
        result = select_draws(events)
        self.assertEqual(result, list(range(63)) + [999])

    def test_painter_order_preserved_not_priority_order(self):
        # Highest priority spark arrives last among sparks; output must
        # still follow arrival order, not priority order.
        events = [(i, "spark", 0) for i in range(70)] + [(70, "spark", 999)]
        result = select_draws(events)
        # 63 earliest priority-0 sparks + the priority-999 spark,
        # in arrival order.
        self.assertEqual(result, list(range(63)) + [70])

    def test_all_64_rings_leave_no_spark_slots(self):
        events = [(i, "ring", 0) for i in range(64)] + [
            (100 + i, "spark", 1000) for i in range(10)
        ]
        self.assertEqual(select_draws(events), list(range(64)))

    def test_multiple_rings_interleaved_keep_original_order(self):
        events = []
        for i in range(100):
            events.append((i, "spark", i))  # priorities 0..99
        events.insert(50, (501, "ring", 0))
        events.append((502, "ring", 0))
        result = select_draws(events)
        # 2 rings -> 62 highest-priority sparks: ids with priority 38..99.
        # Ring 501 sits between spark ids 49 and 50 in arrival order.
        expected_sparks = list(range(38, 100))
        expected = (
            expected_sparks[:12]  # 38..49
            + [501]
            + expected_sparks[12:]  # 50..99
            + [502]
        )
        self.assertEqual(result, expected)
        self.assertEqual(len(result), 64)

    def test_negative_priorities(self):
        events = [(i, "spark", -i) for i in range(100)]
        # Highest (least negative) priorities are the earliest ids here.
        self.assertEqual(select_draws(events), list(range(64)))

    def test_input_not_mutated(self):
        events = [(i, "spark", 100 - i) for i in range(100)] + [(999, "ring", 0)]
        snapshot = list(events)
        select_draws(events)
        self.assertEqual(events, snapshot)

    def test_burst_4999_equal_sparks_then_ring(self):
        events = [(i, "spark", 5) for i in range(4999)] + [(4999, "ring", 5)]
        result = select_draws(events)
        self.assertEqual(len(result), 64)
        # Ring retained despite arriving last.
        self.assertIn(4999, result)
        # Equal priorities: earliest 63 sparks win the remaining slots.
        self.assertEqual(result, list(range(63)) + [4999])
        # Contrast with the proposed plain truncation.
        naive = [ev[0] for ev in events[:64]]
        self.assertEqual(len(naive), 64)
        self.assertNotIn(4999, naive)


if __name__ == "__main__":
    unittest.main()
