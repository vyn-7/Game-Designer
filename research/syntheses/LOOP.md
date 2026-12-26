# Synthesis — stream LOOP: core loop, systems and economy design

## Research questions
- RQ1: What is a core loop, and how should it be documented and decomposed?
- RQ2: What makes a loop engaging and repeatable (rewards, tension, feedback)?
- RQ3: How should game systems be specified, shared, and tuned?
- RQ4: How should in-game economies be designed, balanced, and monetised?
- RQ5: What is missing (gaps), and which hypotheses should this repository test?

## RQ1 — What a core loop is and how to document it
Two independent practitioner traditions agree on the shape. Cook defines the loop as model -> action -> system -> feedback -> updated model, "fractal" across time scales, valuable through being exercised [S-LOOP-002, C-LOOP-001]. Kim (F2P) defines the core loop as the primary repeated user flow and phases it anticipation -> action -> reward, distinguishing it from the compulsion loop (a deliberately habitual chain aimed at neurochemical reward) [S-LOOP-004, C-LOOP-012]. Cook's skill atom (action -> simulation -> feedback -> modeling) is the atomic unit, and a linked skill chain is the mastery map used to find where content should be added and where players burn out [S-LOOP-001, C-LOOP-002]. Procedural takeaway: a loop spec must state the repeating activity chain, the nesting levels and their cadences, and the atom-level feedback for each step. Church adds the vocabulary check for every interaction: can the player form an intention, and is the consequence perceivable [S-LOOP-006, C-LOOP-007]? Finally, decide what should repeat at all: loops build transferable "wisdom" and evergreen value, arcs are one-shot payloads whose serialisation becomes a content treadmill [S-LOOP-002, C-LOOP-013].

## RQ2 — What makes a loop engaging and repeatable
Four levers, each with distinct evidence quality:
1. Reward scheduling. Hopson's translation of operant schedules: variable-ratio produces the highest steady activity; fixed-ratio produces pre-reward pauses that grow with the ratio (the churn mechanism behind rising XP curves); interval schedules pace sessions but create idle gaps; sharp drops in reward rate read as unfairness and cause quitting; concurrent activities cover motivational dips [S-LOOP-005, C-LOOP-008].
2. Uncertainty and suspense. Experiments show closer (higher-parity) matches are more enjoyable than dominant wins, mediated by suspense, even though dominance maximises perceived competence [S-LOOP-009, C-LOOP-004]. This directly informs difficulty ramps, matchmaking and comeback mechanics.
3. Legible cause and effect. Tight, multi-channel, clean-signal feedback lets every pass update the player's mental model; tightness is a dial, not a maximum (deliberate looseness creates expert depth) [S-LOOP-003, C-LOOP-003].
4. Structured review. GameFlow's eight elements (concentration, challenge, skills, control, clear goals, feedback, immersion, social interaction) form a heuristic evaluation checklist that in its validation distinguished a high-rated from a low-rated RTS [S-LOOP-008, C-LOOP-005].

## RQ3 — Specifying and tuning systems
MDA remains the shared systems vocabulary: mechanics give rise to dynamics give rise to aesthetics; the designer traverses in that order, the player consumes in reverse, and tuning iterates around the chain [S-LOOP-007, C-LOOP-006]. Cook's published critique stands next to it: MDA does not model the player experience and offers no testable structure, so it should be paired with skill-chain/loop modelling and logging [S-LOOP-001, C-LOOP-006 qualifies]. Cook's "tight systems" list (feedback strength, noisiness, sensory type, etc.) supplies the concrete tuning knobs [S-LOOP-003]. Procedural takeaway: system specs state target aesthetic -> dynamics -> mechanics in that order, then name the tightness knobs for each mechanic.

## RQ4 — Economies: design, balance, monetisation
- Vocabulary: an economy is resource generation, destruction, trading and/or zero-sum limits [S-LOOP-011, C-LOOP-009]. Player markets converge toward the supply/demand equilibrium "as if by magic" even when players do not know the curves; fewer players means wilder price fluctuation [S-LOOP-011].
- Inflation: positive-sum economies (most MMO gold faucets) shift demand up over time and price out new players; the fixes are negative-sum sinks (taxes, consumables, repair/burn) or capped generation [S-LOOP-011, C-LOOP-009].
- Long-horizon loops: the idle genre shows a complete numeric economy pattern — exponential growth of costs and rewards, short check-in sub-loops, offline progress (which made forced appointment timers unnecessary), and prestige resets that re-sell early-loop growth [S-LOOP-012, C-LOOP-010], with Kongregate production data behind the claims.
- Monetisation constraint: paid randomised rewards are gambling-adjacent — loot-box spend tracked problem-gambling severity (eta2=0.054) while non-random spending barely did (eta2=0.004), n=7,422 [S-LOOP-010, C-LOOP-011]. Design rule: deterministic purchases, earned randomness, or disclosed odds; never bolt paid variable-ratio rewards onto the loop without the ethics/regulatory check.

## Contradictions and tensions
- Challenge-skill balance (flow/GameFlow) vs suspense: GameFlow's "challenge" element implies matching challenge to skill, but Abuhamdeh et al. show suspense (outcome uncertainty) can be enjoyed at the cost of competence — a challenge-matched, easily-won loop is not automatically the enjoyable one [C-LOOP-005 qualifies C-LOOP-004's frame]. Resolution: apply challenge-skill matching to skill acquisition phases and outcome-uncertainty to competitive resolution phases.
- Fixed-ratio pauses (Hopson: avoid, they cause churn) vs idle-game exponential costs (Pecorella: costs grow super-exponentially and retention is "off the charts"). Resolution: idle games convert the pause into anticipation via offline progress and prestige resets — the pause is scheduled, rewarded, and voluntary, which is precisely Hopson's "use the pause" mitigation [C-LOOP-008, C-LOOP-010].
- MDA's formality vs Cook's testability critique: use MDA for shared vocabulary, skill chains for testable player modelling; they are complements, not rivals [C-LOOP-006, C-LOOP-002].
- Compulsion-loop practice vs ethics: the same variable-ratio toolkit that drives retention is the mechanism linked to problem gambling [C-LOOP-008, C-LOOP-011]. The dopamine framing itself is a practitioner simplification (noted in Kim's own sources; motivation literature not examined in this stream).

## Open questions
- Causal direction of the loot-box link (gateway vs self-selection) and its replication status post-2018 (the 2019 replication was found but not read).
- Optimal magnitude of outcome uncertainty (studies show closer > dominant; the sweet spot is unknown).
- Whether GameFlow elements predict enjoyment across modern genres/platforms (2015/2020 revisions exist; not read).
- When compulsion mechanics crowd out intrinsic motivation (self-determination literature — motivation stream's territory).
- Machinations-style simulation of economy sinks/faucets as a design-time validator — tool not probed.

## Testable hypotheses for this repository
- H1: An agent that produces an explicit nested-loop diagram (activity chain + cadence + atom-level feedback) before writing system specs scores measurably higher on core-loop bench rubrics than one that starts from features.
- H2: Reward-schedule annotations (ratio/interval choice per activity, with pause-handling plan) in loop specs predictably change how reviewers grade retention design in bench cases.
- H3: Economy cases that require a faucets/sinks table with an inflation check (new-player affordability at t0 vs tN) separate competent from incompetent economy designs more cleanly than prose rubrics.
- H4: Adding an outcome-uncertainty requirement (comeback/parity mechanisms) to competitive encounter specs improves rubric scores on tension/enjoyment criteria [C-LOOP-004].
- H5: A GameFlow-based expert-review pass finds loop defects that free-form review misses (measurable as defect counts per element in playtest/analytics bench cases).

## Implications for skills (procedural, not summary)
- A core-loop skill should enforce: loop chain + nesting cadence first, atom/skill-chain decomposition, FADT check (intention, perceivable consequence) per interaction, and a deliberate loops-vs-arcs decision [C-LOOP-001, C-LOOP-002, C-LOOP-007, C-LOOP-013].
- A systems-design skill should enforce: aesthetics -> dynamics -> mechanics ordering, tightness-knob review per mechanic, and MDA-as-vocabulary with logging/observation as the testable layer [C-LOOP-006, C-LOOP-003].
- A reward/pacing skill should encode the schedule table (fixed/variable x ratio/interval, their response signatures, pause handling, quitting conditions) plus the suspense requirement for competitive passes [C-LOOP-008, C-LOOP-004].
- An economy skill should enforce: faucet/sink/trading inventory, inflation check, idle/prestige curve templates for long-horizon progression, and a hard loot-box/odds-disclosure guardrail [C-LOOP-009, C-LOOP-010, C-LOOP-011].
- An evaluation skill should carry the GameFlow checklist as a heuristic gate before playtest gates, scoring each of the eight elements with targeted fixes [C-LOOP-005].
- Confidence calibration in downstream skills: reward-schedule and economy rules are professionally_documented/practitioner_heuristic — they must never be presented as empirical laws; the two experimentally-backed rules (suspense, loot-box link) are the only high-evidence anchors in this stream.
