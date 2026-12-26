---
name: production-iteration
description: >-
  Scopes game production work, defines the vertical slice and its acceptance gate, plans
  milestones, detects scope creep and crunch from concrete triggers, and runs the
  build-test-change iteration cycle with postmortems. Use it when a project needs scope
  decisions, a slice or milestone plan, diagnosis of slipped milestones or rising overtime,
  or a retrospective after an iteration.
metadata:
  version: "0.1.0"
  status: candidate
  stage: "preproduction, production, iteration"
  domains: [production, evaluation]
  requires: []
---

# Production iteration

Task and project instructions take precedence over this skill's defaults in every case
[C-BENCH-009]. Route at most ~3 specialist modules per task [C-BENCH-005].

## When to use

Use for a project in preproduction through iteration that must answer: what is in, what is out,
what proves the design is fun, when is it due, and what changed after play. It covers scoping,
the vertical slice and its gate, milestone planning with cut lines, scope-creep and crunch
detection from named triggers, the iteration cycle, and postmortems. It does not design mechanics
or systems (use the core-loop-design skill), does not choose playtest methods or telemetry schemas
(use the playtest-analytics skill), and does not sequence generated content (use the
procedural-generation skill).

## Inputs

- The design brief with pillars and audience, or the closest existing statement of intent.
- Current build state: what runs, on what platform, produced by what build process.
- Feature inventory with rough size (S/M/L) and dependency notes.
- Capacity: who builds, available hours per week, what automation exists (tests, build, deploy).
- Fixed dates (platform submission, event, contract) and dates that can move.
- Prior playtest or telemetry results, if any.

If the brief is missing, build the scope inventory against the pillars you can infer and mark the
rest as unowned. Deliverable paths, filenames, and file layouts come from the project, never from
this skill [C-BENCH-009].

## Procedure

1. Scope inventory. List every feature, mark each must, should, or cut, and for each must item
   write the demo that would prove it works for a player. An item with no demonstrable player
   outcome is a cut candidate.
2. Define the vertical slice. One playable path through the whole core loop, end to end, at the
   quality bar the shipped game needs, for its most representative scene. The slice list is
   content-complete for that path: gameplay, art, audio, UI. Nothing outside the path.
3. Define the slice gate before building starts. All criteria mandatory:
   (a) the slice build installs and runs on the target platform from the standard build process;
   (b) an external player reaches the end of the loop with no developer present or narrating;
   (c) where engineering capacity allows, the pipeline produces the build without manual steps;
   (d) the design question the slice exists to answer is written down, together with the playtest
   purpose that will answer it [C-SOCIAL-006].
4. Plan milestones. Work in short sprints that each end with a shippable build [C-SOCIAL-016].
   Every milestone names its demo, its cut line (the first items dropped when late), and its risk
   item (the thing most likely to invalidate the plan). Schedule the risk item first.
5. Run the iteration cycle: build, playtest against the written purpose, list changes as defect
   fixes or experiment bets, change the build, re-test the changed behavior. Several short cycles
   beat one long one.
6. Track two numbers weekly: overtime hours per person, and backlog delta (items added minus
   items closed).
7. Postmortem at every milestone, not only the failed ones. Format under Outputs.

Applicability boundary: full continuous-delivery adoption (automated pipeline to frequent retail
releases, small manual QA) is a multi-year investment; Rare reports it paid off with 100+
releases, very low bug counts, and minimized crunch [C-SOCIAL-014]. Lightweight fallback for a
team without that capacity: nightly build, a one-page manual smoke checklist, and one external
playtest per sprint [C-BENCH-010]. Treat playtest access itself as production infrastructure,
because it shapes the build system and data pipeline around it [C-SOCIAL-010].

## Failure detection

Check symptoms in this order, then apply the matching corrective action:

- The same milestone slipped twice: check whether the second slip added new work. New work means
  scope creep; the same work means the estimate or a dependency is wrong.
- The slice demo shows systems, not gameplay (a physics showcase or UI tour with no playable
  loop): the slice list was built horizontally, one layer per system, instead of along one player
  path.
- Backlog delta positive for two consecutive sprints: requests are entering faster than work
  leaves; find who is adding them and against what authority.
- Overtime rises while no milestone is in danger: the schedule is already over capacity and this
  precedes visible slips. Crunch is a measured risk with a review trigger, never a planned phase;
  industry survey data records reported crunch nearly doubling in 2021 after years of decline,
  which reads as a process failure signal, not a seasonal event [C-SOCIAL-015].
- The build was unreleasable for more than a day: regression load is manual where automation
  should carry it [C-SOCIAL-014].

### Anti-pattern rules

- Condition: a mid-sprint request targets work outside the slice list. Do: backlog it with the
  trading rule. Don't: absorb it because it looks small.
- Condition: an internal tester reports the game feels fine. Don't: treat that as player evidence
  for a design decision; internal feedback is documented as unrepresentative and reactive, so
  decision-driving tests need external players [C-SOCIAL-007].
- Condition: someone proposes crunch to recover a slipped milestone. Don't schedule overtime;
  apply the cut, then date, then automation ladder [C-SOCIAL-014, C-SOCIAL-015].
- Condition: a proposed milestone item has no demo that would prove it. Don't schedule it.
- Condition: the word "temporary" describes a system inside the slice. Do: give it a removal date
  or cut it.

## Corrective actions

Cheapest first:

- Slip once: re-estimate from what the slip actually cost, drop the milestone's optional items,
  keep the date.
- The same feature slipped twice: remove it from the milestone entirely and schedule a decision
  review; do not extend the date while keeping the feature.
- Positive backlog delta: freeze the slice and milestone lists; new requests wait in a
  post-slice backlog; entering the current milestone requires trading an item out, not adding
  hours.
- Crunch trigger (overtime two consecutive weeks, or overtime plus a slip): cut scope from the
  milestone, then move the date, then invest in automation that removes recurring manual load
  [C-SOCIAL-014]. The trigger exists because crunch policies fail silently without a review
  point [C-SOCIAL-015].
- Horizontal slice: rebuild the milestone around one player path; move horizontal work behind
  the gate.
- After any milestone: produce the postmortem and carry its targets into the next plan.

## Outputs

- Slice definition: content list, gate criteria, and the design question the slice answers.
- Milestone plan: per milestone, demo, cut line, risk item, dates.
- Scope-change log: every addition or removal with date and reason.
- Weekly overtime and backlog-delta tracker entries.
- Postmortem document: planned vs shipped timeline, the top three process defects with evidence,
  decisions to keep or change with named owners, one measurable target for the next milestone.

## Verification

- Every slice gate criterion has a recorded pass, or an explicit date when it will be tested.
- Each milestone shows its cut decision in the scope-change log; a milestone with no cut decision
  was not reviewed.
- The weekly tracker shows the crunch trigger threshold was checked, and any trigger has a
  recorded corrective action [C-SOCIAL-015].
- The last milestone's postmortem exists and its target appears in the next milestone plan.
- No deliverable path, filename, or boilerplate was copied from this skill [C-BENCH-009].

## Failure recovery

- If playtest evidence contradicts the plan (players bounce off the slice), stop feature work and
  run a purpose-driven playtest on the slice before the next production sprint [C-SOCIAL-006];
  route decision-driving tests to external players [C-SOCIAL-007].
- If the automated pipeline is unavailable, use the lightweight fallback (nightly build, smoke
  checklist, external playtest per sprint) and record the limitation rather than claiming
  continuous delivery [C-SOCIAL-014] [C-BENCH-010].
- If date-driven milestones stop being useful (research-heavy preproduction), fall back to a
  single slice-then-iterate loop: slice gate, then evidence-gated batches, keeping the two weekly
  trackers.
- If iterations keep regressing, route the build to the implementation-qa skill; scope discipline
  cannot repair a broken test layer.

## Limitations

- The strongest production evidence here is single-studio and snippet-depth: Rare's
  continuous-delivery outcomes are one talk overview [C-SOCIAL-014], and the agile reference is a
  book registered unread at catalogue depth [C-SOCIAL-016]; treat cadence advice as practitioner
  heuristic, not measured law.
- The crunch survey is self-reported and pre-2022; use it as a warning metric, not a prevalence
  estimate [C-SOCIAL-015].
- Not for live-ops incident response, monetization, or concept selection.
- Solo developers: the external-tester and automation claims come from studio practice; expect to
  substitute community playtests and manually run checks, and downgrade confidence accordingly.

## Evidence

| Claim | Use in this skill |
|---|---|
| [C-SOCIAL-014] | Continuous delivery loop, automation over manual QA, minimized crunch reported; multi-year adoption caveat. Practitioner heuristic, snippet depth, low confidence. |
| [C-SOCIAL-015] | Crunch as measured risk with review trigger; 2021 near-doubling. Professionally documented, medium confidence. |
| [C-SOCIAL-016] | Short sprints producing shippable builds as default structure; content pipelines need adjusted cadences. Practitioner heuristic, low confidence. |
| [C-SOCIAL-007] | Internal testers judged unrepresentative; decision-driving playtests need external players. Empirically supported, medium confidence. |
| [C-SOCIAL-006] | Written playtest purpose determines method, data, and iteration. Benchmark supported, medium confidence. |
| [C-SOCIAL-010] | Playtest infrastructure shapes build system and pipelines. Practitioner heuristic, snippet depth, low confidence. |
| [C-BENCH-005] | At most ~3 modules routed per task. |
| [C-BENCH-009] | Precedence clause; no hard-coded deliverable paths. |
| [C-BENCH-010] | Applicability boundaries and lightweight fallbacks for heavyweight procedures. |
| [C-BENCH-013] | Anti-pattern rules kept as compact condition rules. |
