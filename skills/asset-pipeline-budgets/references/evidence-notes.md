# Asset pipeline budgets evidence notes

Base register: `research/claims/FEEL.yaml`, `research/claims/BENCH.yaml`. Moved out of runtime `SKILL.md` per D-023.

## Claims and evidence tiers

- [C-FEEL-003] Fixed update step must stay longer than worst-case update time (`professionally_documented`, high).
- [C-FEEL-004] Independently toggleable effect layers allow clean ablation and cuts (`technically_verified`, medium).
- [C-FEEL-006] Twelve animation principles (anticipation, volume-preserving squash/stretch, staging) as real-time motion baseline (`practitioner_heuristic`, high).
- [C-FEEL-007] Frame budget (`1000 / target_fps`), before/after profiling on target hardware, and reduced-resolution off-screen particle targets for fill-rate limits (`professionally_documented`, medium).
- Precedence, fallback, and anti-pattern format rules: [C-BENCH-009], [C-BENCH-010], [C-BENCH-013].

## Limitations

- Evidence base is thin (two `technical_art` claims in `FEEL`), so this skill remains `experimental`.
- No universal polycount, texel-density, draw-call, or texture-memory caps exist in the register; derive caps from target-platform docs and live profiling.
- Off-screen particle target magnitudes originate from 2007-era GPU economics; the architectural lever remains valid, but measure savings on current target hardware.
