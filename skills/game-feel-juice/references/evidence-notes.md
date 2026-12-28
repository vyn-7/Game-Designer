# Game feel and juice evidence notes

Base register: `research/claims/FEEL.yaml`; synthesis: `research/syntheses/FEEL.md`. Moved out of runtime `SKILL.md` per D-023.

## Claims and evidence tiers

- [C-FEEL-001] Six metrics and three principles as per-mechanic review checklist (`professionally_documented`, high; preview-depth verification on principle list).
- [C-FEEL-002] `0.1 s` coyote jump-grace timer (`JumpGraceTime = 0.1f`), buffered jump presses, `0.2 s` variable-jump hold (`VarJumpTime = .2f`), probed directly in Celeste source (`technically_verified`, high).
- [C-FEEL-003] Fixed update step longer than worst-case update time, max-updates escape hatch, render interpolation (`professionally_documented`, high).
- [C-FEEL-004] Toggleable layer-by-layer ablation on a minimal prototype (`technically_verified`, medium).
- [C-FEEL-005] Small counter-directional screen shake on fire/impact and outcome-neutral cosmetic randomness (e.g., 33% harmless death explosion) (`practitioner_heuristic`, medium; single trade-press writeup of unwatched talk).
- [C-FEEL-006] Animation principles as real-time motion baseline, with anticipation on telegraphs/windups and immediacy on player-critical responses (`practitioner_heuristic`, high).
- [C-FEEL-007] Off-screen reduced-resolution particle targets and frame-budget profiling (`professionally_documented`, medium).
- Format and precedence rules: [C-BENCH-009], [C-BENCH-010], [C-BENCH-013].

## Limitations

- Probed numbers come from one 2D precision platformer and one toy; transfer to 3D/camera-driven genres requires playtesting.
- No end-to-end poll-to-photon input-latency budgets, measured hitstop durations, or shake amplitudes exist in the registers; tune those in play.
- No controlled paired evaluation has tested this skill in this repository.
