---
name: progression-economy
description: >-
  Designs and audits progression pacing, reward schedules, and currency economies
  as explicit faucet/sink/trading inventories with inflation and new-player
  affordability checks, idle/prestige curve patterns, and a paid-randomness
  guardrail. Use when tuning XP or level curves, reward cadence, currency
  generation or sinks, loot boxes, battle passes, or monetised rewards; when
  progression flattens, prices drift up, or quitting spikes follow reward-rate
  drops.
metadata:
  version: "0.1.1"
  status: candidate
  stage: preproduction,production,iteration,live_ops
  domains: [economy, motivation_progression, systems]
  requires: [core-loop-design]
---

# Progression and economy

## When to use

Activate for progression pacing, reward schedules, XP or level curves, currency faucets and sinks, trading economies, battle passes, and monetised or randomised rewards, and for auditing symptoms such as inflation, flat progression, grind walls, or quitting spikes after reward-rate drops. Requires `core-loop-design`: load it first when no loop spec exists, because schedules attach to loop activities. This skill is one routed module among at most ~3 per task. Do not use it for core-loop structure itself, level layout, or input feel.

## Inputs

Collect: the loop spec from `core-loop-design` (activities and cadences) or a minimal chain; the list of currencies and resources with persistence (per-session or account-persistent) and tradeability; session length targets; monetisation intent (none, cosmetic, or gameplay-affecting); platform and jurisdiction constraints for paid randomness; and live metrics where they exist (D1/D7/D30 retention, ARPPU, price histories). Project and task instructions take precedence over this skill's defaults; never hard-code deliverable paths and write outputs wherever the task specifies.

## Procedure

Scope gate. Run the full pass (steps 1 to 7) whenever a persistent currency, a tradeable resource, or monetisation exists. Run only the fallback (F1 to F3) for a single-currency tweak or a review note on a session-scoped economy, and state in the output which path was taken.

1. Inventory the economy [C-LOOP-009]: one row per resource naming its faucet (generation), its sinks (destruction), whether it is tradeable, and any zero-sum limit. For single-session zero-sum economies, record that inflation is rarely the binding constraint and skip step 3.
2. Attach a reward schedule to every loop activity [C-LOOP-008], chosen from this table:

   | Schedule | Response signature | Apply as |
   | --- | --- | --- |
   | variable-ratio | highest, steadiest response rate; no pre-reward pause | default for repeatable core actions, after the step 6 ethics check |
   | fixed-ratio | pre-reward pause that grows with the ratio | use when the pause itself is the feature (digestion, side-activity windows); raise ratios slowly or players quit |
   | interval | paces sessions but creates idle gaps | use for session pacing; manage the idle gaps it creates |

   Cover motivational dips with multiple concurrent activities so no single activity carries the whole reward flow, and never ship a sharp drop in reward rate: players read it as unfairness and quit [C-LOOP-008].
3. Inflation check [C-LOOP-009]: project faucet and sink rates across the content horizon and compare a new player's entry-loop affordability at t0 versus tN. Positive-sum economies drift prices up and price out new players; correct with negative-sum sinks (taxes, consumables, repair/burn costs) or capped generation. Small player populations fluctuate more; do not read market noise as trend.
4. For long-horizon numeric progression, apply the idle-genre pattern [C-LOOP-010]: exponential growth of both costs and rewards, short check-in sub-loops (log in, spend everything, leave), offline progress earning (which removes appointment timers), and prestige resets that sacrifice progress for permanent multipliers. A prestige cadence must restore early-loop growth measurably faster than the previous cycle's end.
5. Name the compulsion loop explicitly if one is added (anticipation -> action -> reward aimed at habit formation) and cap appointment timers at one session anchor; timers must not stack across every subsystem [C-LOOP-012].
6. Apply the paid-randomness guardrail [C-LOOP-011]: paid randomised rewards are gambling-adjacent. In the underlying survey (n=7,422, PLOS ONE 2018), loot-box spend tracked problem-gambling severity at eta2=0.054 while non-random in-game spend barely registered at eta2=0.004. Default designs away from unsolicited paid randomness: prefer deterministic purchases or earned randomness; where paid randomness ships anyway, disclose odds and record the jurisdiction's regulatory exposure.
7. In competitive loops, keep outcome uncertainty inside the pass (parity and comeback mechanics) so reward drops never coincide with hopeless matches [C-LOOP-004].

Lightweight fallback:

- F1. Name every faucet and sink of the touched currency in two lines [C-LOOP-009].
- F2. Compare new-player entry affordability at t0 versus tN for that currency [C-LOOP-009].
- F3. Check the touched activity's schedule for sharp reward-rate drops and unscheduled pauses [C-LOOP-008].

## Failure detection

| Symptom | Diagnosis |
| --- | --- |
| Quitting spikes after a patch that lowered or reset reward rate | sharp-drop rule violated [C-LOOP-008] |
| Grind-wall complaints under a rising XP curve | fixed-ratio pause growing with the ratio [C-LOOP-008] |
| Players idle at fixed intervals with nothing to do | interval-schedule idle gaps [C-LOOP-008] |
| Second-hand prices only drift up; new players cannot afford entry items | positive-sum inflation [C-LOOP-009] |
| Early game flat after a prestige reset | reset did not restore early-loop growth [C-LOOP-010] |
| Retention holds but sessions read as a chore list | appointment-timer stacking [C-LOOP-012] |
| A paid roll or crate ships without disclosed odds | gambling-adjacent exposure [C-LOOP-011] |

## Corrective actions

Condition -> action:

- Sharp reward-rate drop detected -> restore the prior rate or phase the transition across passes; do not ship the drop and compensate with messaging [C-LOOP-008].
- Inflation drift up -> add negative-sum sinks (taxes, consumables, repair/burn) or cap generation; do not fix it by raising newcomer faucet rates alone [C-LOOP-009].
- Fixed-ratio pause hurting retention -> schedule the pause as content (side activities, offline progress); do not raise the ratio faster [C-LOOP-008] [C-LOOP-010].
- Idle gaps -> add offline progress earning or a concurrent activity; do not lengthen the interval [C-LOOP-008] [C-LOOP-010].
- Paid randomness in the brief -> replace it with a deterministic purchase first; if randomness stays, disclose odds and record the ethics exposure [C-LOOP-011].
- Timers stacking across subsystems -> consolidate to one session anchor; do not add another timer [C-LOOP-012].
- Post-reset flatness -> re-tune the prestige multiplier so early-loop growth outruns the previous cycle's end; do not mask it with new content [C-LOOP-010].

## Outputs

An economy specification containing: the faucet/sink/trading table per resource with rates [C-LOOP-009]; a schedule annotation per loop activity (schedule type, pause handling, quitting condition) [C-LOOP-008]; the inflation projection with entry affordability at t0 versus tN and the chosen sink or cap [C-LOOP-009]; the progression curve spec with growth shape and prestige cadence where used [C-LOOP-010]; and the monetisation guardrail record (paid-randomness decision plus odds-disclosure status) [C-LOOP-011]. Write these wherever the task specifies; this skill fixes no paths.

## Verification

- Every resource row names at least one sink or an explicit zero-sum statement [C-LOOP-009].
- Entry affordability at tN is within the same budget as at t0, with both numbers recorded [C-LOOP-009].
- No activity ships a sharp reward-rate drop between consecutive passes [C-LOOP-008].
- Every paid randomised reward has disclosed odds or a deterministic replacement [C-LOOP-011].
- Where a prestige reset exists, early-loop growth after reset is measurably faster than the previous cycle's end on the curve itself [C-LOOP-010].
- Appointment timers map to one session anchor; no subsystem carries its own timer [C-LOOP-012].

## Failure recovery

- No retention or telemetry data: project the curves on paper, mark every pacing number as a hypothesis, and hand the check list to a playtest pass; do not claim the pacing is validated.
- No economy-simulation tooling: run the faucet/sink projection in a spreadsheet; the register lists Machinations-style simulation as an unprobed open question [C-LOOP-009].
- Playtest quitting not explained by ratio growth: re-derive the symptom from observed sessions before touching curves; the schedule rules are practitioner translations of animal-lab experiments, not game A/B results [C-LOOP-008].
- A jurisdiction bans disclosed-odds loot boxes: replace paid randomness with deterministic purchases; do not relabel the same mechanic [C-LOOP-011].

## Limitations

Practitioner-backed, not empirical law: reward-schedule effects are a practitioner translation of operant-conditioning findings with no published game A/B in the register [C-LOOP-008]; faucet/sink and inflation rules are economic heuristics whose equilibrium claims assume large player populations, not measurements from a live game in this register [C-LOOP-009]; the idle/prestige pattern rests on one genre's Kongregate production data (2013 to 2015) with a partially garbled transcript, and transplanting it into other genres is asserted, not validated [C-LOOP-010]. The loot-box link is correlational (gateway versus self-selection unresolved), self-report, a 2018 snapshot, and small in effect size (5.4 percent of variance) [C-LOOP-011]. The compulsion-loop framing is a practitioner simplification of behavioural psychology, contested in motivation literature this stream did not examine [C-LOOP-012].

## Evidence

Claim register: research/claims/LOOP.yaml (stream LOOP, verified 2026-12-25); synthesis: research/syntheses/LOOP.md. Inline ids C-LOOP-004, C-LOOP-008, C-LOOP-009, C-LOOP-010, C-LOOP-011, C-LOOP-012 resolve there with category, confidence, conditions, and limitations. C-LOOP-011 is the stream's empirically_supported anchor and C-LOOP-004 is benchmark_supported; the rest are professionally_documented or practitioner_heuristic. Status candidate per repo decisions D-003 and D-004; paired with/without evaluation not yet run.
