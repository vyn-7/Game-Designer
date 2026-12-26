import unittest

from water import old_tick, tick


class BothModesMixin:
    def assert_both_modes(self, levels, expected):
        for reverse in (False, True):
            with self.subTest(levels=list(levels), reverse=reverse):
                self.assertEqual(tick(list(levels), reverse=reverse), expected)


class TestTick(BothModesMixin, unittest.TestCase):
    def test_failing_example_does_not_cascade(self):
        # Old forward loop: [2, 1, 0] -> [1, 1, 1] (arriving unit re-sends).
        # Correct: only plot 0 qualifies at tick start -> [1, 2, 0].
        self.assert_both_modes([2, 1, 0], [1, 2, 0])

    def test_old_loop_differs_on_failing_example(self):
        self.assertEqual(old_tick([2, 1, 0], reverse=False), [1, 1, 1])
        self.assertNotEqual(old_tick([2, 1, 0], reverse=False), [1, 2, 0])
        # Reverse happened to mask the bug for this input.
        self.assertEqual(old_tick([2, 1, 0], reverse=True), [1, 2, 0])

    def test_threshold_exactly_two(self):
        self.assert_both_modes([2, 0], [1, 1])
        self.assert_both_modes([1, 0], [1, 0])
        self.assert_both_modes([0, 0], [0, 0])
        self.assert_both_modes([3, 0], [2, 1])

    def test_last_plot_never_sends(self):
        self.assert_both_modes([0, 0, 5], [0, 0, 5])
        self.assert_both_modes([1, 2], [1, 2])
        self.assert_both_modes([5], [5])

    def test_empty_and_singleton(self):
        self.assert_both_modes([], [])
        self.assert_both_modes([0], [0])
        self.assert_both_modes([7], [7])

    def test_multiple_senders(self):
        # Plots 0 and 1 qualify at tick start; plot 2 receives but does not send.
        self.assert_both_modes([2, 2, 1], [1, 2, 2])
        self.assert_both_modes([2, 2, 2], [1, 2, 3])
        self.assert_both_modes([3, 1, 1, 0], [2, 2, 1, 0])

    def test_caller_list_untouched_and_new_list_returned(self):
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                levels = [2, 1, 0]
                result = tick(levels, reverse=reverse)
                self.assertEqual(levels, [2, 1, 0])
                self.assertIsNot(result, levels)
                self.assertEqual(result, [1, 2, 0])

    def test_conservation(self):
        cases = [
            [],
            [0],
            [5],
            [0, 0, 0],
            [2, 1, 0],
            [3, 1, 1, 0],
            [2, 2, 2, 2],
            [10, 0, 10, 0, 10],
            [1, 1, 1, 1],
        ]
        for levels in cases:
            for reverse in (False, True):
                with self.subTest(levels=levels, reverse=reverse):
                    self.assertEqual(sum(tick(list(levels), reverse=reverse)), sum(levels))

    def test_repeated_ticks(self):
        expected_sequence = [
            [3, 1, 1, 0],
            [2, 2, 1, 0],
            [1, 2, 2, 0],
            [1, 1, 2, 1],
            [1, 1, 1, 2],
            [1, 1, 1, 2],
        ]
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                levels = list(expected_sequence[0])
                seen = [list(levels)]
                for _ in range(len(expected_sequence) - 1):
                    levels = tick(levels, reverse=reverse)
                    seen.append(list(levels))
                self.assertEqual(seen, expected_sequence)

    def test_repeated_ticks_failing_example_path(self):
        # [2,1,0] needs two ticks to reach [1,1,1]; old forward did it in one.
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                after_one = tick([2, 1, 0], reverse=reverse)
                self.assertEqual(after_one, [1, 2, 0])
                after_two = tick(after_one, reverse=reverse)
                self.assertEqual(after_two, [1, 1, 1])
                self.assertEqual(tick(after_two, reverse=reverse), [1, 1, 1])

    def test_both_modes_agree(self):
        cases = [
            [2, 1, 0],
            [3, 1, 1, 0],
            [0, 2, 0, 2, 0],
            [5, 5, 5],
            [1, 0, 1, 0],
        ]
        for levels in cases:
            with self.subTest(levels=levels):
                self.assertEqual(
                    tick(list(levels), reverse=False),
                    tick(list(levels), reverse=True),
                )


if __name__ == "__main__":
    unittest.main()
