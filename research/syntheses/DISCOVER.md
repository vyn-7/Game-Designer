# From discovery to automatic use

## 1. Host visibility is the first bottleneck

Automatic activation fails before a router or skill body ever loads if the host
hides, truncates, or drops metadata [C-DISCOVER-001]:

- **Codex CLI (>= 0.176.0)** switched its default initial catalog to **names
  and paths only** (`omit_skill_descriptions = true`). Unless a user enables
  `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml`
  and restarts Codex, only the skill's directory/frontmatter `name` drives
  implicit invocation. Initial catalog budget is 2% of context (8,000-char
  fallback; `skills.max_context_tokens` up to 10,000 tokens).
- **Hermes Agent** truncates index descriptions at **60 characters** by default
  (`skills.index_desc_limit`, range 60–1024), without truncating the full body
  after load.
- **Claude Code** caps total skill-listing metadata at **1% of the context
  window** (`skillListingBudgetFraction`, with a 1,536-char per-skill cap across
  `description` + `when_to_use`). When over budget it **drops descriptions
  starting with least-used skills**, leaving only names. Malformed YAML
  frontmatter silently disables description matching even while `/skill-name`
  still executes (`/doctor`, `/skill-doctor`, `/context`, `--debug` diagnose).
- **Gemini CLI** injects enabled skill names and descriptions at startup and
  activates via `activate_skill` (with `.agents/skills/` taking precedence over
  `.gemini/skills/` in the same tier).

## 2. What makes agents trigger skills automatically

Cross-host documentation and 2026 empirical studies converge on four rules:

1. **Action-first, user-intent format (`G1`–`G2`)** [C-DISCOVER-002]: In a
   study of 138,133 public `SKILL.md` files (91.8% defective), clean routing
   metadata raised deterministic 20,000-skill retrieval from 82.6% to 88.5%
   Hit@1 (0.855 to 0.906 MRR). Lead with `"[Verb] [what]. Use when [trigger]."`
   using words users actually type rather than internal implementation jargon,
   and keep all routing cues in frontmatter rather than the body.
2. **Front-load inside 60 chars and cap under 250 chars (`G3`)** [C-DISCOVER-004]:
   Putting a complete, domain-anchored task sentence in the first 60 characters
   survives Hermes's default index limit; keeping the full description under 250
   characters keeps a 15-skill pack around ~3,500 chars (~875 tokens total),
   protecting sibling skills from budget truncation or dropping.
3. **Counter undertriggering without "bidding war" bloat** [C-DISCOVER-005]:
   Agents skip skills when they think base tools suffice, so explicitly include
   implicit cases (e.g., building a game from a short code/idea prompt, or
   styling a game when no art style was asked). At the same time, resident
   attention is scarce (conservatively `<100` reliable auto-trigger slots;
   50–280 tokens standing tax per skill), so avoid 150-word aggressive trigger
   blocks that dilute the catalog.
4. **Prevent look-alike confusion and broken YAML** [C-DISCOVER-006]: In a
   10,000-skill noisy library (`S1Skills`), overlapping or generic descriptions
   caused BM25 to drop to 59.8% top-1 and open wrong-body look-alikes on 19.5%
   of tasks. Give sibling specialists distinct vocabulary and explicit handoff
   boundaries (e.g., visual polish -> art direction; FPS/frame budgets -> asset
   pipeline budgets; title logos/signs -> art direction vs HUDs/buttons ->
   UI/UX), and validate YAML strictly.

## 3. Why loaded skills still fail or get ignored in execution

Loading `SKILL.md` is only half the problem. Controlled 2026 evaluations show
why agents read a skill and still ignore its references or produce the same
output as no skill:

- **Procedural anchors beat prose and fact dumps** [C-DISCOVER-007]: Across
  8,135 controlled trials (*Demystifying Agent Skills*), skills succeeded
  **65.7%** via procedural anchoring (stabilizing concrete build order, setup,
  and checks) versus **4.5%** via explicit fact injection, and SkillsBench
  found compact/standard skills (+19.0–21.5 pp) beat comprehensive prose
  (+0.7 pp). Stronger models especially ignore generic reminders (Cortex:
  +5.6 pts on Sonnet 5 vs +55.0 on Haiku 4.5).
- **Buried or passive references get skipped** [C-DISCOVER-008]: Hand-written
  skills without explicit contextual hooks were opened in **0/90** held-out
  rollouts (Cortex), and unprompted on-demand skills matched zero docs in
  Vercel's Next.js 16 evals (vs 100% with a compressed 8 KB retrieval index).
  Put a compact, task-mapped `## Read before building` table right at the top
  of `SKILL.md` (one level deep, minimal file fragmentation) with explicit
  stop-and-read gating, and pass exact `SKILL.md` + `references/*.md` paths
  whenever delegating to subagents.
- **Externalize academic and benchmark clutter** [C-DISCOVER-009]: Inline
  `[C-XXX-NNN]` citation tags, sample-size tables, Gate-5 evaluation hooks,
  and repeated "untested hypothesis" disclaimers consume 20–43% of a skill's
  body and train strong models to discount its rules. Move all traceability,
  confidence ratings, and study limits into `references/evidence-notes.md`
  linked in one line at the bottom of `SKILL.md`.
- **Close the Routing -> Adherence -> Verification Scope chain**
  [C-DISCOVER-010] [C-DISCOVER-011]: Across 54 settings (*When Skill Libraries
  Help Coding Agents*), only 9/54 yielded significant resolution gains because
  improving routing or surface adherence alone shifts process without lifting
  quality—whereas broadening **verification scope** to track concrete
  requirements through final checks improved resolution by **+11.3 pp**.
  Similarly, coding agents follow only **38.4%–52.5%** of passive prose rules
  (defaulting back to pretraining habits at 28.2%–42.4%), cover only
  **38.66%–45.51%** of skill behavior constraints (*Skill Coverage*, where
  emphasizing unfollowed observable constraints recovered **16.0%** of failed
  tasks), and in *HANDBOOK.md* (<=36.2% strict pass) frequently check a rule
  then act against it or falsely report compliance. Effective skills therefore
  pair **copy-adaptable procedural blueprints** with **emphasized MUST-PASS
  deliverable gates** carried straight into final QA verification.

## 4. How to test a revision without biasing prompts

- Never edit evaluation prompts to hint at a skill; keep held-out comparison
  briefs untouched [C-DISCOVER-003] [C-BENCH-018].
- Use separate development and unseen trigger sets containing realistic
  unhinted positives and plausible near-miss negatives (e.g., web checkout UI,
  short horror film, job-fair matchmaking).
- Compare old and revised metadata in fresh sessions with identical installed
  skills and host config, repeating each prompt and inspecting actual host
  skill-load or file-read events. Score activation precision/recall separately
  from downstream output quality [C-DISCOVER-003].
- These evaluation steps and the revised descriptions are untested proposals
  pending live multi-host activation runs.
