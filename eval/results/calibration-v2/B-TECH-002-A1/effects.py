"""Select which combat effects to draw for one frame.

The frame budget is 64 draws. Every ring is retained; remaining slots
go to the highest-priority sparks, ties broken by earlier arrival.
Selected events are returned in their original painter order. Events
not selected are dropped for this frame, not deferred.
"""

FRAME_BUDGET = 64


def select_draws(events):
    """Return the ordered IDs to draw for one frame.

    Args:
        events: Sequence of ``(id, kind, priority)`` tuples in arrival
            (painter) order. ``kind`` is ``"ring"`` or ``"spark"``.
            At most 64 rings are present.

    Returns:
        List of selected event IDs in original order.
    """
    indexed = list(enumerate(events))

    rings = [(i, ev) for i, ev in indexed if ev[1] == "ring"]
    sparks = [(i, ev) for i, ev in indexed if ev[1] != "ring"]

    remaining = FRAME_BUDGET - len(rings)
    if remaining < 0:
        # Outside the stated contract (at most 64 rings); keep the
        # earliest rings so the budget still holds.
        selected = rings[:FRAME_BUDGET]
    elif remaining >= len(sparks):
        selected = rings + sparks
    else:
        # Highest priority first; earlier arrival wins ties.
        chosen_sparks = sorted(
            sparks, key=lambda item: (-item[1][2], item[0])
        )[:remaining]
        selected = rings + chosen_sparks

    selected.sort(key=lambda item: item[0])
    return [ev[0] for _, ev in selected]
