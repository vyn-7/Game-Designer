# Game interface composition

## Questions and findings

- **Where should a signal live?** In an FPS, detecting an empty magazine and escaping at an exact health threshold favored different displays [C-INTERFACE-001]. Compare the same fact, at the same moment, across plausible locations. Track late reloads or missed escapes separately.
- **What makes a screen belong to this game?** A console city builder coupled directional input to the city's radial form [C-INTERFACE-002]. A competitive game's designers changed the composition between assembling a party, facing opponents and recognizing an individual [C-INTERFACE-003]. A reusable principle is to depict the relationship that matters in that state.
- **What must survive the style?** Preserve voice when simplifying lettering [C-INTERFACE-004], keep focus visible through dialogs [C-INTERFACE-005] and let touch feedback extend past the player's finger [C-INTERFACE-006].

## Contradictions and open questions

The FPS paper's weapon experiment reports no significant performance differences in section 7.6 despite stronger language in its abstract. Its health participants preferred bars while numbers yielded higher escape success. Section 8's sample and trial totals disagree, so no navigation recommendation is drawn here. The existing [C-UX-013] addresses broader HUD organization and expertise. Neither source establishes a universally appealing layout.

The choice to remove decoration can preserve a focal action while the removal of functions can block existing flows. Which controls are safe to hide for a novice? Can the same visual idea survive a switch to touch or enlarged text?

## Hypotheses and skill implications

For two unrelated games with comparable inventory sizes, compare an existing layout with one designed around each game's distinctive decision. Hold actions and content constant. Ask blinded reviewers to match unlabeled compositions to briefs and cite the visible clues. Separately record selection errors, time and lost actions with representative players. A stronger visual match with more errors is a tradeoff to investigate. These comparisons remain unrun.

The UI skill now starts creative work by comparing structures and checking the selected one in a demanding state. A repair scoped to a broken focus path or clipped caption keeps the surrounding art direction.
