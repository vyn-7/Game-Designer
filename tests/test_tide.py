"""Reproduce the archived B-IMPL-001 scores with separate submission directories."""
import json
from pathlib import Path

import pytest

from tools.grade_tide import grade

ARCHIVE = Path("eval/results/tide")
SCORES = json.loads((ARCHIVE / "scores.json").read_text())


def test_starter_detects_state_loss():
    outcome = grade("bench/fixtures/tide")
    assert outcome == SCORES["starter"]
    assert ["winch", True, "help", "('winch', False)"] in outcome["mismatches"]
    assert not outcome["C1"] and not outcome["C2"]


@pytest.mark.parametrize("arm", "ABCD")
def test_replay_repair(tmp_path, arm):
    (tmp_path / "tide.py").write_bytes((ARCHIVE / "repair.txt").read_bytes())
    (tmp_path / "test_tide.py").write_bytes((ARCHIVE / f"{arm}.tests.txt").read_bytes())
    outcome = grade(tmp_path)
    assert outcome == SCORES[arm]
    assert outcome["C1"] and outcome["C2"]
