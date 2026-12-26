# SWE-bench Verified — reading note (stream BENCH)

Sources: S-BENCH-003 (swebench.com/verified, full), S-BENCH-004 (OpenAI report, partial: head+tail, annotation-result tables skipped), S-BENCH-005 (GitHub repo README, full), S-BENCH-006 (original paper, abstract only).
Read 2026-12-25.

## What it measures
Reliable evaluation of autonomous issue resolution: given a repo and a real GitHub issue, produce a patch that resolves it. 500 instances human-validated for solvability, test correctness, and specification clarity. It contains NO skill conditions - it is a capability benchmark, useful here as the methodological reference for task validation and regression testing, not as skill evidence.

## Task construction
- Base: SWE-bench (2,294 issue-PR pairs from 12 Python repositories; arXiv:2310.06770, ICLR 2024 oral). Each instance = repo at pre-PR commit + issue text (problem statement) + PR diff (gold patch) + tests extracted from the PR.
- FAIL_TO_PASS tests (fail before the gold patch, pass after) decide the issue is solved; PASS_TO_PASS tests (pass before and after) guard unrelated functionality. Both sets must pass. Tests are not shown to the agent.
- Verified: OpenAI Preparedness + SWE-bench authors screened 1,699 samples with 93 professional Python developers; each sample labeled by 3 annotators on two 0-3 severity scales (underspecified problem statement; FAIL_TO_PASS tests that filter out valid solutions) plus a freeform flag; ensembling takes the MAX severity across annotators; samples with any label >=2 or flagged major issues are dropped; 1-4 h and >4 h estimates included by design, remainder random-sampled to 500. Difficulty labels retained (196 easy <15-min, 45 hard >1-h).

## Experimental conditions
Not applicable as a skill benchmark. The site maintains a "bash only" leaderboard evaluating bare LMs in mini-SWE-agent (minimal ReAct loop, no special scaffold) so LM results are comparable; leaderboard version numbers are mini-SWE-agent releases, and 1.x vs 2.x results are explicitly NOT comparable (action parsing vs tool calling).

## Verification method
Containerized Docker harness (adopted Jun 2024 with OpenAI support; current v5 CLI builds images from a task repo). Run FAIL_TO_PASS + PASS_TO_PASS against the agent's patch; gold-patch self-check exists (`swebench eval verified --gold`). Known infra pitfall documented in the README: results are cached by run_id + instance_id, so re-evaluating a changed prediction under the same run_id silently returns stale results - use a new run_id.

## Findings (including negative results about the benchmark itself)
- The original SWE-bench systematically underestimated models because of three defect classes: (1) overly specific or issue-unrelated tests (worked example: scikit-learn__scikit-learn-14520 requires raising a DeprecationWarning whose exact message was only agreed in the hidden PR discussion - nearly unsolvable from the issue text alone); (2) underspecified issue descriptions; (3) unreliable environment setups grading valid patches as failures.
- Human validation (drop-on-any-severe-label) fixed the measured subset; GPT-4o resolves 33.2% of Verified (2024); Agentless roughly doubled from 16% when measured on cleaner instances.
- Scaffold variance dwarfs model variance (GPT-4 on SWE-bench Lite: 2.7% to 28.3% across scaffolds) - evaluation conditions must be held fixed and reported.
- Stated limitations: static public-GitHub data is likely contaminated in pretraining; the suite covers a narrow slice of autonomy risk; annotations over-remove by design (max-severity ensemble).

## Version / license / reproducibility
Subset released Aug 2024; dataset SWE-bench/SWE-bench_Verified on HuggingFace; harness repo SWE-bench/SWE-bench, MIT, main branch as of 2026-12-25 (v5 CLI, 44 tags); OpenAI report updated 2025-02-24. Full annotation rubric and all annotations are published.

## Adopt / avoid for this repo
- ADOPT: the Verified validation protocol for OUR bench cases (multi-annotator severity screening, drop-on-disagreement-max, keep difficulty labels) [C-BENCH-016]; the FAIL_TO_PASS + PASS_TO_PASS pairing as the shape of our regression checks (new behavior works AND old behavior intact); oracle/gold-solution-must-pass-verifier as a publication gate for every case; explicit harness/model versioning on every leaderboard-style result.
- AVOID: scoring across harness versions as one series; run_id-style caching that can return stale results when inputs change; treating benchmark completion as design competence (it measures patch correctness only).
