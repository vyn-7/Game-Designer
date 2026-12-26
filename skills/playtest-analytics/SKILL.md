---
name: playtest-analytics
description: >-
  Plans playtests and game analytics around explicit design questions: a written purpose before
  scheduling, external players for any design decision, heuristic inspection as the complement to
  user tests, telemetry event schemas fixed before implementation, metric definitions with
  explicit windows and pitfalls, and data-blinded guardrails against overclaiming. Use when
  scheduling playtests, defining metrics, instrumenting telemetry, or interpreting playtest or
  analytics evidence for iteration.
metadata:
  version: "0.1.1"
  status: candidate
  stage: testing through live_ops
  domains: [analytics_playtest, evaluation]
  requires: []
---

# Playtest and analytics

Task and project instructions take precedence over this skill's defaults. If the project already
has a research or analytics practice with its own templates, use theirs and apply the checks below.

## When to use

Use when planning a playtest, defining player metrics, instrumenting telemetry, or deciding what
playtest or analytics evidence means for a design change. Skip it for production cadence, crunch
tracking, or content generation; those belong to production and generation skills. Lightweight
fallback: if the only need is "does the build run", a smoke test with a defect list needs none of
the procedure below.

## Inputs

- The design question the test must answer and the player-experience goals attached to it.
- Build state: early prototype, functional, or content-complete; heuristic inspection targets the
  first two, experience questions need players.
- Who can test: internal team, external players, or both, and how many are reachable.
- Instrumentation access: which events the build can emit, where logs land, who can read them.
- For metrics: the decision each metric will inform and any window definitions already in use.

## Procedure

### 1. Write the purpose before scheduling anything

One paragraph per playtest: the design question, the player-experience goals, the method the
question dictates, the data collected, and the decision rule stating what result changes what.
The documented novice misstep is the unfocused "watch people play" session; a test without a
purpose produces notes, not decisions [C-SOCIAL-006].

### 2. Route design decisions to external players

If the result will drive a design decision, the testers must be external. Interview evidence from
indie developers records internal feedback as unrepresentative and non-objective (personal
relationships, developer knowledge of the game) and prone to trigger reactive churn. Internal
sessions remain fine for smoke tests and bug hunts, not for experience verdicts [C-SOCIAL-007].

### 3. Run heuristic inspection before or alongside player tests

Inspect early and functional prototypes against ten game-usability heuristics, derived from
twelve documented problem classes across 108 reviewed games, to catch usability-layer defects
cheaply [C-SOCIAL-008]. Adapt the list to genre: validated questionnaires exist for Action
Adventure, FPS, and RTS; other genres need their own adaptation [C-SOCIAL-009]. Inspection
answers usability questions; gameplay-experience questions still require real players.

### 4. Instrument telemetry from the design question, not from available data

Pick behavior features that map to the question: Tomb Raider: Underworld used six features,
including completion time, deaths, and help/on-demand actions, then segmented 1,365 completers
into four design-usable player types [C-SOCIAL-011]. Fix the event schema before implementation
and keep it stable; structured event logs with positions, deaths and causes, durations, and
on-demand actions keep later claims testable without re-instrumenting [C-SOCIAL-013].

### 5. Define metrics with explicit windows and named pitfalls

Pin each metric's definition: unit, population, window start, aggregation. Retention is the
classic trap: state the anchor (install vs first session), the window shape (calendar-day vs
rolling 24 h), and the timezone before comparing anything, because two anchors on the same data
produce different numbers. Write the pitfall beside each metric: survivorship (TRU modeled only
players who finished the game [C-SOCIAL-011]), small-sample noise, and definitional drift between
builds. Treat metrics as terminology to standardize across the team, not as truth [C-SOCIAL-012].

### 6. Apply data-blinded guardrails

Treat analytics outputs as evidence to interrogate, not truth [C-SOCIAL-012]. For any conclusion
drawn from data, write one counter-interpretation and check it against another cut of the data
before acting. Watch the documented failure modes: A/B tests and predictive models that narrow
design thinking to what the metric can see.

### 7. State what the sample can support

No universal sample size exists in this register. Say in the plan what the sample supports
(defect discovery, directional signal) and what it cannot (population estimates). When testing is
a production pillar, budget it as infrastructure: Overwatch's team reports a playtesting-first
approach shaped their data pipeline, build system, and server stack [C-SOCIAL-010].

## Failure detection

- Every playtest "confirms" the design: the purpose was not a falsifiable question, or observers
  steered players. Re-derive the purpose with a decision rule [C-SOCIAL-006].
- Internal players are enthusiastic while external players stall or quit: the documented
  internal-bias effect. Distrust the internal verdict for experience questions [C-SOCIAL-007].
- Telemetry contradicts interviews: the two measure different things. Check event definitions,
  population filters (completers only?), and segmentation features before deciding which is wrong
  [C-SOCIAL-011].
- A metric moved but nobody can say why: it was defined without a behavior story. Re-derive it
  from the event schema [C-SOCIAL-013].
- Retention improves right after a schema or window change: definitional drift, not player
  change. Lock the definition and recompute history.
- Inspection findings accumulate but are never checked with players: heuristic lists catch
  usability defects only and predate modern platforms; pair them with sessions
  [C-SOCIAL-008, C-SOCIAL-009].

## Corrective actions

Fix in this order, re-verifying between steps:

1. Rewrite the purpose and decision rule; re-scope or cancel tests that still have neither
   [C-SOCIAL-006].
2. Replace or supplement internal testers with external players for design decisions
   [C-SOCIAL-007].
3. Fix the event schema and re-validate logging on real runs before trusting any number
   [C-SOCIAL-013].
4. Re-pin metric windows and recompute affected metrics [C-SOCIAL-012].
5. Re-interpret the result with a written counter-interpretation before acting on it
   [C-SOCIAL-012].

## Outputs

- A playtest plan per session: purpose, method, tester source, data collected, decision rule.
- A heuristic inspection report listing defects by heuristic, each tagged for player-test
  confirmation.
- A telemetry spec: event schema, behavior features, storage location, and metric definitions
  with windows and named pitfalls.
- A findings memo: what the evidence supports, what it conflicts with, and the
  counter-interpretations checked.

## Verification

- Every scheduled session maps to a written purpose and a decision rule; none is scheduled
  without one [C-SOCIAL-006].
- Design-decision playtests used external players; internal-only sessions are labeled smoke tests
  [C-SOCIAL-007].
- The event log validates on real runs: required fields populated, no silent drops, schema
  version recorded [C-SOCIAL-013].
- Each finding cites its evidence type and records contradictions rather than averaging them away
  [C-SOCIAL-012].

## Failure recovery

- No external players available: downgrade conclusions to smoke-test level, record the
  limitation, and do not let internal sessions drive design decisions [C-SOCIAL-007].
- Telemetry volume far below segmentation needs (TRU had 1,365 completers): fall back to
  qualitative sessions instead of forcing clusters [C-SOCIAL-011].
- Schema changed mid-test: discard cross-version comparisons or re-run with the old schema;
  never mix [C-SOCIAL-013].
- The heuristic list misses the platform (touch, live service): add platform-specific checks
  marked as unvalidated extensions [C-SOCIAL-008].
- Purposeful tests keep failing to change anything: the design question may already be answered;
  stop testing and decide [C-SOCIAL-006].

## Limitations

- The purposefulness evidence is abstract-depth and from novice-designer workshops, so transfer
  to experienced teams is unverified [C-SOCIAL-006].
- The external-tester rule comes from an indie interview study of self-reported practice, not a
  controlled outcome study [C-SOCIAL-007].
- Heuristics derive from 2008-era PC reviews; genre questionnaires cover only Action Adventure,
  FPS, and RTS [C-SOCIAL-008, C-SOCIAL-009].
- Player-type segmentation is one title, completers only, thousands of players [C-SOCIAL-011].
- The analytics-harm warning is a snippet-depth practitioner talk [C-SOCIAL-012]; the structured
  event log is an untested project hypothesis [C-SOCIAL-013]; playtest-as-infrastructure is
  snippet-depth at low confidence [C-SOCIAL-010].
- No retention benchmarks, effect sizes, or universal sample-size rules exist in this register.

## Evidence

- [C-SOCIAL-006] benchmark_supported, medium: CHI PLAY 2016 playtest workshop case study,
  abstract read.
- [C-SOCIAL-007] empirically_supported, medium: CHI PLAY 2024 indie developer interview study,
  partial read.
- [C-SOCIAL-008] benchmark_supported, medium: CHI 2008 game usability heuristics paper, abstract
  read.
- [C-SOCIAL-009] empirically_supported, medium: PLAY playability questionnaires, HCI
  International 2009, full read.
- [C-SOCIAL-010] practitioner_heuristic, low: Overwatch GDC 2018, snippet-depth coverage only.
- [C-SOCIAL-011] empirically_supported, medium: IEEE CIG 2009 Tomb Raider: Underworld ESOM
  study.
- [C-SOCIAL-012] professionally_documented, medium: Game Analytics handbook plus Kongregate GDC
  2018.
- [C-SOCIAL-013] project_hypothesis, low: this repository's planned bench event log.
