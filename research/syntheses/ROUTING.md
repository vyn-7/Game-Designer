# Which skill does the decision need?

Targeted source review, 2026-12-26. All three sources were read in part on that date.
The proposed checks below are design hypotheses. No source establishes an optimal
ranking formula or a universal number of skills to load.

## Evidence and limits

- [Dominik Kundel and Gabriel Chua, OpenAI, 2026-01-22](https://developers.openai.com/blog/eval-skills)
  distinguish explicit requests, implicit requests, distracting context and negative
  controls in their skill evaluation guide (§§2-4). Naming a skill can exercise
  execution while bypassing the discovery problem. The example concerns Codex
  setting up a web app. A deterministic catalog lookup has a different discovery mechanism.
- [Anthropic Engineering, 2026-01-09](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
  describes balancing unnecessary and missed searches and checking whether a task
  admits a passing solution (evaluation roadmap, steps 1-3). This is an engineering
  account of tool use. It gives no game-specific error costs.
- [Doug Church, Game Developer, 1999-07-16](https://www.gamedeveloper.com/design/formal-abstract-design-tools)
  separates a player's ability to plan from their ability to understand what their
  action caused (sections on intention and perceivable consequence). This practitioner
  framework suggests questions to ask players. It provides no validated enjoyment score.

## A paired diagnostic

Keep the haunted ferry setting and the two crossing routes constant.

| Request | Required expertise | Unwanted detour |
|---|---|---|
| The fare is hidden under the controller glyph at large text sizes. Repair only that overlap. | UI readability | Redesigning scares |
| The fare display is fixed. Make the empty crossing build dread before the second bell without showing the pursuer. | Horror pacing | Redesigning the fare display |

Freeze the labels before scoring. Run each prompt alone and again with the same
horror genre tag. Record which selections change. For each condition report prompts
missing any required skill and prompts selecting any forbidden skill separately.
A prompt can fail both. Leave unlabeled selections unjudged and report context cost
including prerequisites. Keep pairs together when splitting development and evaluation data.

Then inspect the artifact independently. For the overlap, capture the largest supported
text setting and check the fare and glyph bounds. Before boarding, ask the player
what they expect to pay. Afterward ask what changed their balance. For suspense,
record when a player first predicts a threat and what cue they noticed before
revealing the intended timing. Keep observed behavior, player reports and routing
scores separate. A correct selection alone establishes none of those outcomes.
