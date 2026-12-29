# Sprite craft search log

2026-12-28. How can a sprite preserve action, fit terrain and resist visible
repetition? Counts include the first five titles per web query, including
duplicates. Direct reads of selected results are counted with the query.

| Engine | Exact query | Screened | Included | Selection |
|---|---|---:|---:|---|
| Web | site:factorio.com friday facts ground tiles transitions repetition tiles drawing texture | 5 | 1 | 004 covered repeated textures. Excluded indexes and other terrain issues. |
| Web | site:factorio.com crafting sprite shadows contrast hand painted icon shape detail sprites size | 5 | 0 | Forum requests and rendering cost. |
| Web | site:blog.playstation.com game hand painted sprites 2D art style painted art background character silhouette design readability | 5 | 0 | EarthNight mentioned painted frames but little craft detail. Other titles were general or character promotions. |
| Web | pixel art tutorial clusters pixel art sprite shading jaggies Derek Yu make games | 5 | 1 | 001 worked artist example. Excluded videos, duplicate and class exercise. |
| Web | site:factorio.com Friday Facts Art direction silhouette object design color buildings readability hue design sprites contrast | 5 | 2 | 003 and 005. Skipped performance, duplicates and general update. |
| Web | site:thebehemoth.com painting game art process background color 2d character silhouette OR site:blog.playstation.com painted background layers cutouts game character readability handpainted | 5 | 1 | Reused S-PLANES-004 for pixel style. Skipped repeated runner, 3D and accessibility material. |
| Web | site:blog.playstation.com art color shapes hand painted game background silhouettes 2d painting depth foreground shadow design game hand-drawn | 5 | 1 | 002 provided restoration constraints. Others included duplicated subjects or broader previews. |
| Direct (2026-12-29) | Three.js MeshToonMaterial, MDN globalCompositeOperation, Derek Yu full re-read, Valve NPAR07 TF2 PDF full re-read (S-RENDER-001), Godot StandardMaterial3D (S-RENDER-005), Saint11 (404 / DNS fail) | 6 | 2 | Added 006-007; upgraded 001 to full read; reused S-RENDER-001 (full PDF read) and S-RENDER-005. Excluded broken Saint11 URLs. |

## Coverage and gaps

41 titles screened, seven new records and three prior sources reused
(`S-PLANES-004`, `S-RENDER-001`, `S-RENDER-005`). The 2026-12-29 pass adds
technical recipes for stylized/cartoon 3D (warped diffuse + Fresnel rim +
NearestFilter toon gradient maps), offscreen Canvas 2D alpha-locked sprite
compositing, and full pixel-art cluster/selout/anti-jaggy rules. No
controlled preference tests or engine performance comparisons.
