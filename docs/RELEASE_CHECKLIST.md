# Release gates

A skill or revision is not considered validated because it is written, reviewed by its author, or
cited. Each gate below requires evidence. If a gate is not met, the skill remains `experimental`
or `candidate`, its scope is limited, and the gap is recorded in `docs/LIMITATIONS.md`.

## Gate status legend

- **met**: evidence exists and is linked from the skill/release record.
- **partial**: some evidence exists, gaps documented.
- **unmet**: no sufficient evidence yet.

## Gate 1 — Evidence quality

- [ ] Documented research basis for the domain; source register entries include honest
      `read_depth` and are reachable (manual/`tools/url_check.py` spot-check).
- [ ] Consequential rules cite claim ids; claims trace to sources.
- [ ] Contradictions/qualifying sources recorded; limitations explicit.
- [ ] Automated check: `python3 tools/validate.py --strict`.

## Gate 2 — Procedural completeness

- [ ] `SKILL.md` contains operational inputs, ordered procedure/decision rules, outputs,
      failure detection, corrective actions, verification, failure recovery, limitations, and
      evidence/provenance.
- [ ] A specialist other than the author can follow the procedure without inventing critical
      steps; reviewer records gaps.
- [ ] Required sections non-stub, context budget respected (<=500 lines/~5000 tokens).

## Gate 3 — Compatibility

- [ ] Skill is discoverable via router (`router/catalog.yaml` + `skills/game-design-router`) and
      Agent Skills frontmatter/description triggers are accurate.
- [ ] `tools/select_skills.py` selects it for representative tasks and does not overload context.
- [ ] Engine/platform instructions match current official docs and target tool capabilities
      (recheck platform facts before release).

## Gate 4 — Static quality and safety

- [ ] Validator passes (`ERROR` and relevant `WARN`); reference links resolve; no duplicate or
      conflicting skill guidance.
- [ ] Security/abuse review where applicable (e.g., remote validation, data handling, no secrets
      or unsafe actions in procedures).
- [ ] Third-party tooling use/adaptation documented (`research/benchmarks/tool-probe-results.md`).

## Gate 5 — Task-level evaluation

- [ ] Representative benchmark cases including edge and negative cases were attempted under the
      skill, with artifacts and check results recorded.
- [ ] Failure modes observed and either fixed or documented.

## Gate 6 — Comparative evaluation

- [ ] Controlled A vs C (and D where available) comparison executed using `eval/README.md`, with
      versions/budgets controlled, isolated state, randomized order, and repeats where feasible.
- [ ] Results include positive, null, and negative findings in `docs/RESULTS.md`.
- [ ] If not feasible, unavailability is explicitly documented and skill remains unproven.

## Gate 7 — Regression and cost evaluation

- [ ] New version does not introduce unacceptable regressions on previously evaluated cases;
      historical results retained.
- [ ] Token/context overhead, time, tool calls, and implementation complexity measured where
      feasible.

## Gate 8 — Human or gameplay evaluation

- [ ] For artistic, usability, player-experience, or level-quality claims, human review or
      playtest evidence collected per `docs/VISUAL_GAMEPLAY_ASSESSMENT.md` where feasible.
- [ ] If unavailable, the limitation is stated and no player-experience validation is claimed.

## Release decision record

Record release candidate id/version, gate statuses with evidence links, reviewer, date, and
scope restrictions in `docs/DECISIONS.md`. Current status for all skills is tracked in
`docs/LIMITATIONS.md` and `docs/RESULTS.md`.

## Commands

```bash
python3 tools/validate.py --strict
python3 -m pytest tests/ -q
python3 tools/url_check.py --manifest research/sources/index.yaml  # if a URL manifest is generated
```
