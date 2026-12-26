# Synthesis — UX stream (game UI/UX, readability and accessibility)

## Research questions

- RQ1: What concrete, checkable rules make game UI text readable (default size, scaling, contrast,
  spacing, line length)?
- RQ2: What do platform holders and the store ecosystem mandate or reward (XAG, Apple HIG, AGI tags)?
- RQ3: What peer-reviewed evidence exists about reading and perceiving game UI (subtitles, captions,
  HUD legibility), and where do guidelines and evidence disagree?
- RQ4: How should a small team scope and order an accessibility + readability pass?

## Findings

1. **Text readability has converged, numeric rules.** Xbox, Apple and W3C agree on the same skeleton:
   a minimum default text size measured on real output (XAG: 26px@1080p console body height,
   18px PC/VR; Apple: platform-specific pt defaults e.g. tvOS 29pt), user scaling to >=200% without
   loss of function, a 4.5:1 contrast floor for standard text with 3:1 for large text and UI graphics,
   and spacing defaults (1.5x line, 2x paragraph, 0.12x letter, 0.16x word, <=80-char lines)
   [C-UX-001, C-UX-002, C-UX-003, C-UX-004]. Screen magnification is explicitly NOT an acceptable
   substitute for default text size [S-UX-001].
2. **Subtitles are a package, not a toggle.** Cross-source core: on by default or settable before the
   first cutscene; large defaults encouraged (subtitle text is ephemeral); >=200% scaling; <=40 chars
   per line; <=2 lines; mixed case; sans-serif option; solid configurable background with opacity
   slider; speaker ID plus directional arrows for offscreen audio; captions for meaningful non-speech
   sounds; live preview [C-UX-005]. Subtitles are also mainstream, not niche: ~10% of broadcast
   viewers use them regularly (35% for some online content), majority not hard of hearing [S-UX-010].
3. **Players really read subtitles, under competition.** Eye-tracking (n=64) shows attention focuses
   on task-relevant subtitles, action words are skipped less without audio, and in-game subtitle
   skipping is high (73-87%), while modality did not change performance [C-UX-007]. A 73-player d/Deaf
   survey adds that contrast failure and aesthetics-first fonts are the top practical defects
   [C-UX-006].
4. **Motion and time pressure are readability problems.** Camera shake/bob/blur/sway need per-effect
   opt-outs; moving/blinking/auto-updating content sharing a screen with text needs pause/stop/hide;
   FOV and auto-camera need adjustment [C-UX-008]. Text prompts should be player-paced; auto-dismissing
   UI should be minimized [C-UX-011]. Color must never carry essential information alone [C-UX-009].
5. **Where to spend first.** GAG's complaint tracking ranks remapping, text size, colorblindness,
   subtitle presentation as the four most-complained-about barriers (with a self-declared bias caveat),
   and Yuan et al.'s interaction model gives the audit skeleton: feedback perception, response
   determination, input [C-UX-012, C-UX-014]. AGI tags turn these into store-facing commitments —
   label only what is implemented [C-UX-015].
6. **HUD layout is measurable but under-studied.** The one controlled study found (snippet-depth)
   links HUD composition and spatial organization to player experience, moderated by expertise and
   genre [C-UX-013] — enough to mandate A/B-ing HUD layouts in playtests, not enough to prescribe one.

## Contradictions

- **Subtitle default size.** XAG sets a 26px@1080p floor (larger "encouraged"); GAG demands 46px@1080p
  "by default or through options" [S-UX-001 vs S-UX-007]. Resolution: treat 26px as a hard floor,
  subtitle text above it (larger than menu text), and expose an option — the sources agree on the
  option, disagree on the default.
- **Caption line count.** XAG/BBC norm of <=2 lines vs majority single-line preference in the W4A
  survey, with two-line defenders arguing less eye movement [S-UX-003, S-UX-010 vs S-UX-012]. No
  settled rule exists; test both in target locales. Note BBC's 37-char broadcast cap is Teletext-
  hardware-derived and proportional fonts break the chars-per-line proxy [S-UX-010].
- **High contrast is not universally good.** XAG 102 itself warns high-contrast UI can hurt players
  with some cognitive/reading disabilities; Apple checks contrast in both light and dark appearances
  [S-UX-002, S-UX-009]. Resolution: configurability over maximization.
- **"Minimum text size" is platform-relative, not physical.** XAG px-at-resolution tables, Apple pt
  tables and WCAG CSS px do not share a unit system [S-UX-001, S-UX-008, S-UX-009]. Any claim of a
  universal readable size is unsupported.

## Open questions

- Do subtitle reading-speed caps transfer from broadcast (160-180 wpm live, BBC) to game dialogue,
  where text persists and can be re-read or skipped (73-87% skipping observed)?
- Does single-line captioning win outside English (CJK line-length rules halve the budget)?
- What is the actual mis-tap rate for game-UI targets at 24 vs 28 vs 44px-equivalent sizes on console
  cursor UIs (no study read)?
- Do AGI tag criteria get enforced by storefronts, and does labeling change player behavior?
- Camera-shake opt-out effects on motion-sickness incidence in flat (non-VR) games: no controlled
  study was found in this stream.

## Testable hypotheses

- H1: A UI built to the C-UX-001/002/003 numbers passes a screenshot audit (body-height measurement,
  lowest-contrast-area sampling) on >=95% of text instances on the worst in-game background. Test:
  bench case that screenshots a menu/HUD/subtitle scene and measures pixels per the XAG method.
- H2: Scaling text to 200% breaks fewer than one screenful per 10 screens (no two-axis scrolling,
  no covered UI, including subtitles at max size). Test: automated reflow sweep over menu scenes.
- H3: Player-paced text and motion opt-outs measurably reduce abandoned tutorial/onboarding sessions
  versus a timed-text build. Test: A/B playtest with completion and re-read rates.

## Implications for skills (procedural)

- When producing or reviewing game UI specs, run the readability gate in this order: default size
  (body height, per platform table) -> 200% scaling reflow -> contrast tiers against the lowest-
  contrast background region -> spacing/line-width for >2-line blocks -> subtitle package checklist
  [C-UX-001, C-UX-002, C-UX-003, C-UX-004, C-UX-005].
- Treat accessibility settings as first-class design content, ordered by the top-four complaints
  (remap, text size, colorblind, subtitles) and scoped by the three failure points (perceive, decide,
  input) [C-UX-012, C-UX-014].
- Before shipping store metadata, reconcile every claimed AGI tag with an implemented setting; never
  label unimplemented criteria [C-UX-015].
- In HUD work, do not assert a best layout: generate two composed alternatives and route to playtest
  with expertise-differentiated cohorts [C-UX-013].
