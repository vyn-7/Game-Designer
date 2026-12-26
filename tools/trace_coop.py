"""Exact observations and optimal forecasts for Glass Reef."""

from collections import defaultdict
from itertools import product

TABLE = (
    "01011010",
    "10100101",
    "10010011",
    "01101100",
    "01101001",
    "10010110",
    "11001010",
    "00110101",
)
PAIRS = tuple(product(range(8), repeat=2))
DEBRIEF = (5, 3)


def dive(table, previous, a, b):
    pitch = int(table[previous[0] ^ a][previous[1] ^ b])
    signs = (a >> 2, b >> 2)
    strikes = (((a >> 1) & 1) ^ signs[1], ((b >> 1) & 1) ^ signs[0])
    return pitch, signs, strikes


def _groups(table, histories, *, mute=False):
    # Pool histories only when the previous debrief is unavailable.
    groups = [defaultdict(lambda: [0, 0]) for _ in range(4)]
    for previous in histories:
        for a, b in PAIRS:
            pitch, signs, strikes = dive(table, previous, a, b)
            for side, digit in enumerate((a, b)):
                cue = None if mute else pitch
                groups[side][digit, cue, None][strikes[side]] += 1
                groups[side + 2][digit, cue, signs[1 - side]][strikes[1 - side]] += 1
    return groups


def _scores(groups):
    return [sum(max(pair) for pair in group.values()) for group in groups]


KNOWN = _groups(TABLE, [DEBRIEF])
MUTED = _groups(TABLE, [DEBRIEF], mute=True)
FORGOTTEN = _scores(_groups(TABLE, PAIRS))


def _matches(answer, expected):
    return isinstance(answer, list) and all(type(n) is int for n in answer) and answer == expected


def _witness(w):
    if not isinstance(w, dict) or set(w) != {
        "forecast", "digit", "pitch", "incoming", "counts", "muted"
    }:
        return False
    f, digit, pitch, incoming = (w[k] for k in ("forecast", "digit", "pitch", "incoming"))
    if any(type(n) is not int for n in (f, digit, pitch)) or not 1 <= f <= 4:
        return False
    if incoming is not None and type(incoming) is not int:
        return False
    counts = KNOWN[f - 1].get((digit, pitch, incoming))
    if not counts or min(counts) != 0:
        return False
    muted = MUTED[f - 1][digit, None, incoming]
    return _matches(w["counts"], counts) and _matches(w["muted"], muted)


def _repair(table):
    if not isinstance(table, list) or len(table) != 8 or any(
        not isinstance(row, str) or len(row) != 8 or set(row) - set("01") for row in table
    ):
        return False, False
    edits = sum(a != b for a, b in zip("".join(TABLE), "".join(table)))
    preserved = edits <= 8 and all(row.count("1") == 4 for row in (*table, *zip(*table)))
    before = after = True
    for previous in PAIRS:
        scores = _scores(_groups(table, [previous]))
        before &= scores[:2] == [32, 32]
        after &= scores[2:] == [32, 32]
    return after, before and preserved


def grade(data):
    if not isinstance(data, dict) or set(data) - {"witness", "known", "forgotten", "table"}:
        return dict(C1=False, C2=False, C3=False, C4=False)
    after, preserved = _repair(data.get("table"))
    return dict(
        C1=_witness(data.get("witness")),
        C2=_matches(data.get("known"), _scores(KNOWN)) and _matches(data.get("forgotten"), FORGOTTEN),
        C3=after,
        C4=preserved,
    )
