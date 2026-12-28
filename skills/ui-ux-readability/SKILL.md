---
name: ui-ux-readability
description: "Designs and reviews game UI, GUI, HUDs, in-world displays, menus, inventories, tutorials, subtitles, chat and notifications. Use when creating interfaces, styling buttons and text, replacing generic layouts, or fixing readability and accessibility. Derive composition, typography and control feedback from gameplay, then audit size, scaling, contrast, focus, motion, interaction and color-independent status."
metadata:
  version: "0.3.0"
  status: candidate
  stage: "preproduction, production, testing, iteration"
  domains: [ux_hci, visual_perception]
  requires: []
---

# UI/UX readability

## When to use

Apply whenever building a game includes a player-facing interface, even if the request says nothing about style. Also use for accessibility audits, missed feedback and confusing controls. Follow the requested style, established interface conventions and project requirements. Record any differences from the default floors. Cover screen and in-world information displays here. Character and environment art belong to art direction, input feel to game feel. Use Failure recovery if settings are out of scope.

## Inputs

- Target platform, output resolution, and viewing distance (TV, desktop, handheld) [C-UX-001].
- Screenshots of the real UI at output resolution over the worst-case (busiest) backgrounds [C-UX-003].
- Current font assets and sizes, and whether sizes are measured as rendered body height rather than editor point size.
- Inventory of interactive controls and hit areas, per pointer or gamepad-focus model [C-UX-010].
- Subtitle and caption delivery plan: defaults, line rules, speaker identification, background [C-UX-005].
- Inventory of camera motion effects and of animated or auto-updating UI sharing screens with text [C-UX-008].
- Store metadata if accessibility tags are planned [C-UX-015]. Fallback: without a screenshot pipeline, measure in-editor at output resolution and record the approximation.

## Procedure

### Compose new or redesigned interfaces

Use [interface composition](references/interface-composition.md) for layout. For visible text, apply [type and controls](references/type-and-controls.md). Separate names, values, verbs and reasons. Build a working control with a recognizable target and input states before repeating it. Check the result without color. Give featured titles a [wordmark](../art-direction-readability/references/wordmarks.md) and use [world lettering](../art-direction-readability/references/world-lettering.md) for physical signs. Keep studies internal for builds and narrow fixes local.

1. Name the player's immediate decision, the place they must watch and the cost of a missed cue. Prioritize facts needed now, on selection or only on request. Choose a display per fact. For example, compare weapon-mounted ammunition with a fixed counter and try numeric HUD health for precise escape thresholds in a shooter [C-INTERFACE-001].
2. If the layout is open, sketch two arrangements that differ in how players act or compare information. Tie one to the game's particular spatial or temporal relationship. Changing color, borders or texture alone leaves the same arrangement. Choose by input, legibility and fit to the brief [C-INTERFACE-002] [C-INTERFACE-003]. Preserve requested patterns.
3. Compose the focal subject and its supporting controls together. Set type roles, icon silhouettes and a visible rule for how a meaningful state changes the composition. Preserve identity when simplifying lettering [C-INTERFACE-004]. Make focus distinct from an equipped item, keep it inside the active dialog [C-INTERFACE-005], and expose touch feedback around the finger [C-INTERFACE-006].
4. Build the chosen direction in the requested medium. Inspect the busiest state with the actual game behind it. If it could serve an unrelated game after changing names, revisit the decision or grouping that defines this screen. Keep familiar conventions where speed, consistency or user direction calls for them. This substitution check is a creative heuristic.

### Audit the result

Run applicable gates in order. Any gate failure feeds Failure detection and Corrective actions.

Gate 1, default text size. Measure body height (ascender to descender) on a real screenshot at output resolution. Floors: 26px at 1080p (52px at 4K) console, 18px at 1080p PC and VR, DPI-scaled equivalents on mobile and cloud streaming. Screen magnification is not a substitute for the default size; count outline pixels only when outline-to-background contrast exceeds 2:1 [C-UX-001].

Gate 2, scaling. Ship a text-size setting that scales all game text, including glyphs inside icons, to at least 200% of the default without losing content or function; scrolling, when needed, is single-axis only; allow smaller-than-default at player discretion [C-UX-002].

Gate 3, contrast. Apply the three-tier budget: 4.5:1 for standard-size text and important visual elements, 3:1 for large text (about twice the minimum size), for UI components and meaningful graphics, and for inactive-element text, 7:1 for a provided high-contrast mode. Measure against the lowest-contrast region of the background, not the average. Over gameplay scenery, add solid or semi-opaque containers, outlines, or player-adjustable text color. Do not maximize contrast globally: very high contrast hurts some players with cognitive or reading disabilities, so contrast is a setting, not a constant [C-UX-003].

Gate 4, spacing and line width. For blocks longer than two lines (tutorials, lore, chat logs, settings descriptions), default to line spacing at least 1.5x, paragraph spacing at least 2x line spacing, letter spacing at least 0.12x and word spacing at least 0.16x of font size, and line width at most 80 characters (40 for CJK); expose these as player-configurable options where the settings budget allows [C-UX-004]. Downgrade note per CONVENTIONS: these ratios come from web accessibility (WCAG 1.4.12) adopted by platform guidelines; no game-specific study validates the exact numbers, so treat them as floors, not proven optima.

Gate 5, subtitle package. Audit the package, not a toggle: subtitles on by default or settable before the first cutscene; subtitle text at or above the Gate 1 floor and larger than menu text; scaling to at least 200%; at most 40 characters per line; at most 2 lines; mixed case; a sans-serif option; a player-configurable solid background with 0-100% opacity; speaker identification with directional indicators for offscreen voices; captions for meaningful non-speech sounds; a live settings preview [C-UX-005]. Decision point 1, default size: XAG sets a 26px@1080p floor with larger sizes encouraged, while GAG demands 46px@1080p by default or option; the sources agree on the option and disagree on the default, so ship the floor, make subtitle text larger than menu text, expose a slider, and record the chosen default. Decision point 2, line count: the XAG/BBC norm of at most 2 lines conflicts with the majority single-line preference in the n=73 d/Deaf survey (two-line defenders argue less eye movement); no settled rule exists, so pick a default, expose the alternative, and record the decision instead of hiding it [C-UX-005, C-UX-006]. Subtitle content competes with gameplay for attention: eye-tracking at n=64 found attention concentrated on task-relevant subtitles, action-loaded words skipped less when audio was absent, and in-game subtitle skipping of 73-87%, so keep instructional subtitles short, relevant, timed, and paired with redundant audio [C-UX-007].

Gate 6, interaction and perception. Target sizes: floor of 24x24 CSS px or non-intersecting 24px circles around undersized targets; prefer larger platform minimums where they exist (Apple 28x28pt minimum, 44x44pt default; larger on tvOS); padding (about 12pt with bezel, 24pt without) matters as much as size; virtual controls large and well spaced on small or touch screens [C-UX-010]. Time pressure: let players advance text prompts at their own pace, minimize auto-dismissing views, and provide start and stop controls for autoplaying audio or video; this targets comprehension text, not timed mechanics used deliberately as gameplay [C-UX-011]. Motion: provide per-effect opt-outs or intensity scaling for camera shake, head bob, weapon sway, motion blur, and speed lines, adjustable FOV, disableable automatic camera movement, first/third-person choice, and pause/stop/hide for any moving, blinking, or auto-updating UI sharing a screen with text [C-UX-008]. Color independence: never encode essential information in a fixed color alone; pair color with shape, icon, label, outline, or text; be extra careful with red-green and blue-orange pairings; allow element and character color customization [C-UX-009]. Photosensitivity caution: audit flashing and high-frequency strobing effects and tone down or gate them; this register carries no claim for it, so treat it as professional caution.

Gate 7, settings scope and store claims. Order the accessibility budget by the four most complained-about barriers: control remapping, text size, colorblindness support, subtitle presentation; note the ranking comes from complaint tracking and under-represents players who cannot easily complain [C-UX-012]. Scope the audit across the three interaction failure points (receiving feedback, determining responses, providing input) and pick at least one redundancy strategy for each [C-UX-014]. If shipping on storefronts in the Accessible Games Initiative, reconcile every labeled tag with an implemented setting; never label unimplemented criteria [C-UX-015].

For a comparative HUD study, route both compositions to playtest with new and experienced players [C-UX-013]. Separate task errors and timing from preference [C-INTERFACE-001]. Mark comparisons without participants untested.

## Failure detection

- For generic layouts, compare the action and hierarchy with the ornaments hidden. Check the alternatives in the composition guide.
- If players squint, measure rendered text at the target distance and resolution [C-UX-001]. Check captions against the weakest background region and inspect opacity controls [C-UX-003] [C-UX-006].
- For missed status, isolate color-only meaning [C-UX-009]. For skipped instructions, check relevance, length and timing [C-UX-007] and auto-dismissal [C-UX-011].
- At 200% text size look for clipping, two-axis scroll or subtitles covering controls [C-UX-002] [C-UX-005].
- For motion complaints check opt-outs for shake, bob, blur, sway and speed lines [C-UX-008]. Review priorities against Gate 7 [C-UX-012] [C-UX-014].

## Corrective actions

Apply cheapest first, re-checking the failed gate after each step: (1) resize and re-space defaults to the gate floors, a pure data change; (2) fix contrast over scenery with semi-opaque containers, outlines, or text-background opacity before recoloring art [C-UX-003]; (3) add the cheapest second channel (icon, shape, or label) per color-only element [C-UX-009]; (4) add missing settings: scaling slider, subtitle background opacity, per-effect motion sliders, player-paced text [C-UX-002, C-UX-005, C-UX-008, C-UX-011]; (5) for subtitle content failures, shorten, raise relevance, and re-time before rewriting, pairing with redundant audio [C-UX-007]; (6) for HUD structure failures, produce a second layout and route both to playtest instead of picking by authority [C-UX-013]; (7) only after settings exist, reconcile store tags with what is implemented [C-UX-015].

Avoid common shortcuts. Magnification cannot replace default size and reflow
[C-UX-001] [C-UX-002]. Keep a legible sans-serif option for stylized captions
[C-UX-006]. Make high contrast configurable [C-UX-003].

## Outputs

For creation, deliver the requested interface or design with the chosen hierarchy, action states and any unresolved risks. Keep sketches internal unless alternatives are requested. For a repair, report the affected states and evidence.

For audits, report per-gate outcomes, measured sizes, resolution, worst contrast,
spacing, targets, both subtitle decisions, prioritized fixes and settings
[C-UX-005] [C-UX-012]. Reconcile storefront tags with actual features [C-UX-015].

## Verification

Re-measure on fresh screenshots at output resolution over worst-case backgrounds after fixes. Every audited text instance meets its Gate 1 floor and Gate 3 tier or is listed as an accepted exception with reason; target at least a 95% pass rate on the worst background. Run a 200% scaling reflow sweep and accept fewer than one broken screenful per ten (no two-axis scrolling, no covered UI, including max-size subtitles). Run colorblind simulation and confirm no essential state is conveyed by color alone; record the tool and version, since the register records the simulation workflow as referenced but not read [C-UX-009]. Confirm the subtitle package checklist is fully green or has documented exceptions with both line-count options available. Confirm no auto-dismissing comprehension text. These numbers are audit gates, not player evidence; readability claims still need a playtest per project conventions.

## Failure recovery

- No settings system feasible in budget: ship defaults-only at the floors (size, contrast containers, spacing, subtitle background) and document the missing settings as a known gap; never ship sub-floor defaults plus a promise.
- No screenshot pipeline: measure in-editor at output resolution and record the approximation; editor point size is not rendered body height [C-UX-001].
- Playtest contradicts a floor (your audience reads below-floor text comfortably): keep the platform floor for store compliance, record the audience exception, and re-verify through the project's playtest process; do not silently drop or silently enforce.
- Source numbers conflict (46px vs 26px subtitle default; at-most-2-lines vs single-line preference): resolve as floor plus exposed option and record the decision; if the project brief pre-decides, the brief wins per the precedence clause.
- Engine cannot scale per-element text: fall back to the largest coherent subset, for example global scale plus container contrast, document the limit, and route to production planning.

## Limitations

- Floors come from platform guidelines (XAG px, Apple pt, WCAG CSS px) rather than game-specific psychophysics; web-origin thresholds (200% scale, spacing, 24px targets, contrast) carry downgrades [C-UX-001, C-UX-002, C-UX-003, C-UX-004, C-UX-010].
- Broadcast subtitle speed (160-180 wpm) transfer, HUD layout optimality [C-UX-013], and mis-tap rates [C-UX-010] are open questions; complaint ranking [C-UX-012] reflects popularity, not prevalence; photosensitivity is professional caution only.
- Full caveats: [references/evidence-notes.md](references/evidence-notes.md).

## Evidence

Control treatment and glyph checks [C-CONTROL-001] [C-CONTROL-002] [C-CONTROL-003] [C-CONTROL-004].

The [interface synthesis](../../research/syntheses/INTERFACE.md) distinguishes FPS task results [C-INTERFACE-001], production examples [C-INTERFACE-002] [C-INTERFACE-003] [C-INTERFACE-004], archived focus guidance [C-INTERFACE-005] and a touch demonstration [C-INTERFACE-006]. The creative examples are untested design proposals.

See [references/evidence-notes.md](references/evidence-notes.md) for per-claim methodology, depth, and downgrades (`research/claims/UX.yaml`).
- Technically verified: [C-UX-001], [C-UX-002], [C-UX-003], [C-UX-004], [C-UX-005], [C-UX-008], [C-UX-009], [C-UX-010], [C-UX-011] (high), [C-UX-015] (med).
- Empirical: [C-UX-006] (n=73, med), [C-UX-007] (n=64, med), [C-UX-014] (med).
- Other: [C-UX-012] (professionally_documented, med), [C-UX-013] (benchmark_supported, low).

