import unittest

from tide import step


class TestLatchForever(unittest.TestCase):
    def test_latch_survives_walking_west_and_back_east(self):
        room, raised = step("winch", False, "pull")
        self.assertEqual((room, raised), ("winch", True))
        room, raised = step(room, raised, "west")
        self.assertEqual((room, raised), ("pier", True))
        room, raised = step(room, raised, "east")
        self.assertEqual((room, raised), ("winch", True))
        room, raised = step(room, raised, "board")
        self.assertEqual((room, raised), ("ferry", True))

    def test_latch_survives_help_invalid_command(self):
        room, raised = step("winch", False, "pull")
        self.assertEqual((room, raised), ("winch", True))
        room, raised = step(room, raised, "help")
        self.assertEqual((room, raised), ("winch", True))
        room, raised = step(room, raised, "board")
        self.assertEqual((room, raised), ("ferry", True))

    def test_invalid_commands_are_noops(self):
        for action in ("help", "xyzzy", "", "look", "pullx"):
            self.assertEqual(step("winch", True, action), ("winch", True))
            self.assertEqual(step("winch", False, action), ("winch", False))
            self.assertEqual(step("pier", True, action), ("pier", True))

    def test_boarding_requires_latch(self):
        self.assertEqual(step("winch", False, "board"), ("winch", False))
        # Boarding from ferry/island/other rooms does not move without exit.
        self.assertEqual(step("pier", False, "board"), ("pier", False))

    def test_pull_only_at_winch_and_latches_forever(self):
        self.assertEqual(step("pier", False, "pull"), ("pier", False))
        self.assertEqual(step("ferry", False, "pull"), ("ferry", False))
        room, raised = step("winch", False, "pull")
        self.assertTrue(raised)
        # No valid or invalid action un-latches it.
        for action in ("west", "east", "help", "board", "leave", "sail", "bogus"):
            room2, raised2 = step("winch", raised, action)
            self.assertTrue(raised2, action)

    def test_full_playable_path_to_island(self):
        room, raised = "pier", False
        for action in ("east", "pull", "west", "east", "help", "board", "sail"):
            room, raised = step(room, raised, action)
        self.assertEqual(room, "island")
        self.assertTrue(raised)


if __name__ == "__main__":
    unittest.main()
