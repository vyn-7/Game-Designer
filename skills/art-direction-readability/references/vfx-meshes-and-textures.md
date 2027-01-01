# Build game VFX meshes, fire/energy textures, flipbooks, and shaders

Use this guide whenever building fire, slashes, magic bursts, shockwaves,
lightning, energy beams, smoke, portals, or stylized combat VFX across
Three.js/WebGL, Roblox, Unity, Godot, Unreal, or Canvas 2D. Never ship
plain white circles or uniform linear-fading quads as finished VFX.

## The four-layer anatomy of catchy real-time VFX

High-impact effects (action RPGs, anime/Roblox combat VFX, stylized shooters)
combine four distinct ingredients:

1. **Custom volumetric mesh or curved ribbon** (not a flat square billboard)
   whose UVs align cleanly to the sweep or rise direction.
2. **Seamless procedural noise / cellular texture** (fBm turbulence, Worley/Voronoi
   cells, domain-warped wisps, or anisotropic streaks) with zero hard box borders.
3. **Motion + erosion + temperature ramp:** scroll UVs with noise distortion,
   dissolve silhouettes via **alpha erosion** (`smoothstep` cutoff) instead of
   ghostly linear opacity fade, and remap scalar density through a **hot-to-cool
   color ramp** (white-hot core -> bright yellow -> saturated orange -> crimson
   -> dark charcoal smoke).
4. **Four-phase timing:** brief **anticipation** wind-up (0.06–0.18 s) ->
   snappy **impact flash** (1–3 frames, high value contrast) -> **active
   eroding sweep/burst** (matching exact hit/damage timing) -> **crisp
   dissipation** with a few fast sparks and slower lit/dark smoke.

## Five custom VFX mesh blueprints (with exact UV layouts)

Build tailored procedural geometry instead of spawning dozens of overlapping
flat quads:

| Effect | Geometry to build | UV layout & shader motion |
| --- | --- | --- |
| **Sword / melee slash arc** | Tapered polar annulus ribbon (`130°–210°` sweep, inner radius `r0` to outer `r1`, tapered tips, optional slight cup) | `U = 0..1` along sweep arc, `V = 0..1` inner-to-outer. Scroll streak noise along `U`, keep sharp bright crescent edge near `V = 0.85`, erode tail across lifetime. |
| **Volumetric fire / tornado / energy cone** | Open tapered cylinder/cone (`rBase` -> `rTip`, optional spiral twist, `DoubleSide`, `depthWrite: false`) | `U = angle / 2π` wrapping seamlessly around circumference; `V = 0..1` base-to-tip. Subtract `uTime * speed` from `V` so flames lick upward; fade `V` smoothly at base and tip. |
| **Fresnel energy dome / shield / nova** | Smooth sphere or hemisphere (`24×16` segs) | Edge intensity `pow(1.0 - abs(dot(N, V)), 3.0)` keeps the center clear while edges blaze; layer scrolling Voronoi/hex cracks on top. |
| **Ground shockwave / impact ring** | Flat or lightly cupped annular ring raised `0.02–0.05` above ground (`polygonOffset` enabled) | `U = angle / 2π`, `V = inner..outer`. Expand radius with ease-out `1 - pow(1 - t, 3)` while eroding jagged radial noise inward-to-outward. |
| **Hit flash starburst & weapon trail** | 2–3 crossed stretched-diamond spikes (2–4 frames) + dynamic ribbon swept between blade root & tip | Pure white/warm core over saturated rim; weapon trail fades transparency and narrows width smoothly across lifetime (`0.12–0.28 s`). |

## Procedural VFX texture recipes (zero external PNGs)

Pre-bake 256×256 or 512×512 **tileable** grayscale/mask canvases once at
startup (using periodic `mod` coordinates so seams never show):

- **Stylized fire & plasma tongues:** Combine **recursive domain-warped fBm**
  (`q = vec2(fbm(p), fbm(p + vec2(5.2, 1.3)))`, `f = fbm(p + 2.5 * q)`) with
  vertically stretched **inverted Worley/Voronoi cells** (`1.0 - minCellDist`,
  3×3 cell-space search) to create sharp, organic upward flame licks instead
  of cloudy blobs.
- **Lightning & arcane crack webs:** Use **ridged fBm**
  (`pow(1.0 - abs(snoise), 3.0)`) or sharp Voronoi cell borders (`d2 - d1`)
  so veins read razor-crisp with glowing falloff.
- **Slash & speed-line streaks:** Stretch noise strongly along the sweep axis
  (`freqU = 2`, `freqV = 12`) and multiply by a crescent mask (sharp outer lip
  near `V = 0.85`, jagged trailing teeth toward `V = 0.0`, tapered smoothly
  to `0` at `U = 0` and `U = 1`).
- **Smoke & dust puffs:** Multiply 3–4 octave fBm by a centered soft radial
  mask (`smoothstep(0.48, 0.14, length(uv - 0.5))`) so alpha reaches **0**
  well inside the square border—eliminating visible card edges.

## Copy-adaptable fire / slash erosion shader (Three.js `ShaderMaterial` / GLSL)

Port the same math directly to Unity Shader Graph or Godot `.gdshader`:

```glsl
// Fragment shader for volumetric fire cone or curved slash ribbon
uniform sampler2D uNoiseTex; // Tileable RepeatWrapping noise/Voronoi texture
uniform float uTime;
uniform float uProgress;     // 0.0 (ignite) -> 1.0 (burned out)
uniform float uDistort;      // e.g. 0.14 for turbulent licks
uniform vec3  uColCore;      // e.g. vec3(1.0, 0.96, 0.78) white-hot
uniform vec3  uColMid;       // e.g. vec3(1.0, 0.42, 0.06) vivid orange
uniform vec3  uColEdge;      // e.g. vec3(0.55, 0.06, 0.02) deep crimson
varying vec2  vUv;

void main() {
  // 1. Scroll & distort UVs (swap axis for horizontal slash vs upward fire)
  vec2 nUv = vec2(vUv.x * 2.0, vUv.y * 1.5 - uTime * 1.4);
  vec2 warp = (texture2D(uNoiseTex, nUv).rg - 0.5) * uDistort;
  float n1 = texture2D(uNoiseTex, vec2(vUv.x * 2.0, vUv.y - uTime * 1.8) + warp).r;
  float n2 = texture2D(uNoiseTex, vec2(vUv.x * 3.5, vUv.y * 2.0 - uTime * 2.7)).g;
  float field = mix(n1, n2, 0.45);

  // 2. Shape envelope (pinch smoothly at top/bottom or arc ends)
  float env = smoothstep(0.0, 0.18, vUv.y) * smoothstep(1.0, 0.25, vUv.y);
  float density = field * env;

  // 3. Alpha erosion (crisp burning cutoff instead of muddy linear fade)
  float cutoff = mix(0.18, 0.92, uProgress);
  float alpha = smoothstep(cutoff, cutoff + 0.12, density);
  if (alpha < 0.01) discard;

  // 4. Temperature color ramp (or cosine palette a + b * cos(6.283185*(c*t+d)))
  float heat = clamp((density - cutoff) / max(0.001, 1.0 - cutoff), 0.0, 1.0);
  vec3 col = mix(uColEdge, uColMid, smoothstep(0.0, 0.45, heat));
  col = mix(col, uColCore, smoothstep(0.45, 0.9, heat));

  gl_FragColor = vec4(col * (1.0 + heat * 0.8), alpha);
}
```

**Critical render-state layering (prevents blown-out white mud):**
- Render **dark, lit or alpha-blended backing smoke/ash first**
  (`NormalBlending`, lower render order / negative `ZOffset`, muted dark
  palette receiving scene light so it grounds the effect in daylight and dark
  rooms alike).
- Render **bright emissive flame/slash cores on top** (`AdditiveBlending`,
  `depthWrite: false`, higher render order / positive `ZOffset`). Too many
  stacked additive layers clip straight to flat white—keep additive overdraw
  tight (`2–4` layers max) and contrast bright cores against darker smoke rims.

## Flipbooks and cross-engine implementation map

| Engine / target | Meshes & ribbons | Animated textures & flipbooks | Blend & layering controls |
| --- | --- | --- | --- |
| **Three.js / WebGL** | Procedural `BufferGeometry` slash arc / cone / dome + `ShaderMaterial` | Tileable `DataTexture`/`CanvasTexture` (`RepeatWrapping`) or atlas UV offset per frame | `NormalBlending` dark smoke (`renderOrder = 1`) behind `AdditiveBlending` core (`renderOrder = 2`, `depthWrite: false`) |
| **Roblox** | Custom curved `MeshPart` + cubic Bézier `Beam` (`Width0/1`, `CurveSize0/1`, `TextureSpeed`) + weapon `Trail` | `ParticleEmitter` `FlipbookLayout` (`Grid2x2`/`4x4`/`8x8`) with **transparent inter-frame padding** against mip bleed; `OneShot` for bursts, `FlipbookStartRandom` for fire/smoke | `LightEmission = 1` + positive `ZOffset` for glowing cores; `LightEmission = 0` + negative `ZOffset` + `LightInfluence > 0` for smoke; `VelocityParallel` + `Squash` for stretched sparks |
| **Unity / Godot** | Custom VFX mesh / TrailRenderer / RibbonTrailMesh | `Texture Sheet Animation` (`Whole Sheet` or `Single Row`, randomized `Start Frame`, `Lifetime` curve) + Shader Graph / `.gdshader` UV scroll & erosion | Separate opaque-core/alpha-smoke sub-emitter from additive spark/glow sub-emitter; cap mobile particle rate & overdraw |
| **Canvas 2D** | Tapered quadratic/cubic Bézier crescent polygons + radial starburst polygons | Pre-rendered offscreen procedural noise/erosion frame strips (8–16 frames) | Draw dark smoke (`source-over`) first, then fire core / slash glow (`globalCompositeOperation = 'lighter'`), then crisp embers on top |

**Flipbook safety rules:** Always leave `2–4 px` transparent gutter padding
between grid cells so mipmaps never bleed neighbor frames onto edges, randomize
start frames on looping fire/smoke emitters so sibling particles never pulse in
lockstep, and reuse shared grayscale flipbooks tinted via color curves rather
than allocating huge unique sheets per color.

## Stylized Anime-Style Smoke, Crater Grounding & High-Impact Combat VFX

Never use blurry default engine fog clouds (such as Roblox's stock `smoke_main.dds` blown up to huge sizes) as the main smoke in stylized/anime combat VFX — soft gray airbrush blobs wash out lighting and bury crisp silhouettes. High-end anime/Roblox combat VFX (e.g. *JJK / Battlegrounds / Ufotable / Chromatic Opus*) builds smoke and impact weight from four graphic layers:

1. **Hard-edged scalloped cel-shaded smoke (2D flipbooks & 3D puff clusters):**
   - Author clustered overlapping cauliflower lobes with a **hard alpha edge cutoff** (`smoothstep(0.18, 0.25, sdf)`), **2px dark-ink contour rim**, and **3 quantized tonal steps** (bright lit crest -> mid slate/accent -> deep dark shadow underbelly).
   - **Dissipate via erosion or shrink-pop, never linear ghost fade:** On 2D flipbooks (`build_anime_smoke_flipbook`, `4x4` grid), punch expanding circular cartoon cutout holes through the cloud over frames `6..15`. On 3D sculpted smoke meshes (`vfx_anime_smoke_ring` + `vfx_anime_smoke_puff` via `ForgeVfxSequencer`'s `animeSmoke` track), pop scale in fast (`OutBack` / `OutExpo`), hold crisp silhouette, then **curl and shrink sharply down to `0.04` scale**!
2. **Dark-ink ground crater fracture + swirling wind-slash shockwave:**
   - Ground heavy slams with an immediate fractured dark crater ring (`crater_ring`) and upturned rock chunks (`vfx_crater_rubble`) beneath spinning tapered wind-slash arcs (`shockwave_ring` + `vfx_slash_crescent`).
3. **4-point dark-outlined anime star glints & angled shatter spears:**
   - Frame anticipation peaks and impact frames with hyperbola 4-point dark-rimmed star diamonds (`impact_flare`) and slanted asymmetrical energy spears (`vfx_anime_spike_claw`) rather than symmetrical glowing balls.
4. **Living combat choreography (never orphan empty-space VFX):**
   - Pair every combat ability with real caster casting poses (supporting both modern Roblox `AnimationConstraint` and `Motor6D` via `ForgeCombatAnimator`), curved cubic-Bézier / loop-the-loop target-tracking `homingBlasts`, and synced target stagger / hit-flash / knockback reactions.

## Mandatory VFX disqualifier gate

Reject and revise before sign-off if **any** check fails in live motion captures:
1. Fire, slashes, or energy attacks consist solely of untextured spheres/boxes
   or plain fading white circle sprites.
2. Transparent effects fade uniformly like flat ghosts instead of eroding
   cleanly with hot-to-cool value/color contrast.
3. Square card borders, mip-bleed lines on flipbooks, or z-fighting on ground
   rings appear in motion.
4. Additive stacking blows the entire combat silhouette into flat white or
   hides the active damage boundary / player reticle.
5. An attack sweep's bright leading front disagrees with the actual active
   hitbox timing or lingers brightly after damage ends.
