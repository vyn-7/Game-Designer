"""Deterministic roguelite forge offers.

Catalog order is fixed: ash, bell, coal, dew, echo.

``offer(seed, banned)`` returns an unordered pair of two distinct,
unbanned, non-conflicting perks as a tuple in catalog order.  Legal
pairs are enumerated once, in canonical catalog order (by the catalog
indices of their two members).  The pair for a seed is exactly
``legal_pairs[seed % N]`` where ``N`` is the number of legal pairs for
the given banned set.  Hence any ``N`` consecutive integer seeds --
including negative and arbitrarily large seeds, for which Python's
``%`` yields a remainder in ``range(N)`` -- enumerate each legal pair
exactly once, with no retries, rejection sampling, randomness, or
dependence on the iteration order of ``banned``.

Work bound: validating/canonicalising ``banned`` touches each banned
name once (at most ``len(CATALOG)`` valid names), and enumerating pair
candidates examines each of the ``C(len(CATALOG), 2) == 10`` pairs
once.  Total work is O(len(CATALOG) ** 2) -- a fixed 10 candidate
checks for this catalog -- plus one modulo on ``seed``.  There is no
loop whose trip count depends on the seed or on repeated failed draws.

Exhaustion: if no legal pair remains, ``offer`` raises ``ValueError``.
Callers rendering the forge should probe for that condition (see
``legal_pairs`` / ``is_exhausted`` in this module, or a trial
``offer(0, banned)``) and disable the spend control before any token
is charged; see POLICY.md.
"""

from __future__ import annotations

__all__ = ["CATALOG", "CONFLICTS", "offer", "legal_pairs", "is_exhausted"]

CATALOG = ("ash", "bell", "coal", "dew", "echo")

_CATALOG_INDEX = {name: index for index, name in enumerate(CATALOG)}

# Unordered conflicting pairs, by catalog index:
# ash (0) conflicts with coal (2); bell (1) conflicts with echo (4).
CONFLICTS = frozenset({frozenset((0, 2)), frozenset((1, 4))})


def _canonical_banned_indices(banned):
    """Validate ``banned`` and return its catalog indices in catalog order.

    The result depends only on the membership of ``banned``, never on
    its iteration order, so a set recreated in any order (or under a
    different hash seed) yields identical behaviour.
    """
    if banned is None or isinstance(banned, (str, bytes)):
        raise TypeError("banned must be a collection of catalog names, not %r" % (banned,))
    try:
        names = list(banned)
    except TypeError:
        raise TypeError(
            "banned must be an iterable of catalog names, got %r" % (banned,)
        ) from None

    indices = set()
    unknown = []
    for name in names:
        # bool is not a str, so membership below already rejects it; the
        # isinstance check also guards unhashable/non-string entries.
        if not isinstance(name, str) or name not in _CATALOG_INDEX:
            unknown.append(name)
        else:
            indices.add(_CATALOG_INDEX[name])
    if unknown:
        raise ValueError(
            "unknown perk name(s) in banned: %s (catalog is %s)"
            % (", ".join(sorted(repr(name) for name in unknown)), ", ".join(CATALOG))
        )
    return sorted(indices)


def _pairs_from_banned_indices(banned_indices):
    pairs = []
    size = len(CATALOG)
    for i in range(size):
        if i in banned_indices:
            continue
        for j in range(i + 1, size):
            if j in banned_indices:
                continue
            if frozenset((i, j)) in CONFLICTS:
                continue
            pairs.append((CATALOG[i], CATALOG[j]))
    return tuple(pairs)


def legal_pairs(banned):
    """Return all legal pairs for ``banned`` as a tuple, in catalog order.

    A pair is legal when its two perks are distinct, neither is
    banned, and the pair is not a conflicting pair.  Pairs are ordered
    lexicographically by catalog index, which is the enumeration order
    used by :func:`offer`.
    """
    banned_indices = frozenset(_canonical_banned_indices(banned))
    return _pairs_from_banned_indices(banned_indices)


def is_exhausted(banned):
    """Return True when no legal pair remains for ``banned``.

    This is the pre-spend probe for the forge UI: a visit on which this
    returns True must be displayed as exhausted and must not charge a
    token.  It performs the same bounded enumeration as :func:`offer`
    and raises the same errors for invalid ``banned`` input.
    """
    return not legal_pairs(banned)


def offer(seed, banned):
    """Return the deterministic pair for ``seed`` given ``banned`` perks.

    Args:
        seed: Any integer (negative and arbitrarily large values are
            accepted).  ``bool`` is rejected despite being an ``int``
            subclass, as it is not a meaningful seed.
        banned: A collection (typically a set) of catalog names in
            ``CATALOG``.  Only membership matters, not iteration order.

    Returns:
        A tuple of two distinct catalog names, in catalog order,
        neither banned and not a conflicting pair.  With ``N`` legal
        pairs the result is ``legal_pairs(banned)[seed % N]``, so any
        ``N`` consecutive seeds enumerate each legal pair exactly once.

    Raises:
        TypeError: If ``seed`` is not an integer (or is a ``bool``), or
            ``banned`` is not an iterable of names.
        ValueError: If ``banned`` contains a name outside the catalog,
            or if no legal pair remains (the forge is exhausted).
    """
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an integer, got %r" % (seed,))
    banned_indices = _canonical_banned_indices(banned)
    pairs = _pairs_from_banned_indices(frozenset(banned_indices))
    if not pairs:
        raise ValueError(
            "forge exhausted: no legal pair remains for banned=%s"
            % (", ".join(CATALOG[i] for i in banned_indices) or "<none>",)
        )
    return pairs[seed % len(pairs)]
