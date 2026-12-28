# PLANES search log

How should a scrolling game separate decorative and playable depth, carry the
same layout into a runtime and retain motion on a pixel grid?

| Date | Engine | Exact query or URL | Screened | Included | Selection |
|---|---|---|---:|---:|---|
| 2026-12-28 | Web | `2D game environment art foreground background contrast parallax devlog studio platformer layers site:blog.playstation.com` | 12 | 3 | Read Convergence and Ragebound for production choices and Poncho for a counterexample. Super Neptunia covered similar ground. Other titles were less direct on art direction or repeated a game. Read publisher HTML directly where web extraction failed. |
| 2026-12-28 | Tiled | https://doc.mapeditor.org/en/stable/manual/layers/ | 1 | 1 | Factor composition and viewport math. |
| 2026-12-28 | Unity | https://docs.unity3d.com/Packages/com.unity.2d.pixel-perfect@5.0/manual/index.html | 1 | 1 | Sprite snapping and mode restrictions. |
| 2026-12-28 | Godot | https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html | 1 | 1 | Reused S-CAMERA-004 for repeat and per-view limitations. |

## Coverage and gaps

15 screened, six retained including one existing record. S-RENDER-010 supplies
prior context on display scaling. No survey of player perception, engine
importers, rotating cameras or measured layer budgets.
