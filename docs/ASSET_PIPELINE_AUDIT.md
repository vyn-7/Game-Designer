# Blender asset audit

## Demon boss baseline

The baseline uses Game-Forge revision `c319788` and Blender 4.5.17 LTS. Use a fresh output directory because `generate_mob_asset` reuses cached material packs by preset name even when the seed changes.

```sh
out=$(mktemp -d)
uv run python gds.py gen-mob abyss_demon_boss --seed 42 --resolution 512 -o "$out"
uv run python gds.py grade-visual --glb "$out/abyss_demon_boss.glb" --image "$out/abyss_demon_boss_preview.png"
```

The baseline got **90/100 and passed**. The image scored 100 for framing and tonal checks. The GLB scored 79 with 6,756 triangles, nine meshes, four textured materials with normal maps and an emissive material. There was no collision metadata. These scores missed two production issues.

1. **Hand and face definition.** In the preview the empty hand ends in a rounded mass with three thin spikes. The other hand has no visible grip around the weapon. The eyes read clearly but the mouth and jaw merge into a dark area. In [build_demon_boss](../toolkit/mob_forge.py) each hand ends in a single ball and the claw tips are separate tubes. The main skin forms one connected island after merging coincident positions within 0.00001 units. More smoothing cannot supply missing knuckles or a thumb. Block out the palm and articulated fingers around the hilt. Compare the jaw and brow in neutral clay before adjusting the skin material.
2. **Animation contact.** The exported `MobIdle` has four channels targeting `Part_upper` and the two wing pivots. There are no skins. The sword follows the upper pivot while the body and hand remain static. At frame 24 the sword extends about 0.029 units under the floor. Check motion at the hand and correct the swing or grip pivot before assigning the idle to a character. Locomotion needs a skinned rig and deformation tests.

The old [GLB grader](../toolkit/visual_qa.py) used mesh-local accessor bounds. Its reported floor of -1.3417 ignores the upper pivot's translation. The imported body actually bottoms out at about -0.0002 at frame 1. Moving the whole character up by the reported amount would leave it in the air.

To reproduce the contact check, import the exported GLB into a fresh Blender scene at 24 fps. Run in the Python console with the default glTF import settings. Blender's vertical axis is Z.

```python
import bpy
for frame in (1, 24, 48, 72, 95):
    bpy.context.scene.frame_set(frame)
    for name in ("DemonBody", "DemonGreatsword"):
        obj = bpy.data.objects[name]
        print(frame, name, min((obj.matrix_world @ v.co).z for v in obj.data.vertices))

```

The sampled sword minima were 0.0083, -0.0294, -0.0016, 0.0369 and 0.0101. Sampling these rigid nodes does not test deformation or every instant of a clip. Roblox import and gameplay distance were not checked.

## Other paths inspected in source

| Workflow | Risk and next check |
| --- | --- |
| [Mob sculpt](../toolkit/mob_forge.py) | The demon body uses a 0.046 metaball resolution, four smoothing passes and a 4,400 triangle target before box projection. Preserve a pre-decimation mesh for close facial comparisons. Check changes of projection axis on the curved skin with a checker texture. Use a continuous unwrap if scales break at seams. |
| [Nature](../toolkit/nature_forge.py) | Swept trunks and curved leaf cards need different checks. Inspect branch junctions in clay and leaf coverage from the side and above at gameplay distance. Open card boundaries are intentional. |
| [World](../toolkit/world_forge.py) | The cabin alternates full round logs at the corners. The generator models overlap without cutting saddle joints. For close views, shape the joints and orient the grain along each course. Check the porch and doorway against the intended avatar. |
| [Hero upgrade](../toolkit/blender_forge.py) | Welding, angle-based shading and AO can address split shading and contact contrast. They cannot construct absent anatomy or joints. Compare the simplified LOD against the original silhouette and inspect thin parts and UV boundaries before keeping it. |
| [Character library](../toolkit/character_library.py) and [materials](../toolkit/cc0_library.py) | These paths retrieve existing assets. For a deforming actor, compare a licensed rigged source against the procedural option. Verify actual joints, weights and clips after conversion. Inspect material scale and record source and license before approving a reference. |

The inspected generators use authored recipes and asset retrieval. This audit did not benchmark a learned text-to-3D backend or establish a quality advantage for any external provider. Only the demon was generated for this audit. Keep it as a regression case pending visual review and repair.
