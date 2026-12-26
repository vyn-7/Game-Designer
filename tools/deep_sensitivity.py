"""Post-screen design edits. Keep these diagnostics out of agent scores."""
from itertools import combinations, product
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import deep_coop, deep_economy, deep_encounter, deep_ice
from tools.deep_bench import verify

ARCHIVE = ROOT / "eval/results/calibration-v5"


def economy(base):
    # Recalculate the certificates so stale witness data never causes a failure.
    routes = list(deep_economy._legal_routes())
    for i, (lo, hi) in enumerate(deep_economy.BOUNDS):
        for n in range(lo, hi+1):
            pay = base["pay"].copy()
            if pay[i] == n:
                continue
            pay[i] = n
            table = {r: deep_economy._scores(r, pay) for r in routes}
            peaks = list(map(max, zip(*table.values())))
            witnesses = [max(routes, key=lambda r: (table[r][j], len(set(r)))) for j in range(4)]
            regrets = {r: max(p-v for p,v in zip(peaks, values)) for r,values in table.items()}
            fixed = min(routes, key=regrets.get)
            checks = deep_economy.grade(dict(pay=pay, routes=witnesses, best=peaks,
                                            fixed=fixed, regret=regrets[fixed]))
            yield checks, checks["C2"] and all(len(set(r)) == 3 for r in witnesses)


def encounter(base):
    for branch, i, delta in product("AB", range(2, 5), (-1, 1)):
        edited = {key: seq.copy() for key,seq in base.items()}
        edited[branch][i] += delta
        nominal = True
        for side, types in deep_encounter.BRANCHES.items():
            ready = 0
            for j, kind in enumerate(types):
                first, last, gap = deep_encounter.GUARDS[kind]
                press = edited[side][j]
                nominal &= (press >= max(ready, edited["cues"][j]+4)
                            and first <= edited["hits"][j]-press <= last)
                ready = press + gap
        yield deep_encounter.grade(edited), nominal


def coop(base):
    # Exchange destinations while preserving row and column marginals.
    rows = base["rows"]
    for i,j in combinations(range(8), 2):
        for left,right in product(rows[i], rows[j]):
            if left in rows[j] or right in rows[i]:
                continue
            altered = rows.copy()
            altered[i] = rows[i].replace(left, right)
            altered[j] = rows[j].replace(right, left)
            checks = deep_coop.grade(dict(base, rows=altered))
            yield checks, checks["C1"] and checks["C2"]


def ice(base):
    cells = "".join(base["grid"])
    for wall, target in product(range(36), range(1, 35)):
        if cells[wall] != "#" or cells[target] != ".":
            continue
        changed = list(cells)
        changed[wall], changed[target] = ".", "#"
        checks = deep_ice.grade({"grid": ["".join(changed[i:i+6]) for i in range(0,36,6)]})
        yield checks, checks["C1"] and checks["C2"]


def audit():
    verify()
    results = {}
    for i, mutate in enumerate((economy, encounter, coop, ice), 1):
        cid = f"B-DEEP-{i:03}"
        base = json.loads((ARCHIVE / cid / "A1.json").read_text())
        variants = list(mutate(base))
        shallow = [c for c, ok in variants if ok]
        results[cid] = dict(edits=len(variants), basic_pass=len(shallow),
                            hidden_failures=sum(not all(c.values()) for c in shallow),
                            full_pass=sum(all(c.values()) for c,_ in variants))
    return results


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
