# Search log — SOCIAL stream (multiplayer, playtesting, analytics, production, procedural generation)

Questions driving the search: (1) What primary-source netcode and multiplayer-system guidance exists
(authoritative server/prediction/lag compensation, deterministic lockstep, matchmaking)? (2) What does
peer-reviewed and practitioner evidence say about how to run playtests and how to interpret them?
(3) What is the evidence base for gameplay telemetry/analytics and its limits? (4) What production
methods (continuous delivery, agile, crunch) are documented by studios and industry surveys?
(5) What procedural-generation methods and their limits are established (taxonomy, textbook, shipped
implementations, pacing directors)?

| Date | Engine / source | Exact query or action | #results skimmed | #included | Reason for exclusions |
|---|---|---|---|---|---|
| 2026-12-25 | web_search | `"1500 Archers on a 28.8" GDC Age of Empires network programming Terrano Bettner` | 5 | 1 | docslib/sudonull mirrors excluded (secondary); Yale-hosted GDC paper PDF included |
| 2026-12-25 | web_search | `Overwatch Gameplay Architecture and Netcode GDC 2017 gdcvault` | 5 | 1 | third-party reverse-engineering notes (LINCKODE, prometheus-titan) excluded as corroboration-only; Vault page paywalled to extraction |
| 2026-12-25 | web_search | `Valve latency compensation client/server developer.valvesoftware.com` | 5 | 2 | lobste.rs threads excluded (discussion, not source) |
| 2026-12-25 | web_search | `Gabriel Gambetta fast-paced multiplayer client-server game architecture` | 5 | 1 (series: parts I/II/IV fetched) | live-demo page excluded from register (no new method) |
| 2026-12-25 | web_search | `Claypool "Latency and Player Actions in Online Games" Communications of the ACM 2006` | 5 | 1 | ACM DL paywalled page + dblp used only for metadata; WPI author page (abstract) included |
| 2026-12-25 | web_search | `Pinelle "Heuristic Evaluation for Games" CHI 2008 usability principles pdf` | 5 | 1 | docslib mirror excluded; NEU course PDF unextractable (HTTP 422) -> ACM landing page (abstract) used |
| 2026-12-25 | web_search | `Korhonen Koivisto "Playability heuristics for mobile games" MobileHCI 2006` | 5 | 0 | ACM PDF fetch timed out twice; dropped from register (not registered at snippet-only since free text was never seen) |
| 2026-12-25 | web_search | `Desurvire Wiberg "Game Usability Heuristics (PLAY)" 2009 pdf` | 5 | 1 | psycnet/dl.acm landing pages metadata-only; METU OCW full PDF included |
| 2026-12-25 | web_search | `"Game Analytics" El-Nasr Drachen Canossa Springer open access 2013 book` | 5 | 1 | dblp/OpenAlex excluded (metadata only) |
| 2026-12-25 | web_search | `Drachen Canossa Yannakakis "Tomb Raider Underworld" player modeling CIG 2009 gameplay metrics` | 5 | 1 | CIG 2010 prediction paper and dblp pages excluded (scope) |
| 2026-12-25 | web_search | `Togelius "Search-Based Procedural Content Generation: A Taxonomy and Survey" IEEE 2011` | 5 | 1 | IEEE CSDL + Semantic Scholar excluded (landing pages) |
| 2026-12-25 | web_search | `pcgbook.com Procedural Content Generation in Games Shaker Togelius Nelson free pdf` | 5 | 2 (site + chapter 1) | freecomputerbooks excluded (aggregator) |
| 2026-12-25 | web_search | `mxgmn WaveFunctionCollapse github procedural generation` | 5 | 1 | topics page, context7 mirror excluded; repo + GitHub API used |
| 2026-12-25 | web_search | `Tarn Adams GDC Dwarf Fortress "Practices in Procedural Generation" gdcvault` | 5 | 1 | Vault page paywalled; title/date/speakers verified via Vault listing + Dwarf Fortress wiki interview list + YouTube description |
| 2026-12-25 | web_search | `"Building Worlds Using Math(s)" No Man's Sky GDC 2017 gdcvault Innes McKendrick` | 5 | 1 | McKendrick's "Continuous World Generation" talk noted but not fetched (scope); Game Developer video page duplicate excluded |
| 2026-12-25 | web_search | `Michael Booth "The AI Systems of Left 4 Dead" Valve pdf` | 5 | 1 | scribd + simgrammar mirrors excluded |
| 2026-12-25 | web_search | `gdcvault playtesting talk lessons Riot OR Supercell OR Blizzard playtest` | 5 | 2 | "Playtesting Process for Ultra Small Teams" fetched but page was navigation-only -> dropped; Overwatch playtesting talk kept via Game Developer coverage |
| 2026-12-25 | web_search | `game playtesting empirical study CHI PLAY pdf` | 5 | 2 | Boolean-learning game paper excluded (off-topic) |
| 2026-12-25 | web_search | `postmortem Stardew Valley gamedeveloper.com` | 5 | 0 | no clean primary postmortem surfaced; awesome-list aggregator excluded; postmortems left as a gap |
| 2026-12-25 | web_search | `IGDA Developer Satisfaction Survey 2021 crunch pdf` | 5 | 1 | IGDA landing pages excluded (PDF summary report included; fetched twice, larger limit) |
| 2026-12-25 | web_search | `gdcvault analytics telemetry "data-driven" design decisions talk` | 5 | 3 | Meta VR-analytics and Rainbow Six talks surfaced but not fetched (scope: kept Kongregate talk + corroborating listings) |
| 2026-12-25 | web_search | `GDC talk matchmaking social systems vault "matchmaking"` | 5 | 1 | Halo 5 / NetEase matchmaking talks not fetched (scope); Menke talk kept via Vault + Game Developer coverage |
| 2026-12-25 | web_search | `"continuous delivery" OR "continuous deployment" games GDC talk vault` | 5 | 1 | Jenkins reporting + Git workflows talks excluded (build tooling, out of scope) |
| 2026-12-25 | web_search | `"Data-Driven or Data-Blinded" gdcvault analytics games GDC year` | 5 | 1 | Google Sheets talk list + scribd excluded as metadata-only corroboration; Kongregate blog found but not fetched |
| 2026-12-25 | Direct fetch (web_extract) | 36 URLs: Valve wiki x2, Gambetta x3, WPI, ACM x3, White Rose, METU OCW, Springer, Drachen PDF, Togelius PDF, pcgbook x2, GitHub (README + API), steamcdn, igda S3, O'Reilly, GDC Vault x7, gamedeveloper.com x3 | 36 | 24 registered | Vault login-walled pages recorded at snippet depth; navigation-only and redirect pages dropped |
| 2026-12-25 | Direct fetch (GitHub API) | `api.github.com/repos/mxgmn/WaveFunctionCollapse` + head commit | 2 | 1 | version/license/stars verified |

## Coverage and gaps

URL liveness note (checked 2026-12-25 with tools/url_check.py logic): 4 canonical URLs bot-block plain
HTTP clients (ACM DL x2 -> 403, Springer -> 503, O'Reilly -> 403) yet were fetched successfully through
an extraction service the same day; Togelius PDF returns 200 to a browser user agent (checker UA false
negative). The --stream SOCIAL flag of tools/url_check.py matches f.stem == tag.lower() and therefore
checks zero files for uppercase stream tags (tool quirk, not a data problem).

NOT examined / not done:
- No GDC talk video was watched (Vault pages are login-walled in this environment); four GDC talks are
  registered at snippet depth from Vault overviews or Game Developer coverage, and their claims are
  confidence-capped accordingly.
- Korhonen & Koivisto (MobileHCI 2006) playability heuristics: ACM PDF fetch timed out twice; dropped
  entirely rather than registered unseen.
- Pinelle CHI 2008 read at abstract depth only (course PDF unextractable); the ten heuristics' contents
  were not read.
- Claypool CACM 2006 read at abstract depth (author PDF links 404); no latency thresholds recorded.
- No postmortem sources were collected for production (search surfaced none cleanly); production
  evidence rests on one GDC talk overview, a snippet-depth book, and the IGDA survey.
- Multiplayer social systems beyond netcode/matchmaking (e.g., guilds/parties, voice/text chat, griefing
  moderation) were not searched; netcode dominates the multiplayer slice.
- Procedural generation: no ML/learned-content generation sources (post-2011 survey scope); WFC repo not
  executed; No Man's Sky technical talk (McKendrick) not fetched.
- Analytics: no telemetry-privacy/regulation sources; Game Analytics chapters unread (TOC only).
- Contradicting sources were sought via claims' `qualifies`, but no dedicated null-results search was run
  per sub-area (e.g., studies finding heuristic evaluation finds few real issues).
- ~14 non-registered leads (aggregate lists, mirrors, secondary write-ups) were skimmed and excluded; no
  systematic sweep of citations in either direction was performed.

## 2026-12-26 · Limits on prediction and lockstep

Direct English-language follow-up on two first-hand engineering accounts, both partial reads.

- S-SOCIAL-025, Riot Games. Searched the article for “rewind” and inspected the hit registration section. Included for the defender's perspective on delayed hits. The latency example illustrates the problem and supplies no recommended cap.
- S-SOCIAL-026, Glenn Fiedler. Inspected the Open Dynamics Engine demonstration and cross-build caveat. Included for the determinism failure mechanism. The demonstration cannot establish a scheduling horizon for strategy games.

No live networking tests or independent replay of the physics demo.
