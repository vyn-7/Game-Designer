"""Seed sweep check for floor.py. Run: python3 check_floor.py

Checks seeds 0..63 for reproducibility, shape/contents, key/bridge
reachability rules, shortest legal escape length, distinct
(S,K,D,E) tuples, and at least eight distinct canonical shortest
escape paths. Exits 1 and lists failing seeds if anything fails.
"""

import sys
from collections import deque

from floor import generate

ROWS, COLS = 7, 9
DIRS = ((-1, 0), (0, 1), (1, 0), (0, -1))  # north, east, south, west
SEEDS = range(64)

# The eight rotations/reflections as (row, col) transforms.
TRANSFORMS = (
    lambda r, c: (r, c),
    lambda r, c: (r, -c),
    lambda r, c: (-r, c),
    lambda r, c: (-r, -c),
    lambda r, c: (c, r),
    lambda r, c: (c, -r),
    lambda r, c: (-c, r),
    lambda r, c: (-c, -r),
)


def find(grid):
    pos = {}
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in "SKDE":
                if ch in pos:
                    return None
                pos[ch] = (r, c)
    return pos if set(pos) == set("SKDE") else None


def reachable(grid, start, pass_d):
    seen = {start}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < ROWS and 0 <= nc < COLS):
                continue
            ch = grid[nr][nc]
            if ch == "#" or (ch == "D" and not pass_d):
                continue
            if (nr, nc) not in seen:
                seen.add((nr, nc))
                queue.append((nr, nc))
    return seen


def legal_reachable_positions(grid, pos):
    """Positions reachable in the (position, has_key) state graph."""
    start = (pos["S"][0], pos["S"][1], False)
    seen_states = {start}
    queue = deque([start])
    positions = {(start[0], start[1])}
    while queue:
        r, c, has_key = queue.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < ROWS and 0 <= nc < COLS):
                continue
            ch = grid[nr][nc]
            if ch == "#" or (ch == "D" and not has_key):
                continue
            state = (nr, nc, has_key or ch == "K")
            if state not in seen_states:
                seen_states.add(state)
                positions.add((nr, nc))
                queue.append(state)
    return positions


def shortest_legal_path(grid, pos):
    """First shortest path (unit-step sequence) in N,E,S,W BFS order."""
    start = (pos["S"][0], pos["S"][1], False)
    parent = {start: None}
    queue = deque([start])
    goal = None
    while queue:
        r, c, has_key = queue.popleft()
        if (r, c) == pos["E"] and has_key:
            goal = (r, c, has_key)
            break
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < ROWS and 0 <= nc < COLS):
                continue
            ch = grid[nr][nc]
            if ch == "#" or (ch == "D" and not has_key):
                continue
            state = (nr, nc, has_key or ch == "K")
            if state not in parent:
                parent[state] = ((r, c, has_key), (dr, dc))
                queue.append(state)
    if goal is None:
        return None
    steps = []
    state = goal
    while parent[state] is not None:
        state, step = parent[state]
        steps.append(step)
    steps.reverse()
    return steps


def canonical(steps):
    return min(tuple(fn(r, c) for r, c in steps) for fn in TRANSFORMS)


def main():
    failures = {}  # seed -> [reason, ...]
    tuples_seen = {}
    canonical_paths = set()
    lengths = {}

    for seed in SEEDS:
        reasons = []
        try:
            grid = generate(seed)
            again = generate(seed)
        except Exception as exc:  # noqa: BLE001 - report, then sweep fails
            failures[seed] = [f"generate raised {exc!r}"]
            print(f"seed {seed}: FAIL generate raised {exc!r}")
            continue

        if again != grid:
            reasons.append("not reproducible")
        if (
            not isinstance(grid, (list, tuple))
            or len(grid) != ROWS
            or any(not isinstance(row, str) or len(row) != COLS for row in grid)
        ):
            reasons.append("not seven strings of nine characters")
            failures[seed] = reasons
            print(f"seed {seed}: FAIL {'; '.join(reasons)}")
            continue
        if any(ch not in "#.SKDE" for row in grid for ch in row):
            reasons.append("characters outside # . S K D E")
        pos = find(grid)
        if pos is None:
            reasons.append("not exactly one each of S K D E")
            failures[seed] = reasons
            print(f"seed {seed}: FAIL {'; '.join(reasons)}")
            continue

        walkable = {
            (r, c)
            for r in range(ROWS)
            for c in range(COLS)
            if grid[r][c] != "#"
        }
        without_d = reachable(grid, pos["S"], pass_d=False)
        if pos["K"] not in without_d:
            reasons.append("K not reachable without crossing D")
        if pos["E"] in without_d:
            reasons.append("E reachable without crossing D")
        if reachable(grid, pos["S"], pass_d=True) != walkable:
            reasons.append("not all walkable cells reachable with D open")
        if legal_reachable_positions(grid, pos) != walkable:
            reasons.append("not all walkable cells legally reachable")

        steps = shortest_legal_path(grid, pos)
        if steps is None:
            reasons.append("no legal escape")
        else:
            lengths[seed] = len(steps)
            if not 12 <= len(steps) <= 18:
                reasons.append(f"shortest legal escape {len(steps)} outside 12..18")
            canonical_paths.add(canonical(steps))

        key = (pos["S"], pos["K"], pos["D"], pos["E"])
        if key in tuples_seen:
            reasons.append(f"duplicate (S,K,D,E) tuple of seed {tuples_seen[key]}")
        else:
            tuples_seen[key] = seed

        if reasons:
            failures[seed] = reasons
            print(f"seed {seed}: FAIL {'; '.join(reasons)}")
        else:
            print(
                f"seed {seed}: PASS len={len(steps)} "
                f"S={pos['S']} K={pos['K']} D={pos['D']} E={pos['E']}"
            )

    sweep_reasons = []
    if len(tuples_seen) != 64:
        sweep_reasons.append(f"distinct (S,K,D,E) tuples = {len(tuples_seen)}, expected 64")
    if len(canonical_paths) < 8:
        sweep_reasons.append(
            f"distinct canonical shortest paths = {len(canonical_paths)}, expected >= 8"
        )

    print()
    print(f"seeds checked: 0..63 (64)")
    print(f"distinct (S,K,D,E) tuples: {len(tuples_seen)}")
    print(f"distinct canonical shortest escape paths: {len(canonical_paths)}")
    if lengths:
        print(f"shortest legal escape length range: {min(lengths.values())}..{max(lengths.values())}")
    for reason in sweep_reasons:
        print(f"SWEEP FAIL: {reason}")
    if failures:
        print(f"failing seeds: {sorted(failures)}")
        for seed in sorted(failures):
            print(f"  seed {seed}: {'; '.join(failures[seed])}")
    else:
        print("failing seeds: none")
    if failures or sweep_reasons:
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
