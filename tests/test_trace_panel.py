from tools.trace_panel import LOGS, ORIGINAL, grade, graph, replay

ANSWER = dict(lost=[1, 3, 6], path="ADFED", closure=[1, 2, 17, 18],
              masks=[7, 16, 3, 22, 11, 9])


def test_sessions_and_terminal():
    edges = graph(ORIGINAL)
    assert [replay(edges, s) for s in LOGS] == [25, 4, 17, 30, 31, 2]
    assert replay(edges, 'ADFAA') is None
    assert replay(edges, 'D') is None


def test_panel_alternatives_and_independent_errors():
    assert all(grade(ANSWER).values())
    assert all(grade(dict(ANSWER, masks=[19, 16, 3, 7, 11, 9])).values())
    for change in [dict(path="ADFEDA"), dict(path="ADFAA"), dict(closure=[17]),
                   dict(closure=[True, 2, 17, 18]), dict(path=None)]:
        assert grade(dict(ANSWER, **change)) == dict(C1=True, C2=False, C3=True, C4=True)
    assert not grade(dict(ANSWER, lost=[1, 1, 3, 6]))["C1"]
    assert grade(dict(ANSWER, masks=[19, 16, 3, 14, 11, 9])) == dict(
        C1=True, C2=True, C3=True, C4=False)
    for masks in [ORIGINAL, [7, 16, 3, 7, 11, 9], [True]*6, [None], ""]:
        assert grade(dict(ANSWER, masks=masks)) == dict(C1=True, C2=True, C3=False, C4=False)


def test_every_single_wire_edit_against_forward_search():
    # Independent per-origin frontier expansion with explicit button availability.
    def spread(start, masks):
        seen = set()
        frontier = {start}
        costs = {}
        step = 0
        while frontier:
            seen.update(frontier)
            following = set()
            for s in frontier:
                costs[s] = step
                if s == 31:
                    continue
                enabled = [True, True, s & 2, s & 1 and s & 2, s & 8, s & 1 and s & 4]
                following.update(s ^ w for w, on in zip(masks, enabled) if on)
            frontier = following - seen
            step += 1
        return costs

    accepted = []
    for i, mask in enumerate(ORIGINAL):
        for old in (1, 2, 4, 8, 16):
            for new in (1, 2, 4, 8, 16):
                if not old & mask or new & mask:
                    continue
                masks = ORIGINAL.copy()
                masks[i] += new - old
                d = spread(0, masks)
                checks = grade(dict(ANSWER, masks=masks))
                assert checks["C3"] == (len(d) >= 24 and 5 <= d.get(31, 99) <= 8)
                assert checks["C4"] == all(spread(s, masks).get(31, 99) <= 9 for s in d)
                if all(checks.values()):
                    accepted.append(masks)
    assert len(accepted) == 4
