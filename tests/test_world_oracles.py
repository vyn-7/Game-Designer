"""Independent reference calculations for the world microbenchmarks."""
from itertools import combinations
from math import ceil
from pathlib import Path
from statistics import median

import yaml


def subsets(ids):
    for size in range(len(ids) + 1):
        yield from combinations(ids, size)


def key(n, answer):
    case_id = f"B-WORLD-{n:03d}"
    path, = Path("bench/cases").glob(f"*/{case_id}.yaml")
    case = yaml.safe_load(path.read_text())
    assert case["id"] == case_id
    assert all(type(v) is int for v in case["expected"])
    assert case["expected"] == answer, case_id


def test_level_oracles():
    # Scale ray heights by 30 to keep exact tangencies blocked.
    key(1, [next(h for h in range(31)
                 if all(eye * (30 - x) + h * x > 30 * roof for x, roof in [(6, 3), (18, 6)]))
            for eye in [1, 2]])
    edges = [launch + 9 + brake + offset for launch in [-2, 0]
             for brake in [0, 3] for offset in [-1, 1]] + [7, 13]
    key(2, [min(edges), max(edges), max(edges) - min(edges) - 6])
    trips = []
    for start in [1, 2, 15]:
        tram = next(t for t in range(10, 100, 20) if start + 7 <= t - 2)
        trips.append(min((start + 29, 1), (tram + 11, 2)))
    key(3, [*(t for t, _ in trips), sum(route == 1 for _, route in trips)])
    cost = [0, 4, 2, 3, 6, 2, 1]
    price, ids = min((sum(cost[i] for i in s), s) for s in subsets(range(1, 7))
                     if 6 not in s and {1, 2, 4, 5}.intersection(s) and {3, 4, 6}.intersection(s))
    key(4, [price, *ids])

    def evacuate(a, b, gate):
        exited = 0
        for second in range(1, 25):
            arrived = min(12, second * a) + min(12, second * b)
            exited = min(arrived, exited + gate)
            if exited == 24:
                return second

    best, option = min((evacuate(*caps), i) for i, caps in
                       enumerate([(8, 2, 5), (4, 4, 5), (4, 2, 10)], 1))
    key(5, [evacuate(4, 2, 5), option, best])


def test_multiplayer_oracles():
    opt = {1, 2, 3, 5}
    key(6, [sum(a in opt and {a, b} != {1, 3} and (a, b) not in {(1, 5), (2, 1)}
                for b in opt - {a}) for a in range(1, 6)])
    fired = []
    seen = set()
    last = -100
    for req, t in [(7, 0), (8, 40), (7, 100), (8, 110), (9, 111), (10, 200), (11, 211)]:
        if req not in seen and t - last >= 100:
            fired.append(req)
            last = t
        seen.add(req)
    key(7, fired)
    log = {n: (team, delta) for n, team, delta in
           [(42, 1, 3), (39, 0, 8), (41, 0, 2), (42, 1, 3), (44, 0, 5), (45, 1, 4)]}
    totals = [9, 6]
    seq = 41
    while seq in log:
        side, points = log[seq]
        totals[side] += points
        seq += 1
    key(8, [seq - 1, *totals, seq])
    seats, skill, ping = [0, 2, 2, 2, 1, 1], [0, 16, 13, 11, 9, 7], [0, 40, 65, 80, 48, 32]
    diff, _, ids = min((abs(2 * sum(skill[i] for i in s) - sum(skill)), max(ping[i] for i in s), s)
                       for s in subsets(range(1, 6)) if 1 in s and sum(seats[i] for i in s) == 4)
    key(9, [diff, *ids])
    votes = {i: v for i, v in [(1, 1), (2, 1), (3, 0), (4, 1), (8, 1), (5, 1), (3, 1), (2, 0)]
             if 1 <= i <= 7}
    need = ceil(7 * 2 / 3)
    yes = sum(votes.values())
    key(10, [need, yes, int(yes >= need)])


def test_horror_oracles():
    finish = 600 + 450 + 1200 + 350
    strike = next(t for t in range(2400, 5000, 200) if t - finish >= 100)
    key(11, [strike - 2400, strike - finish])
    priority = {8: 3, 21: 5, 33: 4, 45: 8, 55: 3, 66: 6, 81: 7}
    negative, times = min((-sum(priority[t] for t in s), s) for s in subsets(priority)
                          if all(not 40 <= t <= 50 for t in s)
                          and all(b - a >= 20 for a, b in zip(s, s[1:])))
    key(12, [-negative, *times])
    suspicion, active, changes = 3, False, []
    for tick, action in enumerate("NNSQSNSSQ", 1):
        suspicion = max(0, min(9, suspicion + {"N": 3, "Q": -1, "S": -2}[action]))
        new = suspicion > 2 if active else suspicion >= 7
        if active != new:
            changes.append(tick)
        active = new
    key(13, [*changes, suspicion])
    counts = []
    for mask in [False, True]:
        candidates = ["101", "110", "111", "001", "011"]
        for i, pulse in enumerate("111"):
            if not (mask and i == 1):
                candidates = [c for c in candidates if c[i] == pulse]
            counts.append(len(candidates))
    key(14, counts)


def test_observation_oracles():
    first = ["success", "help", "lost", "timeout", "success", "help"]
    valid = [event for event in first if event != "lost"]
    wins = valid.count("success")
    key(15, [wins, len(valid), len(first) - len(valid), 100 * wins // len(valid)])
    delta = [a - b for a, b in [(12, 10), (80, 20), (9, 12), (30, None), (None, 4), (15, 9)]
             if a is not None and b is not None]
    key(16, [len(delta), sum(d > 0 for d in delta), int(median(delta))])
    pooled, adjusted = [], []
    for a, b, c, d in [(8, 40, 36, 40), (24, 80, 19, 20)]:
        pooled.append(10000 * (a + c) // (b + d))
        adjusted.append(5000 * (a * d + c * b) // (b * d))
    key(17, pooled + adjusted)


def test_production_oracles():
    ends = [max(max(5 + 4 + delay, 10) + 2, 5 + 7) + 3 for delay in (0, 3)]
    key(18, [*ends, max(0, ends[1] - 16)])
    deps = {3: {1}, 4: {1, 2}, 5: {3}, 6: {4, 5}, 7: {2}, 8: {6, 7}}
    changed = {3}
    while True:
        following = changed | {k for k, inputs in deps.items() if inputs & changed}
        if following == changed:
            break
        changed = following
    pending = changed - {3}
    order = []
    while pending:
        order.append(min(k for k in pending if not deps[k] & pending))
        pending.remove(order[-1])
    key(19, order)
    jobs = {1: (2, 1, 3), 2: (3, 2, 6), 3: (2, 4, 8), 4: (1, 1, 4), 5: (2, 2, 5)}
    feasible = []
    for s in subsets(jobs):
        if (2 in s and 1 not in s) or {3, 4}.issubset(s):
            continue
        eng, art, value = [sum(jobs[i][k] for i in s) for k in range(3)]
        if eng <= 6 and art <= 5:
            feasible.append((-value, eng, s))
    neg, _, ids = min(feasible)
    key(20, [-neg, *ids])
    costs = [0, 5, 4, 6, 3, 2]
    kills = {1: {1, 2}, 2: {2, 3}, 3: {1, 3, 4}, 4: {4}, 5: {2}}
    time, _, ids = min((sum(costs[i] for i in s), len(s), s) for s in subsets(kills)
                       if set().union(*(kills[i] for i in s)) == {1, 2, 3, 4})
    key(21, [time, *ids])
