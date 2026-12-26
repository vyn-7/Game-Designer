import pytest

from tools.deep_ice import analyze, grade


@pytest.mark.parametrize("rows,length,worst", [
    (["....##", "..B...", "...##.", ".....#", ".....#", ".##..."], 7, 8),
    (["..###.", ".#...#", "....B.", "......", "....##", "..#..."], 10, 11),
])
def test_two_distinct_solutions(rows, length, worst):
    assert all(grade({"grid": rows}).values())
    assert analyze(rows)["distance"] == length
    assert analyze(rows)["worst"] == worst


@pytest.mark.parametrize("rows,failed", [
    (["....#.", "#.....", ".###..", "...B..", "#....#", "..#..."], "C1"),
    (["..B..#", "....#.", "......", "..##..", "#.....", "..###."], "C2"),
    ([".B....", ".#....", "#..###", "......", "#.#...", "....#."], "C3"),
    (["...#.#", "....#.", "......", "#..B..", "#.#..#", "...#.."], "C4"),
])
def test_counterexamples(rows, failed):
    assert [k for k,v in grade({"grid": rows}).items() if not v] == [failed]
    if failed == "C3":
        assert not analyze(rows)["bypass"] and analyze(rows)["disabled_win"]
    if failed == "C4":
        assert analyze(rows)["stranded"] == [(5, 0), (5, 2)]


@pytest.mark.parametrize("data", [None, {}, {"grid": ["......"]*6}, {"grid": [True]*6}])
def test_invalid(data):
    assert not any(grade(data).values())


def test_slide_search_against_independent_fixed_point():
    """Trace rays in flat cell indices, then propagate winning states backwards."""
    import random

    rng = random.Random(504)
    for _ in range(150):
        tiles = ["."] * 36
        wall, *others = rng.sample(range(1, 35), 9)
        tiles[wall] = "B"
        for cell in others:
            tiles[cell] = "#"
        grid = ["".join(tiles[i:i+6]) for i in range(0, 36, 6)]
        info = analyze(grid)
        for enabled in (True, False):
            edges = {}
            for i, tile in enumerate(tiles):
                if tile == "#":
                    continue
                edges[i] = set()
                if i == 35:
                    continue
                for delta in (-6, 6, -1, 1):
                    j = i
                    while 0 <= j+delta < 36 and tiles[j+delta] != "#":
                        if abs(delta) == 1 and (j+delta)//6 != i//6:
                            break
                        j += delta
                        if enabled and tiles[j] == "B":
                            break
                    if i != j:
                        edges[i].add(j)
            wins = {35: 0}
            for depth in range(1, 36):
                additions = {i: depth for i, choices in edges.items()
                             if i not in wins and choices.intersection(wins)}
                if not additions:
                    break
                wins.update(additions)
            if not enabled:
                assert info["disabled_win"] == (0 in wins)
                continue
            assert info["distance"] == wins.get(0)
            for forbidden in (set(), {wall}):
                seen = {0}
                while True:
                    more = set.union(*(edges[i] for i in seen)) - forbidden - seen
                    if not more:
                        break
                    seen.update(more)
                if forbidden:
                    assert info["bypass"] == (35 in seen)
                else:
                    assert info["stranded"] == sorted(divmod(i, 6) for i in seen - wins.keys())
                    assert info["worst"] == max((wins[i] for i in seen if i in wins), default=None)
