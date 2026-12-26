# Pilot v3 summary

Pool: 2 artifact-grader cases with repaired formats (B-VIS-001 dispositions, B-UIX-001 box lists
plus grader object-box acceptance). Screening: one baseline run per case, Condition A.

- B-VIS-001: PASS (exit 0). The v2 dispositions defect is repaired; baseline conformed
  (gauge shifted 130 px within the 200 px bound, layer order fixes D1, dispositions fixed/fixed
  with rationale). Kept as compliance check only per provisional ceiling.
- B-UIX-001: 0/3 runs pass. Every run wrapped each layout.json key as a bare elements list;
  the grader requires a dict holding an elements list and reports missing elements for all four
  frames before element checks run. Box repair (four item lists) never executed. Zero capability
  evidence either way; classification broken_or_too_hard, cause = pack wrapper phrasing.
- Pool fingerprint re-verified against the freeze record (exact match ac9033b1...).
- Human visual check C2 excluded from scoring on both cases per freeze exclusions.
- Next: v4 freeze states the wrapper explicitly, then re-screen B-UIX-001.
