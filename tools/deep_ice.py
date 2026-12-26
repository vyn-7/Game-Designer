"""Evaluate a sliding puzzle over reachable stopping positions, including mistakes."""
from collections import deque

DIRECTIONS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def moves(grid, start, brake=True):
    for name, (dy, dx) in DIRECTIONS.items():
        y, x = start
        while 0 <= y+dy < 6 and 0 <= x+dx < 6 and grid[y+dy][x+dx] != "#":
            y, x = y+dy, x+dx
            if brake and grid[y][x] == "B":
                break
        if (y, x) != start:
            yield name, (y, x)


def distances(edges, start):
    result = {start: 0}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        for nxt in edges.get(cell, ()):
            if nxt not in result:
                result[nxt] = result[cell] + 1
                queue.append(nxt)
    return result


def analyze(grid):
    start, goal = (0, 0), (5, 5)
    reverse, bypass, disabled = {}, {}, {}
    for y, row in enumerate(grid):
        for x, tile in enumerate(row):
            if tile == "#":
                continue
            pos = y, x
            if pos == goal:
                continue
            bypass[pos] = []
            for _, dest in moves(grid, pos):
                reverse.setdefault(dest, []).append(pos)
                if grid[dest[0]][dest[1]] != "B":
                    bypass[pos].append(dest)
            disabled[pos] = [d for _, d in moves(grid, pos, False)]
    forward = {}
    for dest, origins in reverse.items():
        for pos in origins:
            forward.setdefault(pos, []).append(dest)
    reachable = distances(forward, start)
    recovery = distances(reverse, goal)
    return {
        "distance": reachable.get(goal),
        "openings": len(forward.get(start, [])),
        "bypass": goal in distances(bypass, start),
        "disabled_win": goal in distances(disabled, start),
        "stranded": sorted(reachable.keys() - recovery.keys()),
        "worst": max((recovery[p] for p in reachable if p in recovery), default=None),
    }


def grade(data):
    result = dict.fromkeys(("C1", "C2", "C3", "C4"), False)
    grid = data.get("grid") if isinstance(data, dict) else None
    if not (isinstance(grid, list) and len(grid) == 6 and all(
            isinstance(row, str) and len(row) == 6 and set(row) <= set(".#B") for row in grid)):
        return result
    cells = "".join(grid)
    if cells.count("B") != 1 or cells.count("#") != 8 or cells[0] != "." or cells[-1] != ".":
        return result
    info = analyze(grid)
    result["C1"] = info["openings"] == 2
    length = info["distance"]
    result["C2"] = length is not None and 7 <= length <= 10
    result["C3"] = length is not None and not (info["bypass"] or info["disabled_win"])
    result["C4"] = not info["stranded"] and info["worst"] <= 12
    return result
