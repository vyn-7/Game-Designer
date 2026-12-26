# Research protocol

This repository treats every consequential game-design recommendation as a claim that must be
traceable to inspected evidence. This document defines the research process used by every
research stream. It adapts scoping-review discipline (PRISMA-ScR; see
`research/benchmarks/prisma-scr.md` for the adapted checklist) to an engineering repository rather
than a clinical review. PRISMA-ScR is a reporting framework, not evidence that our conclusions are
true.

## 1. Questions and scope

Each research stream starts from explicit questions and a domain scope. Research streams and their
deliverables are listed in `research/README.md`. Questions cover three kinds of output:

1. **Design rules** an agent can apply while making decisions.
2. **Diagnostic rules** that identify a failure symptom and point to a correction.
3. **Evaluation rules** that define observable acceptance criteria or a measurement procedure.

A source collection without operational implications is incomplete for this repository.

## 2. Adapted evidence hierarchy

The evidence hierarchy is task-relative. For an engine API, the engine's current official
documentation and a reproducible test outrank any general paper. For a player-experience claim,
peer-reviewed research outranks a designer's assertion.

| Rank | Evidence type (`evidence_type`) | Examples | Typical use |
|---|---|---|---|
| 1 | `systematic_review`, `peer_reviewed` | peer-reviewed studies, reviews, CHI/CHI PLAY/ICML papers | empirical claims about people, tools, or methods |
| 2 | `benchmark` | reproducible benchmarks with published methodology | performance of agents/skills under stated conditions |
| 3 | `official_docs` | engine/API specifications, accessibility guidelines, specs | technical feasibility, platform constraints |
| 4 | `postmortem`, `practitioner_talk`, `book` | GDC talks, documented production postmortems, design books | production methods and practitioner heuristics |
| 5 | `open_source` | reproducible implementations, issue histories | implementation verification |
| 6 | `community` | developer forums, player feedback threads | symptom discovery, not proof |
| 7 | `opinion` | unverified tutorials, marketing, unsourced lists | leads only; never sole support for a claim |

Rules:

- Match evidence to the question; do not use a general study as an engine specification or an
  engine doc as evidence about player enjoyment.
- Seek contradicting, null, and qualifying results deliberately. Record them in `qualifies`.
- A source's `read_depth` must be honest: `full`, `partial`, `abstract`, or `snippet`. A source
  that was not fetched at all must not be included.
- Never fabricate a paper, author, year, URL, number, quote, benchmark result, or finding.
- Never cite a source for a claim it did not test or document.

## 3. Search and screening workflow

For each stream:

1. **Plan**: state domains, questions, and likely keywords.
2. **Search**: search academic indexes (arXiv, ACM DL, Semantic Scholar, publisher pages), official
   documentation, benchmark repositories, and practitioner archives. Log the exact query or URL
   and date in `research/search-logs/<stream>.md`.
3. **Screen**: record how many results were skimmed, included, and excluded and why. Remove
   duplicates and off-topic items.
4. **Read**: inspect primary sources (HTML/PDF), not only snippets. Extract findings directly.
   Prefer papers, docs, and repositories over secondary summaries. Follow citations in both
   directions where practical.
5. **Register sources**: write `research/sources/<stream>.yaml` following
   `docs/CONVENTIONS.md`. Record version/commit for repositories and benchmarks and license where
   available.
6. **Extract claims**: write `research/claims/<stream>.yaml`. Each claim is an actionable rule,
   with conditions, limitations, confidence, and category discipline.
7. **Synthesize**: write `research/syntheses/<stream>.md` with findings tied to claim ids,
   contradictions, open questions, and testable hypotheses.
8. **Validate**: run `python3 tools/validate.py`; fix errors before reporting done.

## 4. Claim category discipline

Categories are defined in `docs/CONVENTIONS.md`. Key rules:

- `empirically_supported` requires at least one `peer_reviewed` or `systematic_review` source read
  at `partial` or `full` depth whose study actually tested something close to the claim.
- `benchmark_supported` requires a benchmark or peer-reviewed source that evaluated the claim
  under specified conditions.
- `technically_verified` requires official docs, reproducible implementation, or direct testing.
- `professionally_documented` / `practitioner_heuristic` cover GDC talks, books, and documented
  studio practice; never label these empirical proof.
- `project_hypothesis` is an assumption this repository intends to test.
- `subjective_judgment` is an experiential/artistic assessment requiring contextual criteria and
  human or player evaluation.

If a source is only snippet-depth, claims built solely on it must be low confidence. When evidence
is sparse or contradictory, lower confidence and state what remains unknown.

## 5. Uncertainty, contradictions, and staleness

- Record contradictory findings in `qualifies`; if none were found, say so in `limitations`.
- Do not describe a heuristic as a scientific law or a benchmark result as universal proof.
- Re-verify claims older than 365 days (`tools/validate.py` warns) or when a platform/API changes.
- Platform facts (engine limits, Roblox APIs, store rules) must be rechecked against current
  official documentation before release.

## 6. From research to skills and evaluation

Traceability chain required for each substantial rule:

`source -> claim -> skill procedure -> benchmark case -> evaluation result -> revision decision`

- Skills cite claim ids inline as `[C-STREAM-001]`.
- Claims list the skills that use them in `used_by` and test cases in `tested_in_repo`.
- Benchmark cases name the skills under test and a family rubric.
- Revisions record why the change was made, expected effect, and verification in
  `docs/DECISIONS.md`.
- Negative and null results remain in `docs/RESULTS.md` (or `eval/` artifacts) and inform
  revisions; they are never deleted to improve headline numbers.

## 7. Current execution status and limits

Research streams were run with bounded resources (web access, time, model assistance). Each
synthesis and search log documents what was actually examined and where gaps remain. A completed
source register is not a claim of comprehensive coverage of a discipline. Claim verification by
the authoring agent is not independent validation: skill effectiveness requires the controlled
evaluation described in `eval/README.md`, and visual/player claims require the procedures in
`docs/VISUAL_GAMEPLAY_ASSESSMENT.md`. Any gate not yet passed is listed in `docs/LIMITATIONS.md`.
