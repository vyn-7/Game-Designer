# Detail at decision scale

## Questions and findings

- What belongs at strategic zoom? Factorio changed what it drew under the map
  and radar rules [C-BOARDART-001]. Its GUI artists found only small differences
  for some scaled icons [C-BOARDART-002]. Separate information selection from
  raster cleanup. Check the visibility rules first, then redraw failed marks.
- How does a board belong to its setting? Explore physical construction in
  simple colors [C-BOARDART-003]. Within the board, assign different edges to
  solids and traversable targets [C-BOARDART-004]. Burfield still needed a
  crossing lesson. Testing a move matters even when the picture looks clear.
- Is a smaller tile vocabulary easier? In one single-match task search times
  fell as tile variety rose [C-BOARDART-005]. Fewer competing near-matches
  could explain this. That mechanism remains uncertain. Keep size and variety
  fixed in skin comparisons and separate search from preference.

## Open tests

Does the redrawn fork reduce route reversals on a crowded map? Compare first
commands after zoom against a filtered baseline and reject any live information
leak across fog. Does a flush socket reduce first-crossing detours with the
tutorial held constant? Test fresh players per variant. Neither test has run.
The art skill provides scene recipes, with accessibility handled by [C-UX-009].
