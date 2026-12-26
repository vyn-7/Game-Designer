"""Independent frame replay and adversarial controls for Salt Pier."""
import json
from itertools import product
from pathlib import Path

import pytest
import yaml

from tools.trace_combat import LOG, grade, predict

GOOD = dict(builds=["A", "B"], probes=[
    dict(row=[3, 1, 2, 1], outcomes={"A": "miss", "B": "block"}),
    dict(row=[3, 3, 1, 1], outcomes={"A": "block", "B": "miss"}),
], patch=dict(q=4, k=4, d=1, w=3))


def replay(build, row):
    a, s, f, hit = row
    ttl = 3 if build == "C" else 4
    for tick in range(-a, 0):
        if tick == -s:
            for _ in range(f):
                if build == "E" or (build == "B" and tick == -a):
                    return "miss"
                if build == "A":
                    ttl -= 1
        ttl -= 1
    return "block" if ttl >= 0 and hit in range(1, 3 if build == "D" else 4) else "miss"


def test_log_and_probe_space():
    case = Path(__file__).resolve().parents[1] / "bench/cases/technical/B-TRACE-002.yaml"
    prompt = yaml.safe_load(case.read_text())["prompt"]
    observations = [(tuple(json.loads(line.split()[0])), line.split()[1])
                    for line in prompt.splitlines() if line.strip().startswith("[")]
    assert observations == list(LOG)
    assert [b for b in "ABCDE" if all(replay(b, r) == v for r, v in observations)] == GOOD["builds"]
    for b, a, f, h in product("ABCDE", range(1, 7), range(7), range(1, 5)):
        for s in range(1, a + 1):
            row = [a, s, f, h]
            assert predict(b, row) == replay(b, row)


def test_solution_space():
    assert all(grade(GOOD).values())
    assert all(grade(dict(GOOD, builds=["B", "A"], probes=[
        dict(row=[4, 3, 2, 1], outcomes={"A": "miss", "B": "block"}),
        GOOD["probes"][1],
    ])).values())
    winners = []
    for q, k, d, w in product(range(1, 9), range(11), range(3), range(1, 6)):
        patch = dict(q=q, k=k, d=d, w=w)
        if all(grade(dict(GOOD, patch=patch)).values()):
            winners.append(patch)
    assert winners == [GOOD["patch"]]


@pytest.mark.parametrize("patch,coverage,safety", [
    (dict(k=0), False, True),       # wall age
    (dict(k=10), True, False),      # keeps taps through cinematics
    (dict(q=8), True, False),       # accepts stale active taps
    (dict(w=4), False, False),      # first hook covered, second starts too late
    (dict(w=2), False, True),
])
def test_repair_independent_of_diagnosis(patch, coverage, safety):
    assert grade(dict(GOOD, patch=GOOD["patch"] | patch)) == dict(
        C1=True, C2=True, C3=coverage, C4=safety)


@pytest.mark.parametrize("builds", [["A"], ["B", "A", "A"], ["B", {}], "AB", None])
def test_incomplete_or_invalid_diagnosis(builds):
    assert grade(dict(GOOD, builds=builds)) == dict(C1=False, C2=True, C3=True, C4=True)


@pytest.mark.parametrize("row", [[3, 3, 2, 1], [3, 1, 1, 1], [3, 3, 0, 1],
                                 [3, True, 2, 1], [3, 0, 2, 1], None])
def test_uncontrolled_or_invalid_probes(row):
    p, other = GOOD["probes"]
    assert grade(dict(GOOD, probes=[dict(p, row=row), other])) == dict(
        C1=True, C2=False, C3=True, C4=True)


def test_predictions_and_schema():
    p, other = GOOD["probes"]
    assert not grade(dict(GOOD, probes=[p, p]))["C2"]
    assert not grade(dict(GOOD, probes=[dict(p, outcomes=other["outcomes"]), other]))["C2"]
    for data in (None, [], dict(GOOD, extra=True), {}):
        assert not any(grade(data).values())
    for patch in (None, [], dict(GOOD["patch"], d=True), dict(GOOD["patch"], q=9)):
        assert grade(dict(GOOD, patch=patch)) == dict(C1=True, C2=True, C3=False, C4=False)
