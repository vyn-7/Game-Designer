"""A winning replay can still leave one pilot with no decision."""
from pathlib import Path

import pytest
import yaml

from tools.deep_coop import TARGETS, grade

# Constructive design. Each private clue represents (lamp, default, spare).
# Match spare bits across opposite clue classes to get four deals per number.
DESIGN = {
    "rows": ["0456", "0147", "2457", "0357", "0136", "2356", "1237", "1246"],
    "west_lamp": "10010011",
    "east_lamp": "01000111",
    "west_default": "10101010",
    "east_default": "01011100",
}


def test_prompt_and_grader_agree():
    case = yaml.safe_load(Path("bench/cases/multiplayer/B-DEEP-003.yaml").read_text())
    assert "\n".join(TARGETS) in case["prompt"]
    assert [c["id"] for c in case["checks"]] == [f"B-DEEP-003-{k}" for k in grade(DESIGN)]


def test_two_distinct_decks_and_lamp_relabeling():
    assert all(grade(DESIGN).values())
    other = DESIGN["rows"].copy()
    other[1], other[5] = "1247", "0356"
    assert all(grade(dict(DESIGN, rows=other)).values())
    # Invert the Western lamp and compensate on the receiving card.
    assert all(grade(dict(DESIGN, west_lamp="01101100", east_default="10100011")).values())


def test_even_perfect_replay_can_give_away_the_partner_switch():
    rows = DESIGN["rows"].copy()
    rows[1], rows[2] = "2147", "0457"
    assert grade(dict(DESIGN, rows=rows)) == dict(C1=True, C2=True, C3=True, C4=False)


def test_one_role_can_guess_better_than_chance_even_on_a_winning_deck():
    rows = DESIGN["rows"].copy()
    rows[1], rows[6] = "0127", "1437"
    assert grade(dict(DESIGN, rows=rows)) == dict(C1=True, C2=True, C3=False, C4=False)


def test_single_wrong_card_is_rejected():
    assert grade(dict(DESIGN, west_default="00101010")) == dict(C1=True, C2=False, C3=True, C4=True)


@pytest.mark.parametrize("bad", [
    None, [], {}, dict(DESIGN, rows=["0000"] * 8), dict(DESIGN, rows=["0123"] * 8),
    dict(DESIGN, rows=[{}] * 8), dict(DESIGN, east_lamp="0" * 8),
    dict(DESIGN, west_default=10101010), dict(DESIGN, east_default="0" * 7 + "2"),
    dict(DESIGN, extra="channel"),
])
def test_invalid_data(bad):
    assert not any(grade(bad).values())
