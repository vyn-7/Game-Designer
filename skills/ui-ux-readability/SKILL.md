---
name: ui-ux-readability
description: "Design game UI, HUDs, menus, buttons, and typography. Use when building a game interface, inventory, or objectives, or fixing generic HUDs, small text, subtitles, focus, and accessibility. For title logos and painted signs, use art direction."
metadata:
  version: "0.5.0"
  status: candidate
  stage: "preproduction, production, testing, iteration"
  domains: [ux_hci, visual_perception]
  requires: []
---

# Game UI, HUD, and accessibility

Project conventions, explicit style requests, and platform rules override defaults.

## Core bar

Design every HUD and menu around the player's live decision—never as generic floating stat cards pasted over all four corners. Keep the active playfield clear, bind states to crisp visual feedback, and enforce readable size, contrast, focus, and non-color cues from the first build.

## Read before building

Read the layout section when placing information and the control section when drawing its states. Apply checks for the supported inputs and features.

| What you are building or fixing | Read before implementing |
| --- | --- |
| HUD placement (fixed vs diegetic vs spatial), menu layouts, inventories, touch grips | [Interface composition](references/interface-composition.md) |
| Typography hierarchy, button/toggle states, focus indicators, readable panels | [Type and controls](references/type-and-controls.md) |

## When to use

Use for any game HUD, overlay, title/pause/win/lose screen, inventory, objective tracker, dialog, tutorial prompt, subtitle package, or accessibility pass. Use `art-direction-readability` for title logos/painted world signs and `game-feel-juice` for avatar control feel.

## Workflow

1. **Map information to the live decision.** Mark the action corridor the player watches and keep it unobstructed. Place urgent threshold numbers in a stable fixed HUD (reserve width for max digits so counters never jitter), move inspection-only details onto selection/pause, and place world/tool cues where the eye already sits.
   - Compare the first action, repeated action and completion. Retire redundant onboarding once learned, keeping controls discoverable on demand. Preserve requested persistent hints and accessibility settings.
2. **Design game-specific layout and clear control states.** Organize screens by the game's actual relationship (timeline, spatial map, paired comparison, radial wheel) instead of equal generic cards. Clearly differentiate hover, keyboard/controller focus, pressed, active/equipped, and disabled states; keep focus trapped inside active modals and show touch press feedback past the fingertip.
   - Try replacing the game names. If the HUD still fits anything, bind its form to a mechanic. For a weaving game, show remaining passes as gaps in a woven strip, fill one per confirmed pass and retain a stable count. On completion, expose the next valid action. Trigger it with the supported inputs and confirm reset clears the strip.
3. **Enforce legibility and contrast floors.**
   - **Rendered text body height:** `>= 26 px` at 1080p (`52 px` at 4K) on console/TV, `>= 18 px` at 1080p on desktop/VR, DPI-scaled on mobile. Never substitute zoom magnification for base size.
   - **Scaling:** support up to `200%` text scaling with single-axis scroll only and zero clipped or overlapping controls.
   - **Contrast:** `>= 4.5:1` for standard text, `>= 3:1` for large text, icons, and UI components, `7:1` in optional high-contrast mode—measured against the **worst** background behind the UI (add semi-opaque backing panels or outlines over busy gameplay, and keep high contrast toggleable rather than forced globally).
   - **Long text blocks (>2 lines):** `>= 1.5x` line spacing, `<= 80` chars/line (`40` for CJK), player-paced advance (never auto-dismiss comprehension text).
4. **Ship complete subtitles, targets, motion opt-outs, and color independence.**
   - **Subtitles:** on by default or toggleable before intro, larger than menu text, `<= 40` chars/line, `<= 2` lines (offer 1-line option where settings exist), mixed case, sans-serif option, configurable background opacity (`0–100%`), speaker labels + offscreen direction, concise task-relevant timing paired with audio.
   - **Targets & touch:** `>= 24x24` CSS px minimum (`44x44 pt` preferred on touch) with clear spacing so adjacent controls never mis-tap.
   - **Motion & color:** provide opt-outs/sliders for camera shake, head bob, motion blur, sway, and animated UI sharing space with text; never encode essential status in color alone (pair with shape, icon, outline, or label, avoiding sole red-green or blue-orange distinctions).

## Anti-patterns

- **Generic stat boxes filling all four corners** -> Keep only urgent play cues on-screen; move secondary info to inspect/pause and shape panels to the game's motif.
- **Unreadable bare text over bright/moving gameplay** -> Add semi-opaque containers, scrims, or high-contrast outlines before recoloring world art.
- **Hue-only health, objective, or lock status** -> Add a second non-color channel (icon, shape, text, or pattern).
- **Stylized display font used for dense body copy or tiny counters** -> Keep expressive lettering on headers/titles and crisp readable type with tabular numerals on changing values and body text.
- **Auto-dismissing tutorials or untrapped dialog focus** -> Require player input to advance instruction text and trap keyboard/gamepad focus cleanly inside active modals.

## Verification

- Inspect real screenshots at output resolution over the busiest gameplay background: check text body height, worst-case contrast, digit stability, and zero overlap/clipping.
- Test keyboard/gamepad focus traversal through every interactive screen and modal, plus touch reach/spacing if mobile is supported.
- Check colorblind simulation (or grayscale) to confirm zero hue-only states, verify 200% text scaling reflow where configurable, and reconcile any storefront accessibility tags with implemented settings.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
