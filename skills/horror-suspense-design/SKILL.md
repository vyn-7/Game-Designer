---
name: horror-suspense-design
description: "Design horror games, monster encounters, and scare pacing. Use when chases lose tension, jump scares feel predictable, or threats stop scaring players. Covers dread, audio cues, agency, and recovery. For eerie lighting alone, use art direction."
metadata:
  version: "0.2.0"
  status: candidate
  stage: "concept, preproduction, production, iteration"
  domains: [horror, game_feel]
  requires: []
---

# Horror and suspense design

Project instructions override defaults. For jam-scale horror, focus on steps 1, 2, 4, and 5. Use `art-direction-readability` for purely visual dark lighting without horror gameplay systems.

## Core bar

Dread thrives on vulnerability, anticipation, sound-led unseen threats, and earned quiet—not constant jump-scare spam or power-fantasy combat. Judge every encounter against felt dread and tension recovery, never generic "fun."

## When to use

Use for survival horror, stealth horror, monster encounters, chase tension, scare beat sheets, horror audio/lighting passes, disempowered player kits, or VR horror. Skip for comedic spooky themes or non-horror combat pacing.

## Workflow

1. **Set the dread contract and coping layer.** Define 2–4 concrete dread goals (what hesitation, hiding, or tension looks like in play). Ship intensity/accessibility options, clear content notes, and stop-anytime ergonomics without gating core progression.
2. **Audit player power and stakes.**
   - Strip or deliberately constrain mastery-heavy systems (abundant ammo, reliable combat stuns, loot farming) that crowd out fear—keep health fragile and tools limited/unreliable while preserving player agency, movement, and meaningful choices.
   - Build attachment to the player's role or vulnerable stakes during safety before threatening them; keep encounter odds feeling survivable-but-uncertain (some hope beats guaranteed death or guaranteed safety).
   - Eliminate safe-spot geometry/AI exploits as release-blocking defects—one abusable glitch turns a monster into a harmless game object.
3. **Pace beats as valley -> ramp -> surprise -> startle -> release.**
   - Space scares widely across prolonged quiet; reserve stingers for moments after sustained anticipation so the startle response stays sharp instead of numbing players.
   - Place save/regroup points so each segment forms one complete tension-and-release arc; release must discharge tension even when the mystery stays unresolved.
4. **Lead with audio, then light for dread.**
   - Design sound before visual polish: low unsettling ambience, rich spatial threat audio (unseen sounds scare harder than fully lit monster models), and a mix that ducks ambience when danger nears; reserve music for punctuation.
   - Light with small pools, dark crossings, constrained sightlines, and low-key palettes—while keeping interactive controls and safety-critical UI legible.
5. **Apply targeted vagueness, uncanny tuning, and replay variation.**
   - Keep threat rules slightly opaque (e.g., coarse health/sanity states, optional dark detours) without ever making basic controls confusing.
   - Target subtle uncanny cues (broken facial/eye/lip behavior) for near-human threats, but keep sympathetic human NPCs stylized so they don't read creepy by accident.
   - Vary scare timing/placement across runs to slow desensitization; in VR prioritize responsive, player-aware threats over raw visual realism.

## Anti-patterns

- **Timer-spaced jump-scare spam** -> Cut scare count, lengthen silence, and trigger scares only after a built ramp and surprise.
- **Full combat mastery inside a dread game** -> Constrain weapons/resources or clearly re-scope as action-horror.
- **Showing the monster brightly and repeatedly** -> Keep threat presence audio-led, partially occluded, and rare.
- **Vague or unresponsive basic controls** -> Keep controls and essential UI crisp; confine ambiguity to threat systems.
- **Exploitable safe corners or AI pathing stalls** -> Fix safe-spot glitches immediately before tuning scares.

## Verification

- Beat sheet maps valleys, ramps, surprises, sparse stingers, and recovery/save arcs with no stacked jump scares.
- Sandbox/edge-case test confirms monster pathing stays consistent across vents/doors/furniture with zero trivial safe-spot exploits.
- Audio cues telegraph danger cleanly before full visual reveal, controls remain responsive in darkness, and coping/intensity options work.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
