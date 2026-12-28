# PLANES — depth that survives a pan

**How can an action scene feel inhabited while keeping jumps clear?**
Double Stallion describes foreground print marks and continuous local movement.
The Game Kitchen describes palette, tiles and decorative depth under a constraint
of recognizable geometry and actors. Give action surfaces a repeatable edge
treatment and keep distracting motion away from the jump [C-PLANES-004].
The exact marks and placements are proposals. In Poncho a distant plane can
become the destination, so muting every distant edge could hide a solution.

**Why can a good still break in motion?** A parent factor or a second camera
translation changes apparent depth [C-PLANES-001]. A crop can hide an incorrect
repeat period and two views can require incompatible offsets [C-PLANES-002].
Render snapping retains the underlying position [C-PLANES-003] but very slow
layers move in visible steps. Smooth painting and strict pixel motion warrant
different sampling decisions.

**Open test.** Does reserving a distinct lip for landable surfaces reduce false
jumps without making the scene feel sparse? Compare matched runs with shared
versus distinct edge treatments. Record mistaken landings and ask separately
about visual appeal. First verify registration through reversal, a wrap and
maximum zoom-out. Neither the example speeds nor this test have player results.
