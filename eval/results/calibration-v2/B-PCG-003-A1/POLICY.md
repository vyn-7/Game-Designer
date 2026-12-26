# Forge exhaustion policy

## When the forge is exhausted

A forge visit is exhausted when no legal pair remains for the current
banned set: fewer than two unbanned perks, or the only unbanned perks
conflict with each other (ash–coal, bell–echo). In that state
`forge.offer(seed, banned)` raises `ValueError` for every seed;
`forge.is_exhausted(banned)` / `forge.legal_pairs(banned)` report the
same condition without needing a seed.

## Displaying exhaustion before a token is spent

1. **Probe before rendering the spend control.** When a visit is
   presented, check `is_exhausted(banned)` (or equivalently try
   `offer(0, banned)` and catch `ValueError`). If exhausted, render
   the forge as closed rather than offering the usual two perks:
   disable/grey out the spend-or-forge button and show a message such
   as "Forge exhausted — no legal pair remains" together with the
   player's current banned perks, so the reason is visible.
2. **Re-check at the moment of spending.** Bans can change between
   rendering and confirming, so re-probe immediately before charging.
   If the re-check fails, show the same exhausted display and charge
   nothing.
3. **Never charge on an exhausted forge.** No token is consumed, no
   perk is granted, and the visit does not silently fall through to
   another currency, a random unbanned perk, or an automatic unban.
   Those workarounds are explicitly out of policy: the only remedies
   are the normal between-visit ban changes, after which the next
   visit is probed again and reopens if a legal pair exists.

## Cost of the probe

The exhaustiveness check is the same bounded enumeration used to
produce an offer: at most 10 candidate pairs over the fixed
5-perk catalog are examined once each, plus one pass over the banned
names. There are no retries, no seed-dependent loops, and no
dependence on the iteration order of the banned set, so probing on
every render and again before spending is cheap and deterministic.
