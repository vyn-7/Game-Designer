from itertools import combinations

_CATALOG = ("ash", "bell", "coal", "dew", "echo")
_CONFLICTS = {("ash", "coal"), ("bell", "echo")}
_PAIRS = tuple(pair for pair in combinations(_CATALOG, 2) if pair not in _CONFLICTS)


def offer(seed, banned):
    """Return the pair for this visit or raise ValueError if the forge is exhausted."""
    legal = [(a, b) for a, b in _PAIRS if a not in banned and b not in banned]
    if not legal:
        raise ValueError("No legal perk pair remains")
    return legal[seed % len(legal)]
