# Multiplayer social design evidence notes

Base register: `research/claims/SOCIAL.yaml`; synthesis: `research/syntheses/SOCIAL.md`. Moved out of runtime `SKILL.md` per D-023.

## Claims and evidence tiers

- [C-SOCIAL-001] Authoritative server + client-side prediction + server reconciliation + entity interpolation + lag compensation rewind (Valve Source docs + Gambetta walkthrough; `technically_verified`, high).
- [C-SOCIAL-002] Deterministic lockstep command scheduling and day-one per-subsystem divergence checksums (Age of Empires GDC 2001, full read; `professionally_documented`, high).
- [C-SOCIAL-003] Action latency sensitivity ranked by precision demand and deadline sharpness (Claypool & Claypool, CACM 2006, abstract read; `benchmark_supported`, medium).
- [C-SOCIAL-004] Separate skill model, ranking presentation, and matchmaking queue; tune fairness-vs-wait per audience (Menke, Activision GDC 2016, snippet read; `practitioner_heuristic`, low).
- [C-SOCIAL-005] Co-op intensity pacing controller (`3–5 s` peak, `30–45 s` relax starting points released at natural breaks; Valve AIIDE 2009, full read; `professionally_documented`, medium).

## Limitations

- No universal millisecond latency caps are supported by this register; measure on real player networks, not localhost.
- Social-safety defaults (mute/block/report, griefing-vector rules, lobby segmentation) are conservative professional practice with no backing claim in this register.
- Every cited claim is `tested_in_repo: false`.
