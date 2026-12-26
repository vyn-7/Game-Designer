"""Controls for memory, communication and public feedback in Glass Reef."""

import re
from pathlib import Path

import pytest
import yaml

from tools.trace_coop import DEBRIEF, TABLE, dive, grade

FIX = [
    "01011010", "10100101", "10011001", "01100110",
    "01101001", "10010110", "10101010", "01010101",
]
ANSWER = {
    "witness": {
        "forecast": 3, "digit": 7, "pitch": 0, "incoming": 1,
        "counts": [2, 0], "muted": [2, 2],
    },
    "known": [32, 32, 40, 32],
    "forgotten": [2048] * 4,
    "table": FIX,
}


def test_replays_match_rules():
    case = yaml.safe_load(Path("bench/cases/multiplayer/B-TRACE-003.yaml").read_text())
    assert "\n".join(TABLE) in case["prompt"]
    assert [c["id"] for c in case["checks"]] == [f"B-TRACE-003-{k}" for k in grade(ANSWER)]
    logs = re.findall(r"^([0-7])([0-7]) ([01]) ([01]{2}) ([01]{2})$", case["prompt"], re.M)
    assert len(logs) == 10
    for a, b, cue, signs, strikes in logs:
        assert dive(TABLE, DEBRIEF, int(a), int(b)) == (
            int(cue), tuple(map(int, signs)), tuple(map(int, strikes))
        )


def test_valid_repair_and_alternate_witness():
    assert all(grade(ANSWER).values())
    other = dict(ANSWER["witness"], digit=3, pitch=1, incoming=0, counts=[0, 2])
    assert all(grade(dict(ANSWER, witness=other)).values())


def test_balanced_bell_and_perfect_team_play_can_still_leak():
    assert grade(dict(ANSWER, table=list(TABLE))) == dict(C1=True, C2=True, C3=False, C4=True)


def test_muting_every_bell_discards_the_sound_design():
    assert grade({"table": ["00000000"] * 8}) == dict(C1=False, C2=False, C3=True, C4=False)


def test_too_many_edits_even_with_balanced_cues():
    assert grade({"table": ["01010101", "10101010"] * 4}) == dict(
        C1=False, C2=False, C3=True, C4=False
    )


def test_wrong_memory_control_does_not_invalidate_repair():
    result = grade(dict(ANSWER, forgotten=[2048, 2048, 2560, 2048]))
    assert result == dict(C1=True, C2=False, C3=True, C4=True)


@pytest.mark.parametrize("patch", [
    {"incoming": True}, {"digit": 8}, {"pitch": []}, {"counts": [2, False]},
    {"muted": [2, 0]}, {"forecast": 4}, {"forecast": 3.0}, {"incoming": None},
])
def test_invalid_or_wrong_witness(patch):
    result = grade(dict(ANSWER, witness={**ANSWER["witness"], **patch}))
    assert result == dict(C1=False, C2=True, C3=True, C4=True)


@pytest.mark.parametrize("bad", [None, [], {}, {"table": [1] * 8}, {"table": ["0" * 7] * 8},
                                  {"table": ["2" * 8] * 8}, {"witness": []}, {"known": {}}])
def test_malformed(bad):
    assert not any(grade(bad).values())
