---
name: progression-economy
description: "Balance game XP, rewards, shop prices, and currencies. Use when leveling slows, grinding drags, gold inflates, or upgrades feel unaffordable. Covers loot curves, faucets, sinks, prestige, trading, and battle passes."
metadata:
  version: "0.3.0"
  status: candidate
  stage: preproduction,production,iteration,live_ops
  domains: [economy, motivation_progression, systems]
  requires: [core-loop-design]
---

# Progression and economy

Project instructions override defaults. Requires a core loop (`core-loop-design` first if none exists). For single-currency tweaks, run steps 1 and 3 only.

## Core bar

Every persistent currency needs explicit faucets and sinks so entry affordability stays healthy over time, reward pacing never drops off a cliff, and progression feels earned rather than chore-driven.

## When to use

Use for XP/level curves, upgrade pricing, loot tables, currency faucets/sinks, player trading, prestige/idle loops, battle passes, or diagnosing grind walls, runaway inflation, or post-patch quitting spikes.

## Workflow

1. **Inventory every resource.** For each currency/resource, list its **faucets** (sources), **sinks** (drains/consumables/repairs/taxes), persistence (run vs account), and whether it is tradeable or zero-sum.
2. **Match reward schedules to loop activities.**
   - **Variable-ratio:** steady engagement on repeatable core actions (never combine with unsolicited paid randomness).
   - **Fixed-ratio:** creates a post-reward pause that grows as the ratio rises—ramp XP/cost curves smoothly and pair pauses with side activities so players do not hit a grind wall.
   - **Interval:** paces sessions but creates idle gaps—bridge gaps with secondary goals or offline progress.
   - **No sharp reward-rate drops:** never slash reward rates abruptly between phases or patches; phase adjustments gradually.
3. **Audit inflation and entry affordability.** Run a fresh account and a veteran through the actual reward and purchase rules. At 12 coins earned and 4 spent on repairs per run, a 40-coin tool takes five runs from zero. A repair hike to 8 doubles that wait. If net income is nonpositive the purchase is unreachable through this route. Change the early repair bill or unlock cost and rerun both accounts. For variable payouts, inspect slow earners as well as the median. In trading systems, distinguish transfers from currency destroyed and track prices against newcomer earnings.
4. **Tune long-horizon curves and prestige.** For exponential/idle progression, pair growing costs and rewards with short spend-and-leave check-ins, offline earning (avoiding stacked appointment timers), and prestige resets whose permanent multipliers make early post-reset growth measurably faster than the prior cycle's end.
5. **Apply monetization and ethics guardrails.** Default away from paid randomized rewards (loot boxes/gacha) toward deterministic purchases or gameplay-earned randomness; if paid randomness is explicitly requested, require transparent odds disclosure and flag regulatory/jurisdiction review. Cap appointment timers at one session anchor.

## Anti-patterns

- **Runaway currency inflation** -> Add permanent negative-sum sinks or generation caps; do not try to fix inflation by raising newcomer faucets alone.
- **Abrupt reward-rate nerf or grind wall** -> Smooth the curve or phase changes over time; pair fixed-ratio pauses with concurrent goals.
- **Flat post-prestige reset** -> Increase early multiplier acceleration so the new cycle measurably outpaces the prior cycle's stall.
- **Unsolicited paid random boxes or stacked daily timers** -> Use deterministic rewards/purchases and at most one session timer anchor.

## Verification

- Every persistent resource names both faucets and sinks (or an explicit zero-sum rule), with early (`t0`) and late (`tN`) affordability checked.
- Test a purchase one coin short, exactly funded and retried after reload. Debit and grant together, once. Check time to the next upgrade on both sides of each tier change.
- Any paid randomized mechanic either has a deterministic alternative or explicit odds disclosure and jurisdiction notes.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
