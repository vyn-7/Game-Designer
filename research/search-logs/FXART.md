# Combat effects search log

How do effects preserve attack identity, location and timing across overlapping casts, variants, lighting and viewpoints? Screen studio accounts for described production decisions and failures.

| Date | Engine | Query or direct read | Screened | Included | Selection |
|---|---|---|---:|---:|---|
| 2026-12-28 | Web | `site:riotgames.com league visual effects style guide shape value timing vfx pdf` | 8 | 1 | Art education text (002). Excluded translations, portfolio guidance, contest and netcode. |
| 2026-12-28 | Web | `site:news.blizzard.com Diablo IV visual effects timing shape skills VFX quarterly` | 9 | 1 | Briggs section (001). Excluded regional duplicate and updates on other topics. |
| 2026-12-28 | Web | `"League of Legends" "VFX Style Guide" filetype:pdf` | 20 | 0 | Bibliographies, forum posts and videos. Original Nexus PDF URL redirected to a homepage. No mirror used. |
| 2026-12-28 | Web | `site:playvalorant.com visual effects VFX shapes textures smoke abilities art design VALORANT gameplay` | 12 | 2 | Base weapon identification (003) and material construction (004). Skipped duplicate, wiki, concepts and other skin or agent histories. |
| 2026-12-28 | Direct | https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/ | 1 | 1 | Reused S-CAMERA-009 for misleading cues, boundaries and cosmetic conflicts. |
| 2026-12-29 | Direct | Inigo Quilez warp & palettes, The Book of Shaders ch. 12-13, Three.js ShaderMaterial, Roblox ParticleEmitters/Beams/Trails, Unity Texture Sheet Animation, Nexus VFX PDF (redirected to homepage, excluded) | 10 | 9 | Added 005-013 (all full reads). Excluded redirected Nexus PDF homepage. |

## Coverage and gaps

60 results including duplicates, thirteen new records and one re-read. The
2026-12-29 pass adds cross-engine primary specifications for procedural VFX
textures (fBm turbulence/ridge, Worley/Voronoi, domain warping, cosine ramps),
custom volumetric VFX meshes/beams/trails, GLSL ShaderMaterial setup, and
flipbook padding/playback. No controlled player preference studies or GPU
frame-time benchmarks across engines.
