"""Enumerate legal designs or replay the rules behind the MEC answer keys."""
from itertools import combinations, permutations, product
from pathlib import Path

import yaml


def answers():
    # 1. Every move spends time, including the final bank.
    routes = []
    for count in range(8):
        for moves in product("DS", repeat=count):
            time = heat = cargo = 0
            for move in moves:
                heat = heat + 2 if move == "D" else 0
                cargo += move == "D"
                time += 3 if move == "D" else 2
                if heat > 4:
                    break
            else:
                if time + 2 <= 19:
                    routes.append((cargo, -(time + 2)))
    cargo, cost = max(routes)
    yield [cargo, -cost, routes.count((cargo, cost))]

    # 2. Strict advantage in every weather, excluding ties.
    rain, sun = [6, 3, 1, 2], [2, 5, 2, 1]
    yield [i+1 for i in range(4) if any(a > rain[i] and b > sun[i] for a, b in zip(rain, sun))]

    # 3. Separate the median timer from the worst path.
    lengths = [8+read+ride+4 for read in [3, 9] for ride in [28, 42]]
    yield [min(lengths), max(lengths), sum(n >= 60 for n in lengths)]

    # 4. Pairwise separation by sensor signatures.
    signatures = ["001", "010", "100", "110"]
    yield [sum(len({tuple(s[i] for i in sensors) for s in signatures}) == 4
               for sensors in combinations(range(3), n)) for n in [1, 2, 3]]

    # 5. Dispatch from the tick-start snapshot. Incoming jobs wait.
    stock, kiln, shipped = 3, 0, 0
    for _ in range(5):
        send = min(stock, 2, 3-kiln)
        fire = min(kiln, 1)
        stock, kiln, shipped = stock-send+1, kiln+send-fire, shipped+fire
    yield [stock, kiln, shipped]

    # 6. Search purchase dates including no investment.
    ledgers = []
    for buy in range(7):
        cash = 4
        for day in range(1, 7):
            if day == buy:
                cash -= 9
                if cash < 0:
                    break
            cash += 5 if buy and day >= buy else 2
        else:
            ledgers.append((cash, -buy))
    cash, buy = max(ledgers)
    yield [-buy, cash, cash - dict((b, c) for c, b in ledgers)[0]]

    # 7. Ledger with shared claim ids, spend remains separate.
    seen, money, overflow = set(), 7, 0
    for key, delta in [('A', 5), ('B', -4), ('A', 5), ('C', 3), ('B', -4)]:
        if key not in seen:
            seen.add(key)
            overflow += max(0, money + delta - 10)
            money = min(10, money + delta)
    yield [money, overflow, 5-len(seen)]

    # 8. Account for an indivisible bundle and a minimum reserve.
    builds = [(7*a+5*b, 23-6*a-4*b, a, b) for a,b in product(range(4), range(5))
              if 6*a+4*b <= 21 and a >= 1 and b >= 1]
    assert len([r for r in builds if r[:2] == max(builds)[:2]]) == 1
    yield list(max(builds))

    # 9. Sell-back exploitation across repeated cycles.
    proceeds = [2*(p - (p+9)//10) for p in range(1, 20)]
    yield [max(i+1 for i, x in enumerate(proceeds) if x <= 15), 4*(proceeds[9]-15)]

    # 10. Track leveling carry and irreversible spend.
    xp = rank = 0
    unlocks = []
    for i, gain in enumerate([6, 16, 4, 17, 12], 1):
        xp += gain
        while xp >= 8 + 3 * rank:
            xp -= 8 + 3 * rank
            rank += 1
            unlocks.append(i)
    yield unlocks + [xp]

    # 11. Count unique rotation classes of rune rings, not reflections.
    rings = {p for p in permutations("AABBC") if all(p[i] != p[i-1] for i in range(5))}
    yield [len(rings), len({min(p[i:]+p[:i] for i in range(5)) for p in rings})]

    # 12. Minimal failed seed witnesses for each guard.
    def path(seed):
        left = (seed*3+2) % 7
        right = (seed*2+1) % 7
        return left == right, abs(left-right) > 3
    failures = [path(i) for i in range(21)]
    yield [next(i for i, f in enumerate(failures) if f[k]) for k in range(2)] + [failures.count((False,False))]

    # 13. A one-way edge can strand the player without the key.
    def search(start):
        reached = {start}
        todo = [start]
        while todo:
            room, key = todo.pop()
            for nxt in {'S':'AB', 'A':'C','B':'C','C':'E','E':''}[room]:
                if nxt == 'E' and not key:
                    continue
                state = (nxt, key or nxt == 'A')
                if state not in reached:
                    reached.add(state)
                    todo.append(state)
        return reached
    states = search(('S', False))
    yield [len(states), sum(('E', True) not in search(s) for s in states)]

    # 14. Without replacement, order matters to conditional odds.
    outcomes = list(permutations("RNNNN", 3))
    yield [sum("R" in p for p in outcomes)*100//len(outcomes),
           sum(p[-1] == "R" for p in outcomes)*1000//sum("R" not in p[:2] for p in outcomes)]

    # 15. Enumerate all valid local tile sequences.
    chains = [''.join(p) for p in product("ABCD", repeat=5) if p[0]=='A' and p[-1]=='D'
              and all(b in dict(A='BC', B='AD', C='BD', D='C')[a] for a,b in zip(p,p[1:]))]
    yield [len(chains), sum("D" not in c[:-1] for c in chains)]

    # 16. Reject candidates before exhausting the retry limit.
    def generate(seed):
        for attempt in range(1, 4):
            seed = (seed * 5 + 3) % 16
            if seed <= 3:
                return attempt
        return 0
    tries = [generate(i) for i in range(16)]
    yield [tries.count(i) for i in (1,2,3,0)]

    # 17. Exact coverage of pairs across authored rooms.
    rooms = [{1,2,3}, {1,4}, {2,4}, {3,4}, {1,2,4}, {2,3,4}]
    covers = []
    for n in range(1,7):
        for chosen in combinations(range(6), n):
            if all(any({a,b} <= rooms[i] for i in chosen) for a,b in combinations(range(1,5),2)):
                covers.append(chosen)
    yield [len(covers[0]), sum(len(c)==len(covers[0]) for c in covers)]

    # 18. All three requirements must hold for the same observer.
    records = [(1,1,52), (1,0,38), (0,1,35), (1,1,61), (1,1,60)]
    passes = sum(a and b and t <= 60 for a,b,t in records)
    yield [passes, int(passes>=3), max(0,3-passes)]

    # 19. Branching story cost with merged scenes authored once.
    scenes = {p[:i] for p in product("LR",repeat=3) for i in range(4)}
    costs = [3*(len(scenes)+2)+8, 3*(len(scenes)+2)+8+2*8]
    yield [len(scenes)+2, *costs, max(0, costs[-1]-68)]

    # 20. Intersection of audience, platform and repeat-loop constraints.
    variants = [(1,120,1,2),(2,80,0,3),(3,90,1,2),(4,75,1,1)]
    feasible = [(i, t) for i,t,offline,choices in variants if offline and choices>=2 and 25+3*t<=300]
    assert len(feasible)==1
    i,t = feasible[0]
    yield [i,300-25-3*t]

    # 21. A meaningful distinction must survive both comparison titles.
    baseline = [{1,2,4},{2,3,4}]
    candidates = [{1,3},{2,5},{4,6},{5,6},{1,4}]
    novel = [features-set.union(*baseline) for features in candidates]
    yield [i+1 for i, delta in enumerate(novel) if delta and 2 in candidates[i]]


def test_mechanics_keys():
    cases = sorted(Path("bench/cases").glob("*/B-MEC-*.yaml"), key=lambda f: f.stem)
    assert len(cases) == 21
    for n, (file, expected) in enumerate(zip(cases, answers(), strict=True), 1):
        case = yaml.safe_load(file.read_text())
        assert case["id"] == f"B-MEC-{n:03}"
        assert case["expected"] == expected, case["id"]
