# Decision pilot 01 · frozen before responses

Measure exact agreement on bounded, objectively decidable parts of game design.
This cannot score taste, open-ended design or whether a player understands the result.

- Use the first four IDs in each of MEC, VISUAL and WORLD in each of A, B, C and D.
  Four prompts per fresh history, one family prefix per batch. Twelve prompts,
  48 scored responses, 12 agent histories. Within a batch answers can influence
  each other. No independent repeats, significance tests or cross-model inference.
- A receives only questions. B adds general checking advice. C adds the relevant
  specialist files. D adds those files, the router, failure atlas and release checklist
  as static guidance. This tests supplied material, not automatic skill discovery.
- For remaining decision cases run C only in separate batches. Reserve any case
  explicitly tagged holdout for a later study. Give agents prompt and deliverable
  only, with no access to grading code, oracle values, other responses or feedback.
- Fresh Codex histories, inherited model, local shell and Python standard library,
  separate working directories on the same host. Use fixed task order within each
  matched batch and seeded shuffled arm dispatch. No individually enforceable token
  or time budget. Retain per-batch read reports separately from answer accuracy.
- Exact JSON integer arrays only. Missing, malformed or extra submissions fail.
  Keep initial failures. Audit disputed cases separately and document any revision
  before retesting. A full pass requires every answer. Never pool this score with
  human, visual, playtest, or uncalibrated judge results.
