# UI/UX readability evidence notes

Moved from `SKILL.md` to stay under the 16,000-character cross-harness read cap. All operational gates and thresholds remain in `SKILL.md`.

## Detailed limitations

- All numbers are platform-relative guidelines, not measured perceptual constants: XAG px tables, Apple pt tables, and WCAG CSS px do not share a unit system, so no universal readable size exists [C-UX-001].
- Web-origin downgrades per CONVENTIONS: 200% scaling (WCAG 1.4.4), spacing ratios (WCAG 1.4.12), 24px targets (WCAG 2.5.8), and the contrast tiers are web-scoped rules that platform holders codified for games; no game-specific study validates the exact thresholds [C-UX-002, C-UX-003, C-UX-004, C-UX-010].
- Subtitle reading-speed caps are broadcast-derived (160-180 wpm live TV); transfer to game dialogue is an open question in the register [C-UX-005].
- The original HUD study [C-UX-013] is snippet-depth. The additional FPS experiments [C-INTERFACE-001] address specific decisions. Neither sets a universal layout.
- The top-four barrier order is complaint popularity, not need prevalence [C-UX-012].
- The three-failure-point model is a 2010/2011 survey; modern assistive hardware is outside its scope [C-UX-014].
- Photosensitivity guidance here is professional caution, not a claim in this register.
- Mis-tap rates at specific game-UI target sizes have no supporting study [C-UX-010].

## Detailed claim summary

Base register: `research/claims/UX.yaml` (15 claims, last_verified 2026-12-25):
- [C-UX-001] default text size floors, technically_verified, high confidence.
- [C-UX-002] 200% scaling, technically_verified, high; web origin noted.
- [C-UX-003] contrast tiers, technically_verified, high; configurability over maximization.
- [C-UX-004] spacing defaults, technically_verified, high; web-origin downgrade.
- [C-UX-005] subtitle package, technically_verified, high; two recorded contradictions.
- [C-UX-006] caption defect survey, empirically_supported (W4A 2024, n=73), medium.
- [C-UX-007] subtitle eye-tracking, empirically_supported (JEMR 2025, n=64), medium.
- [C-UX-008] motion opt-outs, technically_verified, high; single-source support (XAG).
- [C-UX-009] color independence, technically_verified, high; guideline-level support.
- [C-UX-010] target sizes, technically_verified, high; web-scoped exceptions.
- [C-UX-011] player-paced text, technically_verified, high; three concordant guidelines, no direct measurement.
- [C-UX-012] top-four barrier ordering, professionally_documented, medium; popularity bias.
- [C-UX-013] HUD layout A/B, benchmark_supported, low; snippet depth.
- [C-UX-014] three failure points, empirically_supported (UAIS 2011), medium; 2010-era survey.
- [C-UX-015] AGI tag reconciliation, technically_verified, medium; partial source depth.
- Interface composition (`interface-composition.md`): [C-INTERFACE-001], [C-INTERFACE-002], [C-INTERFACE-003], [C-INTERFACE-004], [C-INTERFACE-005], [C-INTERFACE-006].
- Typography and interactive controls (`type-and-controls.md`): [C-CONTROL-001], [C-CONTROL-002], [C-CONTROL-003], [C-CONTROL-004].
