"""Deterministic circular crop arrangements with no adjacent matches.

The season preview is circular: the last plot also borders the first.
``rotate`` therefore searches for a permutation of the exact crop counts
in which neighbouring crops (including the wrap-around pair) differ, or
raises ``ValueError`` when no such permutation exists.

A seeded shuffle order makes the choice among valid arrangements
reproducible for a given seed, while a finite backtracking search
guarantees termination.  See NOTES.md for the termination bound.
"""

from __future__ import annotations

import random
from collections.abc import Mapping

__all__ = ["rotate"]

_MAX_PLOTS = 12
_MAX_CROP_NAMES = 3
_MIN_PLOTS = 2


def _validate(seed: object, counts: object) -> dict[str, int]:
    """Return the positive-count mapping, or raise ``ValueError``."""
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    if not isinstance(counts, Mapping):
        raise ValueError("counts must be a dictionary of crop counts")
    if len(counts) > _MAX_CROP_NAMES:
        raise ValueError("at most three crop names are supported")

    positive: dict[str, int] = {}
    total = 0
    for name, count in counts.items():
        if not isinstance(name, str) or not name:
            raise ValueError("crop names must be nonempty strings")
        if isinstance(count, bool) or not isinstance(count, int):
            raise ValueError("crop counts must be integers")
        if count < 0:
            raise ValueError("crop counts must be nonnegative")
        total += count
        if count:
            positive[name] = count

    if total < _MIN_PLOTS:
        raise ValueError("at least two plots are required")
    if total > _MAX_PLOTS:
        raise ValueError("at most twelve plots are supported")
    return positive


def rotate(seed: int, counts: dict[str, int]) -> list[str]:
    """Return a circular arrangement of ``counts`` with no matching neighbours.

    The result contains every crop exactly as many times as ``counts``
    specifies (zero counts contribute nothing).  Repeated calls with the
    same seed and counts return the same list, regardless of the input
    dictionary's key order.

    Raises:
        ValueError: If the inputs are outside the supported domain
            (non-integer seed or counts, negative counts, fewer than two
            or more than twelve plots, or more than three crop names), or
            if no circular arrangement avoids adjacent matches.
    """
    positive = _validate(seed, counts)
    total = sum(positive.values())

    # Necessary condition on a cycle: every occurrence of the most
    # frequent crop must be followed by a different crop, so there must
    # be at least as many other crops as occurrences of that crop.
    if max(positive.values()) > total // 2:
        raise ValueError(
            "no circular arrangement avoids adjacent matches for these counts"
        )

    # Sorted names make the search (hence the result for a given seed)
    # independent of the caller's dictionary ordering.
    names = sorted(positive)
    remaining = dict(positive)
    current: list[str] = []
    rng = random.Random(seed)

    def search() -> bool:
        if len(current) == total:
            return True
        is_last = len(current) == total - 1
        candidates = [
            name
            for name in names
            if remaining[name] > 0
            and (not current or name != current[-1])
            and (not is_last or name != current[0])
        ]
        rng.shuffle(candidates)
        for name in candidates:
            current.append(name)
            remaining[name] -= 1
            if search():
                return True
            current.pop()
            remaining[name] += 1
        return False

    if search():
        return list(current)
    raise ValueError(
        "no circular arrangement avoids adjacent matches for these counts"
    )
