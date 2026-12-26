# Search log — UX stream (game UI/UX, readability and accessibility)

Questions driving the search: (1) what checkable rules govern readable game text (size, scaling,
contrast, spacing, line length)? (2) what do platform holders and store ecosystems mandate (XAG,
Apple HIG, Accessible Games Initiative tags)? (3) what peer-reviewed evidence exists about reading
and perceiving game UI (subtitles, captions, HUD legibility)? (4) how should an accessibility pass
be scoped and ordered?

| Date | Engine / source | Exact query or action | #results skimmed | #included | Reason for exclusions |
|---|---|---|---|---|---|
| 2026-12-25 | web_search | `Xbox Accessibility Guidelines text readability text scaling subtitles official Microsoft XAG` | 5 | 4 | docs.xbox.com duplicates of the learn.microsoft.com pages excluded from registration (same content) |
| 2026-12-25 | web_search | `gameaccessibilityguidelines.com ensure text is readable subtitles contrast basic` | 5 | 3 | GAG checklist XLSX used only to corroborate list wording; full-list page duplicate of basic page |
| 2026-12-25 | web_search | `video game subtitles readability reading speed study peer-reviewed` | 5 | 4 | PubMed record of a 2026 role-based eye-tracking study kept as lead only (register not extended to it) |
| 2026-12-25 | web_search | `video game HUD readability transparency clutter study peer-reviewed` | 5 | 2 | Human Factors HMD navigation study (aviation/VR, not game UI), DiVA student thesis, VR diegetic-UI paper, Fragoso LNCS qualitative study: leads only, not registered |
| 2026-12-25 | web_search | `Yuan Folmer Harris "Game accessibility: a survey" Universal Access in the Information Society` | 5 | 2 | ACM DL duplicate of the Springer record; volume TOC page duplicate |
| 2026-12-25 | web_search | `Accessible Games Initiative tags "clear text" ESA accessibility feature tags` | 5 | 4 | IGN/GDC-News coverage used only to corroborate the 24-tag launch (2025), not registered as evidence |
| 2026-12-25 | Direct fetch (web_extract) | XAG 101, 102, 104, 117 (learn.microsoft.com) | 4 | 4 | — |
| 2026-12-25 | Direct fetch (web_extract) | WCAG 2.2 Understanding pages: contrast-minimum, resize-text, text-spacing, target-size-minimum, non-text-contrast | 5 | 5 | Full WCAG spec and the remaining ~80 SCs not read |
| 2026-12-25 | Direct fetch (web_extract) | Apple HIG Accessibility; BBC Subtitle Guidelines (old github URL redirected to bbc.co.uk); PMC12452717; ACM W4A-24 captions paper (fullHtml); Yuan et al. 2011 PDF mirror (csd.uoc.gr) | 5 | 5 | — |
| 2026-12-25 | Direct fetch (web_extract) | GAG subtitle-presentation page; GAG basic page; AGI Clear Text tag page | 3 | 3 | — |
| 2026-12-25 | Direct fetch (web_extract) | Semantic Scholar API record for DOI 10.1016/j.ijhcs.2015.11.001 (author/venue verification) | 1 | 1 | — |
| 2026-12-25 | Direct fetch (web_extract, FAILED) | HAL green-OA PDF of Caroux & Isbister 2016 (extractor timeout); ACM DL and ScienceDirect pages for the same DOI (HTTP 403) | 3 | 0 | Paper stays snippet-depth; registered honestly with verification method in notes |

## Coverage and gaps

NOT examined / not done:
- Sony/PlayStation and Nintendo accessibility guidelines were not searched at all — the platform
  comparison is Microsoft + Apple only, so platform-relative numbers may not generalize to those
  certification regimes.
- WCAG: only 5 of its success criteria were read directly (1.4.3, 1.4.4, 1.4.11, 1.4.12, 2.5.8).
  Motion (2.3.x), timing adjustments (2.2.x), use-of-color (1.4.1) and reflow (1.4.10) were not read
  first-hand; their game-side treatment here rests on XAG/Apple pages instead.
- Microsoft Accessibility Feature Tags page was read at snippet depth only; its 720p figures and the
  per-tag test procedures are not first-hand verified, and the page contains an unrepaired "4:5:1" typo.
- Netflix Timed Text Style Guide, CEA-608/708 and EBU-TT-D technical specs were not fetched; subtitle
  reading-speed numbers used here are broadcast/live-TV values (BBC) not game-validated.
- Photosensitivity (XAG 118, Harding test), screen narration/TTS (XAG 106), audio description (XAG 111)
  and remapping deep-dives were not read; they are adjacent to but outside this stream's readability focus.
- HUD literature was read at abstract/snippet depth only (publisher 403s); no full HUD study was read.
- No searches in languages other than English; no CJK-specific line-width sources beyond the XAG note.
- No player testing, contrast-tool runs, or game screenshots were measured; every number is as-published.

## 2026-12-26 · Scope of motion, color and timing guidance

Direct English-language follow-up, partial reads of three official documents.

- S-UX-008, [WAI Understanding SC 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html). Compared motion and auto-update criteria. Included only as a web comparison, with no inference about camera safety.
- S-UX-015, XAG 103. Searched for “simulation” and reviewed color configuration options. Included to separate internal screening from user testing.
- S-UX-016, XAG 116. Compared UI timeouts to core gameplay examples. Included to bound the advice for reading prompts.

These sources document guidance. No player or hardware test was conducted.
