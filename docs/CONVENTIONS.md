# Data conventions

All registers are YAML so they are diff-friendly and machine-validated by `tools/validate.py`.
Each research stream writes its **own** files (no shared-file edits), the validator merges them.

## 1. Source register — `research/sources/<stream>.yaml`

```yaml
- id: S-<STREAM>-001          # unique, stable; STREAM is an uppercase tag e.g. BENCH, HORROR, LEVEL
  title: "Exact title"
  authors: ["Last, F.", "..."]   # or organisation
  year: 2026
  venue: "arXiv / CHI 2019 / GDC 2015 talk / official docs / GitHub repo"
  url: "https://..."             # must be a URL you actually fetched or that resolved
  doi: "10.xxxx/..."             # optional
  evidence_type: peer_reviewed | systematic_review | benchmark | official_docs | postmortem | practitioner_talk | book | open_source | community | opinion
  read_depth: full | partial | abstract | snippet   # HONEST: what you actually read
  accessed: 2026-12-25
  version: "v2 / commit abc123 / 2025 edition"   # optional; required for benchmarks & repos
  license: "MIT"                  # optional; required for repos/datasets
  notes: "1-3 lines: what it is, method, sample size, key limitation"
```

Rules: never invent a source. If a URL could not be fetched, either drop the source or set
`read_depth: snippet` and say so in `notes`. A book you know of but did not read is `read_depth: snippet`
at best and may NOT be the sole support for an `empirically_supported` claim.

## 2. Claim register — `research/claims/<stream>.yaml`

```yaml
- id: C-<STREAM>-001
  claim: "Exact, actionable recommendation phrased as a rule an agent can apply."
  domain: level_design            # see domain list below
  category: empirically_supported | benchmark_supported | technically_verified | professionally_documented | practitioner_heuristic | project_hypothesis | subjective_judgment
  supports: [S-LEVEL-003, S-LEVEL-007]
  qualifies: [S-LEVEL-010]        # contradicting / limiting sources; [] if none found (say so in limitations)
  methodology: "e.g. between-subjects lab study, n=48; or 'postmortem, single studio'"
  confidence: high | medium | low
  conditions: "When the rule applies"
  limitations: "When it does not / what is unknown"
  used_by: [level-layout]         # skill ids (may be filled later)
  tested_in_repo: false           # becomes a bench case id list once tested, e.g. [B-LVL-004]
  last_verified: 2026-12-25
```

Domains: `core_loop, systems, level_design, horror, ux_hci, game_feel, visual_perception, motivation_progression,
multiplayer_social, economy, difficulty_encounter, analytics_playtest, technical_art, production, agent_skills, evaluation`.

Category discipline:
- `empirically_supported` requires at least one `peer_reviewed`/`systematic_review` source read at `partial` or `full`
  depth whose study actually tested something close to the claim.
- A GDC talk or designer book is `professionally_documented` or `practitioner_heuristic`, never `empirically_supported`.
- If you are extrapolating from adjacent research (e.g., web usability → game HUD), say so and downgrade.

## 3. Search log — `research/search-logs/<stream>.md`

Table of: date, database/engine, exact query, #results skimmed, #included, reason for exclusions.
Plus a "Coverage and gaps" section stating what was NOT examined.

## 4. Synthesis — `research/syntheses/<stream>.md`

Research questions → findings (citing claim ids) → contradictions → open questions → testable hypotheses
→ implications for skills (procedural, not summary).

## 5. Skills — `skills/<skill-id>/SKILL.md`

Agent Skills format (YAML frontmatter `name`, `description`, plus repo metadata under `metadata:`).
Required body sections (validator-enforced): `## When to use`, `## Inputs`, `## Procedure`,
`## Failure detection`, `## Corrective actions`, `## Outputs`, `## Verification`, `## Failure recovery`,
`## Limitations`, `## Evidence`. Claim ids are referenced inline as `[C-XXX-000]`.

## 6. Bench cases — `bench/cases/<family>/<case-id>.yaml`

See `bench/README.md`.
