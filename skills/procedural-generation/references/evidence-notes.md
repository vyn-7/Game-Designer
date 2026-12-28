# Procedural generation evidence notes

Base registers: `research/claims/SOCIAL.yaml`, `research/claims/BENCH.yaml`. Moved out of runtime `SKILL.md` per D-023.

## Claims and evidence tiers

- [C-SOCIAL-017] PCG taxonomy axes (online/offline, necessary/optional, control degree, generic/adaptive) and explicit evaluation-function gate for search-based PCG (IEEE TCIAIG 2011 survey; `empirically_supported`, medium).
- [C-SOCIAL-018] Quality, variety, creativity, and believability flags; offline generation for complex maps vs online for adaptation (PCG textbook ch. 1; `professionally_documented`, medium).
- [C-SOCIAL-019] WaveFunctionCollapse for local adjacency from examples; lacks global-structure guarantees and carries a custom `"Other"` license requiring check before redistribution (`technically_verified`, medium).
- [C-SOCIAL-020] Infinite math-only terrain is viable for small teams only when art is also procedural (snippet-depth talk; `practitioner_heuristic`, low).
- [C-SOCIAL-021] PCG adoption affects progression, economy, encounters, and QA across systems (snippet-depth; `practitioner_heuristic`, low).
- [C-SOCIAL-005] Online intensity controller for pacing population (`professionally_documented`, medium).
- Format, routing cap, and fallback rules: [C-BENCH-005], [C-BENCH-009], [C-BENCH-010], [C-BENCH-013].

## Limitations

- Taxonomy predates modern ML/learned generators; narrative and dialogue PCG are out of scope.
- Believability has no automated metric in the textbook; human visual sample review is required.
- WFC has not been executed or benchmarked inside this repository.
