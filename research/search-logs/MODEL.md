# MODEL search log

How do artists take a rigid prop beyond blockout? Where can a bevel, bake
or import damage an otherwise strong model? Counts cover inspected titles,
including duplicates. Canonical direct reads from the same search are counted
once unless listed separately.

| Date | Engine | Exact query or URL | Screened | Included | Decision |
|---|---|---|---:|---:|---|
| 2026-12-28 | Web | `site:playvalorant.com weapons arsenal shape silhouette weapons model first person art design blockout` | 5 | 1 | Reused S-FXART-003. Excluded skins and wiki. |
| 2026-12-28 | Web | `site:developer.android.com games optimize geometry silhouette model normal map` | 5 | 2 | 004 and 007, canonical Android pages. Excluded repeated results and general optimization. |
| 2026-12-28 | Web | `site:docs.blender.org bevel modifier harden normals width clamp overlap` | 5 | 0 | Excluded localizations and unavailable English manual. |
| 2026-12-28 | Web | `site:helpx.adobe.com substance painter bake cage skew matching by name` | 5 | 0 | Modeler and asset panel results did not cover Painter projection. |
| 2026-12-28 | Web | `site:dev.epicgames.com unreal static mesh pivot triangulation LOD UV collision sockets` | 5 | 1 | 006. Other versions, duplicate locale and UI overview excluded. |
| 2026-12-28 | Web | `site:help.autodesk.com Maya bevel hard edges highlights width segments normals face weighted bevel` | 5 | 1 | 003. Command references and duplicate pages excluded. |
| 2026-12-28 | Web | `site:80.lv hard surface prop modeling main shapes silhouette blockout high poly bevel game prop reference` | 5 | 2 | 001 and 002 cover scale and profile. Excluded overview and redundant examples. |
| 2026-12-28 | Marmoset | https://marmoset.co/posts/toolbag-baking-tutorial/ | 1 | 1 | 005. Direct projection diagnostics. |
| 2026-12-28 | Blender | https://docs.blender.org/manual/en/4.5/modeling/modifiers/generate/bevel.html and https://docs.blender.org/manual/en/latest/modeling/modifiers/modify/weighted_normal.html | 2 | 0 | Fetch failed. |
| 2026-12-28 | Blender | https://docs.blender.org/manual/en/4.5/render/cycles/baking.html and https://docs.blender.org/manual/en/latest/render/cycles/baking.html | 2 | 0 | Fetch failed. |
| 2026-12-29 | Three.js | https://threejs.org/docs/pages/ExtrudeGeometry.html, LatheGeometry.html, TubeGeometry.html, PMREMGenerator.html, WebGLRenderer.html, MeshStandardMaterial.html | 6 | 5 | Added 008–012 (full read for 008–011; partial read of renderer properties for 012). Reused existing S-REAL-005 for MeshStandardMaterial. |
| 2026-12-29 | Web / Direct | Marmoset PBR theory & art tutorials, Khronos glTF 2.0 spec, Three.js Texture/CanvasTexture/DataTexture/BufferGeometry, Unity PBR charts, Filament material_properties, LearnOpenGL (406), Adobe PBR Guide (403), Neil Blevins (TLS/403) | 12 | 7 | Added 013–019 (full read for Marmoset theory/art, CanvasTexture, DataTexture; partial for glTF 2.0, Texture, BufferGeometry). Reused existing S-RENDER-004 (Filament material_properties). Excluded blocked 403/406/TLS pages and Unity stub chart page lacking embedded numeric table text. |

## Coverage and gaps

58 screened, nineteen new records and three reused (`S-FXART-003`, `S-REAL-005`,
`S-RENDER-004`). Read text only. The 2026-12-29 passes add primary WebGL/Three.js
procedural geometry, PMREM IBL, tone-mapping, Texture/CanvasTexture/DataTexture,
BufferGeometry normal-splitting, glTF 2.0 channel-packing, and Marmoset/Filament
PBR calibration specifications to close realistic 3D modeling and procedural
texturing defects observed in `games-with-skills/last-tram`. Blocked pages
(Adobe HelpX 403, LearnOpenGL 406, Soulburn 403/TLS) were excluded rather than
cited secondhand. No skinned mesh study or controlled in-engine preference data.
