# Search log - LEVEL stream (level design, encounters, spatial cognition)

Questions driving the search: (RQ1) which layout/wayfinding procedures most reliably improve
navigation in 3D game spaces (landmarks, legibility, aid design)? (RQ2) how should encounters be
placed and paced so difficulty reads as designed tension rather than noise? (RQ3) what do
navigation aids do to spatial learning, and when should each aid type be used? (RQ4) how much of
architecture/urban-design theory (Lynch, circulation principles) transfers to game levels?

| Date | Engine / source | Exact query or action | #results skimmed | #included | Reason for exclusions |
|---|---|---|---|---|---|
| 2026-12-25 | web_search | `Darken Sibert "navigating large virtual spaces" pdf wayfinding` | 5 | 3 | IJHCI paywalled landing pages excluded; kept CHI '96 paper (ACM fullHtml) + dblp pointers |
| 2026-12-25 | web_search | `Vinson "design guidelines for landmarks" virtual environments CHI 1999 pdf` | 5 | 2 | IxDF proceedings page excluded (aggregator); kept NRC/arXiv accepted manuscript |
| 2026-12-25 | web_search | `Steck Mallot "role of global and local landmarks" virtual environment navigation 2000` | 5 | 1 | Abstract page kept; no open full text found (MIT Press paywalled) |
| 2026-12-25 | web_search | `minimap wayfinding video game study spatial cognition` | 5 | 3 | Kept Khan & Rahman IJHCI PDF (author-hosted), 2024 Cartography mini-map paper (rejected later: abstract unreachable/paywalled), IEEE impossible-spaces minimap paper (rejected: niche VR room-scaling focus, abstract only) |
| 2026-12-25 | web_search | `Ishikawa GPS mobile navigation wayfinding spatial knowledge study pdf` | 5 | 1 | APA PsycNET + T&F landing pages paywalled; registered as snippet-depth qualifying source only |
| 2026-12-25 | web_search | `"AI Systems of Left 4 Dead" Michael Booth pdf valvesoftware` | 5 | 1 | Scribd/DocsLib mirrors excluded (unauthorized copies); kept Valve's own steamcdn PDF |
| 2026-12-25 | web_search | `Dan Taylor "Ten Principles for Good Level Design" GDC vault` | 5 | 1 | gamedeveloper.com video page + archive.org upload excluded (no transcript; secondary summaries unreliable); kept Vault page as snippet pointer |
| 2026-12-25 | web_search | `Harvey Smith "The Architecture of Level Design" 2001` | 5 | 1 | Kept GameDeveloper.com article of the GDC 2001 talk; FDG '11 Splinter Cell space-syntax paper flagged, full text later unreachable (see below) |
| 2026-12-25 | Semantic Scholar API (curl) | 6 queries: wayfinding video game level design landmarks / design patterns FPS levels Hullett / DDA Hunicke / space syntax game level / wayfinding game study CHI PLAY / encounter design pacing empirical | 0 | 0 | All requests returned HTTP 429 (rate-limited, no API key); no data used from S2 |
| 2026-12-25 | web_search | `Hullett Whitehead "design patterns in FPS levels" FDG 2010 pdf` | 6 | 1 | Kept UCSC author-hosted PDF; ACM abstract page secondary |
| 2026-12-25 | web_search | `"space syntax" video game level design analysis Splinter Cell FDG` | 6 | 1 | Nottingham repository accepted manuscript blocked by Cloudflare challenge on download; dropped from register (no fetched content) |
| 2026-12-25 | web_search | `Hunicke "dynamic difficulty adjustment" games AIIDE pdf` | 6 | 2 | Kept Hunicke & Chapman 2004 (author PDF) + ACM "Case for DDA" (rejected: duplicate mechanism, ACM blocked) |
| 2026-12-25 | web_search | `Lynch "the image of the city" paths edges districts nodes landmarks pdf` | 6 | 1 | Kept the reprinted chapter PDF; other mirrors (pdfcoffee, scribd) excluded as unauthorized |
| 2026-12-25 | web_search | `video game wayfinding landmarks player study CHI PLAY` | 6 | 3 | Kept Johanson et al. CHI PLAY '17 (ACM), FDG '25 "Image of the Open World Game", FDG '26 "On My Mark"; indoor-guided-navigation OSTI record excluded (not game-relevant) |
| 2026-12-25 | web_extract | Valve steamcdn Booth PDF; UCSC Hullett PDF; Lynch chapter PDF; ACM Johanson page; ACM Darken fullHtml | 5 | 5 | Booth/Hullett/Lynch full text captured; Johanson and Darken rendered abstract + references only (paywalled/blocked full text) |
| 2026-12-25 | curl + pdftotext | arXiv Vinson PDF; Brown Khan PDF; Northwestern Hunicke PDF; Nottingham space-syntax manuscript | 4 | 3 | Nottingham download returned a Cloudflare challenge page, not the PDF - excluded |
| 2026-12-25 | web_extract | ACM FDG '26 "On My Mark" full text; ACM FDG '25 "Image of the Open World" PDF; GameDeveloper Harvey Smith article; GDC Vault Taylor page | 4 | 4 | Vault page yielded metadata only (recorded as snippet); others read |
| 2026-12-25 | web_search | `Gomez-Maureira "Level Design Patterns That Invoke Curiosity-Driven Exploration" CHI PLAY 2021 dl.acm.org` | 5 | 1 | ACM PDF download blocked (captcha page, 5 KB); abstract read from landing page |
| 2026-12-25 | web_search | `Steck Mallot 2000 Presence abstract` (second pass) | 5 | 1 | Full abstract captured from ACM page rendering; still no full text |
| 2026-12-25 | web_search + curl | `"On My Mark" ... authors FDG 2025` / dblp / FH Ooe pure page | 8 | 2 | Used only to confirm author list (Lankes, Haunschmied, Hödlmoser, Matzka) and n = 21 within-subjects design |
| 2026-12-25 | web_search | `Lankes "On My Mark" waypoint marking curiosity Haunschmid authors list` | 5 | 3 | Confirmed n = 21 and null self-report curiosity result (p = .302) from ACM/FH abstracts |

## Coverage and gaps

NOT examined / not done:
- Full texts behind paywalls were never read: Darken & Sibert CHI '96 body, Steck & Mallot Presence
  body, Johanson et al. CHI PLAY '17 body, Gómez-Maureira et al. 2021 body, Ishikawa et al. 2008 body.
  All four experiments enter this register at abstract depth; no number from their bodies is quoted.
- Dan Taylor's "Ten Principles" video was not watched (no transcript found); the source is
  snippet-depth and supports no claim.
- Space-syntax analysis of game levels (FDG '11 Splinter Cell paper) could not be fetched past a
  Cloudflare challenge and was dropped entirely; the stream therefore has no space-syntax source.
- Semantic Scholar API was rate-limited (429) for every query; citation-graph traversal in both
  directions was done only via the reference lists that appeared in fetched pages.
- No dedicated search was made for speedrun/competitive level-design practice, roguelike/PCG level
  generation (possibly a separate procgen stream), or horror-specific spatial design (separate
  stream). Encounter claims here are limited to pacing/geometry; tuning-specific difficulty work is
  deferred to the difficulty stream.
- No contradicting/null-result sweep was found for the AI Director pacing model or the FPS pattern
  taxonomy beyond what the sources themselves state; independent replications of L4D's pacing
  numbers (90-180 s, 30-45 s) were not searched for and may not exist publicly.
