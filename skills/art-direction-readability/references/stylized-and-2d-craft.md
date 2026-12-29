# Build stylized/cartoon 3D meshes, painted 2D sprites, and pixel art

Use this guide whenever building stylized/cartoon/cel-shaded 3D assets,
hand-painted/illustrated 2D sprites & tiles, or crisp pixel art. Never treat
"stylized" or "2D" as an excuse for bare untextured boxes, flat solid fills,
or noisy amateur pixels.

## 1. Stylized, cartoon, and hand-painted 3D meshes & textures

Intentional stylization reads clearly from afar because it simplifies noisy
micro-detail while **strengthening silhouette, bevel catchlights, color
temperature, and painterly surface gradients**.

### Mesh craft for stylized 3D
- **Exaggerate primary taper and structural bevels:** flare roofs, shoulders,
  handles, and boots; give edges readable stylized chamfers (`2–6 cm` scale)
  rather than razor-sharp raw cubes.
- **Echo the silhouette internally:** shape major folds, armor plates, wood
  planks, and stone courses to reinforce the outer silhouette while omitting
  high-frequency clutter that turns to mud at play distance.
- **Keep structural joins intentional:** seat belts, collars, roof eaves,
  trim bands, and weapon guards with real overlap thickness instead of letting
  bare cylinders poke into boxes.

### Four-layer stylized albedo texture recipe (Canvas / procedural)
Do **not** leave stylized 3D models as solid flat hex colors. Generate a
256–512 px painterly albedo canvas (plus optional subtle normal/roughness
map) in four ordered passes:
1. **Muted base hue:** start slightly quieter than full saturation so rim
   lights, focal accents, and VFX pop cleanly.
2. **Top-to-bottom vertical gradient:** shift the top ~15–25% brighter and
   warmer and the base deeper and cooler/richer to anchor weight to the floor.
3. **Cool cavity shadows + warm bevel highlights:** darken panel grooves,
   plank seams, and stone cracks with a **saturated cool shadow tint** (never
   pure black/muddy gray) and paint subtle warm highlight strokes along upper
   chamfers and convex edges.
4. **Broad directional brushwork:** stamp large tapered elliptical brush
   strokes aligned to the object's flow (grain, masonry, fabric) so textures
   hold up cleanly even up close without photo artifacts.

### Copy-adaptable stylized 3D shaders (Cel/Toon, Rim, and Inverted Hull)
Choose **one** coherent lighting treatment:

- **Illustrative warped diffuse + upward Fresnel rim (Valve/TF2 style, no
  outlines required):** compute Half-Lambert `h = dot(N, L) * 0.5 + 0.5`,
  remap through a 1D ramp (cool shadow left -> slightly reddened/saturated
  terminator center -> warm lit right), and add an upward-biased rim term
  `pow(1.0 - max(0.0, dot(N, V)), 4.0) * max(0.0, dot(N, vec3(0.0, 1.0, 0.0)))`
  so silhouettes pop cleanly even inside deep shadows.
- **Stepped Cel / Anime Toon (`MeshToonMaterial` + inverted hull):**
  ```js
  // 1. 3-band toon gradientMap (MUST use NearestFilter + NoColorSpace!)
  const tones = new Uint8Array([75,75,75,255, 165,165,165,255, 255,255,255,255]);
  const gradMap = new THREE.DataTexture(tones, 3, 1, THREE.RGBAFormat);
  gradMap.colorSpace = THREE.NoColorSpace;
  gradMap.minFilter = gradMap.magFilter = THREE.NearestFilter;
  gradMap.generateMipmaps = false;
  gradMap.needsUpdate = true;
  const mat = new THREE.MeshToonMaterial({ map: stylizedAlbedo, gradientMap: gradMap });

  // 2. Inverted-hull outline (BackSide extruded along AVERAGED/SMOOTH normals!)
  // NOTE: Averaging normals across shared positions prevents hard box corners
  // from tearing open. Tint outline to a deep dark hue (e.g. #1e1828), not #000.
  const outlineMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    uniforms: { uWidth: { value: 0.025 }, uColor: { value: new THREE.Color(0x1f1929) } },
    vertexShader: `attribute vec3 aSmoothNormal; uniform float uWidth;
      void main() {
        vec4 mv = modelViewMatrix * vec4(position + aSmoothNormal * uWidth, 1.0);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `uniform vec3 uColor; void main(){ gl_FragColor = vec4(uColor, 1.0); }`
  });
  ```

## 2. Painted and illustrated 2D sprites & tiles (Canvas 2D / SVG)

Never draw finished 2D actors or props as flat `fillRect`/`arc` stickers or
default black-stroked circles. Build each complex sprite on a **dedicated
offscreen canvas** (so compositing stays isolated to its silhouette) in five
ordered passes:

```js
// 5-pass alpha-locked Canvas 2D sprite construction (isolated offscreen canvas)
function drawLayeredSprite(ctx, drawSilhouettePath, baseColor, shadowColor, rimColor, strokeColor) {
  // Pass 1: Clean tapered silhouette (transparent background)
  ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = baseColor;
  drawSilhouettePath(ctx);
  ctx.fill();

  // Pass 2: Directional cool shadow mass clipped strictly inside silhouette
  ctx.globalCompositeOperation = 'source-atop';
  ctx.fillStyle = shadowColor; // Cool/saturated darker hue, never translucent #000
  // Paint shadow volume on away-from-light side (35-50% of form) + base AO
  drawShadowForm(ctx);

  // Pass 3: Material surface texture (brush dabs, grain, seams, cloth folds)
  drawSurfaceTexture(ctx); // Still clipped via 'source-atop'!

  // Pass 4: Warm light-facing rim highlight & crisp specular accent
  ctx.strokeStyle = rimColor;
  ctx.lineWidth = 2;
  drawLitRimArc(ctx);

  // Pass 5: Colored weighted contour (thicker on underside, thinner/broken on lit top)
  ctx.globalCompositeOperation = 'source-over';
  ctx.strokeStyle = strokeColor; // Deep saturated local hue, not pure #000 wire
  ctx.lineWidth = 2;
  drawSilhouettePath(ctx);
  ctx.stroke();
}
```

**Seamless 2D terrain & platforms:** Split terrain into (a) a quiet low-contrast
repeating fill tile, (b) dedicated overhanging edge/corner caps (e.g., grass
tuft lip casting a crisp shadow onto cliff masonry below), and (c) sparse
asymmetric detail decals (cracks, stones, moss tufts) placed off the grid so
tiles never expose a checkerboard seam.

## 3. Pixel art sprites, palettes, and animations (native-grid craft)

Pixel art lives or dies on **every single pixel carrying structural weight**:

1. **Hue-shifted tight palettes (16–32 colors total; 3–5 shades per ramp):**
   Never shade by dragging straight down toward black or up toward white.
   Shift **shadows cooler and richer** (yellow -> warm orange -> brick red;
   green -> emerald -> deep blue-teal; brown -> cool umber -> slate purple)
   and shift **highlights warmer** (toward cream/pale yellow). Share shadow
   and highlight anchors across materials so the sprite harmonizes.
2. **Eliminate jaggies and pillow shading:**
   - Keep curve run lengths **monotonic** (e.g., `4-2-1-1-2-4` pixels, never
     broken `3-1-2-1` bumps) except at intentional sharp corners.
   - Sculpt 3D volume with cohesive **clusters** of light and shadow driven by
     one consistent light source—never trace concentric shading rings around
     the outline ("pillow shading") and purge stray 1-pixel confetti noise.
3. **Selective outlining (`selout`) and small-sprite economy:**
   - Replace uniform pure-black borders with dark local shadow hues on shaded
     sides, lighter or broken pixels on top lit sides, and softer internal
     separation lines.
   - At tiny sizes (`16×16`–`32×32`), block clear contrasting color shapes
     first instead of losing 2 px of anatomy to heavy outlines.
4. **Anti-aliasing and dithering rules:**
   - Place manual 1–2 px transitional anti-aliasing **strictly on interior
     edges**—**NEVER** anti-alias the exterior silhouette against transparency
     (creates jagged bright/dark halos over changing backgrounds!).
   - Reserve ordered dithering sparingly for wide skies or rough dirt/stone;
     avoid heavy dithering on small moving characters (causes noisy crawl).
5. **Crisp rendering & expressive pixel animation:**
   - Enforce nearest-neighbor filtering (`imageSmoothingEnabled = false` /
     `NearestFilter`) and clean integer upscaling.
   - For fast swings/dashes, pair 1–2 anticipation frames with a **1–2 frame
     curved smear frame** sweeping the weapon/limb path, a 1-frame bright hit
     flash, and follow-through; use **sub-pixel cluster shifts** (shifting edge
     brightness one ramp step) for breathing idles without breaking the grid.

## Mandatory stylized / 2D / pixel disqualifier gate

Reject and fix before sign-off if **any** check fails in gameplay captures:
1. **Stylized 3D:** solid flat hex colors with zero gradient/brushwork/cavity
   texture, raw sharp cubes with no taper/bevel, `MeshToonMaterial` missing
   `NearestFilter` on `gradientMap`, or split inverted-hull corners from
   unsmoothed normals.
2. **Painted 2D:** bare unshaded geometric shapes (`fillRect`/`arc` stickers),
   muddy black-opacity shadows instead of hue-shifted shading, uniform `#000`
   wire outlines, or visible repeating square tile seams.
3. **Pixel art:** blurry bilinear scaling (`imageSmoothingEnabled = true`),
   broken jaggies or pillow shading, exterior anti-aliasing halos against
   backgrounds, or monochrome non-hue-shifted shadow ramps.
