# Map structure, metrics, topology and the views they create

## Questions and findings

**Which spatial decisions distinguish maps?** Starting with a concrete spatial
question exposed failed layouts in two tactical map postmortems [C-LAYOUT-001].
A dominant central tower displaced combat from objectives; splitting its views
and connecting exits directly to sites realigned seeing, reaching and acting
[C-LAYOUT-002]. Conversely, when attackers could deny the lone defender transfer
on a pincer map, a safer rotation restored counterplay [C-LAYOUT-003]. Balancing
contested territory trades utility, access cost and player information rather
than making any spot uniformly strong: distribute 3–4 chokepoints across lanes
so no single hold covers every approach, bias cover higher in PvE than in PvP
where player utility supplies cover, and tune boldly (doubling or halving on the
first pass) so playtests detect real shifts [C-LAYOUT-012].

**How should metrics, lanes, verticality and cover be structured?** Separate
measured player physics metrics from chosen building metrics, build to playable
camera scale rather than literal real-world dimensions (minimum hallway >= 2x
collision width, 30–35 degree stairs with periodic landings, lowered FPS eye
height), verify in a metrics zoo on world-aligned triplanar grids, and avoid
treating parameterized formulas as infallible [C-LAYOUT-009]. Distinguish
diegetic circulation (what the space represents fictionally) from formal
circulation (lanes and rotations), cap primary multiplayer lanes at 1–3 with
asymmetric risk/reward, and chunk local verticality into at most three floor
planes calibrated to input-device aim limits (e.g., flatter planes and shallow
slopes for gamepad shooters) [C-LAYOUT-010]. Match cover geometry to movement
style (around, with, or through cover), standardize cover heights where cover
systems demand predictability (e.g., >=1.75 m high, 1.0–1.25 m low, <=0.5 m
non-cover), prefer low cover where sightlines and flanking awareness matter,
reserve freestanding 360-degree cover for contested objective sites versus
directional flankable cover on lanes, and invert enemy-exposure layouts between
stealth and cover shooters [C-LAYOUT-011].

**How do revisiting, procedural generation and 3D multi-level spaces behave?**
Previewed one-way shortcuts opened from the far side turn distant areas into
neighbors [C-LAYOUT-004], and top-down puzzle regions can loop back onto a
central teaching axis while persisting solved states [C-LAYOUT-005]. In
procedurally generated maps, define required district graphs, room purposes and
clearances before sampling [C-LAYOUT-006], evaluate generated layouts with space
syntax connectivity and axial sightlines across room-size bounds, and place
spawns in 2–3-exit rooms rather than dead ends or central hubs [C-LAYOUT-015].
Separating eye-level visibility graphs from floor-level permeability graphs
exposes decision junctions (low local visual clustering) and spaces likely to
accumulate traffic (low mean visual step depth) [C-LAYOUT-013]. In stacked or
interwoven indoor-outdoor levels, however, 2D/2.5D floor plans miss floor-to-floor
body rotation and vertical links; check arrival orientation and 3D network
transitions directly in 3D [C-LAYOUT-007] [C-LAYOUT-014].

## Tensions and unknowns

Flow distance orders linear escape routes [C-LEVEL-005] but cannot express
unlocked capabilities on a return loop [C-LAYOUT-008]. Adding routes can prevent
stalling or concentrate play in a new bottleneck. Typologies clarify layout
tradeoffs but can trap designers into repetitive templates if treated as fixed
checklists. Both Visibility Graph Analysis (physical museum occupancy) and 3D
urban volumetric models (Hong Kong pedestrian flows) are empirical outside games
and require playtest verification when transferred to interactive combat or
exploration.

## Proposed checks and skill implications

The layout guide pairs a spatial question, a metrics zoo, a plan/section cut
through the hardest vertical overlap, cover-angle and chokepoint checks, a
visibility-vs-permeability junction pass, and commitment-state verification.
Future matched comparisons should hold travel distance and mechanics constant
while testing: (1) overlook sightline coverage vs objective engagement; (2) low
vs tall cover on flanking awareness; (3) landing sightlines on stacked floors
for first-time vs returning players; and (4) 2–3-exit vs hub/dead-end procedural
spawns. None of these comparative evaluations has been run in this repository.
