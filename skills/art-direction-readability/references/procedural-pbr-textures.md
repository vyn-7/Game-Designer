# Procedural PBR textures and surface depth

Use this guide whenever building realistic or grounded 3D surfaces in code
(Three.js, WebGL, Babylon, Godot, Unity) with no external texture files.
Respect explicit stylized or flat-shaded project briefs; otherwise never
leave large 3D faces as solid hex fills or uniform plastic.

## Calibrate PBR values so models do not look cartoonish

Cartoonish 3D usually comes from physically impossible albedos, flat scalar
roughness, and zero normal/crevice depth. Keep base colors clean (no baked
directional highlights or harsh shadows) and inside real physical ranges:

| Surface type | Metalness | Calibrated sRGB base range (examples) | Roughness range | Key realism rule |
| --- | --- | --- | --- | --- |
| Dark rubber, tires, gaskets, asphalt | `0.0` | `#2b2e35`–`#3d414a` (~45–65 sRGB; never `#000000`) | `0.62–0.90` | Worn tread/ridges smoother (`0.62`), dusty grooves rougher (`0.90`). |
| Weathered painted metal / transit enamel | `0.0` (paint is dielectric!) | Muted tones, e.g. transit red `#8c2d26`, slate `#4f5d6b`, cream `#d6cdb8` (keep luminance ~50–235 sRGB; temper chroma) | `0.28–0.46` clean; `0.65–0.88` grime/chalk | Paint is **not** metal (`metalness: 0.0`); expose `1.0` only in tiny bare-metal edge chips. Optional `MeshPhysicalMaterial` `clearcoat: 0.5–0.75`. |
| Concrete, brick, plaster, raw stone | `0.0` | Concrete `#b5b3ad`, brick `#8e6e63`, warm sand `#a89d7c` | `0.80–0.96` | Broad soft scatter; depth comes from pores, formwork/mortar normals, and damp runoff streaks. |
| Aged wood, bench slats, timber | `0.0` | `#7d5639`–`#966b47` (vary slightly per plank) | `0.55–0.88` | Rubbed seats/handles drop toward `0.52`; recessed grain and splits stay near `0.88`. |
| Bare/brushed steel, iron, brass, chrome | `1.0` | Bright 170–255 sRGB tint: iron `#bdbab6`, aluminum `#e8eaec`, brass `#dec98b`, copper `#e6b998` | `0.18–0.42` | Requires an active PMREM `scene.environment` IBL; rust/oxide patches flip back to `metalness: 0.0`, `roughness: 0.85+`. |
| Cab glass, lenses, gauge covers | `0.0` | Neutral or pale green/blue tint over a **recessed dark interior** | `0.06–0.14` | Use `MeshPhysicalMaterial` (`ior: 1.5`, `clearcoat: 1.0`) with subtle perimeter grime. |

**Three non-negotiable calibration rules:**
1. **No pure black or pure white dielectrics:** keep dark non-metals at or
   above ~45 sRGB and bright paints below ~235 sRGB so shadows and highlights
   do not clip or flatten.
2. **Binary top-layer metalness:** paint, rust, dust, and clearcoat are
   insulators (`0.0`); only bare exposed metal is `1.0`. Use fractional
   values solely along narrow wear/oxidation transitions.
3. **Microsurface roughness carries realism:** dielectric base reflectivity
   barely changes (~4%); believable age, smudges, dampness, and wear read
   through **roughness variation** paired with **normal relief** and **AO**.

## Author textures in physical layers from one shared relief stack

Build every hero surface bottom-up in the order it was manufactured and worn:
1. **Substrate:** bare steel, cast iron, raw wood, or poured concrete.
2. **Structural relief (shared height field `H` in `[0, 1]`):** panel seams,
   bevel lips, recessed rivets/bolts, plank gaps, mortar joints, louver slats,
   corrugated ribs, plus multi-octave fBm / brushed micro-grain.
3. **Coating & graphics:** primer + muted enamel + crisp markings/trim bands
   applied over the substrate without painting fake directional highlights.
4. **Weathering masks driven by structure:**
   - **Crevice AO & grime:** darken and roughen inside seams, bolt sockets,
     under ledges, and along lower splash zones (`y` near ground).
   - **Edge wear & polish:** slightly smooth roughness (`-0.12` to `-0.22`)
     and optionally reveal bright bare metal (`metalness: 1.0`) along rubbed
     grab areas, step nosings, and convex panel lips.

## Copy-adaptable multi-channel PBR generator (Three.js / Canvas)

Generate correlated **`map` (sRGB)**, **OpenGL tangent-space `normalMap`
(`NoColorSpace`)**, and **packed ORM `aoMap` (R) / `roughnessMap` (G) /
`metalnessMap` (B) (`NoColorSpace`)** from the same tileable `N × N` height
and mask buffers (256–512 px):

```js
// Build correlated PBR textures from shared N×N arrays:
// height[i] (0..1), albedoRGB (Uint8ClampedArray), ao[i], rough[i], metal[i] (0..1)
function buildPbrMaps(N, height, albedoRGBA, ao, rough, metal, normalStrength, maxAniso) {
  const norm = new Uint8Array(N * N * 4);
  const orm  = new Uint8Array(N * N * 4);
  const hAt = (x, y) => height[((y + N) % N) * N + ((x + N) % N)];

  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      // Wrapping 3x3 Sobel gradient
      const tl = hAt(x-1,y-1), t = hAt(x,y-1), tr = hAt(x+1,y-1);
      const l  = hAt(x-1,y),                   r  = hAt(x+1,y);
      const bl = hAt(x-1,y+1), b = hAt(x,y+1), br = hAt(x+1,y+1);
      const dX = (tr + 2*r + br) - (tl + 2*l + bl);
      const dY = (bl + 2*b + br) - (tl + 2*t + tr);

      // IMPORTANT vertical sign for OpenGL (+X right, +Y up, +Z out):
      // - DataTexture (flipY=false, row 0 = bottom v=0): ny = -dY * strength
      // - CanvasTexture (flipY=true, row 0 = top v=1):   ny = +dY * strength
      let nx = -dX * normalStrength, ny = -dY * normalStrength, nz = 1.0;
      const inv = 1 / Math.hypot(nx, ny, nz);
      const p = (y * N + x) * 4, i = y * N + x;
      norm[p]   = Math.round((nx * inv * 0.5 + 0.5) * 255);
      norm[p+1] = Math.round((ny * inv * 0.5 + 0.5) * 255);
      norm[p+2] = Math.round((nz * inv * 0.5 + 0.5) * 255);
      norm[p+3] = 255;

      // glTF / Three.js standard ORM channels: R=AO, G=Roughness, B=Metalness
      orm[p]   = Math.round(ao[i] * 255);
      orm[p+1] = Math.round(rough[i] * 255);
      orm[p+2] = Math.round(metal[i] * 255);
      orm[p+3] = 255;
    }
  }

  const mkData = (buf, srgb) => {
    const tex = new THREE.DataTexture(buf, N, N, THREE.RGBAFormat);
    tex.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    // DataTexture defaults to NearestFilter + generateMipmaps=false: override both!
    tex.magFilter = THREE.LinearFilter;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    tex.generateMipmaps = true;
    tex.anisotropy = Math.min(8, maxAniso);
    tex.needsUpdate = true;
    return tex;
  };

  const map = mkData(new Uint8Array(albedoRGBA), true);
  const normalMap = mkData(norm, false);
  const ormMap = mkData(orm, false);
  // Note: scalar roughness=1 and metalness=1 let ormMap drive exact per-texel values.
  return { map, normalMap, aoMap: ormMap, roughnessMap: ormMap, metalnessMap: ormMap };
}
```

**Avoid three silent Three.js texture traps:**
1. **`DataTexture` defaults break realism:** `DataTexture` defaults to
   `NearestFilter`, `generateMipmaps = false`, and `flipY = false`. Always
   switch to linear mipmapping, enable mipmaps, and match the `dY` sign to
   `flipY` so raised rivets do not shade like dimples.
2. **Low `anisotropy` turns floors and side walls into soup:** set
   `texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy())`
   and `RepeatWrapping` on every tiled map, then set `needsUpdate = true` if
   altered after first use.
3. **Scalar multipliers compound maps:** Three.js multiplies
   `roughness * roughnessMap.g` and `metalness * metalnessMap.b`. Keep both
   scalars at `1.0` whenever the packed ORM texture encodes final values.

## Add vertex-color grounding and crevice darkening (zero UV authoring)

Procedural geometry (lofted shells, extruded trim, benches, walls) often
shares tiled UVs that cannot carry whole-object AO. Add a subtle `color`
vertex attribute (`material.vertexColors = true`) scaled by local height
and recess depth:

- Darken undersides, wheel-arch interiors, under-sill shadows, and base
  ground contact gently (`0.58–0.75` factor) fading smoothly to `1.0` over
  the lower `0.25–0.45 m` of the hull or wall.
- Keep the tint slightly cooler or earth-toned rather than muddy grey, and
  pair it with real cast shadows so resting geometry feels seated into the
  environment instead of hovering.

## Five high-craft surface recipes to adapt

| Material | Height field (`H`) | Correlated roughness & metalness | Albedo & AO cues |
| --- | --- | --- | --- |
| **Painted vehicle body** | Recessed panel seams, drip rail, rivet dots, subtle rolled-sheet waviness | Clean enamel `0.32–0.40` (`metal 0`); seams/lower grime `0.72–0.88`; chipped edges `0.24` (`metal 1`) | Muted enamel + faint lower-skirt road splash; AO darkened `0.55` inside seams |
| **Brushed steel / brass** | Directional fine linear streaks + recessed fastener heads | Brushed bands `0.22–0.38` (`metal 1`); recessed oil/oxide `0.75` (`metal 0`) | Bright metallic tint (`#c0bdba` / `#dec98b`); subtle AO rings around bolts |
| **Poured concrete / masonry** | Multi-octave fBm pores + tie-rod holes + horizontal lift/mortar seams | Dry face `0.86–0.95`; damp streaks under ledges `0.35–0.55` (`metal 0`) | Warm/cool mineral mottling `#adaaa2`–`#bebbb3`; darker damp base and joint AO |
| **Aged timber planks** | Domain-warped wood fibers + deep plank grooves + nail dimples | Rough grain `0.80–0.88`; rubbed seat/rail crown `0.52` (`metal 0`) | Slight per-plank value/hue shift; darkened grooves and end-grain moisture |
| **Rubber / worn asphalt** | Fine aggregate or tread blocks + side ribs | Tread peaks `0.62`; recessed grooves/dust `0.88` (`metal 0`) | Mid-charcoal `#30343c` (never `#000000`); dusty lighter crevices on dry road |

## Verify before moving on

Test each hero material under a moving or oblique key light at gameplay
distance:
- **Relief check:** do rivets, seams, mortar, or wood planks catch directional
  highlights on the lit side and darken on the opposite side (confirming
  normal Y-sign is right-side-up)?
- **Microsurface check:** do adjacent painted, bare-metal, matte, rubber, and
  glass parts show clearly different specular highlight widths?
- **Distance check:** pan along the side of a wall or vehicle—do tiled maps
  stay sharp without grazing blur (`anisotropy`) or harsh visible grid repeats?
