"""Count repair tradeoffs after screening. Hold each archived diagnosis fixed."""
from importlib import import_module
from itertools import combinations, product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import trace_bench as bench
from tools.trace_panel import ORIGINAL

ARCHIVE = bench.ROOT / "eval/results/calibration-v6"


def candidates(cid, answer):
    if cid == "B-TRACE-001":
        for add in product(range(3), repeat=10):
            if sum(add) <= 3:
                yield dict(answer, add=list(add))
    elif cid == "B-TRACE-002":
        for q, k, d, w in product(range(1, 9), range(11), range(3), range(1, 6)):
            yield dict(answer, patch=dict(q=q, k=k, d=d, w=w))
    elif cid == "B-TRACE-003":
        # Sample a reproducible neighborhood of balanced tables, not every binary matrix.
        for i, j in combinations(range(8), 2):
            for rows in (True, False):
                table = list(answer["table"])
                if rows:
                    table[i], table[j] = table[j], table[i]
                else:
                    for r, row in enumerate(table):
                        cells = list(row)
                        cells[i], cells[j] = cells[j], cells[i]
                        table[r] = "".join(cells)
                yield dict(answer, table=table)
    elif cid == "B-TRACE-004":
        for i, mask in enumerate(ORIGINAL):
            for new in range(32):
                if mask.bit_count() == new.bit_count() and (mask ^ new).bit_count() == 2:
                    masks = ORIGINAL.copy()
                    masks[i] = new
                    yield dict(answer, masks=masks)


def audit():
    bench.verify()
    result = {}
    for cid, module in bench.MODULES.items():
        grade = import_module("tools." + module).grade
        answer = json.loads((ARCHIVE / cid / "A1.json").read_text())
        counts = dict(total=0, c3_only=0, c4_only=0, both=0, neither=0)
        seen = set()
        for candidate in candidates(cid, answer):
            key = json.dumps(candidate, sort_keys=True)
            if key in seen:
                continue
            seen.add(key)
            checks = grade(candidate)
            if not checks["C1"] or not checks["C2"]:
                raise ValueError(f"Diagnosis failed for {cid}")
            counts["total"] += 1
            counts[{(True, True): "both", (True, False): "c3_only",
                    (False, True): "c4_only", (False, False): "neither"}[
                        checks["C3"], checks["C4"]]] += 1
        result[cid] = counts
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
