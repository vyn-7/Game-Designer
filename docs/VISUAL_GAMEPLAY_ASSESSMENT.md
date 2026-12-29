# Visual and gameplay assessment procedures

Code inspection and passing unit tests are insufficient for claims about visuals, level readability,
game feel, or player experience. These procedures define how this repository collects and evaluates
artifact evidence, and what it must not claim when human or player evidence is unavailable.

For live Roblox Studio visual verification, use `kits/roblox/StudioInspect.luau` with Roblox Studio MCP `screen_capture` and `gds.py audit-roblox`.

## 1. Evidence levels for artifact claims

1. **Automated/static**: tests, assertions, frame timings, contrast calculations, asset metrics.
2. **Visual inspection**: screenshots/recordings from prescribed viewpoints reviewed against a
   rubric by one or more reviewers.
3. **Playtest observation**: observed player interaction (task completion, errors, time-on-task,
   think-aloud) with pre-registered observation criteria.
4. **Player experience measures**: validated questionnaires, physiological or behavioral measures,
   or interviews with reported sampling and uncertainty.

A claim about "fun", "fear", "readability", or "feel" may only cite the highest level actually
collected. A successful tool call or an agent's self-assessment is not player evidence.

## 2. Screenshot and recording capture protocol

For tasks where visual output can be rendered (Roblox Studio, Blender, browser/Three.js, Godot,
Unity, etc.):

- Capture from **predefined viewpoints and states** specified in the task/rubric before seeing
  results (e.g., spawn view, first objective, combat encounter start, HUD default, extreme cases).
- Record engine/build version, resolution, aspect ratio, UI scale, platform, and any graphics
  settings. Capture both desktop and mobile/portrait where the task targets them.
- Use original-quality files (PNG, not chat-recompressed screenshots). Save paired outputs in
  excluded run directories (see `.gitignore`: `runs/`), keeping metadata manifests with paths.
- Capture gameplay clips for motion/interaction claims (feedback timing, animation transitions,
  camera behavior, latency feel) where feasible; sample at the highest supported frame rate.
- For colors/contrast, inspect pixel values or use automated contrast calculations from source
  colors rather than eyeballing compressed images.

## 3. Rubric-first, blinded evaluation

- Define task-specific criteria and weights **before** examining comparative outputs. Use the
  case rubric (`bench/rubrics/<family>.yaml`) and only modify it for documented reasons.
- Keep objective checks (`auto`) separate from `llm_judge`, `visual`, `human`, and `playtest`
  verdicts in reporting. Never aggregate them into one unqualified score without stating weights
  and rater types.
- For paired comparisons (with vs without skill), anonymize file names, strip identifying
  metadata, randomize presentation order, and hide condition labels from reviewers.
- Use multiple independent reviewers for subjective art, level, and gameplay judgments when
  resources permit. Record the rubric, individual ratings, disagreements, and an appropriate
  reliability statistic (e.g., Cohen's kappa or Krippendorff's alpha with the number of raters and
  items) when enough independent ratings exist. Do not compute reliability on one rater.
- Report concrete evidence (screenshots, timestamps, failure descriptions) alongside ratings.

## 4. Gameplay and playtest procedure

1. State the player-facing hypotheses and observable criteria before running (e.g., "new players
   find the exit within 90 seconds without prompting"; "attack feedback reads within one frame at
   60 fps").
2. Recruit participants appropriate to the target audience; record relevant experience. Avoid
   generalizing from the authoring agent or a single experienced player.
3. Use a scripted protocol: consent/privacy, setup, task prompts, think-aloud where appropriate
   (noting its reactivity limits), observation sheet, post-task questions.
4. Capture time-on-task, errors, blockers, and observed confusion; pair with recordings.
5. Report sample size, participant characteristics, task order, and limitations. Small convenience
   samples (including the common 5-user heuristic) can find some usability problems but cannot
   establish prevalence or comparative effectiveness; do not claim statistical significance from
   an inadequate sample.
6. For accessibility, include participants with relevant access needs where feasible; automated
   contrast checks are necessary, not sufficient.

## 5. Tooling and reproducibility

- Capture scripts/configurations belong under `bench/harness/` or the task run manifest, not only
  in chat logs.
- Record tool versions (engine, Blender, screenshot utility) with each run.
- Where no rendering/engine/player access exists, record that limitation explicitly and downgrade
  claims to static or experimental. Do not describe an unrendered visual design as "verified" or
  a player experience as "validated".

## 6. Reporting

Reports (`docs/RESULTS.md`, evaluation logs) must include: task id, condition, model/harness
versions, skill version, artifacts, check types, raw rubric scores, observed failures, reviewer or
playtester information, limitations, and whether results are complete or partial. Null and
negative results are retained.

## 7. Cross-game review

Hold the setting, platform, budget and capture conditions constant. Change the
central action. For example, use two night ferry games. In one, players dock
between moving boats. In the other, they identify passengers by their
belongings. Include a control request to preserve an approved interface.

1. Define the critical moment and failure for each brief before production.
   For docking, record loss of pier clearance during the approach. For passenger
   identification, record occlusion of the distinguishing item during selection.
2. Use the paired protocol above for each brief. Show unbranded clips in random
   order. Ask reviewers which action each supports and what in the scene,
   light response or control arrangement informed their choice. Repeat with the
   intact interface to check labels, focus and feedback.
3. Record whether a repeated structure serves an intentional convention or
   hides a relevant difference. A recolor with unchanged action cues warrants
   review. A requested shared layout should count toward adherence.
4. Report attribution, style preference, adherence and observed player errors
   separately. A distinctive screenshot alone cannot establish better play.
