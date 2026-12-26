# Synthesis — HORROR stream (horror, suspense and emotional pacing design)

## Research questions

- RQ1: Which design levers reliably produce fear and suspense in games, and how strong is the
  evidence behind each lever?
- RQ2: How should fear be paced across a session (tension/release arcs, scare density, downtime,
  checkpoints) so intensity survives a whole campaign?
- RQ3: Why do players seek out and enjoy fear, and what does that imply for framing and options?
- RQ4: What changes in VR, and what does presence research tell us to prioritize?
- RQ5: What remains unproven and should become bench hypotheses for this repository?

## Findings

1. **Fear is manufactured from uncertainty and imagination, not assets.** The strongest convergent
   finding: vague threat systems, off-screen threats, ambiguous shapes and readable-but-unknown
   danger outperform explicit monster showpieces; suspense itself peaks when the protagonist's
   survival odds are small but nonzero and collapses at certainty [C-HORROR-002, C-HORROR-013,
   C-HORROR-007, C-HORROR-008]. Audio is the primary carrier because sound "shows" threats the
   screen does not [C-HORROR-007].
2. **Pacing is an arc with scheduled silence.** Tension should build, release in short incomplete
   bursts, and be followed by downtime; scares belong after suspense ramps and land via surprise;
   the startle stinger works after silence, and its power decays with density [C-HORROR-003,
   C-HORROR-005, C-HORROR-017, C-HORROR-004]. Save/repair stations are pacing valves that create
   relief rhythms [C-HORROR-018].
3. **Protect the fear budget.** Engaging "fun" systems (combat mastery, loot) consume the attention
   fear needs, and player mastery is the classic fear-killer; strip or weaken them and keep the
   player underpowered while the world stays believable and exploit-proof [C-HORROR-011,
   C-HORROR-012, C-HORROR-014]. A defined player role keeps fear personal [C-HORROR-015].
4. **Players buy fear as a safe challenge.** Gratifications are non-mundane negative emotions,
   overcoming an emotional challenge, and avatar identification; audience enjoyment differs
   systematically (sex, empathy, sensation seeking), and a coping layer (intensity options, honest
   content notes, stop-anytime) is part of the design, not an accessibility afterthought
   [C-HORROR-016, C-HORROR-001, C-HORROR-019].
5. **Presence multiplies fear; knowledge erodes it.** VR raises presence and fear through human
   factors rather than raw realism, and retains intensity better across repeat exposure; on flat
   screens, assume decay with knowledge and vary scare placement between runs; near-human characters
   at the uncanny band are a deliberate tool/hazard [C-HORROR-010, C-HORROR-006, C-HORROR-009].
6. **Evaluate against dread, not fun.** Horror design should be verified against stated core
   principles (atmosphere, theme, dread-through-play) with observable proxies, because players
   optimize fear away and self-reports of fun mislead mid-build [C-HORROR-020].

## Contradictions

- **Is VR automatically scarier?** Lemmens 2021 and Lin 2017 say VR raises presence and fear
  [S-HORROR-006, S-HORROR-005]; Jiménez 2017 found first-play fright comparable between VR and flat
  screen, with VR's advantage appearing on repeat exposure [S-HORROR-007]. Resolution: treat VR as
  an intensity *durability* multiplier (presence mediates; knowledge erodes flat-screen fear faster),
  not a first-impression guarantee [C-HORROR-010, C-HORROR-006].
- **Disempowerment vs participation.** Practitioner consensus says strip power; Madsen 2016 (as
  reported in the review) found playing vs watching P.T. raised physiological arousal with no
  difference in self-reported fear [S-HORROR-001]. Resolution: disempower *mastery* (no combat
  solution) while preserving *decision agency* (voluntary entry into danger) - the two claims target
  different constructs [C-HORROR-012, C-HORROR-013].
- **Do warnings spoil scares?** For adults, information about upcoming content sometimes increased
  fright, and spoilers barely mattered; for children, priming about the feared object reduced fear
  and raised enjoyment [S-HORROR-001]. Resolution: audience-dependent coping design, not a blanket
  rule [C-HORROR-019].
- **Scares vs sudden events.** Grip: scares alone fail and spacing beats stacking [S-HORROR-015];
  Endress: players' strongest frights came from sudden in-game events [S-HORROR-010]. Not a real
  contradiction: trigger type (sudden) vs density/placement (spaced, earned) - sudden scares placed
  without buildup are the failure case [C-HORROR-005].

## Open questions

- Is there a measurable optimum scare density or minimum inter-scare interval? No source found that
  measures it (checked deliberately; see search log).
- Does randomized scare placement actually counteract replay decay, or just average it out?
- Where is the clarity threshold for "vague" threat systems before they read as broken?
- Do in-game intensity toggles (fear filters) expand the audience or shrink the intended experience?
- Do the film-based suspense curves (outcome-uncertainty optimum) transfer to interactive encounters
  where players can influence the odds?

## Testable hypotheses

- H1: Encounters scripted as suspense-ramp -> small-nonzero-odds threat -> surprise trigger ->
  release produce more observable fear proxies (audible reactions, hide frequency, hesitation at
  thresholds) than timer-placed scares with identical assets. Test: paired A/B level variants in a
  playtest proxy harness.
- H2: Cutting planned scares by ~half and extending quiet valleys raises player-reported dread
  without lowering completion rates. Test: two builds of one chapter, rubric + telemetry.
- H3: A three-state opaque health/threat meter produces more cautious traversal (slower speed, more
  cover checks) than a transparent numeric meter. Test: instrumented playthroughs.
- H4: A streamer-style exploit audit predicts post-release "fear-breaking" clips; fixing the top
  exploits restores fear-proxy rates. Test: audit checklist on a sandbox build before/after.
- H5: A VR port of the same scene shows less fear decay on second playthrough than the flat build
  (Jiménez replication). Test: within-subject two-session comparison.

## Implications for skills (procedural)

- A horror pacing skill should emit a **beat sheet**: valleys, tension ramps, scares, releases and
  save valves per level, with a minimum inter-scare spacing check [C-HORROR-003, C-HORROR-005,
  C-HORROR-018].
- Threat-encounter checklist: small-nonzero survival odds, attachment before threat, surprise
  trigger after ramp, stinger after silence [C-HORROR-002, C-HORROR-004, C-HORROR-017].
- A **sound-first pass** before visual polish: ambient bed, foley, threat stingers, mix-directed
  attention; then a lighting pass (pools, moving shadows, low dynamic range) [C-HORROR-007,
  C-HORROR-008].
- System-design passes: attention audit (cut/weak fun systems), vagueness pass (opaque meters,
  voluntary danger), exploit audit (consistent monster physics, no safe-box loopholes) [C-HORROR-011,
  C-HORROR-013, C-HORROR-014].
- Audience/coping block in every horror design output: intensity options, content notes, stop-anytime
  ergonomics [C-HORROR-001, C-HORROR-019, C-HORROR-016].
- VR-specific checks: prioritize human factors over realism budget; design for replay decay variance
  [C-HORROR-010, C-HORROR-006].
- Bench cases should treat dread as a rubric-graded subjective dimension (playtest or judge) while
  H1/H3-style behavioral proxies give auto-checkable signals; C-HORROR-017 stays low confidence until
  its effect is replicated outside one lab.
