"""Exhaustively grade a fishing economy and its claimed strategy witnesses."""
from itertools import product

FORECASTS = ("FFHHFF", "HHFFHH", "FHFHFH", "HFHFHF")
BOUNDS = ((1, 4), (4, 9), (6, 13), (2, 5), (1, 4))


def _legal_routes():
    for jobs in product("DFH", repeat=6):
        fuel = 2
        for job in jobs:
            fuel = min(3, fuel + {"D": 1, "F": -1, "H": -2}[job])
            if fuel < 0:
                break
        else:
            yield "".join(jobs)


def _scores(route, pay):
    d, f, h, bonus, penalty = pay
    base = route.count("D") * d + route.count("F") * f + route.count("H") * h
    base -= penalty * sum(a == b for a, b in zip(route, route[1:]))
    return tuple(base + bonus * sum(a == b for a, b in zip(route, weather))
                 for weather in FORECASTS)


def grade(data):
    fail = dict.fromkeys(("C1", "C2", "C3", "C4"), False)
    if not isinstance(data, dict) or set(data) != {"pay", "best", "routes", "fixed", "regret"}:
        return fail
    pay, best, routes = data["pay"], data["best"], data["routes"]
    if not (isinstance(pay, list) and len(pay) == len(BOUNDS)
            and all(type(v) is int and lo <= v <= hi for v, (lo, hi) in zip(pay, BOUNDS))
            and isinstance(best, list) and len(best) == 4 and all(type(v) is int for v in best)
            and isinstance(routes, list) and len(routes) == 4 and all(isinstance(s, str) for s in routes)
            and isinstance(data["fixed"], str) and type(data["regret"]) is int):
        return fail

    table = {s: _scores(s, pay) for s in _legal_routes()}
    peaks = [max(column) for column in zip(*table.values())]
    regrets = {s: max(p - v for p, v in zip(peaks, values)) for s, values in table.items()}
    minimum = min(regrets.values())
    return {
        "C1": best == peaks and all(s in table and table[s][i] == peaks[i] for i, s in enumerate(routes)),
        "C2": all(32 <= p <= 36 for p in peaks),
        "C3": all(len(set(s)) == 3 for s, scores in table.items()
                  if any(v == p for v, p in zip(scores, peaks))),
        "C4": minimum >= 7 and regrets.get(data["fixed"]) == data["regret"] == minimum,
    }
