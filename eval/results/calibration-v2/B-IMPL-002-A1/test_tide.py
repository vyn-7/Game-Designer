import subprocess
import sys
import unittest
from pathlib import Path


def run_transcript(actions):
    result = subprocess.run(
        [sys.executable, "tide.py"],
        input="\n".join(actions) + "\n",
        text=True,
        capture_output=True,
        cwd=Path(__file__).resolve().parent,
    )
    return result


class TideTranscriptTests(unittest.TestCase):
    def assert_transcript(self, actions, expected_stdout):
        result = run_transcript(actions)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, expected_stdout)

    def test_undo_restores_full_state_including_raised_latch(self):
        # west resets the latch (winch/raised -> pier/lowered); undo must
        # restore winch/raised so that board can then succeed.
        self.assert_transcript(
            ["east", "pull", "west", "undo", "board", "sail"],
            "pier lowered\n"
            "> winch lowered\n"
            "> winch raised\n"
            "> pier lowered\n"
            "> rewound\n"
            "winch raised\n"
            "> ferry lowered\n"
            "> island\n",
        )

    def test_empty_undo_and_undo_clears_memory(self):
        # First undo has no memory (empty, state unchanged); after a
        # rewound, memory is cleared so the next undo is empty again.
        self.assert_transcript(
            ["undo", "east", "pull", "undo", "undo", "pull", "board", "sail"],
            "pier lowered\n"
            "> empty\n"
            "pier lowered\n"
            "> winch lowered\n"
            "> winch raised\n"
            "> rewound\n"
            "winch lowered\n"
            "> empty\n"
            "winch lowered\n"
            "> winch raised\n"
            "> ferry lowered\n"
            "> island\n",
        )

    def test_noop_does_not_overwrite_memory(self):
        # board while lowered and pull while already raised are no-ops;
        # neither overwrites the memory of the last state-changing move.
        self.assert_transcript(
            [
                "east",
                "board",
                "undo",
                "east",
                "pull",
                "pull",
                "undo",
                "pull",
                "board",
                "sail",
            ],
            "pier lowered\n"
            "> winch lowered\n"
            "> winch lowered\n"
            "> rewound\n"
            "pier lowered\n"
            "> winch lowered\n"
            "> winch raised\n"
            "> winch raised\n"
            "> rewound\n"
            "winch lowered\n"
            "> winch raised\n"
            "> ferry lowered\n"
            "> island\n",
        )


if __name__ == "__main__":
    unittest.main()
