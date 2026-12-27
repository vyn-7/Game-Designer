# Design a map in plan, section and play

Use the parts that change the requested map. Draw rough working diagrams
internally unless a plan is the deliverable. Examples below are invented
designs. The claims identify their evidence and limits. For a locked
layout, preserve collision, travel times and connections. Work on what
players can see at each decision and flag any remaining geometric conflict.

## Start with a spatial question

Name the decision the shape of this place makes possible [C-LAYOUT-001].
For example, can a courier see which tram to catch from the station roof
while needing street level to board it? What does a missed tram change?
Choose a distinguishing constraint already present in the fiction or rules.
A power station routes people around live equipment. A floodplain changes
which ground exists. Design the consequences of that constraint first.

Compare different organizations of the same places. A tram line down a
central boulevard lets a runner see the next stop but exposes the whole
approach. A line folded around a courtyard can put the stop physically
close across a wall while the route there winds through the station.
Give the player a clue to the detour before they commit. Keep the version
that serves the intended decision. Skip alternatives for a prescribed plan.

| Intended experience | Try this organization | Look for this failure |
| --- | --- | --- |
| Pursuit with a deadline | A forward route with bypasses that rejoin before the next moving threat | Both branches enter the same queue, erasing the time gained |
| Learning a place over visits | A familiar crossing with excursions that open returns on different sides | Every return requires repeating the same solved obstacle |
| Infiltration | Interconnected access by public passage, service void or exposed roof, each with a different tool or risk | One patrol or locked door controls every approach by accident |
| Survey or discovery | Several visible destinations around a basin with saddles that reveal neighboring territory | Every summit exposes the entire remaining world, or no approach ever shows a destination |
| Team territory | Contested front with a protected transfer and an exposed opportunity to flank | One occupied position denies both the objective and every recovery route |

These are starting experiments. Keep a deliberate single path if the game
depends on a compulsory encounter or reveal. Linear progress can turn,
double back above itself and show the same space from a new angle.

## Establish playable metrics before shaping rooms

Separate **measured physics metrics** (avatar collision width and height,
walk/sprint speeds, crouch height, step height, jump apex and distance)
from **chosen building metrics** (hall width, doorway clear span, stair
pitch, ceiling height, cover height) [C-LAYOUT-009]. Build for **playable
camera scale** rather than real-world architectural realism: third-person
cameras, lateral dodging and co-op passing all demand larger interiors than
real buildings provide.

- **Baseline starting ratios to verify in play:** keep standard hallways at
  least `2x` the avatar collision width (wider for third-person cameras or
  co-op traffic), keep stair slopes near `30-35°` with flat landings every
  `12-16` steps, and check lowered first-person eye heights against ceilings
  and railings so sightlines feel proportional [C-LAYOUT-009].
- **World-aligned grid blockout and metrics zoo:** prototype on triplanar
  or world-aligned grid materials marked in real game units inside a live
  metrics zoo (doorways, stairs, slopes, jump gaps, vaults, low/high cover).
  Add jump-arc preview helpers when traversal margins are tight.
- **Formulas are exploratory, not guarantees:** treat parameterized level
  ratios ("rational level design" spreadsheets) as fast starting guesses,
  then tune directly in playable builds [C-LAYOUT-009].

## Choose circulation, lane count and verticality limits

Distinguish **diegetic circulation** (the fictional role of streets, service
corridors or docks) from **formal circulation** (gameplay lanes, hubs,
loops and rotation links) [C-LAYOUT-010].

- **Lane count and asymmetry:** cap primary competitive lanes at **1-3**
  and give each lane a distinct risk/reward profile (fast/exposed vs
  slow/sheltered, high ground vs flank) rather than mirroring identical
  corridors [C-LAYOUT-010].
- **Vertical plane budget:** chunk local action verticality into **at most
  ~3 distinct floor planes** (e.g., trench, ground, balcony) so players can
  track vertical threats without exhausting aim sweeps. Match ramp slopes,
  vertical sightline angles and backspawn clearance to the target input
  device—gamepad controls tolerate shallower verticality and flatter sight
  planes than mouse/keyboard [C-LAYOUT-010]. Exploratory, climbing or
  vertical-puzzle genres may intentionally exceed three planes.

## Draw what connects and what it costs

Mark the start, first useful view, irreversible actions, places that change
capabilities, objectives, recovery points and exits. Join them with directed
links. A line crossing on the page implies no intersection unless explicitly
marked. Record the way back separately for drops, climbs, locks and lifts.
For each real alternative, identify what a player gains and gives up before
the routes meet. Use game units such as time, exposure to a patrol, a tool
charge or the information available at the next decision.

**Worked plan for a rescue in a watermill**

```text
                  rope walk R
                 /           \
entry E <--> fork F            winch W <--> stranded crew C
                 \           /
                  wheel pit P

additional link after winch activation     W <--> E
```

The two arms are traversable in both directions by an unburdened rescuer.
The crew can travel only on level decking. Turning the winch at W lowers a
bridge to E. This makes the final return possible and gives the winch a
reason to exist. Frame the raised deck and the far winch together at entry.
Show the same cracked counterweight from its other side at W so the new
destination is recognizable. Keep it visible when the deck moves.

Illustrative tuning only. Say the upper arm takes 24 m at 4 m/s plus a
2 s climb. The lower arm takes 12 m at 3 m/s plus a wait of 0–6 s for a
paddle gap. The upper trip takes 8 s, the lower 4–10 s before handling
errors. An expert who sees the wheel phase can change routes as the
remaining wait crosses 4 s. A blind wait turns that calculation into a
guess. Cut a slot overlooking the moving wheel at F or choose uncertainty
deliberately. Include approach, acceleration, animations and missed cycles
in the measured version. If both routes are safe and one is always faster,
ask what real benefit remains on the slower one.

## Cut through the most important overlap

A plan cannot show how a ledge masks a lower doorway or how a ceiling hides
the next destination. Draw a side cut through the decision and mark eye
height, collision surfaces, clearance, camera offsets and permitted moves.
Illustrative elevations for the mill follow. Distances are schematic.

```text
 +4                 R ===== rope walk ===== R
                   /                         \
  0     E         F                           W ===== C
                   \           wheel         /
 -2                 P ===== timed gap ===== P
```

- From F, trace the eye line to the paddle gap. Check the near pit lip,
  rail and camera body. If the lip masks the gap, expose a higher part of
  the same turning shaft that shows its phase. Preserve the fall barrier.
- From R, check whether a drop to W or P creates an unintended shortcut.
  Try the longest legal jump, air control, companions and traversal tools.
  For the reverse direction, trace what the camera sees while ascending
  under the bridge. Check clearance again with the bridge down.
- From P, mark where the overhead walk occludes the winch. A chain descending
  from W can carry direction through the blind stretch. Do not give the chain
  a climbable treatment unless climbing is possible.
- Show the bridge link on the plan after activation and in a separate
  transverse cut if it lies outside this section. A raised deck needs swept
  clearance while moving and a safe place for anyone standing beneath it.

For stacked interiors, identify each landing by both a shared reference
and a local difference. For example, face the same hanging pendulum near
its pivot upstairs and near its weight downstairs. After an enclosed
switchback or lift, let players see the reference before choosing a corridor.
Where a shaft must be blind, repeat a floor identifier at the exit. Test
arrivals from both directions, with the camera facing away as well as toward
the intended cue [C-LAYOUT-007]. Do not evaluate multi-level or interwoven
indoor/outdoor maps solely from flattened 2D floor plans: trace **3D
floor-to-floor body rotation**, stacked floor correspondence and
indoor-outdoor connectors directly, since 2D intelligibility breaks down
when vertical turns govern navigation [C-LAYOUT-014]. Treat these as
spatial checks derived from architectural and urban-flow studies; verify
first-visit orientation in play.

## Separate seeing, reaching and controlling

For a tower, balcony or elevated shortcut, mark three different sets on the
plan. What can a player see? What can they affect with their tools? What can
they physically reach before the opportunity closes? For a slide, jump or
ledge, also check what an opponent below can see before exposure.

**Example of a contested crossing.** A dispatch balcony can see both the
transfer yard and its only covered exit. A single defender can hold both.
If the desired contest is in the yard, turn the balcony opening toward the
loading platform, mask the exit with an existing roof and allow a quick
descent onto the platform. Put a slower stair around the opposite side so
an attacker can challenge the balcony [C-LAYOUT-002]. Check whether the
new stair itself is exposed to the balcony for its entire length.

Now simulate the strongest legal obstruction on the defending team's
return route. A second doorway inside the same smoke or hazard footprint
offers little independence. Try a route screened from that footprint with
a longer approach, or a holding position that permits regrouping before
the final crossing [C-LAYOUT-003]. Compare first arrival, visibility at
contact and time to rejoin after a setback for both sides. Equal floor
area alone says little about these opportunities.

## Design cover around movement and combat balance

Shape cover to match how the player interacts with it: moving **around**
cover (peeking and strafing), **with** cover (snap/peek cover shooters) or
**through** cover (vaulting, sliding or destructible barriers)
[C-LAYOUT-011].

| Cover decision | What to specify | Common failure |
| --- | --- | --- |
| Height bands | Standardize predictable bands when cover systems need clarity (e.g., `>=1.75 m` full cover, `1.0-1.25 m` low crouch cover, `<=0.5 m` non-cover) vs deliberate fuzzy cover in tactical sims. | Waist-high props silently break cover-snap rules or expose the head unexpectedly. |
| Low vs full height | Prefer low cover where spatial awareness and flanking telegraphs matter so players can scan over cover while shielded. | High walls everywhere turn fights into blind doorway stalemates. |
| Directional vs freestanding | Place directional, flankable cover along lanes; place freestanding 360-degree cover on contested sites so fights reward "slicing the pie" and repositioning. | Unflankable head-glitch spots lock down an entire site from one angle. |
| Shape and material axes | Vary height, multi-user width, bullet/blast thickness, curved/corner footprint, vision slits and destructibility intentionally. | Identical waist-high crates make every arena play like the same gallery. |
| Genre inversion | Cover shooters face cover toward incoming fire lanes with flank risk; stealth spaces invert exposure with tall sightline blockers and clear patrol cones. | Reusing a cover-shooter arena for stealth leaves enemies staring straight into every approach. |

**Balance contested positions and chokepoints** [C-LAYOUT-012]:

- Trade **utility, access cost and player information** instead of making a
  single spot safe, informative and dominant at once.
- Distribute **3-4 non-overlapping chokepoints** across a contested zone so
  one defender angle cannot lock down every lane.
- Bias static cover **denser in PvE** (where players face sustained AI fire)
  and **sparser in PvP** (where player utility such as smokes or team
  crossfires supplies temporary cover and excessive static cover stalls
  rotations).
- Make **bold first-pass tuning changes (double or halve)** lane widths,
  cover intervals or rotation times during blockout playtests so real
  behavioral shifts register above match noise.

## Separate visibility graphs from floor permeability

Do not assume everything visible is reachable, or that every intersection
behaves the same [C-LAYOUT-013]. Sketch **eye-level visibility** separately
from **floor-level permeability** (railings, windows, low cover and grates
allow sightlines across impermeable drops).

- **Local visual clustering:** high-clustering spaces (convex rooms where
  stepping sideways reveals little new geometry) feel stable and legible;
  low-clustering spaces (multidirectional crossroads where one step drops
  old sightlines and exposes new corridors) act as decision junctions.
- **Visual step depth:** spaces reachable in fewer visual turns from the
  rest of the map naturally concentrate foot traffic and encounters. Note
  that this relationship is grounded in physical gallery observations and
  must be checked against game-specific objectives and spawn rules
  [C-LAYOUT-013].

## Check the map as its rules change

In revisitable spaces, track progress by what has changed. A player may
move closer to the start after solving the hardest part. An increasing
distance check belongs on a directed segment when that is its design goal
[C-LEVEL-005]. For a loop, check the following instead [C-LAYOUT-004]
[C-LAYOUT-005] [C-LAYOUT-008].

| Moment | Required path or observation | Try to break it |
| --- | --- | --- |
| First approach | See the closed link and a viable way around it | Can a long jump skip the only trigger for the next objective? |
| After a drop or consumable use | Continue, recover or reach an intended failure state | Spend the last charge on the optional branch first |
| After opening the return | Recognize the far end and traverse in the promised direction | Leave mid-animation, return from the other side or reload a checkpoint |
| After recruiting a companion | Complete the return with the least mobile required member | Activate escort before lowering the bridge or separate party members across it |

For the mill, prevent departure with the crew until the bridge is down,
or let the rescuer return to W alone to lower it. If a save retains the
crew but resets the bridge, verify that the fix remains available. A
playable detour that bypasses the expected sequence can be a valuable
solution. Keep it if required outcomes still work. Record intended failure
and recovery separately from being trapped in a live, unwinnable state.

For large or generated maps, pin the important links and define what varies
per region [C-LAYOUT-006]. A forest canopy might permit long leaps across
gaps with recovery on a lower trail. A root cellar can ask the same player
to weave through short connected passages with limited headroom. Give the
generator entrance and exit directions, movement clearances, room functions
and return constraints for each. Screen generated room layouts across
room-size bounds with **space-syntax connectivity, axial sightline and
depth checks**, and place spawns in **2-3-exit rooms** rather than dead
ends (trapped) or central high-traffic hubs (immediate crossfire)
[C-LAYOUT-015]. Inspect seeds at the extremes of route length, stacked
crossings and repeated rooms. Match the playable view against the plan.
Report which states or seeds were checked. A walkthrough of one route
cannot establish every possible sequence.
