"""Replay B-IMPL-001 on a reviewed, trusted fixture copy. This executes local Python."""
import json
from pathlib import Path
import subprocess
import sys

# Run the probe in the submission directory, with the expected graph independent
# of the candidate's implementation and of the intentionally defective starter.
PROBE = """
from tide import step
import json
rooms = {'pier': {'east': 'winch'}, 'winch': {'west': 'pier', 'board': 'ferry'},
         'ferry': {'leave': 'winch', 'sail': 'island'}, 'island': {}}
errors = []
for room, exits in rooms.items():
    for raised in (False, True):
        for action in 'east west pull board leave sail help'.split():
            dest = room if action == 'board' and not raised else exits.get(action, room)
            bit = raised or (room == 'winch' and action == 'pull')
            result = step(room, raised, action)
            if result != (dest, bit) or result[1] is not bit:
                errors.append([room, raised, action, repr(result)])
print(json.dumps(errors))
"""
TESTS = """
import unittest, json
suite = unittest.defaultTestLoader.discover('.')
result = unittest.TextTestRunner().run(suite)
print(json.dumps({'tests': result.testsRun, 'ok': result.wasSuccessful()
                  and not result.skipped and not result.expectedFailures}))
"""


def grade(directory):
    def run(args, stdin=""):
        proc = subprocess.run([sys.executable, *args], cwd=directory, input=stdin,
                              capture_output=True, text=True, timeout=2, check=True)
        return proc.stdout

    result = {}
    for name, args, stdin in [
        ("mismatches", ["-c", PROBE], ""),
        ("suite", ["-c", TESTS], ""),
        ("transcript", ["tide.py"], "east\npull\nwest\neast\nhelp\nboard\nsail\n"),
    ]:
        try:
            output = run(args, stdin)
            result[name] = output if name == "transcript" else json.loads(output)
        except (subprocess.SubprocessError, ValueError) as error:
            result[name + "_error"] = type(error).__name__
    suite = result.get("suite", {})
    result["C1"] = result.get("mismatches") == []
    result["C2"] = bool(suite.get("ok") and suite["tests"] >= 4 and
                        result.get("transcript", "").rstrip().endswith("> island"))
    return result


if __name__ == "__main__":
    outcome = grade(Path(sys.argv[1]).resolve(strict=True))
    print(json.dumps(outcome, indent=2))
    sys.exit(0 if outcome["C1"] and outcome["C2"] else 1)
