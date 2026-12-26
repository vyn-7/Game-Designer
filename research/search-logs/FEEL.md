# Search log — FEEL stream (game feel, input, juice, technical art)

Questions driving the search: (1) what is the canonical articulation of "game feel" and its metrics? (2) what do shipped sources say about input-forgiveness numbers (coyote time, buffering, variable jump)? (3) what is the juice method and what techniques/numbers does it actually name? (4) what technical-art foundations (animation principles, particle/render budget) underpin juice effects?

| Date | Engine / source | Exact query or action | #results skimmed | #included | Reason for exclusions |
|---|---|---|---|---|---|
| 2026-12-25 | web_search | `Steve Swink "Game Feel" book "virtual sensation" input response context` | 5 | 3 | Perlego/goodreads kept as corroboration only; Wikipedia excerpt used as lead, not evidence |
| 2026-12-25 | web_search | `"juice it or lose it" Jonasson Purho slides grapefrukt` | 5 | 3 | talkstowatch.com / hackertube.ai / designcanon.in are AI-written summaries — corroboration only, never evidence; prototyprally playable page kept as link from README |
| 2026-12-25 | web_search | `Vlambeer "art of screenshake" Jan Willem Nijman slides vlambeer.com` | 5 | 2 | videohighlight.com AI summary rejected as evidence (unreliable paraphrase); gamedesign.gg kept as listing corroboration; itch.io remake excluded (derivative) |
| 2026-12-25 | web_search | `Lasseter 1987 "Principles of Traditional Animation Applied to 3D Computer Animation" SIGGRAPH pdf` | 5 | 2 | ACM DL abstract page used for bibliographic record only (paywalled); uni-magdeburg BibTeX kept as corroboration |
| 2026-12-25 | web_search | `"Celeste and TowerFall Physics" GDC talk coyote time input buffering gdcvault` | 5 | 1 | frameadvance.net / jaatster-blip / teemo.dev surfaced as leads only (secondary or AI-verified claim sites) — none registered; their source pointer (NoelFB/Celeste) was followed instead; GDC talk video not located/watched |
| 2026-12-25 | web_search | `realtimerendering.com "Real-Time Rendering" fourth edition free sample chapter` | 5 | 1 | free Collision Detection / Ray Tracing chapters not needed for this stream; front-matter PDF registered |
| 2026-12-25 | web_search | `NVIDIA GPU Gems book free online gpugems developer.nvidia.com chapter particles` | 5 | 1 | GPU Gems 1/2 part pages skimmed; GPU Gems 3 ch. 23 registered (particles = the juice-relevant VFX) |
| 2026-12-25 | web_extract | `gameprogrammingpatterns.com/game-loop.html` (full chapter); `courses.cs.washington.edu/.../lasseter.pdf`; `gamedeveloper.com ... building-better-action-games`; `github.com/grapefrukt/juicy-breakout` | 4 | 4 | — |
| 2026-12-25 | Direct (git clone + grep) | cloned `NoelFB/Celeste` at `1b0ce45c75e05649ae91b44a8bb6b196684e4352`; grepped `JumpGraceTime|VarJumpTime|BufferTime|coyote|Buffer` across `Source/`; read `Player.cs` lines 2961-2976 | n/a | 1 | No `BufferTime` constant found in `Source/Input/` (gap, recorded below) |
| 2026-12-25 | web_extract | `developer.nvidia.com/.../chapter-23-high-speed-screen-particles`; `realtimerendering.com/Real-Time_Rendering_4th-TOC_Preface_Intro_Bib_Index.pdf` | 2 | 2 | — |
| 2026-12-25 | Direct (GitHub API) | repo metadata + HEAD/last-commit for `NoelFB/Celeste` and `grapefrukt/juicy-breakout` (dates, license, commit pin) | 2 | 2 | — |

## Coverage and gaps

NOT examined / not done:
- Neither talk video was watched (no transcripts pulled): the juice talk rests on its companion repo/README, and the screenshake talk rests on one contemporaneous Game Developer writeup. Both depths recorded honestly (S-FEEL-003 partial, S-FEEL-005 snippet).
- juicy-breakout source code was not opened (ActionScript; README only), so per-layer technique implementation details are unverified.
- Celeste's jump-buffer duration was not verified: `Input.Jump.ConsumeBuffer()` calls are real, but no `BufferTime` constant surfaced in the grep of `Source/Player/` and `Source/Input/`.
- Swink's book was read at Google Books preview depth only (no library/paid copy in this environment); the six-metric taxonomy and three principles are verified, the remaining principle list is not.
- Lasseter's paper was read to roughly half depth; the timing/staging/follow-through detail sections fell in the omitted middle.
- No HCI/input-latency literature (poll-to-photon delay budgets, keying-delay studies) was searched — input-latency numbers are intentionally NOT claimed anywhere in this stream.
- Only two genre exemplars (precision platformer, twin-stick-ish shooter); 3D/camera-driven feel is unexamined.
- No empirical/perceptual studies of screenshake, hitstop or squash-and-stretch were searched; all juice claims are practitioner evidence.
- The GDC talk "Celeste and TowerFall Physics" was not located as a watchable primary in this session; the released source (S-FEEL-007) replaced it as the input-stream anchor.
