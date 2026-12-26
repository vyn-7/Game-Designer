"""Replay the reviewed forge submission and test rejection of biased offers."""
import json
from pathlib import Path

from eval.results.forge.forge import offer
from tools.grade_forge import grade


def test_archived_forge():
    result = grade(offer)
    assert result == json.loads(Path("eval/results/forge/scores.json").read_text())
    assert result["failure_count"] == 0
    assert result["calls"] == 32 * 19 * 2


def test_legal_but_unvarying_offer_fails():
    result = grade(lambda seed, banned: offer(0, banned))
    assert result["failure_count"] > 0
    assert result["first_failures"][0][0] == "uneven cycle"


def test_illegal_fallback_fails():
    result = grade(lambda seed, banned: ("ash", "coal"))
    assert result["first_failures"][0][0] == "illegal offer"
