---
name: art-direction-readability
description: "Defines and audits a game's visual direction as testable readability decisions: value plan, palette roles, silhouette distinctiveness for characters and landmarks at gameplay distance, motion readability, and asset consistency checks. Use when authoring an art-direction brief, setting art style or palette targets, auditing generated assets and screenshots for consistency, or diagnosing muddy values, indistinct silhouettes, style clash, or weak visual identity."
metadata:
  version: "0.1.1"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [visual_perception, technical_art]
  requires: []
---

# Art direction readability

## When to use

Activate when: authoring or revising an art-direction brief; choosing palette, value, or silhouette targets for a new project; auditing art output (generated assets, screenshots, character sheets) for readability and consistency; or diagnosing the catalog defects inconsistent_art, unreadable_silhouette, muddy_values, style_clash, weak_visual_identity. Do not use for UI text size, subtitle presentation, HUD layout, or control sizes (the UI/UX stream covers those with better evidence), and do not use for mesh/texture production planning or performance pipelines (the asset-pipeline skill covers those). Precedence: task and project instructions take precedence over this skill's defaults. If the project already has an approved art bible, audit against it and treat this skill's targets as fallback checks, not replacements.

## Inputs

Collect before acting:
- Game brief and pillars, genre, camera type, and the typical engagement distance at which players must read gameplay elements (meters, or fraction of screen height at a 1080p-equivalent resolution).
- Platform, rendering constraints, and target frame rate.
- At least one real gameplay-camera screenshot per major scene and per recurring character or NPC, captured at worst-case engagement distance, not editor beauty shots.
- Existing style references and every asset already produced, with its source tool or model noted.
- The intended emotional tone, because some genres (horror, stealth) deliberately invert readability rules.
If screenshots are unavailable, run the fallback audit in Failure recovery and mark outputs unverified.

## Procedure

1. Write readability targets before style targets. Record: engagement distance, typical background class per scene, the smallest gameplay-critical element, and the player decisions art must support (find the exit, tell ally from enemy, read a threat telegraph). No research read covers this step; practitioner judgment.
2. Value plan. Assign every scene a value grouping where gameplay-critical elements sit outside the background's value range. Where practical, target 3:1 or better luminance contrast between critical elements and their surrounding background, measured on a real screenshot [C-UX-003]. Honesty label: the cited claim tests text and critical UI elements, not world art, so applying 3:1 to characters is practitioner judgment borrowing the threshold, not measured evidence.
3. Palette. Use a small, named palette with assigned roles (background, neutral, ally, enemy, interactive, hazard). Never encode essential information in hue alone: pair color with shape, icon, label, or outline, and treat red-green and blue-orange pairings as suspect as sole differentiators [C-UX-009]. Offer player-adjustable element colors where identity matters. The role scheme itself (warm equals interactive, cool equals background) is practitioner judgment, not evidence.
4. Silhouette sheet. Each recurring character, NPC, and key prop must be identifiable as a flat black shape; check pairwise distinctness at engagement distance. Evidence basis: landmark distinctiveness rules (unique silhouette, figure-ground contrast, spatial prominence) and landmark placement at decision points [C-LEVEL-002] [C-LEVEL-001]. Those studies tested environment landmarks, not characters, so character-silhouette distinctness is a project hypothesis extended from landmark evidence. The test method (downscale or blur the screenshot until shapes merge, then compare) is practitioner judgment.
5. Motion readability. Apply the animation principles (anticipation, staging, follow through, exaggeration) to enemy telegraphs and ability windups, and keep player-critical responses immediate [C-FEEL-006]. That claim is practitioner_heuristic: studio doctrine, not a measured result.
6. VFX budget. Treat every effect (particles, flashes, shakes) as a render-budget item that must fit the target frame rate; profile before and after on target hardware [C-FEEL-007]. An effect that drops frame rate degrades the very readability it decorates.
7. Consistency checklist. Derive 5 to 10 binary checks from the brief (palette within the named set, value range per material, edge style, lighting direction, material response, silhouette rules) and run every asset against them. No research was read on consistency-checking methods; practitioner judgment, and a project hypothesis that a written checklist reduces style clash in generated-asset workflows.
8. Scene variety check. Large, uniform, self-similar spaces need orientation cues; verify distinct silhouettes and value accents exist rather than relying on player memory [C-LEVEL-004]. In cramped interiors lean on local distinctiveness (global landmarks may be impossible, per [C-LEVEL-002]).
9. Anti-pattern rules (condition -> action):
   - Critical element shares the background's value range -> do separate by value first; don't add surface detail.
   - State or identity encoded in hue only -> do add a second channel [C-UX-009]; don't swap to "colorblind-safe hues" and stop there.
   - New VFX added without profiling -> do budget it [C-FEEL-007]; don't ship on a beauty-shot frame rate.
   - Assets from mixed tools or models -> do run the checklist; don't eyeball "close enough".
   - Brief lacks an engagement distance -> do define it before tuning readability; don't audit against guessed distances.
   - Feedback says "make it pop" -> do name which check failed; don't raise global saturation.

## Failure detection

Symptoms and diagnosis:
- Players confuse characters or miss threats: run the silhouette downscale test at worst-case distance; if shapes merge, silhouette or value separation failed.
- Screenshots read as mud: compute the value histogram; if critical elements fall inside the background's value band, the value plan failed.
- Style drift across generated assets: if failures cluster on specific checklist items, a rule is missing from the brief, not the asset being bad.
- Frame drops after VFX work: profile; if below target, the VFX budget failed [C-FEEL-007].
- Playtesters report color-based confusion: check for hue-only encoding [C-UX-009].
A checklist pass with continued confusion means the checklist is insufficient, not that players are wrong.

## Corrective actions

Apply in this order, cheapest first, re-auditing after each:
1. Move the critical element's value out of the background band (brighten or darken the element, or the background).
2. Add a framing device: rim light, outline, or local background darkening.
3. Change silhouette geometry (proportions, or one unique shape element per character).
4. Add a non-color channel: shape marker, icon, or label [C-UX-009].
5. Desaturate or shift the background palette.
6. Cut, resize, or rework out-of-budget VFX [C-FEEL-007].
If none of these work within the style, escalate: the style itself conflicts with the readability targets. Take that trade-off to a human decision rather than silently breaking the brief.

## Outputs

- An art-direction brief containing: readability targets (engagement distance, background classes), value plan, named palette with roles, silhouette sheet requirements, motion rules, the VFX budget rule, and the consistency checklist. Store it wherever the project keeps design documents; this skill hard-codes no paths.
- An audit report: per scene and per asset, pass or fail per check with measured values and screenshot references, plus a list of unresolved trade-offs.
Mark any check not yet measured as unmeasured rather than passing it.

## Verification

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

- This skill has no dedicated research stream in this repository: no visual_perception or technical_art claim register was authored for it, so every citation is borrowed from the UX (C-UX-*), FEEL (C-FEEL-*), and LEVEL (C-LEVEL-*) streams. It is experimental and must not be presented as validated.
- Character and NPC distinguishability at gameplay distance has no empirical support in the read evidence; it is a project hypothesis extended from landmark research [C-LEVEL-002].
- The palette role scheme, consistency checklist, silhouette test method, and brief structure are practitioner judgment.
- Horror and stealth games may deliberately invert these rules (confusion and unreadability as design goals); the audit then verifies the intended inversion, not readability.
- Frameworks borrowed from other domains (urban design, film) are unverified in game space until playtested with the actual audience [C-LEVEL-016].
- Style quality is a subjective judgment: a static pass here is hygiene, not proof the art is good or that this skill improves outcomes; no paired evaluation has been run.

## Evidence

- [C-UX-003] Contrast tiers (4.5:1 standard text, 3:1 large text and meaningful graphics, 7:1 high-contrast mode) with lowest-contrast-area measurement; technically_verified, from platform accessibility guidelines. Used for the value plan with its UI scope labeled.
- [C-UX-009] Never encode essential information in color alone; pair color with shape, icon, or label; caution on red-green and blue-orange; player-customizable colors; technically_verified.
- [C-FEEL-006] Animation principles as the real-time technical-art baseline, with anticipation spent on telegraphs; practitioner_heuristic.
- [C-FEEL-007] VFX as render-budget items that must fit the target frame rate; professionally_documented.
- [C-LEVEL-001] Landmark placement at every navigation decision point; benchmark_supported.
- [C-LEVEL-002] Landmark distinctiveness: unique silhouette, figure-ground contrast, global versus local; benchmark_supported.
- [C-LEVEL-004] Do not ship large, uniform, self-similar spaces without orientation cues; benchmark_supported.
- [C-LEVEL-016] Transfer of borrowed frameworks into games is not automatic until playtested; empirically_supported, low confidence.

Unsourced rules (labeled inline): readability targets (step 1), palette roles (step 3), character silhouette hypothesis (step 4), silhouette test method (step 4), consistency checklist (step 7), and the brief structure. None should be quoted as evidence.
