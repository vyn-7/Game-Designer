# Interface composition in play

Use the relevant section while composing a screen. Examples are original proposals for particular constraints. Reuse the decision method and invent the form for the current game.

## Place information where the decision happens

Sketch the playfield first. Mark the aiming corridor, landing zone, line of dialogue, next beat or other area the player must watch. Include the space it sweeps during play. Put the critical event and a competing prompt in the same frame before choosing positions.

| If the player needs to… | Try | Failure to check |
|---|---|---|
| Read a precise threshold while looking around | Fixed numeric HUD with a stable baseline and a labeled limit | A changing digit count moves neighboring controls. Reserve space for the largest value. |
| Monitor a tool in view | Put the readout on the tool itself, a diegetic display the character could see | Sway, reload, left-handed mode or low resolution hides it. Move the cue or provide an equivalent fixed option. |
| Act on a particular location | Anchor a spatial marker to the landing point, blast radius or interaction target | Overlap creates false targets. Prioritize the selected subject and distinguish obscured from reachable targets. |
| Sense an event without reading | Briefly change a surrounding surface, such as condensation growing at a visor edge | Full-screen effects hide the next action. Keep the action area clear and provide a static cue with effects off. |
| Decide among alternatives at leisure | Show aligned comparisons on demand, retaining the current selection as a baseline | Reopening a tooltip loses the prior value. Pin the baseline and highlight only the changing fields. |

These are starting points. In the FPS experiments [C-INTERFACE-001], numeric health helped players escape at a specific threshold while players tended to prefer bars. A bar can still suit a trend. Test the actual decision.

## Turn the game rule into a composition

Pick the relationship the player manipulates. Sequence suggests a timeline, adjacency a shared edge, direction a bearing, comparison an aligned axis. A wheel works when directional input and a small set of stable sectors fit. It becomes awkward when players need to inspect many comparable statistics at once [C-INTERFACE-002].

**A tugboat threading a lock on a phone.** The player has to trim two lines while watching the gap near the bow. One option puts tension needles at the tow points. Another places two short travel tracks under the thumbs with the breaking threshold cut into each track. If the bow often leaves the camera, favor the tracks. Let the track end visibly buckle above the finger under strain. Use the same notch on the dock winch so the shape means something in both views.

**A turn-based glass workshop on a controller.** The player fits jobs between kiln cycles. A shelf of vessel portraits favors browsing, but hides the conflict between cooling times. Start with a horizontal firing schedule. Show the selected vessel as a large cutaway beside it. Preview its cooling interval as a hatched span and mark the conflicting order by name. Keep the selection stable when cycling recipes. A portrait shelf may still suit the collection view.

**A quiet bird survey journal.** The player identifies a bird from partial clues. Compare a full-page field sketch with paired profiles aligned at the eye. For distinguishing two similar birds, choose paired profiles and let focus reveal corresponding beak or wing markings in both. Keep habitat notes subordinate. A page turn can mark a change of species group, while small focus moves should preserve the comparison.

## Give controls a recognizable hand

- **Silhouette and edges.** Choose a feature with meaning, such as a cut corner on orders that can be queued. At the smallest display size, fill icons to silhouettes and look for collisions. If every surface has the same cut, the cue loses its meaning. Use borders for real boundaries or controls.
- **Type and material.** Put expressive lettering where the player can linger. Keep frequent verbs, prices and changing digits clear. Use aligned figures for numeric comparison, separate labels from values by size or weight, and keep grain or bevels outside the glyphs. Try the longest supported string, fallback script and plain reading mode. Retain speaker names if handwriting disappears [C-INTERFACE-004].
- **State.** Draw keyboard or controller focus, activation, persistent selection, unavailable actions and their reasons in one view where applicable. A moving bracket can mark focus while a fixed seal marks the equipped item. Animate only the changed relationship, such as an order moving into its queue slot. Show the same outcome immediately with motion disabled [C-UX-008] [C-INTERFACE-005].
- **Input.** Follow focus across a scroll boundary, into a modal and back to its trigger or a sensible surviving neighbor. On touch, rehearse actions that must happen together. Keep drag paths clear, show the current action glyph and let the pressed edge remain visible around the finger. Hide irrelevant buttons only if their absence will make sense. Preserve unavailable choices people need to plan around [C-INTERFACE-006].

## Diagnose a generic or confusing result

| Symptom | Try this revision | Inspect again |
|---|---|---|
| Every action, fact and decoration sits in an equally prominent tile | Group the facts used together around one working subject. Reserve equal tiles for actual peers. | At reduced scale, can the subject and next action still be located? |
| Panels use the same translucent blur, glow and thin outline over every scene | Let one surface support the text. Reserve the strongest edge for focus or a change in state. Keep glass if the brief calls for it. | Check light and dark scenery, effects disabled and a modal over gameplay. |
| Swapping the title and wallpaper changes the game completely | Translate a mechanic into spacing, alignment or interaction, as in the kiln schedule. Keep conventional settings recognizable. | Compare the composition and action sequence with decoration hidden [C-INTERFACE-003]. |
| Every screen fills all four corners | Remove one cluster at a time. Move detail needed only on inspection to selection. Keep urgent signals available. | Check loss of information during an interruption, a tutorial and a return to play. |
| An attractive mockup has no coherent second state | Drive it from real or explicitly simulated state changes. Include a blocked action, completion or cancellation. | Check where focus goes, what changed and whether the player can recover. |

Capture proposed and observed outcomes separately. A mockup can demonstrate composition. It cannot establish that players noticed a cue in time or preferred the result.
