"""An independent full-trace witness and targeted failures for B-DEEP-002."""
from itertools import product

import pytest

from tools.deep_encounter import grade

FIRST = dict(hits=[12, 20, 30, 39, 49], cues=[3, 11, 21, 30, 37],
             A=[7, 16, 26, 35, 45], B=[7, 16, 26, 36, 45])
SECOND = dict(hits=[12, 23, 32, 41, 49], cues=[0, 11, 23, 32, 37],
              A=[8, 17, 27, 36, 46], B=[8, 17, 27, 37, 46])


def survives(schedule, branch, delays, offsets):
    ready = 0
    heavies = {1, 3} if branch == "A" else {1, 2}
    for i, button in enumerate(schedule[branch]):
        registered = button + delays[i]
        if registered < ready:
            return False
        active = registered + (2 if i in heavies else 1)
        if schedule["hits"][i] + offsets[i] not in range(active, active + 6):
            return False
        ready = active + 7
    return True


@pytest.mark.parametrize("schedule", [FIRST, SECOND])
def test_distinct_winners(schedule):
    assert all(grade(schedule).values())
    for branch in "AB":
        for delays in product(range(2), repeat=5):
            for offsets in product(range(-1, 2), repeat=5):
                assert survives(schedule, branch, delays, offsets)


def test_nominal_success_can_trap_only_the_second_branch():
    bad = dict(FIRST, B=FIRST["A"])
    assert all(survives(bad, b, [0]*5, [0]*5) for b in "AB")
    assert not survives(bad, "B", [0, 0, 1, 0, 0], [0]*5)
    assert grade(bad) == dict(C1=True, C2=True, C3=True, C4=False)


def test_rejects_clairvoyance_and_crowded_cues():
    assert not grade(dict(SECOND, A=[7, 17, 27, 36, 46]))["C3"]
    assert not grade(dict(FIRST, cues=[0, 8, 18, 27, 37]))["C2"]
    assert not grade(dict(FIRST, hits=[12, 24, 27, 42, 49]))["C1"]


def test_late_press_can_miss_early_strike():
    bad = dict(FIRST, B=[7, 16, 26, 36, 47])
    assert survives(bad, "B", [0]*5, [0]*5)
    assert not survives(bad, "B", [0, 0, 0, 0, 1], [0, 0, 0, 0, -1])
    assert grade(bad) == dict(C1=True, C2=True, C3=False, C4=True)


@pytest.mark.parametrize("bad", [None, {}, [], dict(FIRST, A=[True]*5), dict(FIRST, B=[1.0]*5),
                                 dict(FIRST, cues=[]), dict(FIRST, extra=1)])
def test_bad_data(bad):
    assert not any(grade(bad).values())
