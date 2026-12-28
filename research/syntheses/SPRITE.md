# Can the asset carry the action in its final scene?

## Findings and limits

- Pixel contour exercises [C-SPRITE-001] support a cleanup pass where a
  defining shape is lost. Preserve intentional abrupt corners. A painted
  redraw can reveal a mismatch with the story even when faithful to the
  original drawing [C-SPRITE-002]. Check what the player actually operates.
- Integrate color with the terrain [C-SPRITE-003]. A richer palette can
  expose sprite outliers. Separate broad material from detail where tiling
  shows [C-SPRITE-004], while keeping functional seams.
- Check the assembled figure at actual joint extremes [C-SPRITE-005].
  Rotations reduce duplicated drawing but can expose lighting mismatches.
  Repainting individual poses has a production cost.

## Proposed test

With the same route and control, compare a rough harbor bell to a revision
with an open mouth, clear clapper and continuous pull loop. Does the revision
reduce mistaken lamp identifications and missed interactions at night?
Record identification, first grab and preference separately. Check that
the hand stays on the loop throughout the pull. No results recorded.
