"""Independent replay of facts transcribed from the two archived design answers."""
from itertools import product


def test_rescue_answer():
    def simulate(order, hull=3):
        saved = 0
        for choice in order:
            cost, load = {"R": (2, 3), "C": (0, 2), "W": (0, 0)}[choice]
            if cost > hull or (not hull and choice != "W"):
                return -1
            hull -= cost
            saved += load
        return saved

    scores = {"".join(order): simulate(order) for order in product("RCW", repeat=4)}
    best = max(scores.values())
    assert {s for s, value in scores.items() if value == best} == {"RCCC", "CRCC", "CCRC", "CCCR"}
    assert scores["RCCC"] + scores["CCCR"] == 2 * best == 18
    assert [simulate(a, 1) for a in "RCW"] == [-1, 2, 0]
    assert [simulate(a, 3) for a in "RCW"] == [3, 2, 0]


def test_cistern_answer_under_arrival_rule():
    edges = {"SK": 8, "KS": 8, "SR": 6, "RS": 6, "RB": 4, "BE": 6, "EB": 6, "BS": 10}

    def reachable(start):
        seen, todo = {start}, [start]
        while todo:
            room, key = todo.pop()
            for a, b in edges:
                if a != room or ("E" in (a, b) and not key):
                    continue
                state = (b, key or b == "K")
                if state not in seen:
                    seen.add(state)
                    todo.append(state)
        return seen

    states = reachable(("S", False))
    assert len(states) == 8
    assert ("K", False) not in states  # Ninth state in the v1 answer assumes a manual pickup.
    assert ("E", False) not in states
    assert all(("E", True) in reachable(state) for state in states)
    for path, seconds in [("SKSRBE", 16), ("SRBSKSRBE", 26)]:
        assert path.index("K") < path.index("E")
        assert sum(edges[a+b] for a, b in zip(path, path[1:])) == 2 * seconds <= 58
