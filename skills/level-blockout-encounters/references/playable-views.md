# Design the view players actually get

Use for first impressions, a bland landscape, a memorable interior, a route
reveal or a scene that only works in an editor screenshot. Start with the
big shapes. Use the parts that serve this game. The exercises are proposals,
including the worked examples. Claim IDs mark the limits of the evidence.

## 1. Draw the empty space first

Choose a moment worth seeing. A lonely crossing can depend on how much empty
water separates two people. A festival can depend on the crush of awnings
opening onto a dance floor. Write down what a player should want to do after
seeing the place. A pause to look is a valid intention.

Block the enclosing masses and the **shape of the gap** in plan and in a
playable view. Hide texture, scatter, markers and effects temporarily. Compare
two materially different compositions if the brief is open [C-VISTA-001].

| Intended impression | Construction to try | Where it fails |
| --- | --- | --- |
| A monument almost too large to understand | Carve a tiny inhabited passage through a continuous retaining wall. Repeat person-sized doors along the base. Reveal the top from a later crossing. | A giant prop floating in open space offers no familiar scale or way to approach it. |
| Refuge within danger | Set a low inhabited pocket into a broad exposed slope. Let the roof cut the sky when entering. Leave a slit back toward the hazard. | The safe spot and danger have the same exposure or the roof hides the next action. |
| A machine that grew over generations | Interlock distinct additions around a clear central void. Let a later span interrupt the older grid. Continue the original construction under it. | All additions share one size and angle, so the history reads as a row of copies. |
| A sacred absence | Surround a bare, sharply bounded area with dense repeated forms. Stop the repetition at its edge. Let a single physical trace cross it. | A reward chest fills the empty area and becomes the whole subject. |
| Uneasy familiarity | Repeat the normal bay, then break one relationship. A row of apartment balconies continues behind a wall where the street should end. | Random differences everywhere destroy the baseline the anomaly depends on. |

When the silhouette is dull, edit the **dominant interval**. Merge a row of
small roof teeth into a long low eave with one open bay. Cut a notch in a ridge
instead of adding another peak. For a crowded district, compress several
buildings into a continuous street wall so the opening into the square becomes
the exception. Keep regularity when players must count bays or compare lanes.

## 2. Compose depth, angles, values and a reason to look

Trace the main shapes in a thumbnail at the actual field of view. Assign
each of **four functional composition layers** a clear job [C-VISTA-002]
[C-VISTA-003] [C-VISTA-017]:

- **Foreground frame.** Use a darker near edge of the current place to
  locate the viewer and push depth. A cut bank rising on one side can show
  the player they are below the road. Check both sides of the path; a pair
  of foreground pillars can become a sliding blindfold.
- **Center of interest (dominant + counterpoint).** Draw the outline of the
  primary focal mass the player must judge, optionally paired with a
  smaller contrasting **counterpoint** that anchors visual weight or
  tension. Inspect the space immediately behind that outline: avoid a roof
  touching a head, a fence continuing a broken bridge or a tree growing out
  of a mast. Shift one mass enough to create clear overlap or a clear gap
  through the approach. Keep walkable edges and collision in agreement.
- **Background.** Give the horizon a calm, lower-contrast aerial-perspective
  profile that never fights the focal silhouette. Let a river cut or
  repeated roof pitch continue behind the playable boundary, reserving a
  quiet gap around the distinctive part of a landmark. Give scenic
  continuations a legible barrier if similar shapes elsewhere promise a route.
- **Staffage.** Place recognizable human-scale details (figures, doors,
  carts, active machinery) to anchor scale and subtly indicate direction.

**Sight angle, composition angle and funneling** [C-VISTA-017]: choose an
**elevated overview** sight angle when players need to read routes and
layout, and a **low upward** sight angle for monumentality. Avoid flat
eye-level ground reveals unless intervening terrain dips away to expose the
middle ground. Match the framing container to map freedom: use tight
**observation funnels** (doorways, archways, rock notches) for authored
linear reveals, and broad **multi-angle vantage spots** in open worlds so
the composition still holds off-axis.

**Value hierarchy, grayscale checks and areas of rest** [C-VISTA-020]:

- Build **base-to-top value gradients** (darker grounded bases lifting
  toward lighter focal tops) and concentrate crisp value contrast at the
  playable subject or landmark silhouette.
- Inspect the live gameplay camera in **grayscale** during blockout and
  again after color and lighting. Keep diffuse **RGB saturation below 100%**
  so lighting, bloom and VFX retain headroom.
- Frame small **high-detail focal clusters** with large **low-detail areas
  of rest**. Avoid using dominant ground or map hues on foreground actors,
  and verify silhouettes in-context across every biome, map side and
  day/night state [C-VISTA-020].

Try reversing the usual emphasis. In a bright market the dark, empty passage
between crowded stalls might attract interest. In an underground lake the
subject might be a patch of reflected ceiling, the only evidence of a shaft
above. If each depth wants to be the hero, suppress the least relevant edge
pattern and compare again. Avoid a mandatory mountain, central tower or
symmetrical gateway in every view.

**Scale check.** Repeat a known element, such as the same rail spacing on a
near catwalk and a distant bridge, then connect their heights with visible
stairs or supports. If a distant city reads like a tabletop, check whether
windows, boats and people imply incompatible scales. Inspect from a second
elevation before using forced perspective. A scaled backdrop may slip against
the route under lateral travel or become reachable from a new jump.

## 3. Design an approach, reveal and return

Decide when the view should answer a question. A vista that shows everything
at spawn can remove the pleasure of discovering a connection. A late vista
can leave no time to choose. Stage the information in space [C-VISTA-004]
[C-VISTA-011].

| Purpose | First clue | What opens the view | What the next view must resolve |
| --- | --- | --- | --- |
| Plan a descent | Two roads disappear below a parapet | Walk onto a projecting landing | Their divergence, risks and reunion are visible before the stairs split |
| Discover a hidden workshop | Paper scraps travel upstream against the current | Round a bend below the millrace | The wheel drives a suction pipe and the bank gives access to it |
| Feel exposed | Close walls and a slice of cloud | The roof ends before the floor narrows | Open sky surrounds the crossing while its far support stays visible |
| Recognize a shortcut | A barred opening overlooks inaccessible tracks | Open the shutter from the far side | The old station clock reappears from behind, above the original entrance |

For free movement, use the width of a bend, length of a parapet or height of
a crest to shape a **range** of useful views. Try the approach tight to each
wall and looking slightly away. If one precise pose is required, reposition
the cue or repeat its consequence farther along. Avoid forced camera turns
during steering or combat. For an open basin, test the reverse sequence from
a second rim. A silhouette that identifies the settlement from the west may
vanish against the escarpment from the east.

Look along the route in both directions without markers for a diagnostic pass.
Then restore all required aids. Treat static framing and leading lines as
**testable hypotheses, not mind control**: converging rails can suggest a
direction, yet free camera movement breaks still-frame geometry and cannot
prove where players look [C-VISTA-017] [C-VISTA-010]. Offer a reason to
look, such as the tram carrying the object the player is following. If players
chase it past a side turn, preview the switch ahead in its path or hold the
signal through the turn. Test with the target moving [C-VISTA-010].

**Account for novice vs expert gaze** [C-VISTA-016]: first-person
eye-tracking (small-n FPS study, n=10) observed novices anchoring gaze
tightly near center screen along their travel vector and taking roughly
twice as long to scan cluttered combat backdrops, while experts decoupled
gaze from movement to check flanks and minimaps. Place primary first-read
landmarks and hazards near the **forward center travel cone**; when a
landmark rises above eye level, tilt player attention naturally via an
**upward slope, stairs or motion** rather than assuming players look up.

**Replace generic "prospect-refuge" labels and pick wayfinding certainty**
[C-VISTA-019]: instead of vague prospect-refuge checklists, evaluate
explicit **sightlines/vistas**, **cover/enclosure** and **game-state
safety** (because safety flips with encounter state—for example, a hostile
boss arena turning into a safe hub once cleared). Escalate wayfinding along
a four-tier **certainty ladder** only when playtesting shows players stall:

1. **Subtle** — worldbuilding, wear traces, spatial composition.
2. **Coarse** — lighting hierarchy, ground paths, broad color anchors.
3. **Situational** — NPC callouts, audio cues, temporary breadcrumbs.
4. **Direct** — physical barriers, explicit icons, HUD path markers.

Preserve deliberate **anti-wayfinding** (unmarked terrain, compass-only
navigation) in wilderness or route-finding games where reading the land is
the point [C-VISTA-019].

## 4. Write a light and color sequence

Put neighboring views side by side. For each, block the largest light and dark
shapes, the source that explains them, and the accent that is allowed to
compete. Keep an interaction symbol or shape stable across changes. Make
the second view mean something because of the first [C-VISTA-005].

**Run functional lighting in four passes** [C-VISTA-012]:

1. **Global sky and ambient.** Set time of day, bounce fill and overall
   value range. Check base color against material references [C-ATMOS-008].
   Test bounce with a known neutral surface. If the whole room stays dark,
   inspect light transport, exposure and openings before repainting assets.
   For a change of mood, compare the [area studies](../../art-direction-readability/references/area-atmosphere.md).
   For brightness shifts during a crossing, isolate [exposure and grading](../../art-direction-readability/references/color-grade.md).
2. **Critical-path hierarchy.** Light exits, primary doorways and forward
   turns more distinctly than dead ends or background alcoves.
3. **Encounter foreshadowing.** Backlight elevated threats against brighter
   backing walls, illuminate combat floors so low cover silhouettes separate
   cleanly, and streak light through arrival doors or chokepoints to
   telegraph incoming routes.
4. **Mood and spatial fixtures.** Layer motivated fixtures and spatial
   **D6 architectural arrangements** (focal point, focal frame, wall/path
   wash, ambient space, space+focal, space+framed path) rather than static
   three-point film rigs that break when the player orbits [C-VISTA-012].

**Readable darkness, tension contrast and color temperature:**

- **Make darkness readable ("Hollywood darkness")** [C-VISTA-013]: convey
  night and shadow through strong contrast ratios, specular/rim separation,
  directional chromatic shadows and dark silhouettes against brighter
  horizons or mist rather than crushing blacks or darkening base albedos.
  Reserve true pitch-black darkness for deliberate flashlight-beam horror.
- **Tension contrast and obscurity** [C-VISTA-014]: shift brightness
  contrast, warm/cool polarity or sustained saturated color affinity across
  rooms and combat states, combining darkness, fog and architectural
  occlusion as layered obscurity tools. Playtest reactive state-driven
  lighting with veteran genre players, who may reject unsolicited shifts as
  intrusive or a loss of control.
- **Ambient CCT does not fix confusing junctions** [C-VISTA-015]: in a
  virtual wayfinding experiment (n=90, 200 lx), neutral/cool ambient light
  (6500 K and 12000 K) reduced long (>3 s) hesitations compared to warm
  3000 K but did not reduce wrong turns, route errors or completion time.
  Cut ambiguous decision points first—junction count strongly predicted
  both errors and hesitations.

**Worked sequence — an empty concert hall filling with daylight**

| Position | Value, material and color | What becomes legible |
| --- | --- | --- |
| Backstage, before the lift | Tall matte curtains merge into a dark field. A strip of cool reflected skylight crosses worn floorboards. | A stagehand can follow the moving lift cable to its floor slot. |
| Wing, lift rising | Side light skims dusty seat backs. The repeated arcs stop at a broad aisle. Keep brass glints off the near curtain. | The aisle and a missing section of balcony reveal the path to the roof. |
| Stage, shutters open | A pale wedge from the damaged roof lands across the far wall. The suspended scenery stays dark against it. | The gap between two moving flats becomes the jump target. |
| Return from the roof | Seen from above, the aisle now splits the dark seats. The lifted stage interrupts its far end. | The changed floor explains how to get backstage without retracing the climb. |

Test the stage at full travel. If the cable merges with a dark beam, move the
lit patch behind its sweep. If every seat glints, group the rows under a
broad shadow and reserve a glint for the working latch. If opening the shutters
blows out the target, inspect exposure during the transition and soften the
source or add a shaded backing. Treat these as adjustments to the illustrated
scene, not a required sequence for other games.

**Atmospheric depth.** Establish separate silhouettes before adding air.
Compare clear air with haze behind the playable plane. In darkness, a lighter
bank of mist behind an unlit figure can preserve a silhouette without lighting
the whole room [C-VISTA-006]. Outdoors, check toward, across and away from
the sun. Forward scattering can veil one heading while the reverse stays
clear. Vary haze density separately from directional concentration and distance
scale where supported [C-VISTA-007]. For painted layers, group distant values
toward the chosen air color and reduce small edge contrasts. Night haze need
not be blue, and distant shapes need not always be lighter.

## 5. Audit the weak views

An **isovist** is the space visible from a point. On a plan, sketch rays from
a legal eye position to the first blocking surfaces. At stairs, bridges and
overhangs repeat in section. Compare the envelope at successive positions,
then overlay the actual camera cone and check the rendered frame. A full
surrounding view can include a route directly behind the player. A ray can
pass through a gap too narrow to recognize the target [C-VISTA-009].

**Pair top-down plans with serial vision** [C-VISTA-018]: for outdoor
landscapes, parks or large multi-compartment zones, evaluate **sequence**
(evenly spaced eye-level frames captured along the route), **orientation**,
**continuity** and **complexity** alongside the top-down route network. Plan
maps miss horizontal framing and foreground occlusion; eye-level strips miss
global connectivity.

For each important transition, keep a short record in working notes. Example
predictions for the concert hall follow.

| View | Expected information | Deliberate concealment | Failure to check |
| --- | --- | --- | --- |
| Backstage, either wall | Cable moves upward | Size of the auditorium | Door frame hides the entire stroke |
| Wing, normal running speed | Aisle leads to the balcony break | Roof landing beyond it | Seats and aisle merge at the low camera |
| Stage, looking into daylight | Gap opens before takeoff | Next room | Mist, glare or the character's shoulder fills the gap |
| Return, upper landing | Lift has moved | Behind the curtain | Reduced settings remove the only shadow indicating height |

Use the actual gameplay camera, HUD, speed, weather and lowest supported
settings. In competitive play ensure shadows, vegetation or reflections cannot
give away a hidden opponent on just one tier [C-VISTA-008]. On a generated
map compare seeds with very enclosed and very open approaches. A count of
visible items cannot judge their arrangement.

Find the earliest disagreement. If the target never enters view, fix the
opening. If visible but merged, fix overlap or local value. If readable but
misunderstood, change the relationship between the cue and the action. If
clear yet lifeless, revisit the purpose, silhouette and rhythm of the place
before multiplying props. Keep aesthetic preference, task success and visual
inspection as separate findings. On paper, leave observations pending.
