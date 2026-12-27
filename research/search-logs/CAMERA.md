# CAMERA search log

The search on 2026-12-27 concerned game feel, level design, technical art and visual perception. Which views support commitment and reversals? How do projection, layering and occlusion interact? Which failures are observable without players?

| Date | Engine | Exact query or direct URL | Screened | Included | Selection |
|---|---|---|---:|---:|---|
| 2026-12-27 | Web, combined | `site:unity.com isometric tiles sprite sort axis high ground transparency custom axis` / `site:riotgames.com clarity summoners rift map readability hierarchy visual noise combat` / `site:projectzomboid.com cutaway walls roofs visibility hiding behind tall walls isometric cutaway` / `site:docs.unity3d.com Cinemachine 3 Position Composer lookahead damping dead zone Confiner 2D` | 12 | 1 | Kept the Unity height guide (006). Excluded forum questions, unrelated rendering material, old APIs and other versions. |
| 2026-12-27 | Web | site:projectzomboid.com cutaway walls visibility view isometric system | 6 | 1 | Kept the developer's report of remaining cutaway obstructions (007). Release notes were general. Iso Revolution lacked this account. |
| 2026-12-27 | Web | site:leagueoflegends.com visual clarity gameplay hierarchy clarity game art map visual noise | 6 | 1 | Selected the explicit hierarchy and effect revisions (009), skipped regional duplicate and tangential reports. |
| 2026-12-27 | Web | site:gamedeveloper.com scroll back theory camera design side scrollers Itay Keren camera zones | 6 | 1 | Selected Keren's written GDC adaptation (001). Excluded video indexes, author page and narrower analyses. |
| 2026-12-27 | Web | site:docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual Cinemachine Position Composer | 6 | 0 | Index and earlier package versions. Used direct URLs below. |
| 2026-12-27 | Web | game camera occlusion cutaway reveal occluded targets games player study transparency silhouettes 3D games top-down occlusion evaluation pdf | 19 | 2 | Study 008 and book excerpt 010. Excluded duplicates, VR, camera optimization, secondary material and abstract-only game comparisons including a malformed percentage. |
| 2026-12-27 | Official manual | https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/CinemachinePositionComposer.html | 1 | 1 | Direct read for the relevant mechanism. |
| 2026-12-27 | Official manual | https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/CinemachineConfiner2D.html | 1 | 1 | Direct read for the relevant mechanism. |
| 2026-12-27 | Official manual | https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html | 1 | 1 | Direct read for the relevant mechanism. |
| 2026-12-27 | Official manual | https://docs.godotengine.org/en/stable/classes/class_camera3d.html | 1 | 1 | Direct read for the relevant mechanism. |
| 2026-12-27 | OpenAlex OA | `"field of view" "distance perception" virtual environment` -> https://www.psyarxiv.org/preprint/6fps2/v1.pdf | 5 | 1 | Kept Kelly (2022) systematic meta-analysis (S-CAMERA-011, full PDF read). ACM CHI 2022 FOV paper returned HTTP 403; HAL anisotropy returned landing HTML only. |
| 2026-12-27 | OpenAlex OA | `"camera" "level design" OR "third-person" occlusion "video game"` -> https://www.jstage.jst.go.jp/article/jjske/23/1/23_TJSKE-D-23-00064/_pdf | 5 | 1 | Kept Jikihara et al. (2024) empirical occlusion-rendering & blink-rate study (S-CAMERA-012, full PDF read). |
| 2026-12-27 | Official manual | https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/camera/fieldofview | 1 | 1 | Kept Unity 6000.0 perspective vertical FOV and aspect-ratio conversion docs (S-CAMERA-013, full markdown read). Unreal API page returned JS shell only (excluded). |

Counts reflect titles screened, including duplicates, and unique inclusions. The [Chalmers record](https://research.chalmers.se/en/publication/49693) confirms publication details for 008. The first PDF read exposed the abstract and methods, a later request for results failed.

## Coverage and gaps

Thirteen sources retained across tracking, confinement, parallax, isometric sorting, cutaways, combat boundaries, multi-ray camera collision, VR egocentric distance meta-analysis, third-person occlusion rendering with eye-blink fatigue measures, and perspective vertical-FOV aspect scaling. Kelly (2022) covers HMD VR rather than flat desktop monitors, and Jikihara et al. (2024) tested passive 30 s clips rather than interactive control. No controlled gameplay comparisons of dead zones, threshold timing, split-screen framing, or desktop FOV-sickness thresholds were evaluated. The proposed timing procedure needs real builds and player observation.
