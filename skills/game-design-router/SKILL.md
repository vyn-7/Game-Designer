---
name: game-design-router
description: "Use first to build, prototype, or improve a video game. Selects the right game design skills for mechanics, maps, visuals, controls, and UI—even from a brief idea or coding prompt. For one targeted fix, use the matching specialist."
metadata:
  version: "0.7.2"
  status: candidate
  stage: "any"
  domains: [production, evaluation]
  requires: []
---

# Game design router

Task and project instructions take precedence over this skill's defaults in every case,
including any explicit user request to use (or skip) a specific skill: the router never
overrides that [C-BENCH-009]. Route at most ~3 specialist modules per task [C-BENCH-005].

## When to use

Use at the start of any game-design task to decide which specialist
skills to load. Applicability boundary: one routing pass covers one focused task. A
multi-system request (e.g. "add multiplayer horror progression") is several tasks: split
it into sequential focused task specs and route each; the <=3-module cap applies per
task, not per project. This skill selects and sequences skills only; it does not design,
implement, or evaluate anything itself.

## Inputs

- The user request, verbatim (free text).
- Whatever the request states about production stage, genre, platform, and known defects;
  infer the rest and say what you inferred.
- `router/catalog.yaml` (the vocabulary: task_types, stages, genres, defect_triggers,
  query_triggers, strong_triggers, object_triggers, intent_groups, requires_when) and `tools/select_skills.py`.
- The project's own conventions when working inside an existing project; deliverable
  paths and filenames always come from the task or project, never from this skill or the
  catalog [C-BENCH-009].

## Procedure

1. Build the task spec from the user request: `task_type` (one catalog task_type, e.g.
   level, core_loop, economy, multiplayer, procgen, implementation, ui_ux, playtest),
   `stage` (concept, preproduction, production, testing, iteration, live_ops), `genre`
   (lowercase), `platform`, `defects` (catalog defect tags, comma-separated), and `query`
   (the request's own words). Identify the decision being made before routing.
   A horror setting does not turn a subtitle repair into a scare-design task.
   Skip routing for unrelated work even when it mentions game terminology.
   For informal requests, identify the requested decision before assigning one
   primary task type. Use game_feel for missed button presses, asset_planning
   for GPU or content budgets, and technical for implementation verification.
   Leave an uncertain type empty. Retain the original words for secondary cues.
   Primary task types and defect tags are stronger evidence than genre compatibility.
   When creating a playable game or a visual slice, include the visual decisions
   even if the brief says nothing about looks. Once the main action is clear,
   route a focused `art_direction` pass before building the first playable view.
   Carry its focal action, shape and light choices into `level` for playable
   spaces and `ui_ux` for any interfaces in scope. Use the same moment to
   check them together in the build. Reuse decisions already made in earlier
   passes. Keep this internal when the user requests a game.
   For visible text, use art direction for title marks, physical signage
   and map labels, UI/UX for button layout, HUD typography and prompts.
   Keep names and symbols consistent across both. Check action states
   and spelling in the build even if the brief omits typography.
   Route visual realism to `art_direction`. For a new game or map check
   physical consistency within its style. For physics rules, economy or
   historical accuracy alone, route the actual subject.
   For standalone asset creation or polish use `art_direction`, including
   terse object requests. For maps that need new art, run the same focused
   pass on a representative asset before repeating it [C-CRAFT-007].
   A short prompt sets no blockout limit. Honor explicit proxies and reuse.
   For layout alone or a standalone menu, use the relevant specialist.
   Skip unrelated visual work for mechanics, headless tasks, narrow fixes and
   explicit exclusions. Respect existing styles and user requests for reuse.
   The selector checks complete phrases, including short terms like UI. In unstructured
   prose an isolated single-word trigger usually needs corroboration.
2. Resolve this skill directory through any symlinks. Its parent is
   `skills/` and the next parent is the library checkout. Resolve tool,
   catalog and selected skill paths there. Keep game edits in the user's
   project. Run the selector from the checkout with Python and PyYAML.
   Example using uv:
   `uv run --with pyyaml python tools/select_skills.py --task-type <type> --stage <stage> --genre <genre> --platform <platform> --defects <tag,tag> --query "<request words>" --explain`
   or pass a JSON file with `--task-json task.json`. Exit 0 with `"selected": []` means
   nothing reached `min_score` (2.5).
3. Enforce the minimal-sufficient set: at most `max_skills_default` = 3 routed modules
   per task [C-BENCH-005]. `--explain` shows skipped higher-scoring candidates; do not
   load them. Each intent group needs one cue from every subgroup. Check
   conditional prerequisites against the actual deliverable, especially whether
   generation concerns a space or only a reward pool. Declared prerequisites are auto-included even past the cap
   (`overflow_prerequisites: true`): that is intended; do not drop prerequisites.
4. Load ONLY the selected SKILL.md files (this router is the entry skill, always
   included by the selector). Read their `references/` files on demand, never upfront
   [C-BENCH-017]. Then run the routed skills' procedures.
5. Evaluation hook (feeds Gate 5 paired evaluation): after the routed skills run, record
   which skills were loaded and whether their procedures were followed. A skill present
   in context changes behavior even when never invoked [C-BENCH-012], so record loading,
   not just invocation.

## Failure detection

Check in this order:

- Skill never auto-triggered on a natural game request: inspect what names, descriptions, and flags actually reach the model on the active host before rewriting wording—Codex CLI >=0.176.0 omits descriptions by default (`omit_skill_descriptions=true`), Claude Code drops least-used descriptions past its 1% budget or on malformed YAML, and Hermes truncates index descriptions at 60 characters [C-DISCOVER-001] [C-DISCOVER-004] [C-DISCOVER-006].
- `"selected": []` (or every reason is a weak stage/genre-only match at ~3.5): the task
  spec vocabulary did not match the catalog, or the task genuinely needs no specialist.
- Two selected skills give conflicting instructions for the same decision.
- The selector itself is unavailable (no uv, no PyYAML, catalog missing or unparseable).
- A routed skill's own applicability boundary says it does not fit the task after all.

### Anti-pattern rules

- Condition: about to load every skill in `skills/` "just in case". Don't; load only the
  selected files [C-BENCH-005, C-BENCH-017].
- Condition: a genre task. Don't route to all genre skills; one genre module unless
  defect tags name more.
- For a narrow task, load only a relevant specialist. A benchmark average
  [C-BENCH-005] cannot establish a benefit on an individual request.
- Condition: an uninvoked skill's description sits in context. Don't paste catalog
  descriptions into prompts; descriptions steer behavior on their own [C-BENCH-012].
- Condition: the user names a specific skill. Do use it; log that routing was bypassed.
- Condition: two skills conflict. Don't blend silently; resolve by precedence (below)
  and record the resolution [C-BENCH-009].

## Corrective actions

- Empty or weak selection: first align the task spec with catalog vocabulary (copy exact
  task_type and defect tags from catalog entries), rerun. If still empty, use the manual
  fallback (below) and state that the fallback was used.
- Skill disagreement: precedence order is task/project instructions > the more specific
  skill > the more general skill; never average or silently merge [C-BENCH-009].
- Selector unavailable: manual mode: match the request's words against catalog
  `query_triggers`, `strong_triggers` and `defect_triggers`, pick at most 3, and say manual routing was used.
- Wrong module selected (its summary does not match the task despite a passing score):
  drop it, correct the task spec, rerun; keep the mis-route in the routing record.
- Repeated manual fallbacks across tasks: the catalog's query_triggers need revision;
  report to the maintainer instead of patching around it per task.
- Missed automatic skill discovery: verify host visibility first [C-DISCOVER-001], then keep
  every skill description under 250 characters with a complete task clause in the first 60
  characters, imperative user-intent triggers covering implicit prompts without bidding-war bloat,
  distinct sibling boundaries, and valid YAML [C-DISCOVER-002] [C-DISCOVER-004] [C-DISCOVER-005]
  [C-DISCOVER-006]. Re-test on untouched unhinted prompts and near-miss negatives in fresh
  sessions [C-DISCOVER-003].

## Outputs

- The selector's result (or the manual selection): selected ids with scores/reasons and
  `estimated_skill_context_tokens`.
- The set of SKILL.md files actually loaded.
- A routing record appended to the task notes: task spec, selected ids, skills loaded,
  procedures followed (yes/partial/no per skill), and whether a fallback was used.
- The actual design or implementation deliverable comes from the routed skills, not this
  router; no deliverable path or filename originates here [C-BENCH-009].

## Verification

- The selector command ran with exit 0 and a non-empty `selected`, or an explicit
  fallback/manual-mode note is recorded.
- Counted selected ids (scored picks) <= 3; any extra ids are declared prerequisites.
- Every loaded skill id exists verbatim in router/catalog.yaml.
- The routing record exists and names each loaded skill with a followed flag.
- Nothing was loaded from `skills/` that is not in the selection.

## Failure recovery

- Selector crashes on YAML: use the uv invocation above; if uv is unavailable, fall back
  to manual mode and record it.
- Catalog missing or invalid: manual mode from whatever catalog copy exists; report the
  defect rather than editing the catalog (it is main-agent-owned).
- A routed skill contradicts project conventions: project instructions win; record the
  conflict in the routing record so the skill can be revised.
- Routing itself repeatedly fails (fallback used more often than the selector): stop
  trusting routing until the catalog/selector are fixed; note it as a known limitation
  in any result reported.
- No skill fits at all: proceed with task/project instructions alone and record that no
  module was loaded: an honest null beats a forced route.

## Limitations

- The routing probes measure deterministic selection only. They do not test
  whether an agent discovers or follows a skill [C-BENCH-012]. Check the actual
  work requested before loading any selection. Immediate exclusions such as
  "no HUD" are recognized, but quotations and longer negations can mislead.
- Catalog `context_tokens_est` values are estimates and may drift from actual SKILL.md
  sizes as skills are revised.
- The selector's lexical scoring is transparent but shallow: synonyms or vocabulary
  absent from query_triggers will miss even when a skill fits.
- Descriptions steer behavior before any load [C-BENCH-012]; keeping catalog summaries
  accurate is part of routing correctness, but their osmosis effect here is unmeasured.
- Automatic activation depends on host-specific visibility, truncation, and model judgment
  [C-DISCOVER-001] [C-DISCOVER-005]; no controlled cross-host activation trial has run on these
  descriptions yet [C-DISCOVER-003].

## Evidence

| Claim | Use in this skill |
|---|---|
| [C-BENCH-005] | At most ~3 modules routed per task; focused beats comprehensive; basis for the cap and the don't-load-everything anti-pattern. Benchmark supported, high confidence. |
| [C-BENCH-017] | Description-driven discovery and progressive disclosure; load only selected files, references on demand. Technically verified, high confidence. |
| [C-BENCH-012] | Presence in context changes behavior even unloaded; evaluate description-triggering and full-load behavior; routing record must capture loading. Benchmark supported, medium confidence. |
| [C-BENCH-009] | Task/project instructions take precedence; no hard-coded deliverable paths; conflict resolution order. Benchmark supported, high confidence. |
| [C-BENCH-010] | Applicability boundary (single focused task) and lightweight fallback (manual catalog match) for the heavyweight selector procedure. Benchmark supported, high confidence. |
| [C-BENCH-013] | Anti-pattern rules kept as compact condition -> do/don't rules. Benchmark supported, medium confidence. |
| [C-DISCOVER-001] | Verify host metadata visibility, config flags (Codex `omit_skill_descriptions`), and listing budgets before diagnosing missed activation. Technically verified, high confidence. |
| [C-DISCOVER-002] | Distinctive task names, imperative `[Verb] [what]. Use when [trigger].` openings, and explicit boundaries. Professionally documented, medium confidence. |
| [C-DISCOVER-003] | Measure implicit loading on untouched unhinted prompts and near-miss negatives in fresh sessions; score quality separately. Practitioner heuristic, medium confidence. |
| [C-DISCOVER-004] | Front-load core task in <=60 chars, keep total description <=250 chars, and keep routing cues in frontmatter. Benchmark supported, medium confidence. |
| [C-DISCOVER-005] | Name implicit use cases to counter undertriggering while avoiding bloated bidding-war descriptions. Professionally documented, medium confidence. |
| [C-DISCOVER-006] | Separate sibling descriptions to reduce look-alike mis-selection and enforce valid YAML frontmatter. Benchmark supported, medium confidence. |
