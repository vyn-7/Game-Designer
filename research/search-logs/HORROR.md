# Search log — HORROR stream (horror, suspense and emotional pacing design)

Questions driving the search: (1) which design levers for fear/suspense in games are backed by
empirical research? (2) how should fear be paced over time (tension/release, scare density,
downtime)? (3) why do players seek out and enjoy fear? (4) what changes in VR? (5) what remains
unproven and should become this repository's bench hypotheses?

Searches and fetches were performed 2026-12-25. "Included" means carried into the source register;
film-psychology sources are included deliberately (the interactive-fear literature is small and
itself builds on the film canon).

| Date | Engine / source | Exact query or action | #results skimmed | #included | Reason for exclusions |
|---|---|---|---|---|---|
| 2026-12-25 | web_search | `horror game design fear player experience empirical study presence` | 8 | 4 | MDPI MTI Resident Evil Village mixed-methods study excluded (redundant with stronger VR studies); SVR Brazil presence/sentiment analysis excluded (n=4 interviews); RE7 Springer chapter excluded (redundant with Lemmens 2021); Jicol CHI 2023 kept as lead then fetched |
| 2026-12-25 | web_search | `Hoffner Levine 2005 "Enjoyment of Mediated Fright and Violence" meta-analysis Media Psychology` | 5 | 2 | APA PsycNet duplicates excluded; publisher page + uky PDF lead kept (PDF fetch failed, see fetches) |
| 2026-12-25 | web_search | `Zillmann 1986 "opposite-gender companion" horror distress delight attraction excitation transfer` | 5 | 2 | Encyclopedia chapters used as corroboration only; LIU undergraduate thesis excluded (non-primary); psycnet record kept |
| 2026-12-25 | web_search | `Comisky Bryant 1982 "Factors Involved in Generating Suspense" Human Communication Research` | 5 | 2 | ERIC + Semantic Scholar records kept as metadata corroboration; Wiley/OUP duplicates excluded (403 on fetch) |
| 2026-12-25 | web_search | `Perron "Silent Hill" "The Terror Engine" University of Michigan Press` | 5 | 3 | Google Books preview excluded; UMich catalogue + JSTOR OA + intro PDF kept |
| 2026-12-25 | web_search | `"Towards the Design of Affective Survival Horror Games" player affect authors` | 5 | 3 | 2014 CIG affective-adaptation follow-up excluded (not fetched, redundant for our purposes); IEEE + dblp records kept |
| 2026-12-25 | web_search | `"psychological responses to horror films" review Frontiers in Psychology 2019 authors` | 5 | 2 | Citing-article pages (Europe PMC) used only to confirm citation context; Frontiers article kept |
| 2026-12-25 | web_search | `GDC Vault horror game design talk fear tension Amnesia SOMA Alien Isolation` | 8 | 6 | FAITH art-direction talk excluded (aesthetics focus, already covered via roundup quote); Tajerian neuroscience magazine piece excluded (secondary science writing); remaining hits kept (roundup, two Vault pages, RPS, two GameDeveloper essays) |
| 2026-12-25 | web_search | `Frictional Games Amnesia blog "sound design" fear player design decisions` | 5 | 3 | altheragames.com marketing blog EXCLUDED: repeats an unsourced "70% of fear comes from sound design" statistic attributed to "Frictional design notes" - treated as an apocryphal number and not propagated; SOMA launch comment thread excluded (community noise) |
| 2026-12-25 | web_search | `Tinwell uncanny valley games eeriness facial expression study` | 5 | 4 | Psychopathy-perception 2013 paper excluded (tangential to fear design); HCI 2009 usability chapter excluded (redundant with JGVW/CHB studies) |
| 2026-12-25 | web_search | `Lin 2017 "fear" virtual reality survival horror fright reactions coping strategies study` | 5 | 3 | Encyclopedia entry excluded (secondary); Simulation & Gaming memory study excluded (off-topic); ACM mirror + dblp kept |
| 2026-12-25 | web_extract (fetch) | Frontiers review full HTML; CHI PLAY 16 PDF; Frictional blog front page; RPS feature; GameDeveloper mechanics-of-tension + 10-lessons roundup; arXiv 2312.15582 abs; GDC Vault x2 talk pages; ACM pages (Lin 2017, Tinwell 2011, Jicol 2023); Springer chapter (Dreadful Virtualities); Aalborg portal (Tinwell 2010); APA PsycNet (Zillmann 1986); tandfonline abstract (Hoffner & Levine) | 14 | 12 | uky.edu PDF (Hoffner & Levine) HTTP 403; academic.oup.com (Comisky & Bryant) HTTP 403 - both remain snippet/abstract depth |
| 2026-12-25 | Semantic Scholar API | single-paper lookups for DOIs 10.1007/s10055-021-00555-w, 10.1007/978-3-319-76270-8_17, 10.1145/3544548.3581448, 10.1111/j.1468-2958.1982.tb00682.x, 10.1109/ACII.2013.101, 10.1080/08838151.2015.1029128 (batch call rate-limited; retried singly) | 6 | 6 | Madsen 2016 and Lynch & Martins 2015 metadata verified but full abstracts unobtainable (ACM 403; tandfonline paywall) - both used only as described inside S-HORROR-001, not registered as standalone sources |

## Coverage and gaps

NOT examined / not done:
- The GDC talks themselves were not watched; Vault pages give the official overview text only
  (S-HORROR-016, S-HORROR-017 are abstract-depth by construction).
- Full texts not read (paywalls/403s): Hoffner & Levine 2005, Comisky & Bryant 1982, Lin 2017,
  Lemmens 2021, Vachiratamporn 2013 - all used at abstract or snippet depth and their claims carry
  reduced confidence accordingly.
- No source found that tests scare randomization, optimal scare density/spacing intervals, or
  save-point spacing in games: the corresponding register items are practitioner heuristics or
  flagged hypotheses, not measured effects.
- Madsen 2016 (agency and fear) and Lynch & Martins 2015 (fear experiences with video games) were
  used only as reported inside the Martin 2019 review; the primary papers were never fetched.
- Interactive-drama/AI-director approaches to pacing (e.g., L4D-style AI directors) were not
  searched; likely a follow-up stream item.
- Cross-cultural and non-English fear research not examined (Martin 2019 flags the same gap).
- Contradicting/null findings were searched for inside the corpus read and recorded in claim
  `qualifies` fields; no dedicated falsification sweep of non-horror emotion literature (e.g.,
  boredom with repeated startle) was performed.
