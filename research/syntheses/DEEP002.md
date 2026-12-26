# Can the player actually answer both attack strings?

[B-DEEP-002](../../bench/cases/level/B-DEEP-002.yaml) tests a boss designer's
ability to preserve a busy encounter while keeping defense possible. A player
can correctly read and block an attack yet lose the next input during recovery.

## Practitioner evidence

- [Riot Scruffy, Quick Gameplay Thoughts, May 14, 2021](https://www.leagueoflegends.com/en-us/news/dev/quick-gameplay-thoughts-may-14/).
  Partial read, 2026-12-26, Champion Counterplay section. The designer describes
  tactical answers to high-impact moves and combinations, including preparing
  a defense during windup. This motivates checking whether the player has a
  viable action through an entire sequence using ordinary guards.
- [bananaband1t, Clarity in League, March 12, 2021](https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/).
  Partial read, 2026-12-26, clarity goals and ability effects. Riot describes
  how competing cues affect visual hierarchy and how effects can misrepresent
  attack geometry. This motivates limiting simultaneous warnings and separating
  what the player knows from what the encounter author knows.

Both articles report studio design practice in a competitive game. Their
principles inform the question. The boss, time budgets, uncertainty model and
cue limits are local design choices. Neither article establishes a universal
reaction threshold, readability limit or optimal number of overlapping cues.

## Hypothesis and checks

A design that budgets each warning independently can leave no legal chained
response. The two attack branches share their opening, so a proposed defense
cannot use advance knowledge of the reveal. The [grader](../../tools/deep_encounter.py)
separates timing edits, cue occupancy, impact coverage and recovery. It tests
single-strike and adjacent-pair constraints because no other inputs influence
those checks. The [tests](../../tests/test_deep_encounter.py) independently
replay all 15,552 full timing traces per accepted example. A negative control
survives both nominal strings, then loses the fourth block on one branch when
the third press registers late.

A pass proves a robust schedule exists for these rules. It cannot show that
people notice the cues, execute the sequence, enjoy the pace or consider the
fight fair. The level rubric's navigation, visual and player criteria remain
outside this encounter timing test.
