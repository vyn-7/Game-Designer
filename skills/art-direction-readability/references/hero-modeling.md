# Model the object players approach

Use the sections that affect the playable view. The worked example is a
passenger vehicle. Apply the same checks to a machine, building or tool.
Keep deliberate angular forms and the project's style.

## Establish a side elevation before placing details

Mark ground, axle, floor, sill, eye line, roof and overall length in one
local coordinate system. Compare against a person at the entrance and an
approved reference from a similar angle. Set wheel centers and door edges
before dividing the remaining span into windows. Reserve space for pillars,
corner structure and the door's full travel. Distribute the remainder across
window bays. A last pane cut in half by the door is a layout error.

Trace the load from body through underframe and suspension to the support.
For a wheel of rolling radius r on a level surface at y, put its axle at
y + r. Align tread centers to the actual tracks or road. Recess the wheel
behind an arch or skirt, leaving space above it. Where a skirt hides most
of the assembly, keep the visible lower arc and the shadow gap. Check
the far side through the gap from a low legal angle.

## Shape the shell under neutral light

Choose a character for the front before designing the paint. A deep brow
over a raked windshield gives a different profile from a panoramic upright
cab with curved corner glass. Carry the decision through the roof edge,
corner posts, dashboard and bumper. A single bevel radius on every part
makes thin folded metal and thick rubber read as the same substance.

**Avoid "a bunch of shapes put together" (structural hierarchy & joins):**
- **Primary -> Secondary -> Tertiary (70/30 rule):** Lock the contoured
  **primary** volume first (lofted/beveled chassis, roof crown, wheel arches);
  carve or seat **secondary** functional breaks (recessed window bays, door
  pockets, roof HVAC/pantograph, bogies, bumper rails); concentrate **tertiary**
  detail (gaskets, wipers, mirrors, fasteners, grab rails, brackets) into
  ~30% of the area at functional joins, leaving ~70% of major panels calm so
  PBR texture variation carries realism instead of noisy greebles.
- **Never intersect raw primitives cleanly:** Every attached sub-part needs a
  physical transition—a bolted flange or collar (stanchions, mirrors, pipes,
  pantograph), a recessed bezel/socket (lamps, vents, gauges), a rubber gasket
  (windows, hatches), or a gusset/mounting bracket (bumpers, steps, benches)
  plus a narrow seam gap or AO recess line.
- **Control smooth curves vs crisp creases in `BufferGeometry`:** Share
  indexed vertices across curved panels (roof crown, rounded nose, fenders)
  before calling `computeVertexNormals()` so specular highlights wrap cleanly;
  split/duplicate vertices (or separate sub-meshes) at sharp panel corners,
  window reveals, and bumper lips so normals do not pillow-shade across flat
  faces.

For procedural meshes, loft the shell between cross sections. For example,
use local Z along the vehicle and Y up. Sketch a closed XY outline through
the belly, shoulder, window line and roof crown. Keep matching landmarks
in the same order at every station. Narrow the front corners and move the
upper windshield edge back toward the cabin. Preserve the straight sides
along the door tracks.

```text
for each adjacent pair of rings A, B:
    for each edge i of the N-point outline:
        j = (i + 1) mod N
        if this patch is an opening: skip both triangles
        emit A[i], A[j], B[j]
        emit A[i], B[j], B[i]
```

Place section boundaries at both sides of openings and vertices at their
top and bottom. Check outward winding and cap closed ends around openings.
Split normals at creases, smooth across curved strips and bevel only edges
that catch light at the nearest view. In Three.js, an indexed body mesh
can share positions along curved panels. Keep moving leaves as separate
children. Instance identical fixed trim only after checking one bay.

## Match procedural geometry to the real part

Do not stack raw sharp-edged `BoxGeometry` primitives for hero vehicles,
machines, furniture, or focal buildings. Choose the procedural geometry
whose cross-section matches how the part is manufactured:

| Real part | Procedural primitive | Key craft rule |
| --- | --- | --- |
| Curved roof crown, tapered cab nose, sculpted hull, wheel arch | Lofted `BufferGeometry` cross-sections or `ExtrudeGeometry` (`bevelEnabled: true`) | Remember `ExtrudeGeometry` total depth is `depth + 2 * bevelThickness`; match bevel scale to material thickness. |
| Bumpers, chamfered housings, padded benches, crates, thick trim | `RoundedBoxGeometry` or beveled `ExtrudeGeometry` | Use larger radii on rubber/castings/body shells and crisp narrow radii on sheet metal and window frames. |
| Wheels, hubs, bogie rollers, headlamp reflectors, lamps, bollards, bells | `LatheGeometry` (2D `x >= 0` profile revolved around Y) | Step rim lip, sidewall, tread, and recessed hub instead of a plain cylinder. |
| Grab rails, roof pantographs, pipes, cables, handlebars, curved stanchions | `TubeGeometry` along a 3D `Curve` | Note `ExtrudeGeometry` `extrudePath` disables bevels; use `TubeGeometry` for smooth cylindrical rails and bends. |
| Window surrounds, door tracks, louvered vents, socket bezels | Recessed outer frame + inset inner opening | Leave physical depth between outer skin, gasket, pane, and interior backing. |

## Separate PBR material classes and break up flat faces

Never share one default `MeshStandardMaterial({ roughness: 0.6 })` helper
across different substances, and never leave large hero panels, walls, or
floors as solid unvaried hex fills.

| Substance class | PBR starting range | Visual check |
| --- | --- | --- |
| Painted metal / vehicle enamel | `metalness: 0.05–0.15`, `roughness: 0.25–0.42` (or `MeshPhysicalMaterial` `clearcoat: 0.5–0.8`, `clearcoatRoughness: 0.15–0.3`) | Crisp travelling highlight across curved brow and roof edge without looking like bare chrome. |
| Bare or brushed steel, brass, chrome, rails, wheel rims | `metalness: 0.85–1.0`, `roughness: 0.18–0.40` | Needs an active environment map or it renders black; highlights tint to metal albedo. |
| Matte concrete, brick, plaster, raw wood, fabric | `metalness: 0.0`, `roughness: 0.80–0.95` | Soft diffuse roll-off; never shares the vehicle enamel's sheen. |
| Rubber tires, bumpers, gaskets, worn asphalt | `metalness: 0.0`, `roughness: 0.65–0.88`, dark mid-charcoal (`#1f2228`–`#2d3138`) | Readable silhouette against shadow; avoid pure `#000000`. |
| Cab glass, gauge covers, headlamp lenses | `MeshPhysicalMaterial` (`roughness: 0.06–0.15`, `ior: 1.5`, `clearcoat: 1.0`, low opacity or transmissive over recessed interior) | Shows moving sky/lamp highlight over visible interior depth. |

For large surfaces (vehicle hull, station walls, wood planks, concrete deck,
brushed metal), **never** stop at a color-only canvas or flat hex fill. Open
[Procedural PBR textures & depth](procedural-pbr-textures.md) and generate
correlated tileable `map` (`SRGBColorSpace`), OpenGL tangent-space `normalMap`
(`NoColorSpace`), and packed ORM `aoMap`/`roughnessMap`/`metalnessMap`
(`NoColorSpace`) with `RepeatWrapping`, `anisotropy`, and vertex-color base/crevice
AO so surfaces have real tactile depth instead of looking cartoonish.

## Set up the 3D environment map, tone mapping, and shadow baseline

1. **Bind a prefiltered environment map (`scene.environment`):**
   `MeshStandardMaterial` and `MeshPhysicalMaterial` need an environment map
   for metallic and glossy surfaces to reflect light instead of turning
   black. In zero-asset browser builds, construct a tiny offscreen light-rig
   `Scene` (bright sky/ceiling panels, warm station lamp strips, darker
   ground/walls), bake `scene.environment = pmrem.fromScene(envScene, 0.04).texture`,
   and call `pmrem.dispose()` while retaining the returned render target.
2. **Enable filmic or neutral tone mapping:** `WebGLRenderer.toneMapping`
   defaults to `NoToneMapping`, which clips bright headlamps, lanterns, and
   specular edges to harsh white. Set `renderer.outputColorSpace = THREE.SRGBColorSpace`,
   `renderer.toneMapping = THREE.ACESFilmicToneMapping` (or `AgXToneMapping`
   / `NeutralToneMapping`), and tune `renderer.toneMappingExposure` (start
   near `1.0–1.15`). If using a post-processing composer, apply tone mapping
   and sRGB output once in the final output pass.
3. **Ground every resting base with real + contact shadows:** Enable
   `renderer.shadowMap.enabled = true` (`PCFSoftShadowMap` or `PCFShadowMap`),
   fit the key light's shadow frustum tightly around play, adjust `bias` and
   `normalBias` against striping vs detachment, and place darkened contact
   strips or AO planes beneath vehicle underbodies, wheels, benches, and
   columns so nothing appears to hover.

## Give an opening depth

Build the edge in section from outside inward. Turn the painted skin into
a reveal, add a narrow gasket, inset the pane, then place a dashboard,
seat backs or partition behind it. A solid wall directly behind transparent
glass defeats the opening. At a distance a recessed dark cavity with two
offset silhouettes can replace a complete interior.

Give glass a reflected bright strip and a dark interruption from the
surroundings. Walk sideways. The highlight should travel relative to the
frame and the interior should shift behind the near pillar. Test whether
a wiper rests on the pane and pivots from a mount. Fit lamps into sockets
with a lip, reflector and lens. Switch off glow to inspect the housing.

## Make the construction survive interaction

Test closed, half open and fully open. Check that the leaf clears the
body, the handle travels with it, the moving seam uncovers the actual
interior and the threshold meets the floor. Keep a grab rail clear of the
opening. Let interior light reach the step as the gap opens. Match access
to the game's intended trigger and clearance rules.

For a smaller object, use the same cutaway reasoning. A wall switch needs
a backplate seated on the wall, a recessed slot, a lever rotating about a
pin and a stop. Make the active position readable with the lamp off.

## Spend the remaining budget where it shows

Compare the approach, side pass and nearest interaction at gameplay size.
If the profile still reads as a crate, revise the major sections. If
the shape works but looks printed, deepen one opening or separate the
material responses. If movement exposes a floating part, fix its support
or pivot. Then repeat that same view. Drop hidden fasteners and distant
relief before sacrificing the profile, contact gap or visible interior.

## Mandatory pre-handoff disqualifier gate

Do not move to polish or sign off if **any** of these checks fail in code or
in a near oblique gameplay capture:
1. Hero body/roof/bumpers rely on raw sharp `BoxGeometry` stacks or blindly
   clipping primitives with no flanges, bezels, gaskets, or recessed frames.
2. Distinct substances share one flat `MeshStandardMaterial` or use
   cartoonish oversaturated / `#000000` / `#ffffff` dielectric albedos.
3. Large hero faces lack correlated procedural `normalMap` + `roughnessMap` +
   `aoMap` relief (or `DataTexture` still uses default `NearestFilter` /
   `generateMipmaps = false` / `anisotropy = 1`).
4. Metallic or glass materials run without a prefiltered `PMREM`
   `scene.environment` map, or `WebGLRenderer` stays on `NoToneMapping`.
5. Resting wheels, legs, benches, or bases float or lack cast + contact
   shadows and base darkening.
6. Openings are flat painted quads instead of recessed reveals over an
   interior cavity.
