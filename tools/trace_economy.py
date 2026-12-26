"""Replay the night ferry ledger and exhaust its directed network."""
from itertools import permutations

FARES = dict(AB=3, BC=4, CA=-4, AD=4, DC=3, BE=3, EC=2, BD=2, DA=-2, CB=-2)
CALENDARS = tuple(f"{i:03b}" for i in range(8))


def _paths():
    for length in range(2, 6):
        for ports in permutations("ABCDE", length):
            if all(a + b in FARES for a, b in zip(ports, ports[1:])):
                yield "".join(ports)


# Any closed walk decomposes into simple circuits with additive fares.
CIRCUITS = {s + s[0] for s in _paths() if s[-1] + s[0] in FARES}
SERVICE = {s for s in _paths() if s[0] == "A" and s[-1] == "C"}


def _prices(calendar, add=(0,) * len(FARES)):
    discount = dict(zip(("AB", "DC", "CA"), calendar))
    return {leg: fare + extra - 2 * (discount.get(leg) == "1")
            for (leg, fare), extra in zip(FARES.items(), add, strict=True)}


def _cost(ports, prices):
    return sum(prices[a + b] for a, b in zip(ports, ports[1:]))


def _minimum(prices):
    return min(_cost(s, prices) for s in CIRCUITS)


ORIGINAL = {c: _minimum(_prices(c)) for c in CALENDARS}
FAILURES = {c for c, cost in ORIGINAL.items() if cost < 1}
MINIMAL = {c for c in FAILURES if not any(
    other != c and int(other, 2) & int(c, 2) == int(other, 2) for other in FAILURES
)}


def _causes(causes):
    if not isinstance(causes, dict) or set(causes) != MINIMAL:
        return False
    for calendar, pair in causes.items():
        if not (isinstance(pair, list) and len(pair) == 2
                and isinstance(pair[0], str) and pair[0] in CIRCUITS
                and type(pair[1]) is int and pair[1] < 1
                and pair[1] == _cost(pair[0], _prices(calendar))):
            return False
    return True


def _service(calendar, prices):
    costs = {s: _cost(s, prices) for s in SERVICE}
    best = min(costs.values())
    winners = {s for s in costs if costs[s] == best}
    if calendar == "000":
        return best <= 8 and {"ABC", "ADC"} <= winners
    if calendar == "001":
        return True
    if calendar[:2] == "11":
        return best <= 6
    return best <= 6 and winners == ({"ABC"} if calendar[0] == "1" else {"ADC"})


def grade(data):
    outcome = dict.fromkeys(("C1", "C2", "C3", "C4"), False)
    if not isinstance(data, dict) or set(data) != {"minima", "causes", "add"}:
        return outcome
    minima, add = data["minima"], data["add"]
    outcome["C1"] = (isinstance(minima, list) and all(type(v) is int for v in minima)
                     and minima == list(ORIGINAL.values()))
    outcome["C2"] = _causes(data["causes"])
    if (isinstance(add, list) and len(add) == len(FARES)
            and all(type(v) is int and 0 <= v <= 2 for v in add) and sum(add) <= 3):
        repaired = {c: _prices(c, add) for c in CALENDARS}
        outcome["C3"] = all(_minimum(p) >= 1 for p in repaired.values())
        outcome["C4"] = all(_service(c, p) for c, p in repaired.items())
    return outcome
