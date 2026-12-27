---
name: art-direction-readability
description: "Choose a distinctive visual language when creating a game, scene or character, even without an explicit style prompt. Connect player actions to shape, composition, shading, lighting and rendering choices in 2D or 3D. Audit screenshots and generated assets for generic design, muddy values, indistinct silhouettes, motion artifacts and style drift."
metadata:
  version: "0.2.0"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [visual_perception, technical_art]
  requires: []
---

# Art direction readability

## When to use

Use for a new game's look, visual revision, rendering choices and consistency
audits. Task instructions and approved project art take precedence. Use the UI
skill for interface layout and text, and asset planning for production budgets.

## Inputs

Use what exists. For new work, infer a provisional camera and visual constraints
from the game and state consequential assumptions. Do not wait for an art brief.
For an audit, collect evidence for the affected elements:
- Game brief and pillars, genre, camera type, and the typical engagement distance at which players must read gameplay elements (meters, or fraction of screen height at a 1080p-equivalent resolution).
- Platform, rendering constraints, and target frame rate.
- At least one real gameplay-camera screenshot per major scene and per recurring character or NPC, captured at worst-case engagement distance, not editor beauty shots.
- Existing style references and every asset already produced, with its source tool or model noted.
- The intended emotional tone, because some genres (horror, stealth) deliberately invert readability rules.
If screenshots are unavailable, run the fallback audit in Failure recovery and mark outputs unverified.

## Procedure

### Choose a direction before adding detail

For new work or an open redesign, run this comparison internally [C-RENDER-012].
For a locked style, keep its rules and explore only the open decisions. For a
narrow repair, reproduce the defect and change only what causes it.

1. Pick a decisive instant. What is the player doing, what has just changed,
   what must read first and what should stay quiet or uncertain? Inspect available
   references and prior screens. Separate deliberate conventions from accidental
   repetition. Preserve requested reuse.
2. Derive materially different ways to draw that instant from the action and the
   world. Change how space is arranged, how forms catch light, or how state changes
   the scene. If both sketches survive as the same grayscale thumbnail with
   different decoration, push one further. A style adjective is insufficient.
3. Choose one by the intended feeling, the cue players need at speed, the camera
   and the available renderer. Identify a competing treatment and why it loses
   here. Keep alternatives in working notes unless options were requested.
4. Carry the decision across the surfaces in scope. Name a shared rule for shape
   or material and a deliberate exception for gameplay. Give the UI and level
   designers the same action and focal priority. Keep established control meanings.
   Apply the choice to the actual deliverable, including the stressed state.
5. For shading, lighting or surface work, consult the relevant section of the
   [rendering guide](references/rendering.md) before implementation. Choose a
   technique, its failure condition and the simplest fallback that preserves the
   cue. Check engine support and cost on the target. Skip irrelevant effects.

Example of a design fork, not a preset. In a game about tuning a bridge by ear,
a side view can show cable vibration against quiet stone, with a missing beat
visible as a gap in the HUD rhythm. A view along the deck can instead show
successive spans folding into alignment, with the vanishing point as the target.
Choose the first for comparing simultaneous notes, the second for steering through
a timed opening. A glowing cable recolor alone would leave that choice unanswered.

### Check the relevant parts of the chosen direction

1. Write readability targets before style targets. Record: engagement distance, typical background class per scene, the smallest gameplay-critical element, and the player decisions art must support (find the exit, tell ally from enemy, read a threat telegraph). No research read covers this step; practitioner judgment.
2. Value plan. Assign every scene a value grouping where gameplay-critical elements sit outside the background's value range, using base-to-top gradients, grayscale checks, quiet rest areas around focal clusters [C-VISTA-020] and readable darkness (contrast, rim light, brighter horizons instead of crushed blacks except in flashlight horror) [C-VISTA-013]. Where practical, target 3:1 or better luminance contrast on a real screenshot [C-UX-003] (borrowed from UI guidelines; practitioner judgment for world art).
3. Palette. Use a small, named palette with assigned roles (background, neutral, ally, enemy, interactive, hazard), keep RGB saturation off the 100% ceiling for lighting headroom and avoid dominant map hues on foreground actors [C-VISTA-020]. Never encode essential information in hue alone: pair color with shape, icon, label or outline, avoid red-green/blue-orange sole pairings and allow customization [C-UX-009]. The role scheme itself is practitioner judgment.
4. Silhouette sheet. Each recurring character, NPC, and key prop must be identifiable as a flat black shape; check pairwise distinctness at engagement distance. Evidence basis: landmark distinctiveness rules (unique silhouette, figure-ground contrast, spatial prominence) and landmark placement at decision points [C-LEVEL-002] [C-LEVEL-001]. Those studies tested environment landmarks, not characters, so character-silhouette distinctness is a project hypothesis extended from landmark evidence. The test method (downscale or blur the screenshot until shapes merge, then compare) is practitioner judgment.
5. Motion readability. Apply the animation principles (anticipation, staging, follow through, exaggeration) to enemy telegraphs and ability windups, and keep player-critical responses immediate [C-FEEL-006]. That claim is practitioner_heuristic: studio doctrine, not a measured result.
6. VFX budget. Treat every effect (particles, flashes, shakes) as a render-budget item that must fit the target frame rate; profile before and after on target hardware [C-FEEL-007]. An effect that drops frame rate degrades the very readability it decorates.
7. Consistency checklist. Derive 5-10 binary checks from the brief (palette, value range, edge style, lighting, material response, silhouettes) and inspect assets side by side in live playable showcase zoos (props, materials across lighting states, actors, condensed all-biomes mini-world) before route checks [C-TERRAIN-013]; written checklist efficacy in generated workflows remains a project hypothesis.
8. Scene variety check. Large, self-similar spaces need orientation cues rather than memory [C-LEVEL-004]; cramped interiors rely on local distinctiveness [C-LEVEL-002]. Differentiate neighboring districts across material, geometric form and hue temperature with simplified 3D skyboxes [C-TERRAIN-011], and art-pass broadly to ~50% first with consistent functional dressing codes and quiet backdrops [C-TERRAIN-010].
9. Anti-pattern rules (condition -> action):
   - Critical element shares the background's value range -> do separate by value first; don't add surface detail.
   - State or identity encoded in hue only -> do add a second channel [C-UX-009]; don't swap to "colorblind-safe hues" and stop there.
   - New VFX added without profiling -> do budget it [C-FEEL-007]; don't ship on a beauty-shot frame rate.
   - Assets from mixed tools or models -> do run the checklist; don't eyeball "close enough".
   - Brief lacks an engagement distance -> do define it before tuning readability; don't audit against guessed distances.
   - Feedback says "make it pop" -> do name which check failed; don't raise global saturation.

## Failure detection

Symptoms and diagnosis:
- Blank out branding and swap the player action with another game's. If the
  same showroom, prop arrangement and controls still explain it equally well,
  locate the missing action-specific cue. Familiar controls alone are fine.
- Every region uses the same prop scatter, every surface shines or every control
  has equal emphasis. Identify the intended exception and quiet its neighbors.
- The still works but a pan loses the target. Isolate lighting, reflection,
  contour and temporal filtering before repainting the asset.
- Players confuse characters or miss threats: run the silhouette downscale test at worst-case distance; if shapes merge, silhouette or value separation failed.
- Screenshots read as mud: compute the value histogram; if critical elements fall inside the background's value band, the value plan failed.
- Style drift across generated assets: if failures cluster on specific checklist items, a rule is missing from the brief, not the asset being bad.
- Frame drops after VFX work: profile; if below target, the VFX budget failed [C-FEEL-007].
- Playtesters report color-based confusion: check for hue-only encoding [C-UX-009].
A checklist pass with continued confusion means the checklist is insufficient, not that players are wrong.

## Corrective actions

For generic work, change one structural decision first. Stage the route around
the action, give materials different behavior under the same light, or make
the interface reflect the actual sequence of choices. Compare the same moment
again. For readability failures try the cheapest applicable correction and recheck:
1. Move the critical element's value out of the background band (brighten or darken the element, or the background).
2. Add a framing device: rim light, outline, or local background darkening.
3. Change silhouette geometry (proportions, or one unique shape element per character).
4. Add a non-color channel: shape marker, icon, or label [C-UX-009].
5. Desaturate or shift the background palette.
6. Cut, resize, or rework out-of-budget VFX [C-FEEL-007].
If none of these work within the style, escalate: the style itself conflicts with the readability targets. Take that trade-off to a human decision rather than silently breaking the brief.

## Outputs

Match the requested format. For implementation, make the changes and report
the key choice and remaining uncertainty. Use the following as working records
or as deliverables when a brief or audit is requested.
- An art-direction brief containing: readability targets (engagement distance, background classes), value plan, named palette with roles, silhouette sheet requirements, motion rules, the VFX budget rule, and the consistency checklist. Store it wherever the project keeps design documents; this skill hard-codes no paths.
- An audit report: per scene and per asset, pass or fail per check with measured values and screenshot references, plus a list of unresolved trade-offs.
Mark any check not yet measured as unmeasured rather than passing it.

## Verification

- Review the intended action at rest, during motion and under the busiest expected
  conditions. Compare the same camera and state before and after a revision. If
  the cue needs a cut effect to work, fix the fallback or record the dependency.
- Every gameplay-critical element passes the contrast check measured on a real gameplay screenshot, with the target and its scope label from Procedure step 2 [C-UX-003].
- All recurring characters pass pairwise silhouette distinctness at engagement distance.
- No essential information is hue-only [C-UX-009].
- VFX changes profiled at target frame rate [C-FEEL-007].
- Every shipped asset has a recorded checklist result.
- Human review is required for style-intent judgments: automated checks verify readability mechanics only, not taste.

## Failure recovery

- Contrast target unreachable without breaking the style: record the conflict and ship a player-adjustable option (contrast, gamma, or outline toggle) instead of a silent compromise; [C-UX-003] itself warns against globally maximized contrast, so configurability is the honest fallback.
- Playtests contradict a passing audit: the checklist is necessary, not sufficient; treat the playtest as evidence over the audit, revise the checklist, and log the failed rule as a project hypothesis that did not hold.
- No screenshot capture available: audit reference boards and design docs, label every output unverified, and schedule the visual audit for when captures exist.
- Mixed-style assets where the brief is silent: pick the dominant existing style as interim arbiter, record the gap in the brief, and restyle the minority assets.
- Engine output differs from art-tool output (color space, tonemapping): always measure on engine captures; treat art-tool checks as previews only.

## Limitations

- RENDER documents selected techniques and their limits. The direction comparison is an experimental design exercise. No originality or preference advantage has been established.
- Character and NPC distinguishability at gameplay distance has no empirical support in the read evidence; it is a project hypothesis extended from landmark research [C-LEVEL-002].
- The palette role scheme, consistency checklist, silhouette test method, and brief structure are practitioner judgment.
- Horror and stealth games may deliberately invert these rules (confusion and unreadability as design goals); the audit then verifies the intended inversion, not readability.
- Frameworks borrowed from other domains (urban design, film) are unverified in game space until playtested with the actual audience [C-LEVEL-016].
- Style quality is a subjective judgment: a static pass here is hygiene, not proof the art is good or that this skill improves outcomes; no paired evaluation has been run.

## Evidence

- Rendering & direction: illustrated light/hatching/edges [C-RENDER-001] [C-RENDER-002] [C-RENDER-003], materials/projection/baking [C-RENDER-004] [C-RENDER-005] [C-RENDER-006], reflection/tone/motion failures [C-RENDER-007] [C-RENDER-008] [C-RENDER-009], sprite lighting/pixel scale [C-RENDER-010] [C-RENDER-011], direction comparison hypothesis [C-RENDER-012].
- Map/environment visuals: value gradients, grayscale checks and rest areas [C-VISTA-020], readable darkness [C-VISTA-013], 50% art pass and functional dressing [C-TERRAIN-010], multi-axis district grammars and 3D skyboxes [C-TERRAIN-011], live showcase zoos [C-TERRAIN-013] (professionally_documented / practitioner_heuristic).
- Readability, feel & landmarks: contrast tiers (4.5:1 text, 3:1 large/graphics, 7:1 high-contrast; UI scope) [C-UX-003] and non-hue-only encoding [C-UX-009] (technically_verified); animation telegraph principles [C-FEEL-006] (practitioner_heuristic) and VFX render budgets [C-FEEL-007] (professionally_documented); decision-point landmarks [C-LEVEL-001], silhouette/contrast distinctiveness [C-LEVEL-002], anti-uniformity cues [C-LEVEL-004] (benchmark_supported); mixed framework transfer [C-LEVEL-016] (empirically_supported, low).

Unsourced rules (labeled inline): readability targets (step 1), palette roles (step 3), character silhouette hypothesis/test (step 4), checklist rules (step 7) and brief structure. None should be quoted as evidence.
