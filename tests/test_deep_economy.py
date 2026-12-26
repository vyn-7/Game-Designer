"""Counterexamples for the forecast economy."""
from tools.deep_economy import grade


VALID = dict(pay=[1, 4, 7, 5, 2], best=[33, 36, 34, 33],
             routes=["DFDHDF", "DHDFDH", "DHDDFH", "DFDFHD"], fixed="DFDHDH", regret=10)


def test_multiple_pay_tables_and_tied_witnesses():
    assert all(grade(VALID).values())
    assert all(grade(dict(VALID, pay=[1, 5, 8, 4, 3], best=[33, 36, 33, 33],
                          routes=["FDHDFD", "DHDFDH", "DHFDFD", "DFDFHD"],
                          fixed="DFDFDH", regret=8)).values())


def test_tied_fishing_only_offshore_exploit():
    # FFDDFF scores 32 on the first forecast, tying the submitted mixed winner.
    outcome = grade(dict(VALID, pay=[1, 4, 6, 5, 2], best=[32, 34, 32, 32],
                         fixed="FDFFDF", regret=8))
    assert outcome == {"C1": True, "C2": True, "C3": False, "C4": True}


def test_profitable_autopilot_despite_diverse_optima():
    outcome = grade(dict(VALID, pay=[1, 5, 10, 2, 1], best=[32, 34, 33, 32],
                         routes=["DFDHDH", "DHDFDH", "DHDDFH", "HDDDHF"],
                         fixed="DFDHDH", regret=4))
    assert outcome == {"C1": True, "C2": True, "C3": True, "C4": False}


def test_broken_certificates():
    for invalid in (None, [], {}, dict(VALID, pay=[True, 4, 7, 5, 2]), dict(VALID, fixed=[])):
        assert not any(grade(invalid).values())
    assert not grade(dict(VALID, routes=["HHDDDD"] * 4))["C1"]
    assert not grade(dict(VALID, fixed="DDDDDD"))["C4"]
    assert not grade(dict(VALID, pay=[4, 9, 13, 5, 1]))["C2"]
