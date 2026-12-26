"""Replay both pilots' information sets for B-DEEP-003."""

from collections import Counter

TARGETS = (
    "11 11 00 11 10 00 01 10",
    "00 11 00 10 01 10 01 10",
    "10 00 10 00 11 01 01 00",
    "01 10 01 00 11 10 01 11",
    "10 01 10 11 11 00 00 00",
    "00 01 00 01 10 11 10 01",
    "10 00 11 10 10 11 11 01",
    "01 10 01 10 00 10 11 10",
)
CARDS = ("west_lamp", "east_lamp", "west_default", "east_default")


def _valid(data):
    if not isinstance(data, dict) or set(data) != {"rows", *CARDS}:
        return False
    for name in CARDS:
        card = data[name]
        if not isinstance(card, str) or len(card) != 8 or set(card) - set("01"):
            return False
        if name.endswith("lamp") and card.count("1") != 4:
            return False
    rows = data["rows"]
    if not isinstance(rows, list) or len(rows) != 8:
        return False
    for row in rows:
        if not isinstance(row, str) or len(row) != 4 or len(set(row)) != 4 or set(row) - set("01234567"):
            return False
    return Counter("".join(rows)) == Counter("01234567" * 4)


def grade(data):
    """C2–C4 are independently checked once C1 establishes a valid deal space."""
    if not _valid(data):
        return dict(C1=False, C2=False, C3=False, C4=False)

    correct = True
    before = Counter()
    after = Counter()
    for west, row in enumerate(data["rows"]):
        for east in map(int, row):
            targets = tuple(map(int, TARGETS[west].split()[east]))
            for side, local, incoming in (
                (0, west, int(data["east_lamp"][east])),
                (1, east, int(data["west_lamp"][west])),
            ):
                default = int(data[CARDS[2 + side]][local])
                if default ^ incoming != targets[side]:
                    correct = False
                # Signed counts cancel exactly when the two actions are equiprobable.
                before[side, local] += 2 * targets[side] - 1
                after[side, local, incoming] += 2 * targets[1 - side] - 1

    return dict(C1=True, C2=correct, C3=not any(before.values()), C4=not any(after.values()))
