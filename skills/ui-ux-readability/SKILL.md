---
name: ui-ux-readability
description: "Audits game UI and HUD readability against numeric floors drawn from platform requirements and peer-reviewed studies: default text size by platform and resolution, 200% scaling reflow, three-tier contrast, spacing defaults, subtitle packages, target sizes, motion opt-outs, color-independent status, and player-paced text. Use when producing or reviewing menus, HUD, tutorials, subtitles, chat, notifications, or accessibility settings, or when players report unreadable, missed, or skipped UI."
metadata:
  version: "0.1.1"
  status: candidate
  stage: "preproduction, production, testing, iteration"
  domains: [ux_hci, visual_perception]
  requires: []
---

# UI/UX readability

## When to use

Task and project instructions take precedence over this skill's defaults; if a project brief or platform certification sets different floors, follow those and record the difference. Activate when a task creates or changes player-facing text or controls (menus, HUD, objectives, subtitles, chat, notifications, tutorials, settings) or plans an accessibility pass, and when reported defects include unreadable text, low contrast, confusing HUD, or skipped instructions. Boundaries: this covers 2D UI text, subtitles, and interactive controls; world-space readability (characters, environments) belongs to art-direction skills, and input feel belongs to game-feel skills. Lightweight fallback: when no settings system is feasible, run the defaults-only variant in Failure recovery instead of skipping the audit.

## Inputs

- Target platform, output resolution, and viewing distance (TV, desktop, handheld) [C-UX-001].
- Screenshots of the real UI at output resolution over the worst-case (busiest) backgrounds [C-UX-003].
- Current font assets and sizes, and whether sizes are measured as rendered body height rather than editor point size.
- Inventory of interactive controls and hit areas, per pointer or gamepad-focus model [C-UX-010].
- Subtitle and caption delivery plan: defaults, line rules, speaker identification, background [C-UX-005].
- Inventory of camera motion effects and of animated or auto-updating UI sharing screens with text [C-UX-008].
- Store metadata if accessibility tags are planned [C-UX-015]. Fallback: without a screenshot pipeline, measure in-editor at output resolution and record the approximation.

## Procedure

Run the gates in order; any gate failure feeds Failure detection and Corrective actions.

Gate 1, default text size. Measure body height (ascender to descender) on a real screenshot at output resolution. Floors: 26px at 1080p (52px at 4K) console, 18px at 1080p PC and VR, DPI-scaled equivalents on mobile and cloud streaming. Screen magnification is not a substitute for the default size; count outline pixels only when outline-to-background contrast exceeds 2:1 [C-UX-001].

Gate 2, scaling. Ship a text-size setting that scales all game text, including glyphs inside icons, to at least 200% of the default without losing content or function; scrolling, when needed, is single-axis only; allow smaller-than-default at player discretion [C-UX-002].

Gate 3, contrast. Apply the three-tier budget: 4.5:1 for standard-size text and important visual elements, 3:1 for large text (about twice the minimum size), for UI components and meaningful graphics, and for inactive-element text, 7:1 for a provided high-contrast mode. Measure against the lowest-contrast region of the background, not the average. Over gameplay scenery, add solid or semi-opaque containers, outlines, or player-adjustable text color. Do not maximize contrast globally: very high contrast hurts some players with cognitive or reading disabilities, so contrast is a setting, not a constant [C-UX-003].

Gate 4, spacing and line width. For blocks longer than two lines (tutorials, lore, chat logs, settings descriptions), default to line spacing at least 1.5x, paragraph spacing at least 2x line spacing, letter spacing at least 0.12x and word spacing at least 0.16x of font size, and line width at most 80 characters (40 for CJK); expose these as player-configurable options where the settings budget allows [C-UX-004]. Downgrade note per CONVENTIONS: these ratios come from web accessibility (WCAG 1.4.12) adopted by platform guidelines; no game-specific study validates the exact numbers, so treat them as floors, not proven optima.

Gate 5, subtitle package. Audit the package, not a toggle: subtitles on by default or settable before the first cutscene; subtitle text at or above the Gate 1 floor and larger than menu text; scaling to at least 200%; at most 40 characters per line; at most 2 lines; mixed case; a sans-serif option; a player-configurable solid background with 0-100% opacity; speaker identification with directional indicators for offscreen voices; captions for meaningful non-speech sounds; a live settings preview [C-UX-005]. Decision point 1, default size: XAG sets a 26px@1080p floor with larger sizes encouraged, while GAG demands 46px@1080p by default or option; the sources agree on the option and disagree on the default, so ship the floor, make subtitle text larger than menu text, expose a slider, and record the chosen default. Decision point 2, line count: the XAG/BBC norm of at most 2 lines conflicts with the majority single-line preference in the n=73 d/Deaf survey (two-line defenders argue less eye movement); no settled rule exists, so pick a default, expose the alternative, and record the decision instead of hiding it [C-UX-005, C-UX-006]. Subtitle content competes with gameplay for attention: eye-tracking at n=64 found attention concentrated on task-relevant subtitles, action-loaded words skipped less when audio was absent, and in-game subtitle skipping of 73-87%, so keep instructional subtitles short, relevant, timed, and paired with redundant audio [C-UX-007].

Gate 6, interaction and perception. Target sizes: floor of 24x24 CSS px or non-intersecting 24px circles around undersized targets; prefer larger platform minimums where they exist (Apple 28x28pt minimum, 44x44pt default; larger on tvOS); padding (about 12pt with bezel, 24pt without) matters as much as size; virtual controls large and well spaced on small or touch screens [C-UX-010]. Time pressure: let players advance text prompts at their own pace, minimize auto-dismissing views, and provide start and stop controls for autoplaying audio or video; this targets comprehension text, not timed mechanics used deliberately as gameplay [C-UX-011]. Motion: provide per-effect opt-outs or intensity scaling for camera shake, head bob, weapon sway, motion blur, and speed lines, adjustable FOV, disableable automatic camera movement, first/third-person choice, and pause/stop/hide for any moving, blinking, or auto-updating UI sharing a screen with text [C-UX-008]. Color independence: never encode essential information in a fixed color alone; pair color with shape, icon, label, outline, or text; be extra careful with red-green and blue-orange pairings; allow element and character color customization [C-UX-009]. Photosensitivity caution: audit flashing and high-frequency strobing effects and tone down or gate them; this register carries no claim for it, so treat it as professional caution.

Gate 7, settings scope and store claims. Order the accessibility budget by the four most complained-about barriers: control remapping, text size, colorblindness support, subtitle presentation; note the ranking comes from complaint tracking and under-represents players who cannot easily complain [C-UX-012]. Scope the audit across the three interaction failure points (receiving feedback, determining responses, providing input) and pick at least one redundancy strategy for each [C-UX-014]. If shipping on storefronts in the Accessible Games Initiative, reconcile every labeled tag with an implemented setting; never label unimplemented criteria [C-UX-015].

HUD layouts: do not prescribe a best layout. The only controlled study found is snippet-depth and low confidence: HUD composition and spatial organization measurably change player experience, moderated by expertise and genre. Generate two composed alternatives and route both to playtest with new and experienced players [C-UX-013].

## Failure detection

Symptom to diagnosis, ordered by the gates:

- Text unreadable at TV distance or players squint at menus: measure rendered body height at output resolution; below the Gate 1 floor (26px at 1080p console) is a size defect, not a font-taste issue [C-UX-001].
- Colorblind players miss team, state, or damage information: search the UI spec for color-only encoding of essential state; a fixed color with no icon, shape, label, or text is the defect [C-UX-009].
- Players skip instructional subtitles at the 73-87% skipping level seen in eye-tracking (n=64): check length, relevance, and timing; long or irrelevant subtitle blocks are the diagnosis [C-UX-007].
- Captions unreadable over gameplay: sample contrast against the lowest-contrast background region; a ratio below the tier floor or a missing background-opacity control is the diagnosis [C-UX-003, C-UX-006].
- Layout breaks when text is enlarged: reflow at 200%; two-axis scrolling, clipped text, or subtitles covering other UI is the diagnosis [C-UX-002, C-UX-005].
- Players miss prompts or tutorials: any auto-dismissing or time-boxed comprehension text is the diagnosis [C-UX-011].
- Motion complaints or nausea reports in flat games: inventory camera shake, bob, blur, sway, and speed lines for missing opt-outs [C-UX-008].
- Wrong accessibility priorities set: check the settings plan against the top-four complaint order and the three failure points before adding rarer items [C-UX-012, C-UX-014].

## Corrective actions

Apply cheapest first, re-checking the failed gate after each step: (1) resize and re-space defaults to the gate floors, a pure data change; (2) fix contrast over scenery with semi-opaque containers, outlines, or text-background opacity before recoloring art [C-UX-003]; (3) add the cheapest second channel (icon, shape, or label) per color-only element [C-UX-009]; (4) add missing settings: scaling slider, subtitle background opacity, per-effect motion sliders, player-paced text [C-UX-002, C-UX-005, C-UX-008, C-UX-011]; (5) for subtitle content failures, shorten, raise relevance, and re-time before rewriting, pairing with redundant audio [C-UX-007]; (6) for HUD structure failures, produce a second layout and route both to playtest instead of picking by authority [C-UX-013]; (7) only after settings exist, reconcile store tags with what is implemented [C-UX-015].

Condition-to-action anti-pattern rules:

- Condition: body text under the platform floor. Don't argue point sizes; do measure body height on a screenshot and raise the default [C-UX-001].
- Condition: screen magnification offered as the text accommodation. Don't count it; do implement real default size plus 200% scaling [C-UX-001, C-UX-002].
- Condition: status shown only by color. Don't; do pair with shape, icon, label, outline, or text [C-UX-009].
- Condition: an aesthetics-first font chosen for subtitles. Don't; do ship a legible sans-serif option and test contrast, the top reported caption defects [C-UX-006].
- Condition: high contrast forced on all players. Don't; do make contrast configurable, including a 7:1 high-contrast mode [C-UX-003].
- Condition: scaling implemented as two-axis scrolling. Don't; do reflow with single-axis scrolling only [C-UX-002].
- Condition: comprehension text auto-dismisses. Don't; do make text player-paced [C-UX-011].

## Outputs

A readability audit report, stored where project conventions say (no fixed path), containing: per-gate pass or fail with measured numbers (body height in px at resolution, contrast ratios at sampled lowest-contrast regions, spacing ratios, target sizes), the subtitle package checklist with the two recorded decision points (default size, line count) and chosen resolutions, a prioritized fix list following the corrective order, and the settings checklist ordered by the top-four barriers [C-UX-005, C-UX-012]. When AGI storefronts apply, add a tag-to-implementation reconciliation table [C-UX-015].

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

See [references/evidence-notes.md](references/evidence-notes.md) for per-claim methodology, depth, and downgrades (`research/claims/UX.yaml`).
- Technically verified: [C-UX-001], [C-UX-002], [C-UX-003], [C-UX-004], [C-UX-005], [C-UX-008], [C-UX-009], [C-UX-010], [C-UX-011] (high), [C-UX-015] (med).
- Empirical: [C-UX-006] (n=73, med), [C-UX-007] (n=64, med), [C-UX-014] (med).
- Other: [C-UX-012] (professionally_documented, med), [C-UX-013] (benchmark_supported, low).

