---
name: horror-suspense-design
description: >-
  Designs and diagnoses horror and suspense in games: threat encounters, scare pacing and
  spacing, audio-first fear design, disempowerment with retained agency, coping and intensity
  options, VR presence factors, and replay-decay countermeasures. Use when creating or revising
  a horror game, mode, or level (monster and threat behavior, scare placement, dread
  verification) on any platform, including Roblox. Provides beat-sheet pacing, failure symptoms
  such as jump-scare spam, flat tension by minute ten, or players laughing at the monster, and
  evidence-ranked corrections. Not for non-horror encounter pacing or asymmetric multiplayer
  horror; no register claims cover those (see Limitations).
metadata:
  version: "0.1.1"
  status: candidate
  stage: "concept, preproduction, production, iteration"
  domains: [horror, game_feel]
  requires: []
---

# Horror and suspense design

Project and task instructions take precedence over this skill's defaults. This skill hard-codes
no deliverable paths; write artifacts where the project directs.

## When to use

Apply when the task is to design, implement, or revise fear and suspense in a game: threat
encounters and monster behavior, scare placement and pacing, horror audio or lighting passes,
disempowered player kits, horror playtest criteria, VR horror, or replayable horror content.
Covers flat-screen and VR, including Roblox implementations with current APIs. Do not use it for
general non-horror encounter pacing, for comedic spook content with no dread goal, or for
asymmetric multiplayer horror: no claim in any register covers player-versus-player fear
dynamics (see Limitations).

## Inputs

Collect before acting:

- The project's stated horror principles (theme, what dread-through-play should look like) and
  audience and rating constraints. Dread against stated principles, not generic fun, is the
  acceptance bar, and players will not report fear as fun mid-playtest [C-HORROR-020].
- Power-curve inventory: combat, weapons, movement, tools, resources, save system. Player
  mastery and engaging side systems consume the attention fear needs [C-HORROR-011,
  C-HORROR-012].
- Threat roster and behavior spec, including what the threat does off-screen [C-HORROR-014].
- Map topology and segment list, including save-point placement constraints [C-HORROR-013,
  C-HORROR-018].
- Audio and lighting capabilities of the target platform, and whether it is VR [C-HORROR-007,
  C-HORROR-010].
- For revisions: build access, playtest recordings or telemetry, and the specific complaint.

Lightweight fallback: when inputs are missing, proceed with the defaults below, record each
assumption in the output, and mark which verification steps the missing input disables.

## Procedure

1. **Dread contract.** Write 2-4 stated core principles as acceptance criteria (theme; what
   dread-through-play looks like: hiding, hesitation at thresholds, audible reactions). Every
   later check tests the build against these, not against generic fun [C-HORROR-020].
2. **Audience and coping layer.** Profile the audience: enjoyment of fright varies with empathy,
   sensation seeking, and demographics, so make intensity tunable and never gate core
   progression on maximum-fear content [C-HORROR-001]. Ship intensity options, honest content
   notes, and stop-anytime ergonomics as first-class features. Warning effects are
   audience-dependent: for adults, content information can raise fright; for children, priming
   about the feared object reduces fear [C-HORROR-019]. Frame fear as a safe, winnable challenge
   players can opt out of [C-HORROR-016].
3. **Power and attention audit.** Cut or deliberately weaken the fun systems that compete for
   attention (combat mastery, loot, dense puzzles); Frictional cut Amnesia's guns for this
   reason, and Dead Space's mastery arc is the canonical fear-killer. Keep the player
   underpowered: fragile health, limited and unreliable tools, few or no combat answers.
   Disempower mastery, not participation: playing rather than watching raises physiological
   arousal even when self-reported fear does not differ, so preserve decisions, movement, and
   actions [C-HORROR-011, C-HORROR-012, C-HORROR-013].
4. **Role and world.** Give the player a defined role so situations parse and NPCs can voice
   fear on the player's behalf; SOMA's speaking protagonist made events feel personal where a
   silent cipher distanced players [C-HORROR-015]. Keep the world readable and immediately
   believable, then audit it the way a streamer would break it: monster behavior stays
   consistent (if it enters a vent it must traverse it), and safe-spot exploits are
   release-blocking, because one glitch exposes a safe spot players can exploit to stop being afraid
   [C-HORROR-014].
5. **Threat encounters.** Build attachment before threat: contact with the character or thing at
   stake while it is safe. Then script encounters where survival feels possible but not likely.
   Treat the suspense curve as an ordering heuristic, not a number: some hope beats no hope, and
   both beat certainty [C-HORROR-002].
6. **Beat sheet.** For each level, schedule valleys, ramps, scares, and releases. Sequence every
   scripted scare as ramp, then surprise trigger, then startle, then release: arousal from
   unresolved threat carries over and intensifies the next beat (excitation transfer), and in a
   suspense state players felt fear only after a surprise [C-HORROR-003, C-HORROR-017]. Time
   stingers after prolonged quiet and use them rarely: the startle reflex potentiates under
   threat anticipation and its effect decays with repetition [C-HORROR-004]. Cut planned scares
   rather than stacking them, space them far apart, and give players quiet downtime; place save
   or repair stations so the run between them is one complete arc. Release must resolve the
   tension, not the plot: resolutions convert accumulated affect into relief, and unresolved
   plot beats can still be enjoyable [C-HORROR-005, C-HORROR-018, C-HORROR-003].
7. **Audio first, then lighting.** Run the sound pass before visual polish: long low ambient
   tones for unease, detailed threat sounds (which frighten where detailed monster visuals often
   do not), and a mix that drops ambience and raises threat and player sounds when danger is
   near but unseen; reserve music for punctuation [C-HORROR-007]. Then light for dread, not
   legibility: small pools of light with dark crossings between them, lights moving over
   irregular surfaces, low dynamic range, desaturated palettes, constrained views. Keep
   safety-critical UI readable: obscure the world, not the interaction affordances
   [C-HORROR-008].
8. **Vagueness pass.** Let players choose to enter danger (a dark tunnel you may enter, not
   must), keep core threat systems deliberately under-specified (three-state health, opaque
   sanity rules), and prefer hub-based open ordering where anxiety serves the design. Do not
   apply vagueness to basic controls or diegetic UI the player must operate [C-HORROR-013].
9. **Uncanny decisions, per character.** For monsters at the near-human band, target the
   uncanny: broken lip-sync and dead upper-face expressiveness measurably read as eerie. For
   sympathetic or mortal NPCs, err stylized: even expertly animated near-humans rated more
   uncanny than a real human [C-HORROR-009].
10. **Replay and desensitization countermeasures.** Assume fright decays with knowledge of the
    content: vary scare placement and timing between runs and change safe-seeming spaces. Expect
    the drop-off to be slower in VR [C-HORROR-006]. State plainly in the design that randomized
    scare placement as a countermeasure is this repository's hypothesis, not a tested rule.
11. **VR variant.** Presence is the multiplier: prioritize human factors (felt emotion,
    perceived agency, threats that react to the player) over raw technical realism, and expect
    first-play fright comparable to flat screens; VR's advantage is durability across repeat
    exposure [C-HORROR-010, C-HORROR-006].

Lightweight fallbacks: jam-scale scope runs steps 1, 3, 5, 6, and 7 only. Without playtest
access, deliver the checklist audit (step outputs plus the proxy list) and make no behavioral
claims. Without audio capability, still specify the minimum threat-cue set in the design so the
gap is visible.

## Failure detection

Concrete symptom, then diagnosis:

- Players laugh at the monster: it has become a game object. Either a fun system beat it
  (mastery) or it was shown too often or too completely [C-HORROR-011, C-HORROR-012].
- Tension flat by minute 10: no valleys and ramps; the level is constant threat or constant
  safety, so arousal never accumulates or never resolves [C-HORROR-003, C-HORROR-005].
- Jump-scare spam complaints, players numb after the first hour: density too high, stingers
  fired without silence, scares stacked in one area [C-HORROR-004, C-HORROR-005].
- Players speedrun corridors or optimize the fear away: an engaging system is consuming the
  attention budget [C-HORROR-011].
- Complaints that vague systems feel broken: vagueness crossed the clarity line [C-HORROR-013].
- Safe-spot exploit clips circulating: the world is exploitable [C-HORROR-014].
- Known scares bore on replay: knowledge erodes fright [C-HORROR-006].
- VR players report low fear or low presence: the realism budget went to dressing instead of
  threats that react to the player [C-HORROR-010].

Diagnose with observable proxies (hide frequency, hesitation at thresholds, audible reactions,
traversal speed, completion), not self-reported fun, which misleads mid-playtest
[C-HORROR-020].

## Corrective actions

Apply in this order, cheapest and most causal first, re-testing after each step:

1. Re-time scares after ramps and surprises; cut density; extend the silence before stingers
   [C-HORROR-004, C-HORROR-005, C-HORROR-017].
2. Restore valleys and release beats so arousal resolves instead of turning into dysphoria
   [C-HORROR-003].
3. Weaken or cut the fun system that outcompetes fear; reduce player power with explicit tool
   limits [C-HORROR-011, C-HORROR-012].
4. Re-attach stakes before the next threat: safe contact players care about [C-HORROR-002].
5. Fix exploit-class defects and treat them as release-blocking [C-HORROR-014].
6. Re-tune vagueness against the clarity line using playtest, in both directions [C-HORROR-013].
7. For replay decay: vary placement and timing between runs, and test the randomization
   hypothesis rather than assuming it works [C-HORROR-006].

Anti-pattern rules (condition, then rule):

- Scare scheduled by timer or uniform spacing: don't; schedule after a ramp and a surprise
  trigger [C-HORROR-017].
- Threat with certain death or guaranteed safety: don't; keep the odds visibly uncertain
  [C-HORROR-002].
- Full-power combat plus a dread goal: don't accrete; decide the horror/action mix consciously
  and weaken mastery [C-HORROR-011, C-HORROR-012].
- Vague basic controls: don't; vagueness belongs to threat systems, never to affordances
  [C-HORROR-013].
- Detailed monster model as the main fear channel: don't; audio and sound-led reveals carry
  fear [C-HORROR-007].
- Sympathetic NPC at the near-human band: don't; go stylized [C-HORROR-009].
- Iterating horror with find-the-fun: don't; test against the stated dread contract
  [C-HORROR-020].

## Outputs

A horror design packet or revision note containing: the dread contract; the beat sheet (valleys,
ramps, scares, releases, save valves, with inter-scare spacing stated as a design target to
test, not a law); threat-encounter specs (attachment setup, odds feel, surprise triggers,
stinger timing); audio and lighting pass notes; the power and attention audit decisions with
reasons; uncanny decisions per character; the coping and intensity options list with content
notes; the replay-variation plan; and the observable-proxy checklist for playtests. Place
artifacts where the project directs; this skill fixes no paths.

## Verification

- Every scripted scare traces to a preceding ramp and surprise trigger in the beat sheet
  [C-HORROR-017, C-HORROR-003].
- Stinger count is small and each follows prolonged quiet [C-HORROR-004, C-HORROR-005].
- The exploit audit ran on a sandbox build and its top findings are fixed or accepted in writing
  [C-HORROR-014].
- Playtest records the proxies: hide frequency, hesitation, audible reactions, completion rates
  [C-HORROR-020].
- Coping options, content notes, and stop-anytime ergonomics exist and function [C-HORROR-019,
  C-HORROR-016].
- Dread itself is a subjective, rubric-graded dimension: score it by human review or playtest
  observation, never by an automated proxy alone. Where behavioral proxies are needed, treat the
  H1-H5 measures in research/syntheses/HORROR.md as hypotheses to test, not established effects.

## Failure recovery

- A corrective action did not move the proxies: record the negative result with the build state,
  revert to the previous documented approach, and flag the claim involved for register revision.
  Do not keep a rule that failed and do not hide the failure.
- Evidence contradicts a default (for example, cutting scares did not raise dread): treat it as
  a finding, re-diagnose from symptoms, and note the contradiction for the synthesis.
- A required capability is missing (no audio designer, no VR hardware): use the lightweight
  fallback, record the limitation, and make no fear claims about the untested channel.
- Fear never lands even after the corrective order: revisit the audience step and the core
  promise; the project may be an action-horror hybrid, which is a choice to state, not an
  accident [C-HORROR-001, C-HORROR-011].
- The exploit audit finds systemic sandbox leaks: restrict interaction scope at the root instead
  of patching holes one by one [C-HORROR-014].

## Limitations

- Strongest studies are film/small-lab; odds-curve [C-HORROR-002] and surprise timing [C-HORROR-017] are low/extrapolated confidence; most craft rules are convergent studio practice [C-HORROR-005, C-HORROR-007, C-HORROR-011, C-HORROR-012].
- No empirical scare-density optimum exists; spacing targets are testable hypotheses (`research/syntheses/HORROR.md` H1-H5).
- Asymmetric PvP horror has no register claims; single-player pacing transfers remain untested.
- Detailed caveats and qualifying evidence: [references/evidence-notes.md](references/evidence-notes.md).

## Evidence

See [references/evidence-notes.md](references/evidence-notes.md) for per-claim notes and qualifying findings.
- Empirical: [C-HORROR-001], [C-HORROR-002], [C-HORROR-003], [C-HORROR-004], [C-HORROR-009], [C-HORROR-010], [C-HORROR-016] (low), [C-HORROR-019].
- Benchmark: [C-HORROR-006], [C-HORROR-017] (low).
- Professionally documented: [C-HORROR-015], [C-HORROR-020].
- Practitioner heuristic: [C-HORROR-005], [C-HORROR-007], [C-HORROR-008], [C-HORROR-011], [C-HORROR-012], [C-HORROR-013], [C-HORROR-014], [C-HORROR-018].
