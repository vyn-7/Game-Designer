"""Deterministic generator for 7x9 key-and-bridge floors.

The walkable cells form a tree: a single induced spine
``S ... K ... D ... E`` plus dead-end branches that each attach to
exactly one existing walkable cell.  Because the walkable graph is a
tree, the route from ``S`` through ``K`` and ``D`` to ``E`` is the
unique legal escape route, so its length is unambiguous under any
breadth-first search order.  Generation uses a fixed attempt budget;
every candidate is validated before it is returned.
"""

from collections import deque
import random

ROWS = 7
COLS = 9
# North, east, south, west.
DIRS = ((-1, 0), (0, 1), (1, 0), (0, -1))
_SPECIALS = "SKDE"

_MAX_ATTEMPTS = 128
_MAX_WALK_TRIALS = 200


def _neighbours(row, col):
    for d_row, d_col in DIRS:
        n_row, n_col = row + d_row, col + d_col
        if 0 <= n_row < ROWS and 0 <= n_col < COLS:
            yield n_row, n_col


def _random_induced_walk(rng, cell_count):
    """Return a self-avoiding walk with no adjacency between
    non-consecutive cells, or ``None`` within the trial budget."""
    for _ in range(_MAX_WALK_TRIALS):
        start = (rng.randrange(ROWS), rng.randrange(COLS))
        walk = [start]
        seen = {start}
        while len(walk) < cell_count:
            tail = walk[-1]
            candidates = []
            for cell in _neighbours(*tail):
                if cell in seen:
                    continue
                # Induced: no walkable neighbour besides the tail, so
                # the spine can never shortcut or bypass itself.
                if any(nb in seen and nb != tail for nb in _neighbours(*cell)):
                    continue
                candidates.append(cell)
            if not candidates:
                break
            nxt = rng.choice(candidates)
            walk.append(nxt)
            seen.add(nxt)
        if len(walk) == cell_count:
            return walk
    return None


def _walkable_neighbours(grid, row, col):
    return [
        (n_row, n_col)
        for n_row, n_col in _neighbours(row, col)
        if grid[n_row][n_col] != "#"
    ]


def _add_branches(rng, grid):
    """Attach dead-end branches of length one or two cells.

    Each new cell is placed only where its sole walkable neighbour
    is its parent (and, for the second cell of a length-two branch,
    the first branch cell), preserving the tree structure.
    """
    for _ in range(rng.randint(4, 10)):
        chain_len = rng.choice((1, 1, 2))
        parents = [
            (r, c)
            for r in range(ROWS)
            for c in range(COLS)
            if grid[r][c] != "#"
        ]
        rng.shuffle(parents)
        placed = False
        for parent in parents:
            if placed:
                break
            dirs = list(DIRS)
            rng.shuffle(dirs)
            for d_row, d_col in dirs:
                row, col = parent[0] + d_row, parent[1] + d_col
                if not (0 <= row < ROWS and 0 <= col < COLS):
                    continue
                if grid[row][col] != "#":
                    continue
                if _walkable_neighbours(grid, row, col) != [parent]:
                    continue
                grid[row][col] = "."
                tip = (row, col)
                if chain_len == 2:
                    tip_dirs = list(DIRS)
                    rng.shuffle(tip_dirs)
                    for d2_row, d2_col in tip_dirs:
                        row2, col2 = tip[0] + d2_row, tip[1] + d2_col
                        if not (0 <= row2 < ROWS and 0 <= col2 < COLS):
                            continue
                        if grid[row2][col2] != "#":
                            continue
                        if _walkable_neighbours(grid, row2, col2) != [tip]:
                            continue
                        grid[row2][col2] = "."
                        break
                placed = True
                break


def _shortest_legal_steps(grid):
    """First shortest legal escape (steps) in N,E,S,W order, or None.

    State is ``(row, col, has_key)``; ``D`` may be entered only with
    the key, and stepping on ``K`` grants it permanently.
    """
    pos = {}
    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c] in _SPECIALS:
                pos[grid[r][c]] = (r, c)
    if set(pos) != set(_SPECIALS):
        return None
    start = (pos["S"][0], pos["S"][1], False)
    queue = deque([start])
    parent = {start: None}
    goal = None
    while queue:
        row, col, has_key = queue.popleft()
        if (row, col) == pos["E"] and has_key:
            goal = (row, col, has_key)
            break
        for d_row, d_col in DIRS:
            n_row, n_col = row + d_row, col + d_col
            if not (0 <= n_row < ROWS and 0 <= n_col < COLS):
                continue
            cell = grid[n_row][n_col]
            if cell == "#":
                continue
            if cell == "D" and not has_key:
                continue
            state = (n_row, n_col, has_key or cell == "K")
            if state in parent:
                continue
            parent[state] = (row, col, has_key, d_row, d_col)
            queue.append(state)
    if goal is None:
        return None
    steps = []
    state = goal
    while parent[state] is not None:
        row, col, has_key, d_row, d_col = parent[state]
        steps.append((d_row, d_col))
        state = (row, col, has_key)
    steps.reverse()
    return steps


def _reachable_without_d(grid):
    pos = {}
    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c] in _SPECIALS:
                pos[grid[r][c]] = (r, c)
    if set(pos) != set(_SPECIALS):
        return None, None
    seen = {pos["S"]}
    queue = deque([pos["S"]])
    while queue:
        row, col = queue.popleft()
        for n_row, n_col in _neighbours(row, col):
            cell = grid[n_row][n_col]
            if cell == "#" or cell == "D":
                continue
            if (n_row, n_col) not in seen:
                seen.add((n_row, n_col))
                queue.append((n_row, n_col))
    return seen, pos


def _is_valid(grid, spine_steps):
    if len(grid) != ROWS or any(len(row) != COLS for row in grid):
        return False
    if any(ch not in "#." + _SPECIALS for row in grid for ch in row):
        return False
    for special in _SPECIALS:
        if sum(row.count(special) for row in grid) != 1:
            return False
    without_d, pos = _reachable_without_d(grid)
    if without_d is None:
        return False
    if pos["K"] not in without_d or pos["E"] in without_d:
        return False
    walkable = {
        (r, c)
        for r in range(ROWS)
        for c in range(COLS)
        if grid[r][c] != "#"
    }
    # Every walkable cell must be reachable once D is unlocked; the
    # tree construction reaches the far side via K then D.
    queue = deque([pos["S"]])
    seen = {pos["S"]}
    while queue:
        row, col = queue.popleft()
        for n_row, n_col in _neighbours(row, col):
            if grid[n_row][n_col] == "#":
                continue
            if (n_row, n_col) not in seen:
                seen.add((n_row, n_col))
                queue.append((n_row, n_col))
    if seen != walkable:
        return False
    steps = _shortest_legal_steps(grid)
    # 13..17 moves also reads as 14..18 cells, inside 12..18 either way.
    return steps is not None and len(steps) == spine_steps and 12 <= len(steps) <= 18


def generate(seed):
    """Return a floor for ``seed`` as seven strings of nine characters."""
    rng = random.Random(0x5EED + int(seed) * 1_000_003)
    for _ in range(_MAX_ATTEMPTS):
        steps = rng.randint(13, 17)
        walk = _random_induced_walk(rng, steps + 1)
        if walk is None:
            continue
        key_index = rng.randint(2, steps - 4)
        bridge_index = rng.randint(key_index + 2, steps - 1)

        grid = [["#"] * COLS for _ in range(ROWS)]
        for row, col in walk:
            grid[row][col] = "."
        grid[walk[0][0]][walk[0][1]] = "S"
        grid[walk[key_index][0]][walk[key_index][1]] = "K"
        grid[walk[bridge_index][0]][walk[bridge_index][1]] = "D"
        grid[walk[-1][0]][walk[-1][1]] = "E"

        _add_branches(rng, grid)
        rows = ["".join(row) for row in grid]
        if _is_valid(rows, steps):
            return rows
    raise RuntimeError("no valid floor found within the generation budget")
