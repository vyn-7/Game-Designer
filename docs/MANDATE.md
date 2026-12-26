# HIGH-PRIORITY MANDATE: Evidence-Based Game Design Intelligence, Scientific Research, and Benchmark-Gated Skill Engineering

## 1. The actual objective

Build a research-backed, experimentally evaluated, engineering-grade game design skill system that measurably improves AI agents' ability to design and produce high-quality games.

The target is not a large collection of game-design documents. It is a system of specialized agent skills whose procedures, examples, decision rules, constraints, and validation methods are derived from credible sources, professional practices, documented production evidence, relevant scientific research, and controlled evaluation.

The repository must combine:

1. Established game-design knowledge.
2. Empirical research on players, usability, perception, cognition, and interactive systems.
3. Professional game-production methods.
4. Technical engineering practices.
5. Research into AI agents and agent-skill effectiveness.
6. Benchmarking and experimental evaluation.
7. Specific anti-patterns and corrective procedures.
8. Repeated validation against actual design artifacts, game implementations, and visual outputs.

The skills must teach an agent how to make design decisions, recognize bad decisions, select appropriate methods, implement its decisions, evaluate the results, and revise its work.

The ultimate measure is not how convincing the documentation sounds. It is whether the agent produces better game designs and implementations under comparable conditions.

Do not claim that this will be the best game-design skill system ever created unless that claim can be meaningfully defined and supported. Instead, establish an explicit performance target, compare the system against strong baselines, identify its limitations, and improve it through evidence.

## 2. Research the existing skill-evaluation landscape before creating new skills

Before writing the repository's substantive content, investigate existing agent-skill systems, benchmark suites, evaluation harnesses, skill repositories, and game-development benchmarks.

This is mandatory research. Do not reinvent methodologies that already exist without first understanding them.

### 2.1 Benchmark and evaluation projects that must be investigated

Read the available papers, methodology descriptions, implementation repositories, datasets, test cases, and limitations of the following projects.

**[SkillsBench](https://arxiv.org/abs/2602.12670)**

Investigate how it evaluates agent skills against tasks with and without those skills. Study its task construction, curated procedural knowledge, verification methods, experimental conditions, and analysis of positive and negative skill effects.

Determine how its findings should influence the architecture and granularity of this repository.

**[SWE-Skills-Bench](https://arxiv.org/abs/2603.15401)**

Study its evaluation of skills against real software-engineering tasks, including acceptance criteria, reproducible repository states, executable verification, token overhead, context compatibility, and regressions.

Determine how to distinguish a skill that merely changes an agent's behavior from one that improves task success.

**[NVIDIA SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator)**

Inspect the implementation and documentation. Evaluate the relevance of its structural validation, skill-loading and compatibility checks, semantic-overlap analysis, security validation, and live agent evaluations.

Reuse appropriate tooling or adapt its methodology where licensing and practical compatibility permit. Do not implement a competing evaluation framework from scratch if an existing, maintained tool meets the requirements.

**[GameDevBench](https://proceedings.mlr.press/v306/chi26a.html)**

Examine how game-development tasks are constructed and evaluated, especially tasks requiring the manipulation of visual assets, shaders, scenes, and existing game code.

Study its use of image and video feedback and the implications for an agent that must inspect actual game output rather than infer quality from code alone.

Do not assume that a benchmark of game-development task completion fully measures game-design competence. Examine precisely what it measures and what it leaves unmeasured.

**[SWE-bench Verified](https://www.swebench.com/verified)**

Investigate its approach to validating task descriptions, expected behavior, and executable tests. Apply appropriate lessons to technical implementation tasks and regression testing.

**[PRISMA-ScR](https://www.prisma-statement.org/scoping)**

Use the scoping-review reporting framework as a reference for documenting the search strategy, eligibility criteria, evidence collection, and synthesis of the research corpus.

PRISMA-ScR is a reporting framework, not proof that the underlying conclusions are correct. Adapt it to this engineering project rather than applying a medical-research methodology mechanically.

### 2.2 Discover additional systems

Do not stop at the named projects.

Search for newer benchmarks, peer-reviewed papers, reproducible agent evaluations, maintained repositories, and independent attempts to measure the utility of procedural knowledge supplied to language models.

Investigate:

- Whether the same skill works across different models.
- Whether it works across different agent harnesses.
- Whether it improves output quality or only changes procedure.
- Whether a larger skill provides more benefit than a focused skill.
- Whether skills increase token consumption, latency, or tool usage.
- Whether skill instructions conflict with existing project conventions.
- Whether the skill can be discovered and invoked correctly.
- Whether a skill improves performance on cases not used to create it.
- Whether the evaluation captures actual user-facing quality.
- Whether negative results or regressions have been documented.

For every benchmark, read the underlying methodology and limitations instead of relying on a vendor's marketing summary.

Record the benchmark's version, code commit, task coverage, supported environments, licensing, reproducibility, and suitability for this project.

Never claim that this repository is benchmarked merely because its README mentions benchmark names.

## 3. Adopt evidence-based research as the default method

The repository must be developed through a structured research and engineering process, not through the agent's recollection of game-development advice.

An AI agent may assist with research, extraction, comparison, synthesis, and drafting. It must not be treated as the sole authority validating its own conclusions.

### 3.1 Use a hierarchy of evidence

For each important recommendation, investigate the strongest relevant evidence available.

Prioritize:

1. Peer-reviewed research, systematic reviews, and established scientific studies relevant to the question.
2. Reproducible benchmarks and controlled experiments with accessible methodology.
3. Official technical documentation, formal specifications, and verifiable implementation examples.
4. Professional game-development postmortems, production talks, technical-art demonstrations, and documented workflows from experienced practitioners.
5. Open-source implementations, issue histories, and reproducible engineering examples.
6. Developer discussions, player feedback, forums, and community postmortems.
7. Unverified tutorials, opinion pieces, promotional material, and unsupported assertions.

This is a starting hierarchy, not a universal ranking. A direct engine specification is stronger evidence for an API's behavior than a general research paper. A credible production postmortem may be more informative than an unrelated controlled study for understanding a particular studio's workflow.

Match the evidence to the question.

### 3.2 Investigate game design specifically

Research established game-design literature and professional practice in:

- Core-loop and systems design.
- Level design and spatial cognition.
- Horror, suspense, and emotional pacing.
- Human-computer interaction and usability.
- Game feel, input response, animation, and feedback.
- Visual perception, contrast, legibility, and composition.
- Player motivation and progression.
- Multiplayer behavior and social systems.
- Economy design and simulation.
- Difficulty balancing and encounter design.
- Game analytics and player research.
- Technical art and asset pipelines.
- Production engineering and iterative development.

Investigate original research where accessible. Follow citations from useful papers to their underlying studies. Seek contradictory findings rather than collecting only evidence that supports an existing intuition.

Use official engine documentation to establish technical feasibility. Use actual developer experiences to investigate production difficulties. Use player testing and relevant empirical research to evaluate the resulting experience.

Do not substitute one evidence type for another.

### 3.3 Maintain a claim-level evidence register

Every consequential recommendation must be traceable to the evidence supporting it.

Record:

- Claim identifier.
- Exact recommendation.
- Relevant skill or domain.
- Supporting sources.
- Contradictory or qualifying sources.
- Evidence type.
- Research methodology where applicable.
- Date of publication and last verification.
- Confidence and limitations.
- Conditions under which the recommendation applies.
- The skill that uses the finding.
- Whether the finding has been independently tested in this repository.

Distinguish the following categories:

**Empirically supported:** Backed by relevant experimental or observational evidence.

**Benchmark-supported:** Supported by a documented evaluation under specified conditions.

**Technically verified:** Confirmed through official documentation, reproducible implementation, or direct testing.

**Professionally documented:** Supported by a credible production process or postmortem.

**Practitioner heuristic:** A useful professional rule that is not universally established by controlled evidence.

**Project hypothesis:** An assumption that this repository intends to test.

**Subjective judgment:** An artistic or experiential assessment requiring contextual criteria and appropriate evaluation.

Do not describe a professional heuristic as a scientific law. Do not describe a benchmark result as proof of universal effectiveness.

When evidence is sparse, make the uncertainty explicit and devise a suitable test.

## 4. Use a reproducible research workflow

For every major skill family, establish research questions before collecting material.

Examples:

- Which level-layout procedures most reliably improve navigation in the intended game type?
- What production sequence reduces costly rework when constructing a complex environment?
- Which character-design decisions make NPCs easier to distinguish at gameplay distance?
- What methods help AI agents detect visual inconsistency across generated assets?
- Which horror-design principles are supported by research, and which are primarily professional heuristics?
- Which skill structures improve an agent's implementation of a genre-specific feature?
- What methods detect when a skill makes an agent slower or less reliable?

For each subject:

1. Define the scope and research questions.
2. Search relevant academic databases, primary documentation, benchmark repositories, professional resources, and developer communities.
3. Record the queries, sources, inclusion criteria, and exclusions.
4. Remove duplicates and irrelevant results.
5. Read important original sources rather than relying exclusively on summaries.
6. Follow citations in both directions when practical.
7. Extract claims and methodological details.
8. Search for contradictory evidence and failure reports.
9. Synthesize findings into actionable procedures.
10. Identify unanswered questions and assumptions.
11. Build tests for the questions that can be tested.
12. Update the relevant skills based on the findings.

Maintain a record of research coverage and gaps. Do not equate a large bibliography with comprehensive research.

When resource limits prevent complete coverage, state what was examined, what remains unexamined, and how that limitation affects the conclusions.

## 5. Convert knowledge into procedural skills using engineering principles

A skill must not be a lightly edited collection of source summaries.

It must transform relevant knowledge into an operational procedure that an AI agent can execute.

For every major skill, define:

### A. Domain specification

Identify the exact task, the intended outcome, the relevant context, and the circumstances in which the skill should activate.

### B. Required inputs

Specify what the agent must inspect or collect before acting. This may include the game brief, existing implementation, references, platform constraints, target audience, available tools, or test environment.

### C. Decision procedure

Provide explicit steps for evaluating alternatives, selecting a method, considering trade-offs, and resolving conflicts.

Where appropriate, include diagrams, state models, equations, pseudocode, production sequences, or decision tables.

### D. Failure detection

Identify concrete symptoms of common failure modes and explain how to diagnose them.

### E. Corrective actions

Specify which modifications to make, in what order, under which conditions, and why they should address the diagnosed problem.

### F. Outputs

Define the actual artifact the agent should produce. Examples include a level blockout, system specification, asset brief, state machine, playtest plan, NPC behavior definition, or implemented feature.

### G. Verification

Define observable acceptance criteria and appropriate tests.

### H. Failure recovery

Explain what to do when the method fails, the evidence contradicts the original assumption, the environment lacks a required capability, or the resulting output introduces a regression.

### I. Limitations

Document the circumstances in which the procedure should not be applied or requires modification.

### J. Evidence and provenance

Connect important rules to the supporting research and identify whether they are empirically supported, technically verified, or heuristic.

A skill is ready for evaluation only when it contains enough detail for an agent to perform the task without inventing the critical steps itself.

## 6. Do not mistake comprehensive documentation for effective instruction

Use the evidence from agent-skill benchmarks to make deliberate architectural decisions.

The repository may contain extensive reference material, but individual tasks should receive focused, relevant instructions.

Do not automatically load every genre skill, research note, template, and anti-pattern into context.

Build a routing and retrieval system that selects the minimum sufficient set of specialist procedures.

The routing system should consider:

- The task requested.
- The current production stage.
- The genre.
- The platform and available tools.
- The dependencies of the requested feature.
- Existing project conventions.
- Known defects.
- The quality gates that the task must pass.

Test whether the agent selects and follows the correct skills. A skill that contains excellent guidance but is not discovered, invoked, or followed is not an effective skill.

Avoid both extremes: a monolithic document that overwhelms context and a fragmented library of tiny files that cannot express a complete working method.

Choose module boundaries through practical evaluation.

## 7. Build an original game-design benchmark suite

Existing agent benchmarks provide useful methods, but the repository requires its own benchmark suite because the target includes design judgment, genre coherence, visual quality, playability, and artistic consistency.

Do not assume that ordinary code tests or the successful completion of tutorial-derived tasks can evaluate all these dimensions.

Construct an independently documented evaluation suite covering the tasks this repository is intended to improve.

### 7.1 Required benchmark categories

Include cases for:

1. Game concepts and design briefs.
2. Core-loop design.
3. Mechanics and system specifications.
4. Level-layout and encounter design.
5. Art direction and visual reference interpretation.
6. Mesh and asset-production planning.
7. Character and NPC design.
8. UI, UX, and typography.
9. Genre-specific design.
10. Economy, balancing, and progression.
11. Multiplayer systems.
12. Procedural generation.
13. AI tool orchestration.
14. Actual game implementation.
15. Visual inspection and revision.
16. Playtesting and design iteration.
17. Technical correctness and performance.
18. Regression prevention and scope management.

The suite must test both design artifacts and situations in which the agent must interact with a real project or engine.

### 7.2 Include multiple task difficulties

Create tasks for:

- Small, self-contained design problems.
- Tasks with several interacting systems.
- Tasks requiring several specialist skills.
- Ambiguous briefs requiring reasonable assumptions.
- Conflicting requirements requiring explicit trade-offs.
- Existing projects with design defects.
- Projects containing legacy code and established conventions.
- Genre-specific edge cases.
- Platform-constrained design decisions.
- Tasks in which no single universal solution exists.
- Negative cases in which a commonly recommended technique would be inappropriate.

Do not simply create many paraphrases of the same task. Each test should assess a meaningful capability or a different failure mode.

### 7.3 Develop a substantial evaluation corpus

Target at least 100 distinct benchmark cases across the full repository, with deeper coverage of the highest-priority domains: core-loop design, level design, visual art direction, UI/UX, horror design, multiplayer, and agent implementation and testing.

As a minimum pilot, construct at least 30 genuinely distinct cases distributed across these domains. Use the pilot to debug the evaluation infrastructure before expanding.

For each major skill family, target at least 10 relevant evaluation cases in the mature suite. Ensure that each mandatory genre has multiple cases and that the cases exercise its specific design requirements rather than only its general documentation.

These are coverage targets. If resources or tool access prevent reaching them, preserve the target, document the completed coverage, and identify the missing cases.

Do not declare broad genre coverage validated when the corresponding tests have not been run.

## 8. Run controlled comparisons to measure whether skills help

The evaluation must isolate the actual contribution of the skill system.

For matched tasks, compare at least the following conditions:

**Condition A — Baseline:** The agent receives the task without the new specialist skill.

**Condition B — Existing guidance:** The agent receives an appropriate established skill or conventional general guidance, where a relevant and suitable baseline exists.

**Condition C — New skill:** The agent receives the new research-grounded specialist skill.

**Condition D — Full production workflow:** The agent receives the specialist skill together with the relevant routing, anti-pattern diagnostics, and validation procedures.

Add further ablations when necessary to investigate whether individual features contribute value.

For every comparison, keep the model, agent harness, project state, task, tools, evaluation conditions, and available time or token budget as consistent as possible. The presence of the tested skill should be the intended independent variable.

Use separate, isolated environments for runs. Start from the same known project state. Record agent versions, model versions, skill versions, tool versions, execution settings, and relevant configuration.

Repeat stochastic runs where feasible. A single successful completion is not adequate evidence of consistent improvement.

Use a suitable experimental design and statistical analysis for the sample size and metric. Report effect sizes, uncertainty, and failures where applicable. Do not manufacture statistical significance from an inadequate sample.

### 8.1 Evaluate the skill itself

Measure whether the skill:

- Is discovered at the correct time.
- Is loaded correctly by the target agent.
- Provides relevant instructions.
- Changes the agent's actual actions.
- Improves the quality or correctness of the result.
- Reduces significant defects.
- Prevents documented anti-patterns.
- Helps the agent diagnose and recover from failure.
- Generalizes to previously unseen cases.
- Avoids harmful conflicts with project context.
- Uses an acceptable amount of additional context and execution time.

Separate instruction compliance from successful outcomes.

An agent can follow a skill perfectly and still produce a poor result because the skill itself is wrong or incomplete.

### 8.2 Evaluate the finished artifact

Measure the resulting game design or implementation rather than grading the documentation alone.

Depending on the task, assess:

- Requirement compliance.
- Design coherence.
- Core-loop clarity.
- Genre fit.
- Meaningful player choices.
- Navigation and spatial readability.
- Visual identity and art-direction consistency.
- Asset quality and reusability.
- NPC behavior and readability.
- Interface usability.
- Gameplay completeness.
- Technical correctness.
- Performance.
- Test coverage.
- Severity of unresolved defects.
- Revision cost.
- Tool usage and token overhead.

Use a predefined task-specific rubric. Do not expect the same criteria or weights to apply equally to an MMORPG, a short horror experience, and a simulation game.

Some measures are objective and can be tested automatically. Others require qualified human judgment or actual player testing. Keep these measures distinct.

## 9. Make visual and gameplay feedback part of the experimental design

Because the target includes game design and visual production, evaluation cannot stop at code inspection.

When available, use Roblox Studio, Blender, or the relevant engine to capture and inspect the resulting implementation.

For appropriate tasks, collect:

- Screenshots from prescribed viewpoints.
- Gameplay recordings.
- Scene or asset inspection results.
- Playtest observations.
- Relevant logs and performance measurements.
- Code and automated test results.

Create paired examples in which evaluators compare outputs produced with and without the specialist skill.

Where practical, conduct blinded comparisons so the evaluator does not know which output came from which condition.

Use multiple qualified reviewers for subjective art-direction, level-design, and gameplay-quality assessments when resources permit. Define the rubric before reviewing the results, record disagreements, and report inter-rater reliability using an appropriate method when sufficient independent ratings are available.

Do not reduce all artistic quality to one arbitrary numeric score.

For visual judgments, specify the intended target, observable criteria, and comparison conditions. For gameplay judgments, test whether the intended interactions and player decisions actually work.

For player-facing features, use actual playtests where feasible. Agent self-evaluation, another model's opinion, or a successful tool call is insufficient as the sole source of evidence.

If actual player tests or visual inspection are unavailable, record the limitation and avoid claiming the relevant experience has been validated.

## 10. Use failed benchmark results to improve the repository

Negative results are required research outputs, not embarrassing details to be discarded.

If a skill produces no meaningful improvement, investigate why.

Possible causes include:

- The task does not need the skill.
- The skill repeats information the model already knows.
- The instructions are too vague.
- The skill is too large.
- The wrong module is activated.
- Relevant context is missing.
- The skill conflicts with the existing project.
- The requested output cannot be verified.
- The benchmark measures the wrong thing.
- The method is technically invalid.
- The task needs human judgment or unavailable tools.
- The evaluation is too small or noisy to support a conclusion.

If a skill harms performance, identify whether the problem lies in the instructions, routing, compatibility, experimental setup, or the underlying methodology.

Do not hide negative deltas or remove difficult tasks simply to improve the reported score.

Make a change only when there is a reason to expect improvement. Then rerun the relevant cases and regression suite.

Retain historical results so that a later revision can be compared against the previous version.

## 11. Add regression tests for knowledge quality

The repository needs tests that go beyond checking whether Markdown files exist.

Create automated validation for:

- Skill metadata and format compliance.
- Link and reference integrity.
- Missing research citations.
- Claims unsupported by their cited sources.
- Missing evidence classifications.
- Contradictory instructions.
- Duplicate or overlapping skills.
- Broken routing relationships.
- Missing prerequisites.
- Unsupported engine capabilities.
- Outdated instructions.
- Missing acceptance criteria.
- Missing failure-detection procedures.
- Missing verification procedures.
- Excessive context requirements.
- Test cases that no longer reflect the skill.
- Regression in previously improved benchmark tasks.

Where human judgment is necessary, keep a review requirement instead of pretending that an automated checker can verify artistic quality.

Use versioned skill files and maintain a record of which evidence, tests, and decisions motivated significant revisions.

## 12. Apply engineering discipline to the research and release process

Treat each major skill as an engineered component.

Maintain a traceable chain:

**Source evidence → synthesized design principle → operational procedure → skill implementation → benchmark task → evaluation result → revision decision.**

Every substantial design rule should connect to the relevant evidence and the operational procedure it supports.

Every benchmark should connect to the capability it measures and the skill or workflow it evaluates.

Every major revision should have a reason, an expected effect, and a verification method.

Keep a research log, evaluation log, decision log, and known-limitations register.

Pin or record the versions of external tools and benchmarks used in evaluations. Recheck current documentation when the platform, tool, or API changes.

Use automated checks in continuous integration when the available infrastructure supports them.

Do not spend resources building a sophisticated evaluation platform when an existing maintained tool can handle the task. Equally, do not force a general-purpose skill evaluator to stand in for assessments it cannot perform, such as judging whether an original horror character is memorable.

## 13. Establish explicit release gates

A skill must not be released merely because it has been written, reviewed by the authoring agent, or populated with citations.

A release candidate must satisfy the following stages.

### Gate 1 — Evidence quality

The skill has a documented research basis, the important claims are traceable, contradictions are recorded, and its limitations are explicit.

### Gate 2 — Procedural completeness

The skill provides the inputs, steps, decisions, expected outputs, failure handling, and verification procedures required for its intended tasks.

### Gate 3 — Compatibility

The skill is discoverable and can be loaded by the intended agent configurations. Instructions match the target platform and tool capabilities.

### Gate 4 — Static quality and safety

The skill passes relevant structural checks, reference validation, duplication checks, and security review.

### Gate 5 — Task-level evaluation

The skill has been tested against representative tasks, including negative and edge cases.

### Gate 6 — Comparative evaluation

A suitable with-skill versus without-skill comparison has been completed, or the unavailability of such evidence is explicitly documented.

### Gate 7 — Regression and cost evaluation

The new version does not introduce unacceptable regressions, and its effect on tokens, time, tool calls, and implementation complexity has been measured where feasible.

### Gate 8 — Human or gameplay evaluation

For skills whose purpose includes artistic judgment, usability, player experience, or level quality, obtain the appropriate human review or player evidence when feasible.

Do not define arbitrary universal improvement thresholds in advance of understanding the metric. Establish task-appropriate acceptance thresholds before examining final comparative results.

If a skill does not pass a gate, either revise it, limit its stated scope, or mark it as experimental. Do not silently label an unvalidated skill as proven.

## 14. Scientific honesty and research integrity

These rules are mandatory.

- Never fabricate papers, citations, datasets, benchmark scores, quotations, or findings.
- Never claim that a source was read when only its title or snippet was seen.
- Never claim that a benchmark was run when it was not.
- Never misrepresent correlation as causation.
- Never present expert opinion as experimental proof.
- Never assume that popular practice is universally effective.
- Never omit known negative results that materially affect a recommendation.
- Never claim that a skill improved performance based only on the agent's self-assessment.
- Never present one successful example as proof of general reliability.
- Never hide a failure caused by the proposed method.
- Never treat high citation counts or large source collections as substitutes for methodological quality.
- Never claim that the repository has comprehensively covered a discipline when significant gaps remain.
- Never use the term "best" to evade a measurable comparison.

When findings are uncertain, state the uncertainty. When controlled evaluation is impossible, document the available evidence and explain what conclusion it does and does not support.

## 15. Final research deliverables

The repository must include the following evidence and engineering artifacts:

1. A research protocol and search log.
2. A traceable source register.
3. A claim-level evidence register.
4. A literature and practitioner synthesis for each major skill family.
5. A benchmark inventory and suitability assessment.
6. A skill architecture and routing rationale.
7. A set of operational specialist skills.
8. A game-development failure atlas.
9. A custom benchmark task suite.
10. Reproducible baseline and with-skill evaluation procedures.
11. Evaluation rubrics and automated graders where appropriate.
12. Visual and gameplay assessment procedures.
13. A results report that includes positive, null, and negative findings.
14. A regression suite.
15. A versioned decision and revision log.
16. A known-limitations register.
17. A reproducible release checklist.
18. A roadmap for expanding under-tested domains.

Document the distinction between research that has been completed, experiments that have been run, and work that remains planned.

## 16. Definition of success

The result should be a skills repository whose practical value can be demonstrated.

Given a task such as designing a multiplayer horror game in Roblox, the system should retrieve relevant general and genre-specific procedures; ground consequential decisions in appropriate evidence; produce a coherent design; implement or guide implementation; inspect the actual result; diagnose weak output; apply corrective methods; and verify the changes against predefined criteria.

The same architecture should support simulation, tycoon, RPG, MMORPG, puzzle, roguelite, and other genres through their own specialist methods and tests.

A strong final result must demonstrate that:

- The skills contain more than generic advice.
- Their procedures are specific enough to execute.
- Their claims are grounded and traceable.
- Their routing selects relevant information.
- They reduce identifiable failures.
- Their output performs better than appropriate baselines on a representative set of tasks.
- Their failures and limitations are documented.
- Their improvements survive regression testing.
- Their visual and gameplay claims are evaluated through actual artifacts wherever possible.

**Do not optimize this project for the appearance of expertise. Optimize it for measurable competence, traceable evidence, reproducible procedures, and demonstrated improvement in the games that agents produce.**