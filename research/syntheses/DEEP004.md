# When a solvable puzzle fails to teach

Stuart Burfield describes how players found ways around parts of his puzzles
in [Reflections on puzzle design in Puzzledorf](https://www.gamedeveloper.com/game-platforms/reflections-on-puzzle-design-in-puzzledorf)
(2021, sections on dead space and blocking, partial read 2026-12-26).
He distinguishes accidental omissions from alternate solutions worth keeping.
His discussion of stuck blocks also shows where undo becomes necessary.

[B-DEEP-004](../../bench/cases/level/B-DEEP-004.yaml) makes a specific teaching
contract explicit. It accepts alternative layouts and routes. Removing the
brake tests whether the mechanic changes solvability. A separate search asks
whether a player can skip the brake in the actual room. A stop beside a wall
can visit B without demonstrating that its stopping effect mattered.
A third search starts from the exit and exposes mistakes that strand the player
even if the designer's own solution works.

The no-reset policy, dimensions and move budgets are local test constraints.
The experiment does not establish that every puzzle needs those constraints
or that a solver's route will be discoverable to a player.
