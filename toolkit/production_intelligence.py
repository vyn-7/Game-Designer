"""Actionable game-development intelligence layer for agentic Roblox production.

Unifies structured engineering rules, domain specifications, Roblox engine constraints,
known AI failure modes, and symptom-to-fix corrective playbooks across all 10 game
production domains. Integrates directly with `router/catalog.yaml`, `tools/select_skills.py`,
`toolkit/style_profiles.py`, and `toolkit/craft.py` so knowledge constrains workflows
instead of living only as passive prose.
"""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Any

from tools.select_skills import load_catalog, select_skills

from . import craft
from .style_profiles import STYLE_PROFILES, get_style_profile

REPO_ROOT = Path(__file__).resolve().parents[1]

PRODUCTION_DOMAINS: tuple[str, ...] = (
    "gui_ui",
    "mesh_prop",
    "character_mob",
    "rig_animation",
    "vfx_particles",
    "material_texture",
    "map_environment",
    "audio_ambience",
    "gameplay_system",
    "integrated_feature",
)

# Canonical Roblox avatar & UX physical/engine metrics used by planners and evaluators.
ROBLOX_ENGINE_METRICS: dict[str, Any] = {
    "studs_per_meter": 1.0 / 0.28,
    "r15_avatar_height_studs": 5.5,
    "r15_avatar_width_studs": 2.4,
    "r15_jump_height_studs": 7.2,
    "min_doorway_width_studs": 7.0,
    "min_doorway_height_studs": 9.0,
    "min_corridor_width_studs": 8.0,
    "max_mesh_triangles": 10000,
    "mobile_hero_triangles": 4500,
    "mobile_prop_triangles": 1800,
    "min_touch_target_px": 44,
    "min_contrast_ratio_normal": 4.5,
    "min_contrast_ratio_large": 3.0,
    "max_mobile_shadow_lights": 4,
    "max_play_client_mutable_editable_meshes": 7,
    "surface_appearance_ignores_color0": True,
}

COMBAT_POSE_GUIDE = (
    "Time casterAnimation from wind-up through release, follow-through and recovery. "
    "Raise arms forward with positive X. Bend R15 forearms on X only (0 to 135 degrees) "
    "and shins on X only (-135 to 0). Keep the action readable from shoulders and hips on R6. "
    "Lead with weight shift and torso rotation, then extend the casting arm. Counterbalance with the other arm. "
    "Align the grip with launchTime, then let the hand overshoot and settle. Omitted channels return to neutral. "
    "Scrub BindTimeline with SetTime at keys and midpoints, then Stop. "
    "Check both rigs in Studio with effects off, then on. Inspect hand position at launch, "
    "planted feet, target visibility and return to locomotion after completion and cancellation."
)

UI_LAYOUT_GUIDE = (
    "Lead with one primary readout or action. Use heading and text cells for distinct type roles, "
    "short verb labels on buttons and keybind chips only for supported inputs. "
    "Check long labels and changing values on phone and desktop with studio_verify_ui. "
    "Reflow crowded rows before shrinking text. Inspect contrast over gameplay, 44px hit targets, "
    "focus, press feedback and whether the HUD obscures the action."
)

DOMAIN_INTELLIGENCE: dict[str, dict[str, Any]] = {
    "gui_ui": {
        "title": "GUI and Functional UI",
        "purpose": "Design, construct, wire, and verify responsive Roblox ScreenGui interfaces tied to real gameplay state.",
        "required_spec_fields": [
            "player_decisions",
            "hud_or_modal_role",
            "state_bindings",
            "target_devices",
            "visual_hierarchy",
        ],
        "production_steps": [
            "List the exact player decisions and state variables this UI serves before creating layout nodes.",
            UI_LAYOUT_GUIDE,
            "Build strict `--!strict` Luau ScreenGui using Scale sizing, UIListLayout/UIGridLayout, UIPadding, UISizeConstraint, and UITextSizeConstraint.",
            "Bind every interactive control to real controller callbacks, Attributes, or validated RemoteEvents/RemoteFunctions.",
            "Run static UI evaluation (`evaluate_gui_ui`) to verify responsiveness, touch target sizes, contrast, and handler wiring.",
            "Verify live in Roblox Studio (`studio_verify_ui`) to measure actual rendered AbsoluteSize, TextFits, overlap, and 0 console errors.",
        ],
        "quality_standards": {
            "strict_luau": "Script starts with `--!strict` and passes static Luau audit with 0 errors.",
            "responsive_layout": "Uses Scale sizing or UILayout/UIAspectRatioConstraint/UISizeConstraint instead of hardcoded pixel-only frames.",
            "touch_targets": "All interactive buttons/controls meet >= 44px minimum hit size on mobile viewports.",
            "legibility_contrast": "Foreground text meets >= 4.5:1 contrast (3:1 large) with UITextSizeConstraint and zero TextFits clipping.",
            "functional_wiring": "Interactive elements connect to real Activated/MouseButton1Click/FocusLost handlers and state bindings.",
            "lifecycle_cleanup": "Connections and tweens disconnect cleanly on ScreenGui destroy or player respawn.",
        },
        "common_ai_failures": [
            "Building a pretty screenshot layout with hardcoded pixel offsets that breaks or clips on mobile screens.",
            "Creating buttons with zero functional event handlers or dead placeholder callbacks.",
            "Low-contrast text over noisy 3D viewports without dark backing plates, UIStroke, or backdrop contrast.",
            "Mixing game-rule authority (subtracting gold or dealing damage directly on client) into UI click handlers.",
            "Leaving ResetOnSpawn=true on persistent HUDs so state desyncs after player death.",
        ],
        "corrective_playbook": {
            "PIXEL_ONLY_LAYOUT": "Convert top-level frames and controls to UDim2.fromScale with UISizeConstraint/UIAspectRatioConstraint and UIListLayout/UIGridLayout.",
            "DEAD_UI_CONTROLS": "Wire every TextButton/ImageButton to explicit Activated handlers connected to client controller or server-validated RemoteEvent.",
            "SMALL_TOUCH_TARGET": "Increase button UISizeConstraint.MinSize to at least Vector2.new(44, 44) and add UIPadding.",
            "LOW_CONTRAST_TEXT": "Add a translucent dark backing plate (BackgroundTransparency <= 0.35), UIStroke, or boost text luminance to >= 4.5:1 contrast.",
            "UI_TINY_TEXT": "Keep rendered text at least 11px and reserve larger sizes for primary readouts. Shorten labels or split the row before reducing type.",
            "UI_UNBOUNDED_TEXT": "Give each TextScaled control a UITextSizeConstraint with readable limits for its role, then verify TextFits at the narrowest supported width.",
            "TEXT_CLIPPED_IN_STUDIO": "Enable TextScaled with UITextSizeConstraint or AutomaticSize, widen container padding, and re-verify rendered TextFits in Studio.",
            "OVERLAPPING_INTERACTIVE_BOUNDS": "Replace manual sibling positioning with UIListLayout/UIGridLayout + Padding so buttons never overlap.",
            "UNSAFE_CLIENT_AUTHORITY": "Move currency, inventory, and damage mutations to a server RemoteEvent handler; UI only sends intent and renders replicated state.",
            "GENERIC_STYLE_FONT_MISMATCH": "Replace generic Gotham/SourceSans fonts with style-matched native Roblox fonts (`ui_constructor._STYLE_FONTS`: GrenzeGotisch/Antique for dark fantasy, Michroma/Jura for cyberpunk, Bodoni/Garamond for mythic eastern).",
            "RAW_UNSTYLED_UI_BOX": "Eliminate plain untextured gray Frame boxes; author bespoke UI chrome via `toolkit/ui_art_forge.py` + `ForgeOrnateHud` (1 sprite atlas) or styled UIStroke + UIGradient + UICorner hierarchy.",
        },
        "roblox_constraints": [
            "Set ScreenGui.IgnoreGuiInset intentionally for full-screen overlays and respect SafeArea insets on mobile.",
            "Use Activated (works on mouse, touch, and gamepad) rather than MouseButton1Click alone.",
            "Never mutate leaderstats, inventory, or health from client UI code; send validated intent to ServerScriptService.",
        ],
        "evaluator": "gui_ui",
        "studio_verification": "Spawn ScreenGui in Roblox Studio, measure AbsoluteSize/AbsolutePosition/TextFits/overlap, capture PNG, verify 0 console errors.",
    },
    "mesh_prop": {
        "title": "3D Meshes and Static/Interactive Props",
        "purpose": "Construct silhouette-first, clean-topology, PBR-textured 3D assets with accurate load paths, sockets, and Roblox scale.",
        "required_spec_fields": [
            "asset",
            "function",
            "silhouette",
            "features",
            "materials",
            "style",
            "camera_m",
            "max_triangles",
        ],
        "production_steps": [
            "Define function, silhouette, material breakup, physical dimensions in meters, and gameplay camera distance.",
            "Check approved project references (`craft_references`) and choose the right construction backend (bespoke `forge_bpy`, sculpted base, or CC0 scan).",
            "Block out primary silhouette volumes and real mechanical/structural contact paths before adding small trim.",
            "Author clean bevels/chamfers, outward-recalculated normals, low-stretch UVs, and PBR maps with baked color in baseColorTexture.",
            "Inspect across all 7 Blender views (front, side, rear, three_quarter, detail, clay, wire) and run `measure_glb`.",
            "Fix measured defects (detached islands, UV stretch > 8:1, open/nonmanifold edges, degenerate faces) and diff against `previous_revision`.",
            "Verify exact GLB SHA-256 live in Roblox Studio (`craft_studio_verify`) for silhouette, material response, ground contact, and sockets.",
        ],
        "quality_standards": {
            "triangle_budget": "Strictly < 10,000 triangles for Roblox MeshPart (<= 1,800 mobile prop, <= 4,500 hero asset).",
            "silhouette_and_form": "Reads unmistakably at stated gameplay camera distance without crude unblended primitive stacks.",
            "watertight_contacts": "Zero unintended detached floating islands (<= 25 mm tolerance) and grounded bottom contact at Z/Y=0.",
            "uv_and_topology": "Zero degenerate triangles, zero collapsed UVs, area above 8:1 UV stretch <= 5%, consistent outward normals.",
            "roblox_color_import": "Base color palette baked directly into baseColorTexture (never relying solely on glTF COLOR_0 which Roblox SurfaceAppearance ignores).",
            "sockets_and_collision": "Explicit Attachment sockets (Socket_Ground, Socket_Interact, etc.) aligned to real geometry pivots.",
        },
        "common_ai_failures": [
            "Stacking raw boxes, spheres, and cylinders with sharp 90-degree edges and painting flat solid colors on them.",
            "Leaving gaps between legs, handles, barrels, or roofs that look fine from one angle but float in side/clay views.",
            "Relying on glTF COLOR_0 vertex colors with a white baseColorTexture so the mesh imports white in Roblox Studio.",
            "Mirrored sub-meshes with inverted face normals that look solid in Blender doubleSided view but vanish in single-sided Roblox rendering.",
        ],
        "corrective_playbook": {
            "DETACHED_COMPONENTS": "Rebuild intersecting joint geometry or structural supports so loads transfer through actual contact; never mask with smoothing.",
            "UV_STRETCH": "Re-unwrap stretched surfaces with arc-length or triplanar/box projection matched to surface aspect ratio.",
            "OPEN_EDGES": "Cap open cylindrical/lofted ends or solidify thin armor/cloth/roof shells and recalculate outward normals.",
            "NONMANIFOLD_EDGES": "Split coincident shared edges/seams or resolve overlapping coplanar faces before re-exporting.",
            "DEGENERATE_TRIANGLES": "Clamp tapered blade tips and thin ribbons to >= 3 mm thickness and weld duplicate vertices.",
            "COLOR0_ONLY_ALBEDO": "Bake style/material albedo colors into baseColorTexture PNG so Roblox native 3D Importer and SurfaceAppearance display true color.",
            "TRIANGLE_BUDGET": "Decimate low-detail curvature areas while preserving silhouette silhouette edges and functional cutouts.",
            "PLAY_CLIENT_MESH_BUDGET": "Keep unskinned multi-part GLBs <= 7 mesh nodes and <= 6 materials (ideally 1 shared Cycles PBR atlas across <= 6 articulated limbs) so Roblox Play Client EditableMesh limits never drop parts.",
            "BLACK_BAKED_METALLIC_ALBEDO": "Temporarily set Metallic = 0 on Principled BSDF materials during the Cycles DIFFUSE color bake pass (restoring Metallic afterward), or Cycles bakes steel/brass/armor metals pure black.",
        },
        "roblox_constraints": [
            "Hard Roblox MeshPart ceiling is 10,000 triangles; keep props <= 2,000 and hero assets <= 4,500 on mobile.",
            "Roblox SurfaceAppearance ignores glTF COLOR_0 when ColorMap is bound.",
            "Roblox MeshPart/EditableMesh renders single-sided by default unless DoubleSided=true; always export outward normals.",
        ],
        "evaluator": "mesh_prop",
        "studio_verification": "Run craft_studio_verify in Edit or Play mode to confirm SHA-256 match, ground clearance, PBR SurfaceAppearance, and framing.",
    },
    "character_mob": {
        "title": "Characters, Monsters, and Mobs",
        "purpose": "Build readable, anatomically grounded characters and monsters with cohesive materials, rig plan, and gameplay readiness.",
        "required_spec_fields": [
            "asset",
            "function",
            "silhouette",
            "features",
            "materials",
            "style",
            "camera_m",
            "max_triangles",
            "behavior_role",
        ],
        "production_steps": [
            "Define gameplay role (stalker, boss, ranged minion, vendor NPC), player readability at camera distance, and distinguishing anatomical silhouette.",
            "Choose method: Metaball/Voxel-Remesh sculpted Blender `forge_bpy` for custom creatures, or Mixamo-rigged OpenGame character for deforming humanoids.",
            "Sculpt continuous fused torso/limb/head volumes first (zero disconnected floating limb balls), then carve brow/eyes/jaw and hands/grips.",
            "Author distinct material zones (skin/scales, bone/horn, cloth, forged metal, emissive eyes/cores) with roughness contrast.",
            "Inspect all 7 Blender views including close-up face/hands/feet and verify animation/grip clearance across poses.",
            "Integrate collision bounds, sound/VFX hooks, and AI/combat state machine before verifying live in Roblox Studio Play mode.",
        ],
        "quality_standards": {
            "anatomical_continuity": "Primary body volumes fuse organically with clean shoulder, hip, neck, and grip transitions.",
            "face_and_silhouette": "Head, eyes, limbs, and weapon silhouette read clearly at target gameplay camera distance.",
            "ground_and_grip_contact": "Feet seat cleanly at Y=0 and held weapons connect visually to palms/fingers without floating or floor clipping.",
            "material_separation": "Distinct roughness and color contrast between skin/chitin, armor/metal, fabric, and glowing weak-points.",
            "studio_play_budget": "Stays <= 4,500 tris for mobile NPCs and within Play Client EditableMesh limits via FixedSize freezing and static sibling merging.",
        },
        "common_ai_failures": [
            "Primitive snowman/cylinder monsters with sharp joints and floating armor plates or weapons.",
            "Eyes or visor glow buried inside helmet geometry or indistinguishable dark faces.",
            "Weapons swinging below the ground plane during idle/attack animations.",
            "Building a static statue with no rig plan, collision capsule, or gameplay behavior scripts.",
        ],
        "corrective_playbook": {
            "DETACHED_COMPONENTS": "Weld organic body regions via Metaballs/Voxel Remesh and anchor armor/weapons into limbs with real contact.",
            "FLOOR_PENETRATION": "Raise weapon rest angle or adjust pivot height/swing amplitude so all vertices stay >= 0 across every animation keyframe.",
            "INVERTED_NORMALS": "Reverse mirrored X-axis loft row winding and run `bmesh.ops.recalc_face_normals` before export.",
            "LOW_CONTRAST_SILHOUETTE": "Separate skin/cloth/metal roughness values, add crevice AO, and boost rim/focal readability around head and weapon.",
            "MISSING_RIG_PLAN": "Either export with a skinned bone rig (R15/S15 compatible) or pull a verified Mixamo-rigged character when locomotion deformation is needed.",
            "RIGID_STATUE_MOB": "Partition the mob into separate articulated joint-pivot nodes (`forge.group_articulated_limb` -> Part_Torso, Part_Head, Part_LegL, Part_LegR, Part_ArmR_*, Part_ArmL_*) sharing 1 Cycles PBR atlas and drive animations via `ForgeMobAnimator`, or fetch a Mixamo-rigged character (`forge_cc0`).",
            "PLAY_CLIENT_MESH_BUDGET": "Consolidate limbs onto 1 shared Cycles PBR atlas (<= 6 articulated MeshParts, 1 material) so Play Client stays cleanly under Roblox's EditableMesh cap.",
            "BLACK_BAKED_METALLIC_ALBEDO": "Zero Principled BSDF Metallic during Cycles DIFFUSE baking so armor/steel/brass bakes true metallic albedo instead of pitch black.",
        },
        "roblox_constraints": [
            "Humanoid/NPC rigs need clean CollisionGroup separation and RootPart ground height aligned to hip height.",
            "Play Client live EditableMesh previews must freeze meshes with FixedSize=true to avoid the ~7 mutable mesh budget cap.",
        ],
        "evaluator": "character_mob",
        "studio_verification": "Run craft_studio_verify --playtest to verify live RenderStepped motion, ground clearance, Neon emissives, and 0 console errors.",
    },
    "rig_animation": {
        "title": "Rigging and Animation",
        "purpose": "Ensure skeletal rigs, rigid hierarchies, pivots, and animation clips deform cleanly, stay grounded, and communicate gameplay timing.",
        "required_spec_fields": [
            "rig_type",
            "required_clips",
            "pivot_anchors",
            "ground_clearance_rule",
            "gameplay_telegraph_timing",
        ],
        "production_steps": [
            "Decide rig type up front: skinned Bone/R15 rig for deforming creatures/humanoids, or rigid node hierarchy for mechanical turrets/chests/vehicles.",
            "Align every pivot directly to its true mechanical hinge, turret bearing, or anatomical joint.",
            "Author keyframe clips with clear anticipation, active strike/motion, and follow-through/recovery phases.",
            "For avatar casts only. " + COMBAT_POSE_GUIDE,
            "Sample extreme poses (rest, min, mid, max) to verify zero floor penetration, zero self-clipping, and static anchor stability.",
            "Validate Luau Animator/Humanoid or RenderStepped playback with clean clip transitions and zero runtime errors in Studio Play mode.",
        ],
        "quality_standards": {
            "anchor_stability": "Static bases (turret tripods, chest bottoms, character plant feet) never drift or rotate with moving child parts.",
            "ground_clearance": "Animated vertices do not clip below Y=0 floor plane across sampled keyframes (<= 5 mm tolerance).",
            "clip_completeness": "Contains non-degenerate keyframes with positive duration and clean start/end loop continuity for looping clips.",
            "telegraph_readability": "Combat/hazard clips separate anticipation wind-up from active hit frames for fair player reaction.",
        },
        "common_ai_failures": [
            "Animating the root model left/right or up/down so turret stands, feet, or pedestals spin and slide awkwardly.",
            "Swords, tails, or hinged lids clipping through the floor or parent housing at extreme keyframes.",
            "Using rigid breathing bobs where locomotion requires a skinned bone rig.",
            "Loading animations via deprecated Humanoid:LoadAnimation() instead of Animator:LoadAnimation().",
        ],
        "corrective_playbook": {
            "BASE_ANCHOR_DRIFT": "Keep the static base on the root node and move animation channels exclusively onto child pivot nodes (e.g. Part_turret_head, Part_lid).",
            "FLOOR_PENETRATION": "Audit vertex minima across all keyframes and clamp downward rotation/translation or lift weapon rest pose above Y=0.",
            "DEPRECATED_ANIMATION_API": "Load AnimationTracks through `Humanoid:WaitForChild('Animator')` or `AnimationController.Animator`, never `Humanoid:LoadAnimation()`.",
            "STIFF_OR_MISSING_KEYFRAMES": "Add anticipation and follow-through keyframes with >= 6 samples per cycle and matching loop endpoints.",
            "RIGID_MOB_MISSING_ANIMATOR": "Replace whole-model `PivotTo` bobbing with per-limb articulated animation (`kits/roblox/ForgeMobAnimator.luau`) or `Animator:LoadAnimation()` driving stride, head-look, and telegraphed attack combos.",
            "WEAPON_SWING_BACKWARDS": "Fix joint Euler rotation sign/order around the shoulder/torso pivot so the weapon BLADE TIP (not the handle butt!) sweeps forward (+Z) through the target during impact, then re-verify with `verify_weapon_swing`.",
            "WEAPON_SWING_SHORT_ARC": "Increase torso windup coil and weapon-arm follow-through so the blade tip sweeps >= 3.5 studs in a clear readable telegraph-to-impact arc.",
            "WEAPON_FLOOR_CLIP": "Raise weapon rest height or clamp downward arm pitch so neither blade tip nor handle butt drops below Y = 0 during the swing.",
            "WEAPON_MISSING_STRIKE_REACH": "Drive torso forward pitch/yaw and arm extension during impact frames so the weapon blade reaches the mob's strike standoff distance in front (+Z).",
        },
        "roblox_constraints": [
            "Always load AnimationTrack on Animator (not deprecated Humanoid:LoadAnimation).",
            "Set appropriate Enum.AnimationPriority (Idle < Movement < Action) so attacks override walk cycles reliably.",
        ],
        "evaluator": "rig_animation",
        "studio_verification": "Verify live animation poses in Roblox Studio Play Client (`--playtest`) and check base clearance + moving child displacement.",
    },
    "vfx_particles": {
        "title": "Visual Effects and Particle Systems",
        "purpose": "Author readable, silhouette-strong, mobile-safe Roblox VFX using custom flipbooks, Beams, Trails, and timed lifecycles.",
        "required_spec_fields": [
            "effect_role",
            "silhouette_and_timing",
            "color_palette",
            "emission_mode",
            "mobile_overdraw_budget",
        ],
        "production_steps": [
            "Define gameplay meaning (telegraph, hit confirm, ambient mood, status cue), duration, and foreground-vs-background contrast.",
            "For combat, use construct_vfx_sequence with archetype custom. Author vfx_spec for the requested motion, caster poses, target reaction, meshes and smoke. Evaluate the output directory, then inspect the cast at eye level and from above.",
            COMBAT_POSE_GUIDE,
            "Author custom flipbook sprite sheets or soft radial/directional textures with clean alpha falloff (zero square border clipping).",
            "Layer dark smoke/backing behind additive hot cores (`ZOffset < 0`) so bright VFX stay readable even against bright daylight skies.",
            "Configure Roblox ParticleEmitter/Beam/Trail with ColorSequence, NumberSequence size/transparency fade-out, and bounded Rate * Lifetime.",
            "Evaluate both texture alpha/grid integrity and Luau VFX script budgets (`evaluate_vfx_particles`).",
            "Smoke-test in Roblox Studio Play mode to confirm timing, readability, and automatic cleanup (no leaked emitters).",
        ],
        "quality_standards": {
            "no_default_roblox_textures": "Never uses Roblox's built-in default sparkle/fire/smoke placeholder textures.",
            "clean_alpha_and_edges": "Flipbook/VFX textures have true transparency with 0% clipped opaque pixels along frame edges.",
            "timing_and_lifecycle": "Burst VFX use `:Emit(count)` with explicit cleanup (`Debris:AddItem` / `task.delay(destroy)`), never leaking infinite emitters.",
            "overdraw_budget": "Continuous emitters keep estimated live particle count (`Rate * LifetimeMax`) <= 60 on mobile.",
            "value_taper": "Uses Size and Transparency NumberSequences so particles scale and fade organically instead of popping in/out.",
        },
        "common_ai_failures": [
            "Spawning default Roblox ParticleEmitters with stock sparkle squares and rainbow blobs.",
            "Hard square clipping along flipbook cell borders because the texture touches the tile edge.",
            "Infinite `Enabled = true` hit bursts that never stop or destroy, Tanking FPS after 20 attacks.",
            "All-additive white glow with no dark backing so effects vanish against bright skies.",
        ],
        "corrective_playbook": {
            "DEFAULT_SPARKLE_TEXTURE": "Replace empty/default ParticleEmitter.Texture with a custom Game-Forge flipbook or authored radial/slash asset ID.",
            "FLIPBOOK_EDGE_CLIP": "Re-render VFX texture with >= 8% transparent outer margin around every flipbook cell.",
            "EXCESSIVE_PARTICLE_OVERDRAW": "Reduce Rate or Lifetime so Rate * LifetimeMax <= 60 and cap Squash/Size on mobile quality levels.",
            "MISSING_VFX_CLEANUP": "Trigger one-shots via `emitter:Emit(n)` and schedule parent cleanup with `task.delay(maxLifetime + 0.2, cleanup)`.",
            "MISSING_ALPHA_FADE": "Add a Transparency NumberSequence ramping smoothly to 1.0 at lifetime end so particles never pop off abruptly.",
            "BILLBOARD_WORLD_FIRE": "NEVER use `BillboardGui` for standing world fire (it tilts flat onto the floor from bird's-eye/top-down views!). Use 3-plane crossed VERTICAL world-space `SurfaceGui` flame cards (`kits/roblox/ForgeVfxRig.luau` at 0/60/120 deg around World Y) and verify from both eye-level and bird's-eye camera angles.",
            "UNSUPPORTED_EDITABLE_PARTICLE_CONTENT": "Roblox Play Client does not render `ParticleEmitter.TextureContent = Content.fromObject(editableImage)`. Render custom EditableImage flipbooks via 3-plane crossed `SurfaceGui` `ImageLabel.ImageContent` and layer built-in `fire_main.dds`/`smoke_main.dds` particles for wisps, embers, and smoke.",
            "FLAT_BEAM_OR_NEON_FIRE": "Replace flat geometric `Beam` cones or solid `Neon` fire spheres with 3-plane crossed vertical `SurfaceGui` 16-frame curling flames (`ForgeVfxRig`) + charred `CrackedLava` embers + wisps + sparks + dark smoke.",
            "MISSING_STREAMING_HYDRATION": "Attach world VFX via `root.DescendantAdded` (`ForgeVfxRig.HydrateWorld`) and `ModelStreamingMode.Persistent` on key landmarks so `StreamingEnabled` never leaves distant torches unlit.",
            "VFX_LOW_FLAME_DETAIL": "Re-render the flame flipbook using sharp multi-tongue domain-warped ridge turbulence (`toolkit/vfx_studio_runtime.py`) instead of a soft blurred radial oval.",
            "OVEREXPOSED_POINT_LIGHT": "Calibrate point-blank character/lantern/heart PointLight Brightness <= 1.5 so nearby PBR `SurfaceAppearance` meshes keep rich dark shading instead of blowing out flat yellow/white.",
            "VFX_SEQ_NO_CUSTOM_3D_MESHES": "Author >= 3 sculpted 3D VFX mesh types (`vfx_halo_ring`, `vfx_sky_pillar`, `vfx_shock_dome`, `vfx_slash_crescent`, `vfx_vortex_ribbon`) via `toolkit/vfx_mesh_forge.py` and `construct_vfx_sequence` instead of plain particles or plastic spheres.",
            "VFX_SEQ_CASTER_POSE": "Use finite XYZ triples. Set Y and Z to zero on forearms and shins. Keep forearm X between 0 and 135 degrees and shin X between -135 and 0 degrees.",
            "VFX_SEQ_CASTER_TIMING": "Assign each pose a distinct t in seconds, strictly increasing within [0, duration]. Align release with the attack cue.",
            "VFX_SEQ_STATIC_CASTER": "Vary the torso, shoulders and hips across anticipation, release and recovery. Check the silhouette without particles on R6 and R15.",
            "VFX_SEQ_MISSING_CASTER_ANIMATION": "Add >= 3 procedural R15/R6 `Motor6D.Transform` poses in `casterAnimation` (cast flicks, anticipation kneel/crouch, explosive release lunge) driven by `kits/roblox/ForgeCombatAnimator.luau` so the caster visibly performs every beat.",
            "VFX_SEQ_MISSING_TARGET_INTERACTION": "Spawn or bind a real Combat Target Mob (`ForgeCombatAnimator.SpawnCombatDummy`) and author curved target-tracking `homingBlasts` (with swirling dome micro-detonations) + `targetReactions` (hit-stagger, hit-flash, knockback launch) so combat VFX never fire into empty space.",
            "VFX_SEQ_LOW_LAYER_RICHNESS": "Layer >= 3 stylized smoke & burst tracks combining sculpted `animeSmoke` (`ground_ring`, `billow_burst`, `cel_cards`), `vfx_anime_smoke_ring`, `crater_ring`, and velocity-stretched `prism_sparks` for crisp multi-tier depth.",
            "VFX_SEQ_BLURRY_DEFAULT_SMOKE": "Use animeSmoke tracks with ground_ring, ground_plume_flat and billow_burst. Check the impact at eye level and from above.",
            "VFX_SEQ_MESH_PACK": "Choose registered mesh_primitives and keep the set within six unique meshes including the shard prototype.",
            "VFX_SEQ_TIMING": "Place every cue before the sequence ends and give animated tracks positive durations.",
            "VFX_SEQ_SMOKE_TRACK": "Choose a supported anime_smoke_kinds entry with positive count and scale.",
            "VFX_SEQ_SMOKE_ATLAS": "Regenerate the sequence with construct_vfx_sequence and sync ForgeVfxSequencer, ForgeVfxCinematicAtlas and ForgeVfxAtlasChunks together. Verify anime_smoke_0 through anime_smoke_7 in Play mode.",
            "VFX_SEQ_SPECULAR_VOID_SPHERE": "Never use glossy `SmoothPlastic` `void_sphere` balls for black-hole implosions; use feathered matte `void_abyss` SurfaceGui clouds (`void_core`) + `void_abyss_cloud` particles for true zero-specular negative space.",
            "VFX_SEQ_MISSING_IMPACT_FRAME": "Add `impactFrames` entries with 1-3 frame ColorCorrection contrast snap, screen-edge Chromatic Aberration flash, Bloom surge, FOV punch, and damped camera shake.",
            "VFX_SEQ_MISSING_ANTICIPATION": "Add a >= 0.25s anticipation beat (curved target-tracking homing blasts, descending sky vortex, or matte void abyss implosion with FOV tighten) before main detonation.",
            "VFX_SEQ_MISSING_GROUND_RESPONSE": "Pair an expanding floor-aligned `ground_disc` shockwave (`SurfaceGui` on Top face) with rolling `ground_ring` and `ground_plume_flat` animeSmoke tracks so the detonation grounds physically onto the arena.",
            "VFX_SEQ_NO_VALUE_CONTRAST": "Contrast blinding white cores and delicate prismatic veins against velvety matte `void_abyss` clouds, inner dark Trail cores, and shadowed `smoke_dark_underbelly` billows so silhouettes stay razor-sharp.",
            "VFX_SEQ_MISSING_CLEANUP": "Track all temporary Lighting effects, ScreenGuis, Camera.FieldOfView offsets, and world folders and restore/destroy them deterministically on finish or Cancel().",
        },
        "roblox_constraints": [
            "Use FlipbookLayout (Grid2x2, Grid4x4, Grid8x8) only with square power-of-two textures.",
            "Disable Shadows on cosmetic VFX PointLights and keep LightEmission balanced with dark smoke layers.",
        ],
        "evaluator": "vfx_particles",
        "studio_verification": "Spawn VFX attachment in Studio Play Client, trigger burst/loop, capture frames, verify cleanup and 0 console errors.",
    },
    "material_texture": {
        "title": "Materials and PBR Textures",
        "purpose": "Author believable PBR materials (ColorMap, NormalMap, RoughnessMap, MetalnessMap) with physical response and zero stretching.",
        "required_spec_fields": [
            "material_family",
            "surface_response",
            "texel_density_or_resolution",
            "tileability",
            "style_alignment",
        ],
        "production_steps": [
            "Specify physical class (matte stone, brushed steel, painted armor, weathered wood, woven cloth, organic skin) and target roughness/metalness ranges.",
            "Choose CC0 scanned PBR (Poly Haven / ambientCG) for photoreal surfaces or procedural/stylized PBR maps for stylized/pixel palettes.",
            "Ensure ColorMap carries real albedo (never flat white relying on vertex color) and Normal/Roughness/Metalness maps have real variance.",
            "Check seamless tiling and inspect specular response under neutral lighting in Blender detail view and Roblox SurfaceAppearance.",
        ],
        "quality_standards": {
            "channel_completeness": "Includes ColorMap + NormalMap + RoughnessMap (plus MetalnessMap for metallic surfaces) at power-of-two resolutions.",
            "roughness_separation": "Materials visibly distinguish matte cloth/stone (roughness >= 0.75) from metal/wet surfaces (roughness <= 0.40).",
            "non_flat_maps": "Maps contain real surface micro-detail (non-zero variance) without harsh high-frequency noise artifacts.",
            "roblox_compatible_albedo": "Full albedo baked into baseColorTexture so SurfaceAppearance matches Blender/Three.js renders.",
        },
        "common_ai_failures": [
            "Flat monochrome textures or raw Roblox Plastic/SmoothPlastic parts everywhere.",
            "Uniform 0.5 roughness on wood, steel, skin, and cloth so everything looks like clay or rubber.",
            "Exporting white baseColorTexture with COLOR_0 tinting that disappears on Roblox import.",
        ],
        "corrective_playbook": {
            "FLAT_ALBEDO_MAP": "Bake palette values, wear gradients, and grain variation directly into the albedo texture.",
            "FLAT_ROUGHNESS_OR_NORMAL": "Author surface-appropriate micro-relief normal map and roughness contrast (crevices rougher, worn edges smoother).",
            "UNTEXTURED_PLASTIC": "Assign SurfaceAppearance PBR maps or calibrated MaterialVariant instead of raw Plastic/SmoothPlastic.",
        },
        "roblox_constraints": [
            "SurfaceAppearance expects ColorMap (sRGB), NormalMap (OpenGL tangent-space), RoughnessMap (linear grayscale), and MetalnessMap (linear grayscale).",
            "Keep uploaded textures <= 1024x1024 (Roblox caps textures at 1024px).",
        ],
        "evaluator": "material_texture",
        "studio_verification": "Verify SurfaceAppearance bindings and neutral-light specular response in Roblox Studio.",
    },
    "map_environment": {
        "title": "Maps, Levels, and Environments",
        "purpose": "Design navigable, well-lit, performance-budgeted playable spaces with clear sightlines, landmarks, and avatar-accurate scale.",
        "required_spec_fields": [
            "layout_topology",
            "landmarks_and_sightlines",
            "lighting_mood",
            "avatar_scale_metrics",
            "performance_budget",
        ],
        "production_steps": [
            "Choose level topology (3-lane combat arena, loop/flank horror wing, hub-and-spoke town) and place primary landmarks visible from spawn.",
            "Block out playable paths against Roblox R15 metrics (5.5-stud height, 7.2-stud jump, >= 7x9-stud doorways, >= 8-stud corridors).",
            "Configure calibrated LightingRig + Atmosphere + post-processing (GlobalShadows, balanced brightness, silhouette contrast).",
            "Integrate environment assets with grounded contacts, walkable collision hulls, and anchored static geometry.",
            "Audit scene layout, lighting, raw-plastic ratio, unanchored parts, and shadow-light budget (`evaluate_map_environment`).",
            "Verify live in Roblox Studio (`StudioInspect.luau` + oblique/spawn screenshots) for wayfinding and avatar clearance.",
        ],
        "quality_standards": {
            "avatar_scale_fit": "Doorways >= 7x9 studs, corridors >= 8 studs wide, required jumps <= 7.2 studs, steps walkable.",
            "lighting_and_atmosphere": "Has Atmosphere, GlobalShadows enabled, and intentional lighting contrast without pitch-black unnavigable rooms.",
            "surface_craft": "Raw untextured Plastic/SmoothPlastic parts kept <= 25% of world parts.",
            "physics_hygiene": "Zero unanchored static architecture parts and clean collision hulls around doorways/stairs.",
            "mobile_perf_budget": "Shadow-casting lights <= 4 in view and total parts/triangles sized for target device.",
        },
        "common_ai_failures": [
            "Building a pretty diorama from one angle that has blocked doorways, unwalkable stairs, or dead-end softlocks.",
            "Dropping dozens of unanchored parts that collapse when Play mode starts.",
            "Spamming shadow-casting PointLights everywhere and leaving raw SmoothPlastic gray blocks.",
            "Forgetting lighting Atmosphere and spawn sightlines so players spawn facing a wall in uniform flat gray.",
        ],
        "corrective_playbook": {
            "TOO_MUCH_RAW_PLASTIC": "Apply SurfaceAppearance PBR materials, Smooth Terrain, or MaterialVariants to replace raw Plastic/SmoothPlastic blocks.",
            "MISSING_ATMOSPHERE": "Apply LightingRig mood preset with Atmosphere, SunRays, Bloom, and ColorCorrection tuned to the biome.",
            "UNANCHORED_STATIC_PARTS": "Anchor all static floors, walls, props, and terrain structures (`Anchored = true`) before Play testing.",
            "TOO_MANY_SHADOW_LIGHTS": "Disable Shadows on secondary fill lights and keep <= 4 shadow-casting lights active per zone.",
            "AVATAR_SCALE_MISMATCH": "Resize doorways to >= 7x9 studs and widen corridors to >= 8 studs relative to Roblox's 5.5-stud R15 avatar.",
        },
        "roblox_constraints": [
            "R15 avatar is ~5.5 studs tall and jumps ~7.2 studs at default JumpPower=50.",
            "Use StreamingEnabled-safe client scripts (`WaitForChild` / `CollectionService`) on large maps.",
        ],
        "evaluator": "map_environment",
        "studio_verification": "Run StudioInspect.luau in open Roblox Studio and inspect spawn vista + oblique overview PNGs.",
    },
    "audio_ambience": {
        "title": "Sound Effects and Ambience",
        "purpose": "Produce clean, non-clipping, loop-safe audio cues and spatial soundscapes wired through Roblox SoundGroups.",
        "required_spec_fields": [
            "sound_role",
            "is_looping",
            "spatial_rolloff",
            "mix_group",
            "variation_plan",
        ],
        "production_steps": [
            "Define acoustic role (UI feedback, combat impact, creature telegraph, horror ambience) and whether it loops.",
            "Synthesize or source audio with layered transients and headroom (peak <= -1 dBFS, no DC offset).",
            "For loops, verify start-to-end zero-crossing continuity so there is zero audible click on wrap.",
            "Wire Roblox Sound instances under SoundGroups (`SFX`, `Music`, `Ambience`, `UI`) with explicit RollOffMinDistance/RollOffMaxDistance and pitch variation.",
            "Run DSP + Luau evaluation (`evaluate_audio_ambience`) to catch clipping, silence, loop clicks, and missing SoundGroup wiring.",
        ],
        "quality_standards": {
            "peak_headroom": "No digital clipping (peak amplitude < 0.98 / -0.2 dBFS) and audible RMS signal (not silent).",
            "dc_offset_clean": "Mean DC offset magnitude < 0.02.",
            "loop_continuity": "Looping ambience tracks have smooth boundary transition (|end - start| < 0.08) to avoid loop clicks.",
            "roblox_mixing": "Luau Sound setup routes through SoundGroups with spatial RollOff and slight PlaybackSpeed randomization for repeating SFX.",
        },
        "common_ai_failures": [
            "Generating clipped harsh square beeps or near-silent audio files.",
            "Looping ambience that audibly clicks every 4 seconds at the buffer boundary.",
            "Playing global 2D monster roars instead of 3D spatialized sounds attached to the creature's RootPart.",
        ],
        "corrective_playbook": {
            "AUDIO_CLIPPING": "Normalize peak amplitude to -1.5 dBFS (~0.84) with soft limiting.",
            "AUDIO_SILENT": "Increase synthesis gain or verify export pipeline wrote non-zero PCM frames.",
            "LOOP_SEAM_CLICK": "Apply a 30–100 ms crossfade at the start/end boundary so the waveform wraps smoothly.",
            "MISSING_SOUND_GROUP": "Route sounds through `SoundService` SoundGroups (`SFX`, `Ambience`, `UI`, `Music`) and set RollOffMin/MaxDistance for 3D cues.",
        },
        "roblox_constraints": [
            "Play 3D spatial sounds parented to a BasePart or Attachment; sounds parented to SoundService play 2D globally.",
            "Roblox audio uploads accept .ogg / .mp3 / .wav up to 20 MB.",
        ],
        "evaluator": "audio_ambience",
        "studio_verification": "Verify AudioKit sound playback and zero failed asset load warnings in Studio Play console output.",
    },
    "gameplay_system": {
        "title": "Gameplay Systems and Interactive Objects",
        "purpose": "Implement server-authoritative, type-safe `--!strict` Luau mechanics with clean contracts, rate limits, and zero leaks.",
        "required_spec_fields": [
            "player_verbs",
            "server_authority_boundaries",
            "remote_and_attribute_contract",
            "failure_and_edge_cases",
            "cleanup_lifecycle",
        ],
        "production_steps": [
            "Define player verbs, state machine transitions, and exact RemoteEvent/RemoteFunction/Attribute contracts between Server and Client.",
            "Implement server-side validation for every remote payload (type checks, NaN/Inf guards, distance/line-of-sight checks, per-player rate limits).",
            "Keep client code strictly for responsive input, VFX/SFX feedback, and rendering replicated state.",
            "Ensure all RunService/Player/Character connections clean up on PlayerRemoving or instance Destroy.",
            "Run deterministic Luau + security + contract evaluation (`evaluate_gameplay_system`).",
            "Verify live in Roblox Studio Play mode with 0 script errors and verified state transitions.",
        ],
        "quality_standards": {
            "strict_and_modern": "All scripts start with `--!strict`, use `task.wait`/`task.spawn`, and pass `roblox_auditor` with 0 errors.",
            "server_authority": "All RemoteEvent `OnServerEvent` handlers validate argument types, ranges, and cooldowns server-side.",
            "memory_safety": "No unbounded connection leaks inside loops and PlayerRemoving/Destroying cleanup present.",
            "persistence_safety": "Any DataStore calls wrap `UpdateAsync`/`GetAsync` in `pcall` with retry and session safety.",
            "contract_match": "All planned RemoteEvents, ModuleScript exports, and CollectionService tags match across Server and Client.",
        },
        "common_ai_failures": [
            "Trusting client-sent damage numbers, coin amounts, or item grants directly on `OnServerEvent`.",
            "Connecting `RunService.Heartbeat` inside a `Touched` or tool-equip callback without disconnecting.",
            "Using legacy `wait()`, `spawn()`, `delay()`, `BodyVelocity`, or untyped Luau.",
            "Creating server and client scripts that reference mismatched RemoteEvent names or missing folders.",
        ],
        "corrective_playbook": {
            "UNVALIDATED_REMOTE_SERVER": "Add `typeof(...)` checks, `math.isfinite` / range guards, distance validation, and per-player cooldown timestamps inside `OnServerEvent`.",
            "LEGACY_LUAU_API": "Replace `wait/spawn/delay` with `task.wait/task.spawn/task.delay`, and `BodyMovers` with `LinearVelocity`/`AlignOrientation`.",
            "UNSAFE_DATASTORE": "Wrap DataStore operations in `pcall` with exponential backoff and prefer `UpdateAsync` over `SetAsync`.",
            "CONNECTION_LEAK_RISK": "Store RBXScriptConnections and disconnect on `Destroying`/`PlayerRemoving` or move polling to a single shared Heartbeat loop.",
            "MISSING_CONTRACT_SYMBOL": "Ensure exact RemoteEvent names, ModuleScript exports, and tags declared in the plan exist in both producer and consumer scripts.",
            "ENEMY_NO_STANDOFF_OR_COLLISION": "Give enemy/boss root parts solid `CanCollide = true`, stop pursuit at a weapon `STRIKE_STANDOFF` distance instead of walking inside the player's torso, and add obstacle steering or `PathfindingService` around pillars and walls.",
        },
        "roblox_constraints": [
            "Never trust client arguments over RemoteEvents; exploiters can send arbitrary types, NaN, inf, or spoofed Instances.",
            "Run server logic in ServerScriptService, shared contracts in ReplicatedStorage, and client logic in StarterPlayerScripts.",
        ],
        "evaluator": "gameplay_system",
        "studio_verification": "Run Play Client smoke test in Roblox Studio and confirm 0 script errors/warnings in console output.",
    },
    "integrated_feature": {
        "title": "Complete Integrated Game Feature",
        "purpose": "Verify that UI, 3D assets, rigs/animations, VFX, audio, maps, and Luau systems actually work together as one playable feature.",
        "required_spec_fields": [
            "feature_goal",
            "included_domains",
            "cross_domain_contracts",
            "end_to_end_verification_scenario",
        ],
        "production_steps": [
            "Confirm every constituent domain task (assets, UI, gameplay, VFX, audio, map) passed its own evaluator with 0 blocking defects.",
            "Verify cross-domain wiring: UI events map to real Gameplay remotes, Gameplay triggers real VFX/Audio/Animation cues, Map hosts interactive sockets.",
            "Run live end-to-end verification in Roblox Studio Play mode covering the actual player flow.",
            "Record final verification evidence and preserve the accepted design context and artifacts in the project reference library.",
        ],
        "quality_standards": {
            "all_subtasks_green": "Every dependency task in the production run passes its domain evaluator with 0 errors.",
            "cross_domain_wiring": "Zero orphaned remotes, missing asset bindings, or dead UI hooks across domains.",
            "live_studio_clean": "Studio Play mode runs with 0 console errors and clean StudioInspect metrics.",
            "honest_acceptance": "Automated verification leaves status at `studio_verified` / `prototype` until explicit human approval promotes to `accepted`.",
        },
        "common_ai_failures": [
            "Building a monster mesh, a HUD script, and a combat script that never actually connect to each other.",
            "Declaring the feature done after each file compiles individually without testing the integrated flow in Studio.",
            "Faking acceptance or silently ignoring failing sub-tasks.",
        ],
        "corrective_playbook": {
            "SUBTASK_BLOCKED": "Resolve all blocking errors on failed constituent tasks before attempting final integration sign-off.",
            "BROKEN_CROSS_DOMAIN_CONTRACT": "Align RemoteEvent names, Asset IDs, Socket names, and UI state keys across all linked domain artifacts.",
            "MISSING_STUDIO_EVIDENCE": "Run live Roblox Studio verification (`studio-verify` / `studio-verify-ui`) or explicitly report Studio unavailability without claiming live verification.",
        },
        "roblox_constraints": [
            "Integrated Play verification must confirm Server and Client DataModels both boot with 0 errors.",
        ],
        "evaluator": "integrated_feature",
        "studio_verification": "Run full Studio Play verification across UI, gameplay, and visual assets with StudioInspect + console output + captures.",
    },
}


_ROUTER_TASK_TYPES = {
    "gui_ui": "ui_ux",
    "mesh_prop": "blender_forge",
    "character_mob": "character_npc",
    "rig_animation": "blender_forge",
    "vfx_particles": "blender_forge",
    "material_texture": "art_direction",
    "map_environment": "level",
    "audio_ambience": "roblox_visuals",
    "gameplay_system": "implementation",
    "integrated_feature": "orchestration",
}


# The selector treats the catalog as read-only. Parse it once across all tasks in a plan.
_skill_catalog = cache(load_catalog)


def read_skill(skill_id: str) -> dict[str, str]:
    """Expose only bundled guides, never caller-supplied filesystem paths."""
    for skill in _skill_catalog()["skills"]:
        if skill["id"] == skill_id:
            path = REPO_ROOT / skill["path"]
            return {"id": skill_id, "guide": path.read_text(encoding="utf-8")}
    raise ValueError("Unknown skill ID. Use the matched_skills from a production task.")


def _select_repo_skills(
    query: str, *, genre: str | None = None, platform: str = "roblox", task_type: str = "roblox_visuals"
) -> list[dict[str, Any]]:
    """Resolve the router's shortlist to readable files even outside the invoking project's directory."""
    catalog = _skill_catalog()
    skills = {skill["id"]: skill for skill in catalog["skills"]}
    task = {"query": query, "genre": genre, "platform": platform, "task_type": task_type}
    selected = select_skills(task, catalog=catalog)["selected"]
    # A long brief can fill every slot with other domains. In that case route
    # just the declared task so its specialist and prerequisites stay together.
    if not any(task_type in skills[item["id"]]["task_types"] for item in selected):
        selected = select_skills({**task, "query": ""}, catalog=catalog)["selected"]
    return [
        {
            "id": item["id"],
            "path": str(REPO_ROOT / skills[item["id"]]["path"]),
            "summary": skills[item["id"]]["summary"],
            "score": item["score"],
            "why": item["reasons"],
        }
        for item in selected
    ]


def list_domains() -> list[dict[str, Any]]:
    """Return a concise overview of all 10 production domains."""
    return [
        {
            "domain": key,
            "title": DOMAIN_INTELLIGENCE[key]["title"],
            "purpose": DOMAIN_INTELLIGENCE[key]["purpose"],
            "evaluator": DOMAIN_INTELLIGENCE[key]["evaluator"],
            "required_spec_fields": DOMAIN_INTELLIGENCE[key]["required_spec_fields"],
        }
        for key in PRODUCTION_DOMAINS
    ]


def get_domain_intelligence(
    domain: str,
    *,
    style: str | None = None,
    genre: str | None = None,
    query: str | None = None,
) -> dict[str, Any]:
    """Return actionable rules, constraints, playbooks, matched skills, and style budgets for a domain."""
    if domain not in DOMAIN_INTELLIGENCE:
        raise ValueError(f"Unknown production domain '{domain}'. Valid: {list(PRODUCTION_DOMAINS)}")
    spec = dict(DOMAIN_INTELLIGENCE[domain])
    result: dict[str, Any] = {
        "domain": domain,
        **spec,
        "roblox_engine_metrics": dict(ROBLOX_ENGINE_METRICS),
    }
    if domain in ("mesh_prop", "character_mob", "material_texture"):
        result["craft_standards"] = {
            "core": craft.CORE,
            "categories": craft.CATEGORIES,
            "directions": craft.DIRECTIONS,
        }
    if domain == "vfx_particles":
        from .vfx_sequence_constructor import VFX_SEQUENCE_ARCHETYPES, VFX_SEQUENCE_SPEC_SCHEMA

        result["vfx_sequence_spec_schema"] = VFX_SEQUENCE_SPEC_SCHEMA
        result["vfx_sequence_archetypes"] = list(VFX_SEQUENCE_ARCHETYPES)
    if style:
        prof = get_style_profile(style)
        result["style_profile"] = {
            "id": style,
            "name": prof["label"],
            "lighting_mood": prof["mood"],
            "vfx_palette": prof.get("vfx_palette"),
            "perf_budget": prof.get("perf_budget"),
        }
    skill_query = query or f"{domain.replace('_', ' ')} {spec['title']} roblox"
    result["matched_skills"] = _select_repo_skills(skill_query, genre=genre, task_type=_ROUTER_TASK_TYPES[domain])
    return result


def prescribe_fixes(domain: str, defect_codes: list[str]) -> list[dict[str, str]]:
    """Map concrete defect codes from an evaluator to exact corrective operations."""
    if domain not in DOMAIN_INTELLIGENCE:
        raise ValueError(f"Unknown production domain '{domain}'")
    playbook = DOMAIN_INTELLIGENCE[domain]["corrective_playbook"]
    out: list[dict[str, str]] = []
    seen: set[str] = set()
    for code in defect_codes:
        if code in seen:
            continue
        seen.add(code)
        action = playbook.get(
            code,
            f"Inspect `{code}` defect details, repair the root cause in source/geometry/script, and re-run evaluation.",
        )
        out.append({"defect": code, "corrective_action": action})
    return out


def available_styles() -> list[str]:
    return sorted(STYLE_PROFILES)
