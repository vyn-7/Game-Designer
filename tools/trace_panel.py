"""Exhaustive lighthouse panel replay. The lit goal has no outgoing edges."""

ORIGINAL = [19, 16, 3, 22, 11, 9]
NEEDS = [0, 0, 2, 3, 8, 5]
LOGS = ["ABDFAD", "ADFEC", "ADFED", "ABDFEF", "ADFA", "ADFEDA"]


def graph(masks):
    return {s: {key: s ^ mask for key, mask, need in zip("ABCDEF", masks, NEEDS)
                if s != 31 and s & need == need} for s in range(32)}


def replay(edges, path):
    state = 0
    for button in path:
        state = edges[state].get(button)
        if state is None:
            break
    return state


def distances(edges, start):
    dist = {start: 0}
    queue = [start]
    for s in queue:
        for t in edges[s].values():
            if t not in dist:
                dist[t] = dist[s] + 1
                queue.append(t)
    return dist


def remaining(edges):
    reverse = {s: {} for s in edges}
    for s, row in edges.items():
        for t in row.values():
            reverse[t][s] = s
    return distances(reverse, 31)


def matches(items, expected):
    return (isinstance(items, list) and len(items) == len(expected)
            and all(type(x) is int for x in items) and set(items) == set(expected))


def grade(data):
    data = data if isinstance(data, dict) else {}
    edges = graph(ORIGINAL)
    reach = distances(edges, 0)
    bad = reach.keys() - remaining(edges).keys()
    lost = {i for i, log in enumerate(LOGS, 1) if replay(edges, log) in bad}
    path = data.get("path")
    witness = False
    if isinstance(path, str) and len(path) == min(reach[s] for s in bad):
        end = replay(edges, path)
        witness = end in bad and matches(data.get("closure"), distances(edges, end))

    masks = data.get("masks")
    depth = recovery = False
    if (isinstance(masks, list) and len(masks) == 6
            and all(type(x) is int and 0 < x < 32 for x in masks)):
        changes = [(a, b) for a, b in zip(ORIGINAL, masks) if a != b]
        if len(changes) == 1:
            a, b = changes[0]
            if a.bit_count() == b.bit_count() and (a ^ b).bit_count() == 2:
                edited = graph(masks)
                reach = distances(edited, 0)
                left = remaining(edited)
                depth = len(reach) >= 24 and 5 <= reach.get(31, 0) <= 8
                recovery = all(left.get(s, 10) <= 9 for s in reach)
    return {"C1": matches(data.get("lost"), lost), "C2": witness,
            "C3": depth, "C4": recovery}
