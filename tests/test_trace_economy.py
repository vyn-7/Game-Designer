"""Controls and near misses for the night ferry audit."""
from pathlib import Path
import re

import yaml

from tools.trace_economy import CIRCUITS, SERVICE, _cost, _prices, grade

VALID = dict(minima=[2, 1, 1, -1, 1, -1, 0, -2],
             causes={"011": ["ADCA", -1], "101": ["ABCA", -1], "110": ["ABDCA", 0]},
             add=[1, 0, 1, 0, 1, 0, 0, 0, 0, 0])


def test_published_wallet_traces_and_network():
    path = Path(__file__).resolve().parents[1] / "bench/cases/economy/B-TRACE-001.yaml"
    prompt = yaml.safe_load(path.read_text())["prompt"]
    rows = re.findall(r"^\s*([01]{3})\s+([A-E]+)\s+(\d+)$", prompt, re.M)
    assert len(rows) == 6
    for calendar, ports, end in rows:
        assert 20 - _cost(ports, _prices(calendar)) == int(end)
    assert SERVICE == {"ABC", "ADC", "ABDC", "ABEC"}
    assert {s for s in CIRCUITS if s[0] == min(s)} == {
        "ADA", "BCB", "ABCA", "ABDA", "ADCA", "BDCB", "BECB", "ABDCA", "ABECA"
    }


def test_multiple_repairs_rotated_and_nonminimum_witnesses():
    assert all(grade(VALID).values())
    causes = {"011": ["DCAD", -1], "101": ["ABECA", 0], "110": ["BDCAB", 0]}
    assert all(grade(dict(VALID, causes=causes, add=[0, 0, 2, 0, 0, 0, 0, 1, 0, 0])).values())


def test_fixing_both_triangles_leaves_a_free_detour():
    add = [0, 0, 2, 0, 0, 0, 0, 0, 0, 0]
    assert _cost("ABDCA", _prices("111", add)) == 0
    assert grade(dict(VALID, add=add)) == dict(C1=True, C2=True, C3=False, C4=True)


def test_eliminating_free_travel_breaks_the_ordinary_tie():
    add = [1, 0, 2, 0, 0, 0, 0, 0, 0, 0]
    assert grade(dict(VALID, add=add)) == dict(C1=True, C2=True, C3=True, C4=False)


def test_diagnosis_is_independent_of_repair():
    for wrong in (None, ["ABCA", -1], {"111": ["ABDCA", -2]},
                  {**VALID["causes"], "111": ["ABDCA", -2]},
                  {k: v for k, v in VALID["causes"].items() if k != "110"}):
        assert grade(dict(VALID, causes=wrong)) == dict(C1=True, C2=False, C3=True, C4=True)
    for pair in (None, [[], 0], ["ABDCA", False], ["ABCA", 0], ["ABDCABDCA", 0]):
        assert not grade(dict(VALID, causes={**VALID["causes"], "110": pair}))["C2"]
    for wrong in (None, [], [2, True, 1, -1, 1, -1, 0, -2], [2, 1, 1, -1, 1, -1, 1, -1]):
        assert grade(dict(VALID, minima=wrong)) == dict(C1=False, C2=True, C3=True, C4=True)


def test_invalid_shapes_and_surcharge_budget():
    for malformed in (None, [], {}, dict(VALID, extra=0)):
        assert not any(grade(malformed).values())
    for add in (None, [], [True] + VALID["add"][1:], [3] + [0] * 9, [1] * 10, [-1] * 10):
        assert grade(dict(VALID, add=add)) == dict(C1=True, C2=True, C3=False, C4=False)
