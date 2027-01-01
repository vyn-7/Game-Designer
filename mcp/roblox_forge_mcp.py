#!/usr/bin/env python3
"""Research-optimized zero-API-key stdio MCP server for AI-driven 3D Monsters, NPCs, Maps, Sprites, VFX & Roblox Forge.

Designed directly around 2024-2026 empirical agent-tool & technical-art research (SceneCraft,
BlenderGym, LL3M, Dead Cells 3D-to-2D pipeline, Valve TF2 silhouette hierarchy, Blender 4.5
Remesh/Skin/Solidify modifiers, Anthropic MCP guidance, and MCP 2025-03-26 spec):
  - ZERO external API keys: the user's own AI harness drives local Blender 4.5 + free CC0
    studio libraries (Poly Haven + ambientCG) + 14 cohesive game styles + Luau kits + audits.
  - 7 consolidated tools:
      1. forge_cc0     : search / fetch_pbr / fetch_model / fetch_style (14 styles, Poly Haven + ambientCG)
      2. forge_blender : run_script (forge_bpy monsters/NPCs/objects/maps + apply_style + LOD1) /
                         sculpt_preset / kitbash / render_preview / render_sprite (3D-to-2D pixel/cel/iso + normal sheets!) /
                         optimize_roblox
      3. forge_vfx     : render_blender_vfx (9 presets x 10 palettes, bloom & pixel-art!) / gen_flipbook_pack
      4. forge_project : doctor / list_styles (14 rich styles) / init_roblox / get_studio_inspect
      5. forge_audit   : deterministic static Luau/Rojo + live StudioInspect JSON craft gate
      6. forge_recipe  : list (filter by monster|npc|object|map) / get across 12 studio cookbook recipes
      7. forge_production : plan, construct, evaluate, revise and verify tracked runs
  - Native multimodal ImageContent ({type: "image", data: base64, mimeType: "image/png"}) returned
    inline on every 3D/Sprite/PBR/VFX render so multimodal agents visually self-critique immediately.
  - Full MCP primitives: InitializeResult.instructions + 7 Resources + 4 Prompts.
"""

from __future__ import annotations

import base64
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp import craft_workflow
from toolkit.blender_bridge import blender_version, find_blender
from toolkit.blender_forge import (
    BLENDER_SCULPT_PRESETS,
    convert_gltf_to_roblox_glb,
    kitbash_assets_in_blender,
    render_mesh_contact_sheet,
    render_mesh_preview,
    run_custom_blender_script,
    sculpt_mesh_in_blender,
    upgrade_mesh_hero,
)
from toolkit.audio_forge import SFX_NAMES, generate_sfx_pack
from toolkit.engine_scaffold import ENGINES, init_engine_project
from toolkit.scene_assembler import SCENE_TEMPLATES, build_scene
from toolkit.ui_forge import generate_ui_kit, render_inventory_icon
from toolkit.visual_qa import grade_visual_artifact
from toolkit.blender_vfx import BLENDER_VFX_PRESETS, render_blender_vfx
from toolkit.vfx_sequence_constructor import (
    VFX_SEQUENCE_ARCHETYPES,
    VFX_SEQUENCE_SPEC_SCHEMA,
    build_amber_fault_spec,
    construct_vfx_sequence,
)
from toolkit.cc0_library import (
    STYLE_CC0_CURATION,
    fetch_ambientcg_pbr,
    fetch_polyhaven_model,
    fetch_polyhaven_pbr,
    fetch_style_cc0_pack,
    search_ambientcg,
    search_polyhaven,
)
from toolkit.character_library import (
    fetch_character,
    fetch_quaternius_model,
    list_character_animations,
    search_characters,
    search_quaternius,
)
from toolkit.cli import LIGHTING_MOODS
from toolkit.pbr_generator import PBR_PRESETS
from toolkit.mesh_catalog import CATEGORIES, DESIGNS
from toolkit.mesh_generator import MESH_PRESETS, generate_mesh_asset, list_meshes, resolve_mesh_presets
from toolkit.mob_forge import HERO_PROPS, MOB_PRESETS, generate_mob_asset, list_mob_presets
from toolkit.nature_forge import (
    NATURE_ART_STYLES,
    NATURE_PRESETS,
    generate_nature_asset,
    generate_nature_variants,
    list_nature_presets,
)
from toolkit.domain_refiners import refine_audio_wav, refine_vfx_flipbook
from toolkit.gameplay_constructor import (
    GAMEPLAY_ARCHETYPES,
    GAMEPLAY_SPEC_EXAMPLE,
    GAMEPLAY_SPEC_SCHEMA,
    construct_gameplay_module,
)
from toolkit.map_constructor import MAP_ARCHETYPES, MAP_SPEC_EXAMPLE, MAP_SPEC_SCHEMA, construct_map_layout
from toolkit.production_assembler import assemble_production_run, sync_assembled_to_studio
from toolkit.production_intelligence import (
    COMBAT_POSE_GUIDE, PRODUCTION_DOMAINS, ROBLOX_ENGINE_METRICS, UI_LAYOUT_GUIDE,
    get_domain_intelligence, list_domains,
)
from toolkit.production_orchestrator import (
    approve_task,
    compare_revisions,
    evaluate_task,
    get_run_status,
    get_task_context,
    init_production_run,
    record_studio_verification,
    search_project_references,
    set_cross_domain_contracts,
)
from toolkit.production_planner import build_production_plan
from toolkit.production_refiner import REFINER_OPERATIONS, refine_3d_asset
from toolkit.providers import discover_providers, invoke_custom_provider, select_provider
from toolkit.rig_forge import RIG_CLIPS, auto_rig_character_glb
from toolkit.ui_constructor import UI_ARCHETYPES, UI_SPEC_EXAMPLE, UI_SPEC_SCHEMA, construct_ui_module
from toolkit.vertical_slice import VERTICAL_SLICE_PRESETS, build_vertical_slice
from toolkit.visual_critique import VISUAL_CRITIQUE_RUBRICS, build_visual_critique_sheet, record_visual_critique, visual_rubric
from toolkit.recipes import get_recipe, list_recipes
from toolkit.roblox_auditor import run_roblox_audit
from toolkit.roblox_cloud import upload_roblox_assets
from toolkit.roblox_rbxlx import ROBLOX_BIOMES, ROBLOX_GENRES, export_rbxlx_place, export_rbxmx_model
from toolkit.roblox_scaffold import ROBLOX_KIT_DIR, init_roblox_project
from toolkit.sprite_forge import SPRITE_MODES, render_sprite_sheet
from toolkit.style_profiles import STYLE_PROFILES
from toolkit.vfx_generator import VFX_PALETTES, generate_vfx_pack
from toolkit.world_forge import WORLD_PRESETS, generate_world_asset, list_world_presets

SERVER_INFO = {"name": "game-forge", "version": "0.8.0"}
PROTOCOL_VERSION = "2024-11-05"

SERVER_INSTRUCTIONS = (
    "For Roblox requests start with forge_production(action='init_run', request=..., run_dir=<new project path>) "
    "or plan for read-only work. Inspect existing project assets and scripts first. Carry the project's art direction, "
    "materials, scale and player decisions across domains. Follow execution_waves and set_contracts before building. "
    "Use status with run_dir and task_id for the current brief, dependencies, matched skills and construction schema. "
    "Author custom UI, map and gameplay specs for the brief. Use presets as starting points only. "
    "Use forge_blender for bespoke meshes, forge_cc0 for sourced assets and forge_vfx for flipbooks. "
    "For combat VFX, author vfx_spec, call forge_production(action='construct_vfx_sequence', archetype='custom') "
    "and evaluate the output directory. Always inspect motion on R15 and R6, including transitions. "
    "For UI, check type hierarchy, text fit and interaction feedback on phone and desktop by default. "
    "Evaluate every artifact. Repair defects and re-evaluate. Inspect actual renders with visual_critique, "
    "record_critique with observations, and compare_revisions after changes. Static checks alone cannot establish appearance. "
    "Verify UI via studio_verify_ui and meshes via craft_studio_verify with playtest. "
    "Report missing evidence. Never invent human approval or publish automatically.\n"
    + craft_workflow.START
)

FORGE_BPY_QUICKREF = """# `forge_bpy` Studio Modeling, Real PBR, Organic Welding, Cycles AO & BVH Audit Engine (pre-loaded as `forge`)

Available inside `forge_blender(action="run_script", code=...)` alongside `bpy`, `bmesh`, `math`, `mathutils`, `OUT_DIR`, `OUT_GLB`, `OUT_OBJ`:

## Realism, glTF PBR Packing, Organic Welding, Cycles AO & Contact Audit (USE THESE!)
- `forge.pbr_mat(name, preset, uv_scale=2.0, tint_hex=None, size=512)` — REAL glTF-packable 512px PNG PBR maps (`forged_damascus_steel`, `woven_crimson_cloth`, `worn_brown_leather`, `obsidian_dragon_scales`, `carved_bone_horn`, `woven_bamboo_straw`, `glazed_pagoda_tile`, `stone_masonry`, `aged_timber`, `aged_brass`, `scifi_hex_panel`, `lush_stylized_grass`, `mossy_cobblestone`, `carved_obsidian_rune`, + 18 more!). Never rely on procedural noise-only `forge.mat` for realistic assets (glTF drops procedural nodes!).
- `forge.mat_from_pbr_dir(name, pbr_dir, uv_scale=1.0)` — wires downloaded Poly Haven / ambientCG `albedo/normal/roughness/metalness` PNGs.
- `forge.weld_organic(objs, name='SculptedBody', voxel_size=0.032, smooth_iters=6, sculpt_detail=0.014, target_tris=4200, material=None)` — VOXEL Remesh + Smooth + organic Displace + Decimate + Smart UVs fusing separate monster body parts into ONE seamless continuous sculpted mesh!
- `forge.bake_ao_vertex_dirt(strength=0.45, samples=10)` — headless Cycles CPU Ambient Occlusion baked directly into glTF-compatible `ForgeAO` vertex colors (`COLOR_0`) for grounded crevices under hats, collars, pauldrons, armor seams & roofs!
- `forge.audit_geometry(max_gap=0.04)` — automated 3D BVH contact checker run inside `finish_and_export()`, catching floating hats/shields/spines (`floating_parts`) and untextured plastic materials (`untextured_materials`).

## Core & Hard-Surface Helpers
- `forge.mat(name, color_rgb, roughness=0.55, metallic=0.0, emission=None, emission_strength=0.0)` — use for glowing emissives (`emission_strength > 0`) or flat cartoon/cel overrides.
- `forge.bevel_box(name, loc, size, rot_deg=(0,0,0), bevel_w=0.03, segs=2, material=None)`
- `forge.lathe(name, profile=[(r, z), ...], segs=24, loc=(0,0,0), rot_deg=(0,0,0), cap_ends=True, material=None)` (IMPORTANT: define `z` relative to `0` when using `rot_deg`, and place via `loc`, so tilted hats/helmets pivot around their own crown!)
- `forge.kite_shield(name, loc, width=0.48, height=0.78, thickness=0.05, curve_depth=0.05, rot_deg=(0,0,0), material=None, trim_mat=None)` — curved beveled heater shield with rim & boss.
- `forge.sweep_beam`, `forge.tube`, `forge.fluted_column`, `forge.sculpt_rock`, `forge.crystal_spire`, `forge.foliage_frond`, `forge.boolean_cut`, `forge.import_asset`

## Monster, Creature & NPC Anatomy Helpers
- `forge.sculpt_torso`, `forge.articulated_limb(joint_ball=False when welding!)`, `forge.sculpt_head(kind='humanoid'|'helmet'|'hood'|'beast'|'mech')`, `forge.horn_pair`, `forge.wing_pair(wing_kind='bat'|'mech')`, `forge.tail`, `forge.cape`, `forge.skin_skeleton`

## Modular Map & Architecture Helpers (Grid-Snapped)
- `forge.arched_wall`, `forge.modular_stairs`, `forge.gable_roof(eave_curl>0 for pagoda!)`, `forge.fortress_tower`, `forge.terrain_patch`

## Style Transform & Performance-Budgeted LOD Export
- `forge.apply_style('voxel_craft'|'pixel_3d_hd2d'|'anime_action'|'cel_cartoon'|'lowpoly_vibrant'|'retro_psx_horror', outline_thickness=0.018, voxel_depth=5)`
- `forge.finish_and_export(OUT_GLB, OUT_OBJ, role='prop'|'npc'|'monster'|'map_chunk'|'hero', export_lod=True)` — runs BVH `geometry_audit`, auto-grounds Z=0, enforces role budgets, exports optional `*_lod1.glb`, and reports `perf_grade`!
"""

TOOLS: list[dict[str, Any]] = [
    {
        "name": "forge_production",
        "description": "Start Roblox work here. Use plan for a dependency graph and next_call, or init_run with a new run_dir to start tracking revisions. Both return per-task mcp_calls templates for construction and evaluation. Use status with run_dir and task_id for one task, its design constraints, custom specs and outstanding reviews. Set shared names with set_contracts, fix defects and evaluate again. Use intelligence for domain constraints, select_provider for backend ranking, and studio_verify_ui or studio_verify_feature for live checks.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "plan",
                        "intelligence",
                        "providers",
                        "select_provider",
                        "invoke_provider",
                        "init_run",
                        "set_contracts",
                        "construct_ui",
                        "construct_gameplay",
                        "construct_map",
                        "construct_vfx_sequence",
                        "build_vertical_slice",
                        "evaluate",
                        "verify_weapon_swing",
                        "refine_3d",
                        "refine_audio",
                        "refine_vfx",
                        "auto_rig",
                        "visual_critique",
                        "record_critique",
                        "compare_revisions",
                        "assemble",
                        "studio_sync",
                        "status",
                        "studio_verify_ui",
                        "studio_verify_feature",
                        "approve_task",
                        "search_references",
                    ],
                },
                "request": {"type": "string", "description": "Natural-language game or feature request for `plan` or `init_run`."},
                "domain": {"type": "string", "enum": list(PRODUCTION_DOMAINS), "description": "Target production domain for `intelligence`, `select_provider`, or `search_references`."},
                "skill_id": {"type": "string", "description": "Pass a matched skill ID to intelligence to read its packaged guide directly."},
                "domains": {"type": "array", "items": {"type": "string", "enum": list(PRODUCTION_DOMAINS)}, "description": "Optional explicit domain subset for `plan`/`init_run`."},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES)},
                "genre": {"type": "string"},
                "device": {"type": "string", "enum": ["mobile", "desktop", "console"], "default": "mobile"},
                "camera_m": {"type": "number"},
                "allow_paid_external": {"type": "boolean", "default": False},
                "needs_rigged_deformation": {"type": "boolean", "default": False},
                "run_dir": {"type": "string", "description": "Directory for persistent Production Run workspace (`plan.json`, `run.json`, revisions)."},
                "task_id": {"type": "string", "description": "Task ID from `plan.json` (e.g. `T01_gui_ui`, `T02_gameplay_system`)."},
                "artifact_path": {"type": "string", "description": "Primary artifact path (.luau, .glb, .png, .wav, .rbxlx, manifest/studio_dump .json, or project dir)."},
                "secondary_path": {"type": "string", "description": "Optional paired artifact (e.g. VFX script + flipbook PNG, or WAV + Sound script)."},
                "out_dir": {"type": "string", "description": "Output directory for `studio_verify_ui` captures."},
                "playtest": {"type": "boolean", "default": True, "description": "For `studio_verify_ui`: mount inside live Play Client PlayerGui (default true) or Edit StarterGui (false)."},
                "studio_mcp": {"type": "string", "description": "Optional explicit path to local Roblox Studio MCP binary."},
                "is_looping": {"type": "boolean", "default": False, "description": "For `audio_ambience` evaluation: enable loop seam click detection."},
                "require_skinned": {"type": "boolean", "default": False, "description": "For `rig_animation` evaluation: require glTF skins/bone rig."},
                "required_remotes": {"type": "array", "items": {"type": "string"}},
                "required_ui_signals": {"type": "array", "items": {"type": "string"}},
                "required_assets": {"type": "array", "items": {"type": "string"}},
                "operations": {"type": "array", "items": {"type": "string", "enum": list(REFINER_OPERATIONS)}, "description": "Optional explicit surgical Blender operations for `refine_3d` (defaults to auto-selecting from evaluator defects)."},
                "target_tris": {"type": "integer", "default": 4500, "description": "Target Roblox triangle budget for `refine_3d`."},
                "export_lod1": {"type": "boolean", "default": False, "description": "For `refine_3d`: also emit a ~38% triangle LOD1 GLB."},
                "rev_a": {"type": "string", "description": "Optional baseline revision_id for `compare_revisions`."},
                "rev_b": {"type": "string", "description": "Optional target revision_id for `compare_revisions`."},
                "server_script": {"type": "string", "description": "Server .luau script path for `studio_verify_feature`."},
                "client_script": {"type": "string", "description": "Client .luau script path for `studio_verify_feature`."},
                "bundle_name": {"type": "string", "default": "GameForgeFeatureVerify"},
                "provider_id": {"type": "string", "description": "Custom provider ID from `.game-forge/providers.json` for `invoke_provider`."},
                "asset_name": {"type": "string", "default": "generated_asset"},
                "archetype": {"type": "string", "enum": sorted(set(UI_ARCHETYPES) | set(GAMEPLAY_ARCHETYPES) | set(MAP_ARCHETYPES) | set(VFX_SEQUENCE_ARCHETYPES) | {"custom"}), "description": "Archetype for `construct_ui`, `construct_gameplay`, `construct_map`, or `construct_vfx_sequence`."},
                "vfx_spec": {"type": "object", "description": "Custom construct_vfx_sequence timeline with casterAnimation, homingBlasts, targetReactions, meshes, animeSmoke, whips, surfaces, bursts, shards, lights and impactFrames. See vfx_spec.schema in task status or vfx_particles intelligence."},
                "ui_spec": {"type": "object", "description": "Agent-authored responsive UI for construct_ui, archetype custom. Get the schema and example via intelligence(domain=gui_ui) or task status."},
                "map_spec": {"type": "object", "description": "Agent-authored layout and model placements for construct_map, archetype custom. See intelligence(domain=map_environment) or task status."},
                "gameplay_spec": {"type": "object", "description": "Agent-authored server-authoritative state, remotes, tick rules and DataStore persistence for construct_gameplay, archetype custom. See intelligence(domain=gameplay_system) or task status."},
                "slice_preset": {"type": "string", "description": f"Named vertical slice preset ({', '.join(VERTICAL_SLICE_PRESETS)}) or free-text request for `build_vertical_slice`."},
                "title": {"type": "string", "description": "Title heading for `construct_ui` or `visual_critique`."},
                "clips": {"type": "array", "items": {"type": "string", "enum": list(RIG_CLIPS)}, "description": "Animation clips to bake in `auto_rig`."},
                "rubric_kind": {"type": "string", "enum": list(VISUAL_CRITIQUE_RUBRICS), "default": "3d_asset"},
                "clay_path": {"type": "string", "description": "Optional neutral clay PNG for `visual_critique`."},
                "checks": {"type": "array", "items": {"type": "object", "required": ["criterion", "passed", "observation"], "properties": {
                    "criterion": {"type": "string"}, "passed": {"type": "boolean"}, "observation": {"type": "string"},
                }}, "description": "Observed criteria from visual_critique. Supply the sheet as artifact_path with record_critique."},
                "project_name": {"type": "string"},
                "allow_partial": {"type": "boolean", "default": False},
                "export_rbxlx": {"type": "boolean", "default": True},
                "assembled_dir": {"type": "string", "description": "Output directory from `assemble` for `studio_sync`."},
                "notes": {"type": "string"},
                "arm_node_name": {"type": "string", "default": "Part_ArmR", "description": "Articulated weapon/arm glTF node prefix for `verify_weapon_swing`."},
                "torso_node_name": {"type": "string", "default": "Part_Torso", "description": "Torso glTF node prefix for `verify_weapon_swing`."},
                "keyframes": {"type": "array", "items": {"type": "object"}, "description": "Swing keyframes (`label`, `torso_yaw_deg`, `torso_pitch_deg`, `arm_x_deg`, `arm_y_deg`, `arm_z_deg`) for `verify_weapon_swing`."},
                "strike_zone_z_min": {"type": "number", "default": 3.5, "description": "Minimum forward (+Z studs) blade reach required at impact for `verify_weapon_swing`."},
                "reviewer": {"type": "string", "description": "Named human reviewer for `approve_task`."},
                "observation": {"type": "string", "description": "Human review observation for `approve_task`."},
                "reference_dir": {"type": "string", "description": "Directory storing accepted cross-domain project references."},
                "review_dir": {"type": "string", "description": "Optional craft review archive for approved 3D references."},
            },
            "required": ["action"],
        },
    },
    {
        "name": "forge_cc0",
        "description": "Search & download FREE zero-API-key real studio 3D libraries: OpenGame Character DB (2,375 artist-sculpted, Mixamo-rigged NPCs/knights/monsters/bosses + 168 animations across 15 styles), Quaternius CC0 (1,545 modular buildings/dungeons/props), Poly Haven (878+ PBR scans, 522+ props), and ambientCG (2,000+ PBR) — auto-decimated <=9,500 tris with inline 3-panel preview.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "search",
                        "fetch_pbr",
                        "fetch_model",
                        "fetch_style",
                        "search_characters",
                        "fetch_character",
                        "list_animations",
                        "search_quaternius",
                        "fetch_quaternius",
                    ],
                },
                "query": {"type": "string", "description": "Search query for search / search_characters / list_animations / search_quaternius."},
                "type": {"type": "string", "enum": ["textures", "models", "hdris"], "default": "textures"},
                "provider": {"type": "string", "enum": ["polyhaven", "ambientcg", "all"], "default": "polyhaven"},
                "asset_id": {"type": "string", "description": "ID for fetch_pbr, fetch_model, fetch_character, or fetch_quaternius."},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "description": "For action='fetch_style'."},
                "char_style": {"type": "string", "description": "Optional OpenGame art-style filter (e.g. 'Photoreal', 'Painterly', 'Stylized', 'Anime', 'Creature')."},
                "role": {"type": "string", "description": "Optional OpenGame role filter (e.g. 'Knight', 'Boss', 'Monster', 'Merchant', 'Guard')."},
                "genre": {"type": "string", "description": "Optional OpenGame genre filter (e.g. 'Dark fantasy', 'Horror', 'Sci-fi')."},
                "pack": {"type": "string", "description": "Optional Quaternius pack name filter."},
                "closeup": {"type": "boolean", "default": True, "description": "Render 3-panel Hero + Head/Seam Close-Up + Reverse sheet for characters."},
                "out_dir": {"type": "string"},
                "resolution": {"type": "string", "default": "1k"},
                "size": {"type": "integer", "default": 1024},
                "stylize": {"type": "string", "enum": ["anime", "painterly", "horror", "pixel"]},
                "max_tris": {"type": "integer", "default": 9500},
                "limit": {"type": "integer", "default": 10},
            },
            "required": ["action"],
        },
    },
    {
        "name": "forge_blender",
        "description": "Build 37 Studio-Craft Blender 4.5 assets: organic trees with falling leaves/variants/styles (`list_nature`, `generate_nature`), Desert biome/buildings/gameplay props (`list_world`, `generate_world`), Metaball-sculpted Hero Mobs/NPCs/chest/turret (`list_mobs`, `generate_mob`), bespoke `run_script`, 1,012 procedural presets (`list_meshes`, `generate_mesh`), 3D scenes (`build_scene`), icons, sprites, or Roblox optimization.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list_nature", "generate_nature", "list_world", "generate_world", "list_mobs", "generate_mob", "run_script", "list_meshes", "generate_mesh", "build_scene", "upgrade_mesh", "render_icon", "sculpt_preset", "kitbash", "render_preview", "render_sprite", "optimize_roblox"]},
                "variants": {"type": "integer", "default": 1, "description": "For generate_nature: generate N unique seeded tree silhouettes (1-8)."},
                "art_style": {"type": "string", "enum": list(NATURE_ART_STYLES), "default": "realistic", "description": "For generate_nature: realistic, anime, stylized, or voxel."},
                "template": {"type": "string", "enum": sorted(SCENE_TEMPLATES), "description": "For action='build_scene': combat_arena, dungeon_room, town_square, or outpost_fort."},
                "icon_size": {"type": "integer", "default": 256, "description": "For action='render_icon': output icon pixel resolution."},
                "pixelate": {"type": "boolean", "default": False, "description": "For action='render_icon': apply crisp pixel-art quantization."},
                "code": {"type": "string", "description": "For action='run_script': Python code using pre-loaded `forge` helpers."},
                "preset": {"type": "string", "description": "For generate_mesh use an ID from list_meshes, 'style:<name>' (optionally narrowed by category), or 'all'. For sculpt_preset use blender_sculpt_presets from doctor."},
                "presets": {"type": "array", "items": {"type": "string"}, "description": "Optional list of preset IDs for batch generate_mesh."},
                "category": {"type": "string", "enum": ["classic", "nature_trees", "desert_biome", "buildings_props", "roblox_essentials", *CATEGORIES], "description": "Category filter for list_meshes, list_nature, list_world, or batch generate_mesh."},
                "query": {"type": "string", "description": "Optional search words for list_meshes, e.g. windmill."},
                "parts": {"type": "array", "description": "For action='kitbash': list of {path, loc, rot_deg, scale}.", "items": {"type": "object"}},
                "pbr_override_dir": {"type": "string"},
                "mesh_path": {"type": "string", "description": "Input mesh for render_preview, render_sprite, or optimize_roblox."},
                "out_dir": {"type": "string"},
                "asset_name": {"type": "string", "default": "custom_asset"},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "description": "Filter list_meshes, preview lighting for render_preview and auto-stylize pipeline for run_script (e.g. voxel_craft, anime_action, cel_cartoon, lowpoly_vibrant, retro_psx_horror)."},
                "role": {"type": "string", "enum": ["prop", "npc", "monster", "map_chunk", "hero"], "default": "hero"},
                "export_lod": {"type": "boolean", "default": False, "description": "Also export a 30%-tri *_lod1.glb for distance LOD performance."},
                "sprite_mode": {"type": "string", "enum": list(SPRITE_MODES), "default": "pixel_art"},
                "cell_size": {"type": "integer", "default": 64},
                "directions": {"type": "integer", "enum": [4, 8], "default": 4},
                "export_normal_sheet": {"type": "boolean", "default": True},
                "scale": {"type": "number", "default": 1.0},
                "max_tris": {"type": "integer"},
                "closeup": {"type": "boolean", "default": False, "description": "For render_preview: render 3-panel Hero + Detail Close-Up + Reverse sheet."},
                "make_preview": {"type": "boolean", "default": True, "description": "Render an inline PNG preview (defaults to False on offline generate_mesh unless explicitly set True)."},
            },
            "required": ["action"],
        },
    },
    {
        "name": "forge_vfx",
        "description": "Render real 3D Blender EEVEE Next Shader + Optical Bloom VFX sprites, pixel-art explosions, lightning strikes, impact smoke & ground crack decals (`render_blender_vfx`, 9 presets x 10 palettes) or fast offline 12-asset flipbook packs (`gen_flipbook_pack`), returning a dark-staged preview inline.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["render_blender_vfx", "gen_flipbook_pack"]},
                "preset": {"type": "string", "enum": sorted(BLENDER_VFX_PRESETS), "description": "For action='render_blender_vfx'."},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "description": "Default palette and, for gen_flipbook_pack, spell, slash and shockwave shapes."},
                "palette": {"type": "string", "enum": sorted(VFX_PALETTES), "description": "Overrides the style palette. Defaults to fire without a style."},
                "out_dir": {"type": "string"},
                "size": {"type": "integer", "default": 512},
            },
            "required": ["action", "out_dir"],
        },
    },
    {
        "name": "forge_project",
        "description": "Inspect capabilities (`doctor`), list 14 styles (`list_styles`), scaffold a Rojo Roblox project + playable genre starter (`init_roblox`), export double-click Roblox Studio `.rbxlx` places (`export_rbxlx`) or `.rbxmx` models (`export_rbxmx`), batch-upload via Roblox Open Cloud (`upload_roblox`), scaffold Three.js/Godot/Unity starters (`init_engine`), generate 9-slice 2D UI kits (`gen_ui_kit`), synthesize procedural `.wav` SFX packs (`gen_sfx_pack`), or return `StudioInspect.luau` (`get_studio_inspect`).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["doctor", "list_styles", "init_roblox", "export_rbxlx", "export_rbxmx", "upload_roblox", "init_engine", "gen_ui_kit", "gen_sfx_pack", "get_studio_inspect"]},
                "engine": {"type": "string", "enum": list(ENGINES), "description": "For action='init_engine': threejs, godot, or unity."},
                "genre": {"type": "string", "enum": sorted(ROBLOX_GENRES), "description": "Optional playable Roblox genre starter (arena_shooter, dungeon_rpg, survival_horror, town_sim)."},
                "biome": {"type": "string", "enum": sorted(ROBLOX_BIOMES), "description": "Optional Smooth Terrain biome (sakura_shrine, alpine_trail, desert_oasis, medieval_dock)."},
                "template": {"type": "string", "enum": sorted(SCENE_TEMPLATES), "description": "Optional scene template override for export_rbxlx."},
                "preset": {"type": "string", "description": "For action='export_rbxmx': preset ID from list_meshes."},
                "assets_dir": {"type": "string", "description": "For action='upload_roblox': directory containing generated meshes/vfx/ui/audio."},
                "dry_run": {"type": "boolean", "default": True, "description": "For action='upload_roblox': preview uploads & emit AssetRegistry.luau without network calls."},
                "out_dir": {"type": "string", "description": "Output directory (or .rbxlx/.rbxmx file path) for scaffold/export actions."},
                "name": {"type": "string", "default": "RobloxForgeGame"},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "default": "dark_fantasy"},
                "max_meshes": {"type": "integer", "default": 12, "description": "For init_engine: number of starter meshes to export."},
                "source": {"type": "string", "enum": ["auto", "cc0", "blender", "offline"], "default": "auto"},
                "mood": {"type": "string", "enum": list(LIGHTING_MOODS)},
                "vfx_palette": {"type": "string", "enum": sorted(VFX_PALETTES)},
                "size": {"type": "integer", "default": 512},
                "with_assets": {"type": "boolean", "default": True},
            },
            "required": ["action"],
        },
    },
    {
        "name": "forge_audit",
        "description": "Check a Roblox project, Studio dump, render or GLB. " + craft_workflow.START,
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {"type": "string"},
                "studio_dump": {"type": "string"},
                "image_path": {"type": "string", "description": "Optional PNG render/icon/sprite path for automated visual QA grading."},
                **craft_workflow.PROPERTIES,
                "transparent_expected": {"type": "boolean", "default": False},
                "strict": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "forge_recipe",
        "description": "Browse (`list`, optional `category`: monster|npc|object|map) or load (`get`) any of 12 copy-adaptable `forge_bpy` studio cookbook scripts (abyss demon boss, crystal golem, voxel drake, paladin knight, shrine merchant, mecha trooper, katana, chest, turret, fortress gatehouse, pagoda shrine, CC0 kitbash).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "get"]},
                "category": {"type": "string", "enum": ["monster", "npc", "object", "map"]},
                "recipe_id": {"type": "string", "enum": [r["id"] for r in list_recipes()]},
            },
            "required": ["action"],
        },
    },
]

RESOURCES: list[dict[str, Any]] = [
    {"uri": craft_workflow.GUIDE_URI, "name": "3D asset review workflow",
     "description": "Brief, example tool calls, review criteria and Studio evidence.",
     "mimeType": "application/json"},
    {
        "uri": "forge://api/forge_bpy",
        "name": "forge_bpy Studio Modeling, Anatomy, Maps & Style API Reference",
        "description": "Concise helper API pre-loaded as `forge` inside `forge_blender(action='run_script')`.",
        "mimeType": "text/markdown",
    },
    {
        "uri": "forge://styles/catalog",
        "name": "14 Cohesive Game Visual Style Profiles",
        "description": "JSON catalog of all 14 styles, 18 lighting moods, 10 VFX palettes, anatomy/map/sprite guides, performance budgets & CC0 IDs.",
        "mimeType": "application/json",
    },
    {
        "uri": "forge://recipes/list",
        "name": "12 forge_bpy Monster, NPC, Object & Map Recipes",
        "description": "Available copy-adaptable Blender modeling & kitbashing recipes grouped by category.",
        "mimeType": "application/json",
    },
    {
        "uri": "forge://kits/studio-inspect",
        "name": "StudioInspect.luau",
        "description": "Roblox Studio MCP `execute_luau` telemetry and multi-angle camera bookmark script.",
        "mimeType": "text/plain",
    },
    {
        "uri": "forge://production/playbook",
        "name": "Game-Forge Production Intelligence & Provider Playbook",
        "description": "Structured JSON overview of all 10 game-production domains, Roblox engine metrics, and discovered local/external providers.",
        "mimeType": "application/json",
    },
    {
        "uri": "forge://kits/studio-preview",
        "name": "StudioPreview.luau",
        "description": "Local Roblox Studio Play-client EditableMesh + EditableImage + SurfaceAppearance GLB preview runtime.",
        "mimeType": "text/plain",
    },
]

PROMPTS: list[dict[str, Any]] = [
    {
        "name": "forge_produce_feature",
        "description": "Production-centric end-to-end Roblox feature/game workflow: Plan DAG -> Specify -> Select Providers -> Construct -> Evaluate & Revise -> Live Roblox Studio Verification.",
        "arguments": [
            {"name": "request", "description": "What Roblox game, mechanic, creature, UI, VFX, or integrated feature to build.", "required": True},
            {"name": "style", "description": "Optional art style from the 14 Forge profiles.", "required": False},
            {"name": "run_dir", "description": "Workspace directory to track plan.json, run.json, and revisions.", "required": False},
        ],
    },
    {
        "name": "forge_hero_asset",
        "description": "Guided Plan -> CC0/Blender forge_bpy Monster/NPC/Object/Map Build -> Visual Critique -> Style/LOD Export (+ optional 2D Sprite Sheet).",
        "arguments": [
            {"name": "asset_description", "description": "What 3D monster, NPC, prop, or map piece to build.", "required": True},
            {"name": "style", "description": "One of the 14 Forge styles (e.g. dark_fantasy, voxel_craft, anime_action, cel_cartoon, mecha_scifi).", "required": False},
            {"name": "category", "description": "monster | npc | object | map", "required": False},
        ],
    },
    {
        "name": "forge_vfx_suite",
        "description": "Author a custom Roblox combat timeline or render an individual VFX texture with Blender.",
        "arguments": [
            {"name": "theme", "description": "Combat or magic VFX theme.", "required": True},
            {"name": "palette", "description": "fire|arcane|frost|void|gold|poison|sakura|cyber|jade|crimson", "required": False},
        ],
    },
    {
        "name": "forge_roblox_scene",
        "description": "End-to-end Roblox Studio map/scene build combining real CC0 PBR/models, modular map chunks, monsters/NPCs, LightingRig/StyleKit/VfxKit, and forge_audit.",
        "arguments": [
            {"name": "scene_brief", "description": "Map or environment description.", "required": True},
            {"name": "style", "description": "One of the 14 Forge styles.", "required": False},
        ],
    },
]


def _encode_image_content(img_path: Path) -> dict[str, Any] | None:
    if not img_path.is_file() or img_path.stat().st_size > 4_000_000:
        return None
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return {
        "type": "image",
        "data": b64,
        "mimeType": "image/png",
    }


def _find_preview_path(payload: Any) -> Path | None:
    if not isinstance(payload, dict):
        return None
    for key in ("preview", "file", "sheet"):
        v = payload.get(key)
        if isinstance(v, str) and v.endswith(".png") and Path(v).is_file():
            return Path(v)
    files = payload.get("files")
    if isinstance(files, dict) and isinstance(files.get("preview"), str):
        for base_k in ("out_dir", "glb"):
            base_v = payload.get(base_k)
            if isinstance(base_v, str):
                cand = (Path(base_v).parent if base_k == "glb" else Path(base_v)) / files["preview"]
                if cand.is_file():
                    return cand
    return None


def _wants_combat_vfx(request: str) -> bool:
    """A requested sprite sheet is still a texture, even when intended for combat."""
    if re.search(r"\b(?:flipbooks?|sprite[ -]?sheets?)\b", request, re.I):
        return False
    if re.search(
        r"\b(?:combat|attacks?|abilit(?:y|ies)|slash(?:es)?|combos?|finishers?|homing|"
        r"knockback|shockwaves?|projectiles?|spellcasts?)\b",
        request, re.I,
    ):
        return True
    if re.search(r"\b(?:ambient|campfires?|torches|torch|braziers?)\b", request, re.I):
        return False
    return bool(re.search(
        r"\b(?:vfx (?:sequences?|timelines?|animations?)|(?:anime(?:[ -]style)?|cinematic) (?:smoke|vfx))\b",
        request, re.I,
    ))


def _production_handoff(result: dict[str, Any], args: dict[str, Any]) -> dict[str, Any]:
    """Expose tool-call templates to clients without requiring local CLI access."""
    def call(name: str, action: str, **kwargs: Any) -> dict[str, Any]:
        return {"name": name, "arguments": {"action": action, **kwargs}}

    run_dir = result.get("run_dir", "<new run directory>")
    style = result["context"]["style"]
    if args["action"] == "plan":
        fields = ("request", "style", "genre", "device", "camera_m", "domains", "review_dir", "allow_paid_external")
        options = {key: args[key] for key in fields if key in args}
        result["next_call"] = call("forge_production", "init_run", run_dir=run_dir, **options)
    else:
        result["next_actions"][0] = "Call status with run_dir and task_id for the task brief, project inputs, construction schema and evidence checklist."
        if len(result["tasks"]) > 1:
            result["next_actions"].insert(1, "Declare shared names with forge_production(action='set_contracts', run_dir=..., required_remotes=..., required_ui_signals=..., required_assets=...) before building.")

    result["next_actions"].insert(0, "Replace <placeholders> before calling tools. Use each task's mcp_calls in wave order. Adapt constructor output to the brief before evaluation. For GLBs, follow craft_guide through craft_inspect and all seven craft_view checks.")
    constructors = {
        "gui_ui": ("construct_ui", UI_ARCHETYPES, "<script_path>"),
        "gameplay_system": ("construct_gameplay", GAMEPLAY_ARCHETYPES, "<script_path>"),
        "map_environment": ("construct_map", MAP_ARCHETYPES, "<manifest_path>"),
    }
    # Preserve explicit preset choices when ranking suggests a different backend.
    requested = set(re.findall(r"\bpreset\s+([a-z0-9_]+)", args["request"].lower()))
    presets = {"generate_nature": NATURE_PRESETS, "generate_world": WORLD_PRESETS, "generate_mob": MOB_PRESETS}
    for task in result["tasks"]:
        domain = task["domain"]
        if "run_dir" in result:
            task["details"] = call("forge_production", "status", run_dir=run_dir, task_id=task["id"])
        provider = task.get("provider") or (task.get("selected_provider") or {}).get("id")
        out_dir = str(Path(run_dir) / "artifacts" / task["id"])
        calls = task["mcp_calls"] = []
        artifact = "<asset.glb>"
        if domain in constructors:
            action, choices, artifact = constructors[domain]
            task["archetype_options"] = ["custom", *choices]
            spec_key = {"gui_ui": "ui_spec", "map_environment": "map_spec", "gameplay_system": "gameplay_spec"}[domain]
            options: dict[str, Any] = {spec_key: {}} if domain == "gameplay_system" else {"style": style, spec_key: {}}
            task["design_input"] = f"Author {spec_key} for this request. Read its schema via intelligence or task status."
            if domain == "gui_ui":
                task["design_input"] += " " + UI_LAYOUT_GUIDE
            calls.append(call("forge_production", action, archetype="custom", out_dir=out_dir, **options))
        elif domain == "vfx_particles" and _wants_combat_vfx(args["request"]):
            task["archetype_options"] = ["custom", *VFX_SEQUENCE_ARCHETYPES]
            task["design_input"] = (
                "Author vfx_spec using the schema in task status. Coordinate caster poses, "
                "target hits and smoke timing. Inspect the cast at eye level and from above. "
                + COMBAT_POSE_GUIDE
            )
            calls.append(call("forge_production", "construct_vfx_sequence", archetype="custom", out_dir=out_dir, vfx_spec={}))
            artifact = out_dir
        elif domain == "vfx_particles":
            calls.append(call("forge_vfx", "gen_flipbook_pack", style=style, out_dir=out_dir))
            artifact = "<flipbook.png>"
        elif domain == "audio_ambience":
            calls.append(call("forge_project", "gen_sfx_pack", style=style, out_dir=out_dir))
            artifact = "<sound.wav>"
        elif domain == "integrated_feature":
            artifact = None
        else:
            calls.append(call("forge_audit", "craft_guide"))
            for action, catalog in presets.items():
                for preset in sorted(requested.intersection(catalog)):
                    character = action == "generate_mob" and preset not in HERO_PROPS
                    if domain == ("character_mob" if character else "mesh_prop"):
                        calls.append(call("forge_blender", action, preset=preset, out_dir=out_dir))
            if len(calls) > 1:
                task["evaluation_note"] = "Evaluate each generated GLB separately with this task ID."
            elif domain == "material_texture":
                calls.append(call("forge_cc0", "search", type="textures", query="<material>"))
                calls.append(call("forge_cc0", "fetch_pbr", provider="<result provider>", asset_id="<result id>", out_dir=out_dir))
                artifact = "<model with material applied.glb>"
            elif provider == "cc0_rigged_library":
                if domain == "rig_animation":
                    calls.append(call("forge_cc0", "list_animations", query="<motion>"))
                else:
                    character = domain == "character_mob"
                    calls.append(call("forge_cc0", "search_characters" if character else "search_quaternius", query="<search terms>"))
                    calls.append(call("forge_cc0", "fetch_character" if character else "fetch_quaternius", asset_id="<result id>", out_dir=out_dir))
            elif provider == "blender_forge_bpy":
                role = "prop" if domain == "mesh_prop" else "hero"
                calls.append(call("forge_blender", "run_script", role=role, style=style, code="<custom forge_bpy script>", out_dir=out_dir))
            elif provider == "blender_studio_craft":
                mob = domain == "character_mob"
                calls.append(call("forge_blender", "list_mobs" if mob else "list_world"))
                calls.append(call("forge_blender", "generate_mob" if mob else "generate_world", preset="<preset id>", out_dir=out_dir))
            elif provider == "procedural_mesh_catalog":
                calls.append(call("forge_blender", "list_meshes", query="<prop>"))
                calls.append(call("forge_blender", "generate_mesh", preset="<preset id>", out_dir=out_dir))
        paths = {"artifact_path": artifact} if artifact else {}
        if domain == "map_environment":
            paths["secondary_path"] = "<luau_builder>"
        calls.append(call("forge_production", "evaluate", run_dir=run_dir, task_id=task["id"], **paths))
    if "run_dir" in result and result["tasks"]:
        result["next_call"] = min(result["tasks"], key=lambda t: t["wave"])["details"]
    # Keep the handoff visible even if a client truncates a long multi-domain plan.
    handoff = {key: result[key] for key in ("next_call", "next_actions") if key in result}
    return {**handoff, **result}


def _design_inputs(domain: str) -> dict[str, Any]:
    """Keep large schemas and examples out of tools/list and multi-task responses."""
    inputs = {}
    if domain == "gui_ui":
        inputs["ui_spec"] = {"schema": UI_SPEC_SCHEMA, "example": UI_SPEC_EXAMPLE, "guidance": UI_LAYOUT_GUIDE}
    elif domain == "map_environment":
        inputs["map_spec"] = {"schema": MAP_SPEC_SCHEMA, "example": MAP_SPEC_EXAMPLE}
    elif domain == "gameplay_system":
        inputs["gameplay_spec"] = {"schema": GAMEPLAY_SPEC_SCHEMA, "example": GAMEPLAY_SPEC_EXAMPLE}
    elif domain == "vfx_particles":
        inputs["vfx_spec"] = {"schema": VFX_SEQUENCE_SPEC_SCHEMA, "example": build_amber_fault_spec(), "guidance": COMBAT_POSE_GUIDE}
    rubric = visual_rubric(domain)
    if rubric:
        inputs["visual_checks"] = VISUAL_CRITIQUE_RUBRICS[rubric]
    return inputs


def _task_handoff(run_dir: Path, task_id: str) -> dict[str, Any]:
    detail = get_task_context(run_dir, task_id)
    task = detail["task"]
    domain = task["domain"]
    detail.update(_design_inputs(domain))
    if task["status"] in ("planned", "revising") and not detail["blocked_by"]:
        _production_handoff(
            {**detail, "tasks": [task], "next_actions": [""]},
            {"action": "status", "request": detail["request"]},
        )
    return detail


def dispatch_tool(name: str, args: dict[str, Any]) -> tuple[Any, Path | None]:
    """Execute a consolidated tool and return (json_payload, optional_preview_png_path)."""
    if name == "forge_production":
        act = args["action"]
        if act == "plan":
            plan = build_production_plan(
                args["request"],
                style=args.get("style"),
                genre=args.get("genre"),
                device=args.get("device", "mobile"),
                camera_m=float(args["camera_m"]) if args.get("camera_m") is not None else None,
                domains=args.get("domains"),
                review_dir=Path(args["review_dir"]) if args.get("review_dir") else None,
                allow_paid_external=bool(args.get("allow_paid_external", False)),
            )
            return _production_handoff(plan, args), None
        if act == "intelligence":
            if args.get("skill_id"):
                from toolkit.production_intelligence import read_skill
                return read_skill(args["skill_id"]), None
            if not args.get("domain"):
                return {"domains": list_domains(), "roblox_engine_metrics": ROBLOX_ENGINE_METRICS}, None
            intel = get_domain_intelligence(
                args["domain"],
                style=args.get("style"),
                genre=args.get("genre"),
                query=args.get("request"),
            )
            return {**intel, **_design_inputs(args["domain"])}, None
        if act == "providers":
            return {"providers": discover_providers()}, None
        if act == "select_provider":
            if not args.get("domain"):
                raise ValueError("Provide domain for select_provider")
            return select_provider(
                args["domain"],
                allow_paid_external=bool(args.get("allow_paid_external", False)),
                needs_rigged_deformation=bool(args.get("needs_rigged_deformation", False)),
            ), None
        if act == "invoke_provider":
            if not args.get("provider_id") or not args.get("request") or not args.get("out_dir"):
                raise ValueError("Provide provider_id, request, and out_dir for invoke_provider")
            return invoke_custom_provider(
                args["provider_id"],
                prompt=args["request"],
                out_dir=Path(args["out_dir"]),
                asset_name=str(args.get("asset_name") or "generated_asset"),
            ), None
        if act == "refine_3d":
            if not args.get("artifact_path"):
                raise ValueError("Provide artifact_path (.glb) for refine_3d")
            in_glb = Path(args["artifact_path"])
            out_dir = Path(args["out_dir"]) if args.get("out_dir") else in_glb.parent
            out_glb = out_dir if out_dir.suffix.lower() == ".glb" else (out_dir / f"{in_glb.stem}_refined.glb")
            res = refine_3d_asset(
                in_glb,
                out_glb,
                domain=str(args.get("domain") or "mesh_prop"),
                operations=args.get("operations"),
                target_tris=int(args.get("target_tris", 4500)),
                export_lod1=bool(args.get("export_lod1", False)),
            )
            if args.get("run_dir") and args.get("task_id"):
                ev_rec = evaluate_task(
                    Path(args["run_dir"]),
                    args["task_id"],
                    Path(res["output_glb"]),
                    notes=f"refine_3d: {', '.join(res['applied_operations'])}",
                )
                res["run_revision"] = ev_rec["revision_id"]
                res["run_delta"] = ev_rec["delta"]
            return res, None
        if act == "compare_revisions":
            if not args.get("run_dir") or not args.get("task_id"):
                raise ValueError("Provide run_dir and task_id for compare_revisions")
            res = compare_revisions(
                Path(args["run_dir"]),
                args["task_id"],
                rev_a=args.get("rev_a"),
                rev_b=args.get("rev_b"),
            )
            prev = Path(res["preview"]) if res.get("preview") else None
            return res, (prev if prev and prev.is_file() else None)
        if act == "studio_verify_feature":
            from toolkit.studio_feature_verify import verify_feature_in_studio

            out_dir = Path(args["out_dir"]) if args.get("out_dir") else Path("./out/studio_feature_verify")
            res = verify_feature_in_studio(
                out_dir,
                bundle_name=str(args.get("bundle_name") or "GameForgeFeatureVerify"),
                remotes=args.get("required_remotes"),
                server_script=Path(args["server_script"]) if args.get("server_script") else None,
                client_script=Path(args["client_script"]) if args.get("client_script") else None,
                studio_mcp=args.get("studio_mcp"),
            )
            if args.get("run_dir") and args.get("task_id"):
                record_studio_verification(Path(args["run_dir"]), args["task_id"], res)
            prev = Path(res["preview"]) if res.get("preview") else None
            return res, (prev if prev and prev.is_file() else None)
        if act == "init_run":
            if not args.get("request") or not args.get("run_dir"):
                raise ValueError("Provide request and run_dir for init_run")
            run = init_production_run(
                args["request"],
                Path(args["run_dir"]),
                style=args.get("style"),
                genre=args.get("genre"),
                device=args.get("device", "mobile"),
                camera_m=float(args["camera_m"]) if args.get("camera_m") is not None else None,
                domains=args.get("domains"),
                review_dir=Path(args["review_dir"]) if args.get("review_dir") else None,
                allow_paid_external=bool(args.get("allow_paid_external", False)),
            )
            return _production_handoff(run, args), None
        if act == "set_contracts":
            if not args.get("run_dir"):
                raise ValueError("Provide run_dir for set_contracts")
            return set_cross_domain_contracts(
                Path(args["run_dir"]),
                required_remotes=args.get("required_remotes"),
                required_ui_signals=args.get("required_ui_signals"),
                required_assets=args.get("required_assets"),
            ), None
        if act == "construct_ui":
            if not args.get("archetype") or not args.get("out_dir"):
                raise ValueError("Provide archetype and out_dir for construct_ui")
            res = construct_ui_module(
                args["archetype"],
                Path(args["out_dir"]),
                name=args.get("asset_name"),
                title=args.get("title"),
                style=str(args.get("style") or "dark_fantasy"),
                remotes=args.get("required_remotes"),
                state_keys=args.get("required_ui_signals"),
                ui_spec=args.get("ui_spec") or None,
            )
            if args.get("run_dir") and args.get("task_id"):
                ev_rec = evaluate_task(Path(args["run_dir"]), args["task_id"], Path(res["script_path"]), notes=f"construct_ui:{args['archetype']}")
                res["run_revision"] = ev_rec["revision_id"]
            return res, None
        if act == "construct_gameplay":
            if not args.get("archetype") or not args.get("out_dir"):
                raise ValueError("Provide archetype and out_dir for construct_gameplay")
            res = construct_gameplay_module(
                args["archetype"],
                Path(args["out_dir"]),
                name=args.get("asset_name"),
                remotes=args.get("required_remotes"),
                gameplay_spec=args.get("gameplay_spec") or None,
            )
            if args.get("run_dir") and args.get("task_id"):
                ev_rec = evaluate_task(Path(args["run_dir"]), args["task_id"], Path(res["script_path"]), notes=f"construct_gameplay:{args['archetype']}")
                res["run_revision"] = ev_rec["revision_id"]
            return res, None
        if act == "construct_map":
            if not args.get("archetype") or not args.get("out_dir"):
                raise ValueError("Provide archetype and out_dir for construct_map")
            res = construct_map_layout(
                args["archetype"],
                Path(args["out_dir"]),
                style=str(args.get("style") or "dark_fantasy"),
                map_spec=args.get("map_spec") or None,
            )
            if args.get("run_dir") and args.get("task_id"):
                ev_rec = evaluate_task(Path(args["run_dir"]), args["task_id"], Path(res["manifest_path"]), secondary_path=Path(res["luau_builder"]), notes=f"construct_map:{args['archetype']}")
                res["run_revision"] = ev_rec["revision_id"]
            return res, None
        if act == "build_vertical_slice":
            req = args.get("slice_preset") or args.get("request")
            if not req or not args.get("out_dir"):
                raise ValueError("Provide slice_preset (or request) and out_dir for build_vertical_slice")
            return build_vertical_slice(
                req,
                Path(args["out_dir"]),
                style=args.get("style"),
                project_name=args.get("project_name"),
                export_rbxlx=bool(args.get("export_rbxlx", True)),
            ), None
        if act == "refine_audio":
            if not args.get("artifact_path"):
                raise ValueError("Provide artifact_path (.wav) for refine_audio")
            in_w = Path(args["artifact_path"])
            out_w = Path(args["out_dir"]) if args.get("out_dir") else in_w.with_name(f"{in_w.stem}_clean.wav")
            if out_w.is_dir() or out_w.suffix.lower() != ".wav":
                out_w = out_w / f"{in_w.stem}_clean.wav"
            res = refine_audio_wav(in_w, out_w, is_looping=bool(args.get("is_looping", False)))
            if args.get("run_dir") and args.get("task_id"):
                ev_rec = evaluate_task(Path(args["run_dir"]), args["task_id"], Path(res["output_wav"]), is_looping=bool(args.get("is_looping", False)), notes="refine_audio")
                res["run_revision"] = ev_rec["revision_id"]
            return res, None
        if act == "refine_vfx":
            if not args.get("artifact_path"):
                raise ValueError("Provide artifact_path (.png) for refine_vfx")
            in_p = Path(args["artifact_path"])
            out_dir = Path(args["out_dir"]) if args.get("out_dir") else in_p.parent
            out_p = out_dir if out_dir.suffix.lower() == ".png" else (out_dir / f"{in_p.stem}_padded.png")
            emit_luau = out_p.with_suffix(".luau")
            res = refine_vfx_flipbook(in_p, out_p, emit_luau_script=emit_luau)
            if args.get("run_dir") and args.get("task_id"):
                ev_rec = evaluate_task(Path(args["run_dir"]), args["task_id"], Path(res["output_png"]), secondary_path=Path(res["luau_script"]) if res.get("luau_script") else None, notes="refine_vfx")
                res["run_revision"] = ev_rec["revision_id"]
            return res, Path(res["output_png"])
        if act == "auto_rig":
            if not args.get("artifact_path"):
                raise ValueError("Provide artifact_path (.glb) for auto_rig")
            in_g = Path(args["artifact_path"])
            out_dir = Path(args["out_dir"]) if args.get("out_dir") else in_g.parent
            out_g = out_dir if out_dir.suffix.lower() == ".glb" else (out_dir / f"{in_g.stem}_rigged.glb")
            res = auto_rig_character_glb(in_g, out_g, clips=args.get("clips") or RIG_CLIPS)
            if args.get("run_dir") and args.get("task_id"):
                ev_rec = evaluate_task(Path(args["run_dir"]), args["task_id"], Path(res["output_glb"]), require_skinned=True, notes="auto_rig")
                res["run_revision"] = ev_rec["revision_id"]
            return res, None
        if act == "visual_critique":
            if not args.get("artifact_path"):
                raise ValueError("Provide artifact_path (.png) for visual_critique")
            in_img = Path(args["artifact_path"])
            out_dir = Path(args["out_dir"]) if args.get("out_dir") else (in_img.parent / "critique")
            res = build_visual_critique_sheet(
                in_img,
                out_dir,
                rubric_kind=str(args.get("rubric_kind") or "3d_asset"),
                title=str(args.get("title") or in_img.stem),
                clay_path=Path(args["clay_path"]) if args.get("clay_path") else None,
            )
            if args.get("run_dir") and args.get("task_id"):
                res["next_call"] = {"name": "forge_production", "arguments": {
                    "action": "record_critique", "run_dir": args["run_dir"], "task_id": args["task_id"],
                    "artifact_path": res["preview"], "checks": [
                        {"criterion": c["criterion"], "passed": None, "observation": ""} for c in res["rubric"]
                    ],
                }}
            return res, Path(res["preview"])
        if act == "record_critique":
            if not args.get("run_dir") or not args.get("task_id") or not args.get("checks"):
                raise ValueError("Provide run_dir, task_id, reviewer/critic, and checks for record_critique")
            return record_visual_critique(
                Path(args["run_dir"]),
                args["task_id"],
                critic=str(args.get("reviewer") or "agent_visual_critique"),
                checks=args["checks"],
                critique_sheet=Path(args["artifact_path"]) if args.get("artifact_path") else None,
            ), None
        if act == "assemble":
            if not args.get("run_dir") or not args.get("out_dir"):
                raise ValueError("Provide run_dir and out_dir for assemble")
            return assemble_production_run(
                Path(args["run_dir"]),
                Path(args["out_dir"]),
                project_name=args.get("project_name"),
                export_rbxlx=bool(args.get("export_rbxlx", True)),
                allow_partial=bool(args.get("allow_partial", False)),
            ), None
        if act == "studio_sync":
            target_dir = args.get("assembled_dir") or args.get("out_dir")
            if not target_dir:
                raise ValueError("Provide assembled_dir for studio_sync")
            return sync_assembled_to_studio(Path(target_dir), studio_mcp=args.get("studio_mcp")), None
        if act == "construct_vfx_sequence":
            out_dir = Path(args["out_dir"]) if args.get("out_dir") else (Path(args["run_dir"]) / "vfx_sequence" if args.get("run_dir") else Path("vfx_sequence"))
            res = construct_vfx_sequence(
                str(args.get("archetype", "custom" if "vfx_spec" in args else "chromatic_opus")),
                out_dir,
                name=args.get("title") or args.get("asset_name"),
                style=args.get("style"),
                vfx_spec=args.get("vfx_spec"),
            )
            atlas_p = Path(res["files"]["atlas_png"])
            return res, (atlas_p if atlas_p.is_file() else None)
        if act == "verify_weapon_swing":
            from toolkit.production_evaluators import verify_weapon_swing_kinematics

            if not args.get("artifact_path") or not args.get("keyframes"):
                raise ValueError("Provide artifact_path (.glb) and keyframes list for verify_weapon_swing")
            return verify_weapon_swing_kinematics(
                Path(args["artifact_path"]),
                arm_node_name=str(args.get("arm_node_name", "Part_ArmR")),
                torso_node_name=str(args.get("torso_node_name", "Part_Torso")),
                keyframes=list(args["keyframes"]),
                strike_zone_z_min=float(args.get("strike_zone_z_min", 3.5)),
            ), None
        if act == "evaluate":
            if not args.get("run_dir") or not args.get("task_id"):
                raise ValueError("Provide run_dir and task_id for evaluate")
            result = evaluate_task(
                Path(args["run_dir"]),
                args["task_id"],
                Path(args["artifact_path"]) if args.get("artifact_path") else None,
                secondary_path=Path(args["secondary_path"]) if args.get("secondary_path") else None,
                notes=str(args.get("notes", "")),
                is_looping=bool(args.get("is_looping", False)),
                require_skinned=bool(args.get("require_skinned", False)),
                expected_signals=args.get("required_ui_signals"),
                expected_remotes=args.get("required_remotes"),
            )
            result["next_call"] = {"name": "forge_production", "arguments": {
                "action": "status", "run_dir": result["run_dir"], "task_id": result["task_id"],
            }}
            return result, None
        if act == "status":
            if not args.get("run_dir"):
                raise ValueError("Provide run_dir for status")
            root = Path(args["run_dir"])
            if args.get("task_id"):
                return _task_handoff(root, args["task_id"]), None
            status = get_run_status(root)
            status["next_calls"] = [
                {"name": "forge_production", "arguments": {"action": "status", "run_dir": str(root), "task_id": tid}}
                for tid in dict.fromkeys([*status["ready_next_tasks"], *status["pending_visual_reviews"]])
            ]
            return status, None
        if act == "studio_verify_ui":
            from toolkit.studio_ui_verify import verify_ui_in_studio

            if not args.get("artifact_path"):
                raise ValueError("Provide artifact_path (.luau ScreenGui script) for studio_verify_ui")
            out_dir = Path(args["out_dir"]) if args.get("out_dir") else (Path(args["artifact_path"]).parent / "studio_ui_verify")
            res = verify_ui_in_studio(
                Path(args["artifact_path"]),
                out_dir,
                studio_mcp=args.get("studio_mcp"),
                playtest=bool(args.get("playtest", True)),
                expected_signals=args.get("required_ui_signals"),
            )
            if args.get("run_dir") and args.get("task_id"):
                record_studio_verification(Path(args["run_dir"]), args["task_id"], res)
            prev = Path(res["preview"]) if res.get("preview") else None
            return res, (prev if prev and prev.is_file() else None)
        if act == "approve_task":
            if not args.get("run_dir") or not args.get("task_id"):
                raise ValueError("Provide run_dir, task_id, reviewer, and observation for approve_task")
            return approve_task(
                Path(args["run_dir"]),
                args["task_id"],
                reviewer=str(args.get("reviewer", "")),
                observation=str(args.get("observation", "")),
                reference_dir=Path(args["reference_dir"]) if args.get("reference_dir") else None,
            ), None
        if act == "search_references":
            if not args.get("reference_dir"):
                raise ValueError("Provide reference_dir for search_references")
            return search_project_references(
                Path(args["reference_dir"]),
                domain=args.get("domain"),
                style=args.get("style"),
                genre=args.get("genre"),
            ), None
        raise ValueError(f"Unknown forge_production action: {act}")

    if name == "forge_cc0":
        act = args["action"]
        if act == "search":
            res: list[dict[str, Any]] = []
            prov = args.get("provider", "all")
            atype = args.get("type", "textures")
            limit = int(args.get("limit", 10))
            if prov in ("polyhaven", "all"):
                res.extend(search_polyhaven(args["query"], asset_type=atype, limit=limit))
            if prov in ("ambientcg", "all") and atype == "textures":
                res.extend(search_ambientcg(args["query"], limit=limit))
            return res, None
        if act == "fetch_pbr":
            out = Path(args["out_dir"])
            if args.get("provider") == "ambientcg":
                r = fetch_ambientcg_pbr(
                    args["asset_id"], out,
                    resolution=str(args.get("resolution", "1K")).upper(),
                    size=int(args.get("size", 1024)),
                    stylize=args.get("stylize"),
                )
            else:
                r = fetch_polyhaven_pbr(
                    args["asset_id"], out,
                    resolution=str(args.get("resolution", "1k")).lower(),
                    size=int(args.get("size", 1024)),
                    stylize=args.get("stylize"),
                )
            return r, (out / "preview.png" if (out / "preview.png").is_file() else None)
        if act == "fetch_model":
            r = fetch_polyhaven_model(
                args["asset_id"], Path(args["out_dir"]),
                resolution=str(args.get("resolution", "1k")).lower(),
                max_tris=int(args.get("max_tris", 9500)),
                make_preview=True,
            )
            return r, _find_preview_path(r)
        if act == "fetch_style":
            r = fetch_style_cc0_pack(
                args["style"], Path(args["out_dir"]),
                resolution=str(args.get("resolution", "1k")).lower(),
                size=int(args.get("size", 1024)),
            )
            return r, None
        if act == "search_characters":
            return search_characters(
                query=args.get("query", ""),
                style=args.get("char_style"),
                role=args.get("role"),
                genre=args.get("genre"),
                limit=int(args.get("limit", 12)),
            ), None
        if act == "fetch_character":
            r = fetch_character(
                args["asset_id"],
                Path(args["out_dir"]),
                max_tris=int(args.get("max_tris", 9500)) if args.get("max_tris") is not None else 9500,
                make_preview=True,
                closeup=bool(args.get("closeup", True)),
            )
            return r, _find_preview_path(r)
        if act == "list_animations":
            return list_character_animations(query=args.get("query", ""), limit=int(args.get("limit", 20))), None
        if act == "search_quaternius":
            return search_quaternius(query=args.get("query", ""), pack=args.get("pack"), limit=int(args.get("limit", 15))), None
        if act == "fetch_quaternius":
            r = fetch_quaternius_model(
                args["asset_id"],
                Path(args["out_dir"]),
                max_tris=int(args.get("max_tris", 9500)),
                make_preview=True,
            )
            return r, _find_preview_path(r)
        raise ValueError(f"Unknown forge_cc0 action: {act}")

    if name == "forge_blender":
        act = args["action"]
        if act == "list_nature":
            cat = args.get("category")
            if cat not in ("nature_trees", "roblox_essentials", None):
                cat = None
            return list_nature_presets(category=cat, query=args.get("query", "")), None
        if act == "generate_nature":
            out_dir = Path(args["out_dir"])
            preset = args["preset"]
            variants = int(args.get("variants", 1))
            art_style = str(args.get("art_style", "realistic"))
            if variants > 1:
                r = generate_nature_variants(
                    preset=preset,
                    out_dir=out_dir,
                    variants=variants,
                    art_style=art_style,
                    make_preview=bool(args.get("make_preview", True)),
                    preview_res=420,
                )
                first_prev = _find_preview_path(r["items"][0]) if r.get("items") else None
                return r, first_prev
            r = generate_nature_asset(
                preset=preset,
                out_dir=out_dir,
                art_style=art_style,
                make_preview=bool(args.get("make_preview", True)),
                preview_res=480,
            )
            return r, _find_preview_path(r)
        if act == "list_world":
            cat = args.get("category")
            if cat not in ("desert_biome", "nature_trees", "buildings_props", None):
                cat = None
            return list_world_presets(category=cat, query=args.get("query", "")), None
        if act == "generate_world":
            r = generate_world_asset(
                preset=args["preset"],
                out_dir=Path(args["out_dir"]),
                make_preview=bool(args.get("make_preview", True)),
                preview_res=420,
            )
            return r, _find_preview_path(r)
        if act == "list_mobs":
            return list_mob_presets(query=args.get("query", "")), None
        if act == "generate_mob":
            r = generate_mob_asset(
                preset=args["preset"],
                out_dir=Path(args["out_dir"]),
                make_preview=bool(args.get("make_preview", True)),
                preview_res=480,
            )
            return r, _find_preview_path(r)
        if act == "run_script":
            r = run_custom_blender_script(
                code=args["code"],
                out_dir=Path(args["out_dir"]),
                asset_name=args.get("asset_name", "custom_asset"),
                max_tris=int(args["max_tris"]) if args.get("max_tris") is not None else None,
                role=args.get("role", "hero"),
                style=args.get("style"),
                export_lod=bool(args.get("export_lod", False)),
                make_preview=bool(args.get("make_preview", True)),
            )
            return r, _find_preview_path(r)
        if act == "list_meshes":
            return list_meshes(args.get("style"), args.get("category"), args.get("query", "")), None
        if act == "generate_mesh":
            out_dir = Path(args["out_dir"])
            scale = float(args.get("scale", 1.0))
            targets = resolve_mesh_presets(
                preset=args.get("preset"),
                style=args.get("style"),
                category=args.get("category"),
                presets=args.get("presets"),
            )
            single = len(targets) == 1 and not args.get("presets") and not str(args.get("preset", "")).startswith("style:") and args.get("preset") != "all"
            want_preview = bool(args.get("make_preview", False))
            if single:
                res = generate_mesh_asset(targets[0], out_dir, scale=scale)
                prev_path: Path | None = None
                if want_preview and find_blender():
                    design = DESIGNS.get(targets[0])
                    out_png = out_dir / f"{targets[0]}_preview.png"
                    pr = render_mesh_preview(
                        out_dir / res["files"]["glb"],
                        out_png,
                        label=targets[0],
                        style=args.get("style") or (design.style if design else None),
                    )
                    if pr.get("ok") and out_png.is_file():
                        res["files"]["preview"] = out_png.name
                        prev_path = out_png
                return res, prev_path
            items = [generate_mesh_asset(p, out_dir, scale=scale) for p in targets]
            payload: dict[str, Any] = {"count": len(items), "out_dir": str(out_dir), "items": items}
            prev_path = None
            if want_preview and find_blender():
                out_png = out_dir / "batch_preview.png"
                glbs = [out_dir / it["files"]["glb"] for it in items if "glb" in it["files"]]
                pr = render_mesh_contact_sheet(glbs, out_png)
                if pr.get("ok") and out_png.is_file():
                    payload["preview"] = str(out_png)
                    prev_path = out_png
            return payload, prev_path
        if act == "build_scene":
            r = build_scene(
                template=args["template"],
                style=args.get("style", "dark_fantasy"),
                out_dir=Path(args["out_dir"]),
                name=args.get("asset_name"),
                make_preview=bool(args.get("make_preview", True)),
            )
            return r, _find_preview_path(r)
        if act == "upgrade_mesh":
            r = upgrade_mesh_hero(
                mesh_path=Path(args["mesh_path"]),
                out_dir=Path(args["out_dir"]),
                asset_name=args.get("asset_name"),
                style=args.get("style"),
                max_tris=int(args.get("max_tris", 9500)) if args.get("max_tris") is not None else 9500,
                export_lod=bool(args.get("export_lod", True)),
                make_preview=bool(args.get("make_preview", True)),
            )
            return r, _find_preview_path(r)
        if act == "render_icon":
            target = args.get("preset") or args.get("mesh_path")
            if not target:
                raise ValueError("Provide preset or mesh_path for render_icon")
            r = render_inventory_icon(
                mesh_or_preset=target,
                out_dir=Path(args["out_dir"]),
                style=args.get("style"),
                size=int(args.get("icon_size", 256)),
                pixelate=bool(args.get("pixelate", False)),
            )
            return r, _find_preview_path(r)
        if act == "sculpt_preset":
            out = Path(args["out_dir"])
            r = sculpt_mesh_in_blender(
                args["preset"], out,
                scale=float(args.get("scale", 1.0)),
                make_preview=bool(args.get("make_preview", True)),
            )
            prev = out / f"{args['preset']}_preview.png"
            return r, (prev if prev.is_file() else None)
        if act == "kitbash":
            r = kitbash_assets_in_blender(
                parts=args["parts"],
                out_dir=Path(args["out_dir"]),
                asset_name=args.get("asset_name", "kitbash_prop"),
                pbr_override_dir=Path(args["pbr_override_dir"]) if args.get("pbr_override_dir") else None,
                max_tris=int(args.get("max_tris", 9500)),
                make_preview=bool(args.get("make_preview", True)),
            )
            return r, _find_preview_path(r)
        if act == "render_preview":
            out_png = Path(args["out_dir"])
            if out_png.suffix.lower() != ".png":
                out_png = out_png / f"{Path(args['mesh_path']).stem}_preview.png"
            r = render_mesh_preview(
                Path(args["mesh_path"]),
                out_png,
                label=args.get("asset_name"),
                closeup=bool(args.get("closeup", False)),
                style=args.get("style"),
            )
            return r, (out_png if out_png.is_file() else None)
        if act == "render_sprite":
            r = render_sprite_sheet(
                mesh_path=Path(args["mesh_path"]),
                out_dir=Path(args["out_dir"]),
                mode=args.get("sprite_mode", "pixel_art"),
                cell_size=int(args.get("cell_size", 64)),
                directions=int(args.get("directions", 4)),
                export_normal_sheet=bool(args.get("export_normal_sheet", True)),
                asset_name=args.get("asset_name"),
            )
            return r, _find_preview_path(r)
        if act == "optimize_roblox":
            out_glb = Path(args["out_dir"])
            if out_glb.suffix.lower() != ".glb":
                out_glb = out_glb / f"{Path(args['mesh_path']).stem}_roblox.glb"
            r = convert_gltf_to_roblox_glb(
                Path(args["mesh_path"]), out_glb, max_tris=int(args.get("max_tris", 9500))
            )
            return r, None
        raise ValueError(f"Unknown forge_blender action: {act}")

    if name == "forge_vfx":
        act = args["action"]
        style = args.get("style")
        if act == "render_blender_vfx":
            r = render_blender_vfx(
                args["preset"], Path(args["out_dir"]),
                palette=args.get("palette", STYLE_PROFILES[style]["vfx_palette"] if style else "fire"),
                size=int(args.get("size", 512)),
            )
            return r, _find_preview_path(r)
        if act == "gen_flipbook_pack":
            out = Path(args["out_dir"])
            r = generate_vfx_pack(out, size=int(args.get("size", 512)), palette=args.get("palette"), style=style)
            sample = out / ("magic_rune_circle.png" if style else "fire_burst_4x4.png")
            return r, (sample if sample.is_file() else None)
        raise ValueError(f"Unknown forge_vfx action: {act}")

    if name == "forge_project":
        act = args["action"]
        if act == "doctor":
            exe = find_blender()
            return {
                "toolkit_version": "0.7.0",
                "zero_api_keys_required": True,
                "blender_found": exe is not None,
                "blender_version": blender_version(exe) if exe else None,
                "character_libraries": {
                    "opengame": "2,375 artist-sculpted Mixamo-rigged 3D NPCs/monsters + 168 animations (zero API key)",
                    "quaternius_cc0": "1,545 CC0 .glb modular buildings, dungeons, sci-fi & props (zero API key)",
                },
                "pbr_presets_count": len(PBR_PRESETS),
                "mesh_presets_count": len(MESH_PRESETS),
                "mesh_categories": ["classic", *CATEGORIES],
                "mesh_lookup_hint": "Call forge_blender(action='list_meshes', style=..., category=..., query=...) to search all 1,012 presets; export single/batch kits via action='generate_mesh', assemble complete 4m-grid dioramas via action='build_scene', or upgrade to Cycles-AO Hero + LOD1 via action='upgrade_mesh'.",
                "scene_templates": sorted(SCENE_TEMPLATES),
                "roblox_genres": sorted(ROBLOX_GENRES),
                "roblox_biomes": sorted(ROBLOX_BIOMES),
                "sfx_presets": list(SFX_NAMES),
                "engines": list(ENGINES),
                "styles": sorted(STYLE_PROFILES),
                "lighting_moods": list(LIGHTING_MOODS),
                "vfx_palettes": sorted(VFX_PALETTES),
                "blender_sculpt_presets": sorted(BLENDER_SCULPT_PRESETS),
                "nature_presets": sorted(NATURE_PRESETS),
                "world_presets": sorted(WORLD_PRESETS),
                "mob_presets": sorted(MOB_PRESETS),
                "blender_vfx_presets": sorted(BLENDER_VFX_PRESETS),
                "sprite_modes": list(SPRITE_MODES),
                "recipes": [r["id"] for r in list_recipes()],
            }, None
        if act == "list_styles":
            return {
                k: {
                    "label": v["label"],
                    "mood": v["mood"],
                    "vfx_palette": v["vfx_palette"],
                    "mesh_presets": v["mesh_presets"],
                    "geometry_style": v["geometry_style"],
                    "proportion_guide": v["proportion_guide"],
                    "map_kit_guide": v["map_kit_guide"],
                    "sprite_style": v["sprite_style"],
                    "recommended_recipes": v["recommended_recipes"],
                    "perf_budget": v["perf_budget"],
                    "cc0_curation": STYLE_CC0_CURATION.get(k),
                }
                for k, v in STYLE_PROFILES.items()
            }, None
        if act == "init_roblox":
            return init_roblox_project(
                target_dir=Path(args["out_dir"]),
                name=args.get("name", "RobloxForgeGame"),
                style=args.get("style", "dark_fantasy"),
                source=args.get("source", "auto"),
                mood=args.get("mood"),
                vfx_palette=args.get("vfx_palette"),
                texture_size=int(args.get("size", 512)),
                with_assets=bool(args.get("with_assets", True)),
                genre=args.get("genre"),
                biome=args.get("biome"),
                export_rbxlx=bool(args.get("export_rbxlx", False)),
            ), None
        if act == "export_rbxlx":
            out_p = Path(args["out_dir"])
            if out_p.suffix.lower() != ".rbxlx":
                out_p = out_p / f"{args.get('name', 'GameForgePlace')}.rbxlx"
            return export_rbxlx_place(
                out_path=out_p,
                style=args.get("style", "cyberpunk_neon"),
                genre=args.get("genre", "arena_shooter"),
                scene_template=args.get("template"),
                name=args.get("name", "GameForgePlace"),
                biome=args.get("biome"),
            ), None
        if act == "export_rbxmx":
            out_p = Path(args["out_dir"])
            if out_p.suffix.lower() != ".rbxmx":
                out_p = out_p / f"{args['preset']}.rbxmx"
            return export_rbxmx_model(preset=args["preset"], out_path=out_p), None
        if act == "upload_roblox":
            return upload_roblox_assets(
                assets_dir=Path(args["assets_dir"]),
                dry_run=bool(args.get("dry_run", True)),
            ), None
        if act == "init_engine":
            return init_engine_project(
                engine=args["engine"],
                target_dir=Path(args["out_dir"]),
                name=args.get("name", "ForgeGame"),
                style=args.get("style", "dark_fantasy"),
                with_assets=bool(args.get("with_assets", True)),
                max_meshes=int(args.get("max_meshes", 12)),
                texture_size=int(args.get("size", 512)),
            ), None
        if act == "gen_ui_kit":
            r = generate_ui_kit(
                out_dir=Path(args["out_dir"]),
                style=args.get("style", "dark_fantasy"),
                size=int(args.get("size", 256)),
            )
            return r, _find_preview_path(r)
        if act == "gen_sfx_pack":
            r = generate_sfx_pack(
                out_dir=Path(args["out_dir"]),
                style=args.get("style", "dark_fantasy"),
            )
            return r, _find_preview_path(r)
        if act == "get_studio_inspect":
            return {"luau": (ROBLOX_KIT_DIR / "StudioInspect.luau").read_text()}, None
        raise ValueError(f"Unknown forge_project action: {act}")

    if name == "forge_audit":
        action = args.get("action", "audit")
        if action not in craft_workflow.PROPERTIES["action"]["enum"]:
            raise ValueError("Unknown forge_audit action. Start with craft_guide.")
        if action in ("craft_guide", "craft_view", "craft_status", "craft_references", "craft_studio_preview", "craft_studio_verify"):
            return craft_workflow.discovery(action, args)
        out: dict[str, Any] = {}
        if args.get("project_dir") or args.get("studio_dump"):
            report = run_roblox_audit(
                project_dir=Path(args["project_dir"]) if args.get("project_dir") else None,
                studio_dump=Path(args["studio_dump"]) if args.get("studio_dump") else None,
            )
            out.update(report.to_dict())
        if action != "audit" or any(k in args for k in ("craft_brief", "review_dir", "previous_revision")):
            from toolkit import craft

            if not args.get("review_dir") or not args.get("craft_brief"):
                raise ValueError("Provide craft_brief and review_dir. Call craft_guide for an example.")
            options = {"previous": args.get("previous_revision"), "size": args.get("size", 384)}
            if action == "craft_build":
                if args.get("glb_path"):
                    raise ValueError("Use craft_inspect with an existing glb_path")
                result = craft.build(args["review_dir"], args["craft_brief"], **options)
            else:
                if not args.get("glb_path"):
                    raise ValueError("Provide glb_path to inspect an export")
                result = craft.inspect(args["glb_path"], args["review_dir"], args["craft_brief"], **options)
            result["next"] = {"action": "craft_view", "revision": result["folder"], "view": "clay"}
            out["craft"] = result
            out["passed"] = out.get("passed", True) and result["automated_passed"]
            out["visual_qa"] = result["qa"]
            if not args.get("image_path"):
                return out, Path(result["folder"])/"three_quarter.png"
        if args.get("image_path") or args.get("glb_path"):
            vqa = grade_visual_artifact(
                image_path=Path(args["image_path"]) if args.get("image_path") else None,
                glb_path=Path(args["glb_path"]) if args.get("glb_path") else None,
                transparent_expected=bool(args.get("transparent_expected", False)),
            )
            if not out:
                return vqa, None
            out["additional_qa" if "craft" in out else "visual_qa"] = vqa
            out["passed"] = out.get("passed", True) and vqa["passed"]
        if not out:
            report = run_roblox_audit()
            return report.to_dict(), None
        return out, None

    if name == "forge_recipe":
        act = args["action"]
        if act == "list":
            return list_recipes(category=args.get("category")), None
        if act == "get":
            return get_recipe(args["recipe_id"]), None
        raise ValueError(f"Unknown forge_recipe action: {act}")

    raise ValueError(f"Unknown tool: {name}")


def read_resource(uri: str) -> dict[str, Any]:
    if uri == craft_workflow.GUIDE_URI:
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(craft_workflow.guide(), indent=2)}
    if uri == "forge://api/forge_bpy":
        return {"uri": uri, "mimeType": "text/markdown", "text": FORGE_BPY_QUICKREF}
    if uri == "forge://styles/catalog":
        data = {
            k: {
                "label": v["label"],
                "mood": v["mood"],
                "alt_moods": list(v["alt_moods"]),
                "mesh_presets": v["mesh_presets"],
                "vfx_palette": v["vfx_palette"],
                "geometry_style": v["geometry_style"],
                "proportion_guide": v["proportion_guide"],
                "map_kit_guide": v["map_kit_guide"],
                "sprite_style": v["sprite_style"],
                "recommended_recipes": v["recommended_recipes"],
                "perf_budget": v["perf_budget"],
                "cc0_curation": STYLE_CC0_CURATION.get(k),
            }
            for k, v in STYLE_PROFILES.items()
        }
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(data, indent=2)}
    if uri == "forge://recipes/list":
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(list_recipes(), indent=2)}
    if uri == "forge://kits/studio-inspect":
        return {"uri": uri, "mimeType": "text/plain", "text": (ROBLOX_KIT_DIR / "StudioInspect.luau").read_text()}
    if uri == "forge://production/playbook":
        return {
            "uri": uri,
            "mimeType": "application/json",
            "text": json.dumps(
                {
                    "domains": list_domains(),
                    "roblox_engine_metrics": ROBLOX_ENGINE_METRICS,
                    "providers": discover_providers(),
                },
                indent=2,
            ),
        }
    if uri == "forge://kits/studio-preview":
        return {"uri": uri, "mimeType": "text/plain", "text": (ROBLOX_KIT_DIR / "StudioPreview.luau").read_text()}
    raise ValueError(f"Unknown resource URI: {uri}")


def get_prompt(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "forge_produce_feature":
        req = args.get("request", "a playable Roblox feature")
        style = args.get("style", "")
        run_dir = args.get("run_dir", "./out/production_run")
        style_clause = f", style='{style}'" if style else ""
        return {
            "description": f"Production-centric end-to-end Roblox engineering workflow for: {req}",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Develop `{req}` using Game-Forge's production & quality-engineering loop:\n"
                            f"1. Call `forge_production(action='init_run', request={json.dumps(req)}, run_dir={json.dumps(run_dir)}{style_clause})` to create the dependency DAG, select providers, and lock Roblox constraints.\n"
                            "2. Lock cross-domain contracts (`set_contracts` for shared RemoteEvents, UI state keys, and asset names) before writing dependent modules.\n"
                            "3. Execute Wave 1 tasks in parallel using the selected providers (bespoke Blender `forge_bpy`, CC0 rigged characters, strict `--!strict` Luau kits, custom VFX/audio).\n"
                            "4. Evaluate EVERY produced artifact via `forge_production(action='evaluate', ...)` and fix all reported defects until passing; inspect before/after `delta`.\n"
                            "5. Verify 3D assets live via `forge_audit(action='craft_studio_verify', playtest=True)` and UI live via `forge_production(action='studio_verify_ui')`.\n"
                            "6. Run `evaluate` on the `integrated_feature` task and report verified evidence clearly (never fabricate human approval)."
                        ),
                    },
                }
            ],
        }
    if name == "forge_hero_asset":
        desc = args.get("asset_description", "a sculpted hero game asset")
        style = args.get("style", "dark_fantasy")
        cat = args.get("category", "monster")
        return {
            "description": f"Build & visually verify {desc} ({cat}, style {style})",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Build a studio-grade 3D {cat} ({desc}) in style `{style}` using `game-forge` MCP:\n"
                            f"1. Call `forge_recipe(action='list', category='{cat}')` and read `forge://api/forge_bpy` + `forge://styles/catalog`.\n"
                            "2. Author a detailed anatomical/architectural `forge_bpy` script (primary mass + secondary silhouette extensions + clean joins) and run `forge_blender(action='run_script', style=..., role=..., export_lod=True)`.\n"
                            "3. " + craft_workflow.START + "\n"
                            "4. Optionally call `forge_blender(action='render_sprite')` if 2D pixel-art or isometric sprites + normal maps are also needed."
                        ),
                    },
                }
            ],
        }
    if name == "forge_vfx_suite":
        theme = args.get("theme", "combat slash & burst")
        pal = args.get("palette", "fire")
        if _wants_combat_vfx(theme):
            return {
                "description": f"Choreograph Roblox combat VFX for {theme}",
                "messages": [{"role": "user", "content": {"type": "text", "text": (
                    f"Build a custom {theme} sequence using a {pal} palette. "
                    "Start with forge_production init_run and status for the VFX task. "
                    "Use vfx_spec.schema and adapt vfx_spec.example to the brief. Change the poses, "
                    "attack path, impact timing, ground response and smoke layers. "
                    "Call construct_vfx_sequence with archetype='custom' and evaluate its output directory. "
                    "Verify the target, smoke decay and cleanup in Studio at eye level and from above. "
                    + COMBAT_POSE_GUIDE
                )}}],
            }
        return {
            "description": f"Render Blender 3D shader/pixel VFX suite for {theme}",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Create a cohesive VFX suite for `{theme}` using palette `{pal}`:\n"
                            "1. Call `forge_vfx(action='render_blender_vfx')` from the 9 presets (`anime_slash`, `fire_burst_4x4`, `energy_explosion_4x4`, `vortex_portal_4x4`, `pixel_explosion_4x4`, `lightning_strike_4x4`, `smoke_impact_4x4`, `magic_circle`, `ground_crack_decal`).\n"
                            "2. Inspect every returned dark-staged preview to verify bright core contrast, clean alpha falloff, and zero square border clipping.\n"
                            "3. Wire `smoke_impact_4x4` behind additive cores (`ZOffset < 0`) in `VfxKit.luau`."
                        ),
                    },
                }
            ],
        }
    if name == "forge_roblox_scene":
        brief = args.get("scene_brief", "a playable Roblox arena")
        style = args.get("style", "dark_fantasy")
        return {
            "description": f"Build a full studio-grade Roblox scene ({style})",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Build a cohesive Roblox Studio scene for `{brief}` in style `{style}`:\n"
                            "1. Scaffold the Rojo 7.7.1+ project via `forge_project(action='init_roblox', style=..., source='cc0')`.\n"
                            "2. Build grid-snapped modular map chunks + 1 hero monster/NPC via `forge_blender(action='run_script', export_lod=True)` and visually critique every render.\n"
                            "3. Render real Blender shader/pixel VFX via `forge_vfx(action='render_blender_vfx')`.\n"
                            "4. " + craft_workflow.START + "\n"
                            "5. Pass `forge_audit` with 0 errors and verify live via Studio MCP `StudioInspect.luau` + `screen_capture`."
                        ),
                    },
                }
            ],
        }
    raise ValueError(f"Unknown prompt: {name}")


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")
    if method == "notifications/initialized" or req_id is None:
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                "serverInfo": SERVER_INFO,
                "instructions": SERVER_INSTRUCTIONS,
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "resources/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"resources": RESOURCES}}
    if method == "resources/read":
        uri = (req.get("params") or {}).get("uri", "")
        try:
            return {"jsonrpc": "2.0", "id": req_id, "result": {"contents": [read_resource(uri)]}}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": str(exc)}}
    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"prompts": PROMPTS}}
    if method == "prompts/get":
        params = req.get("params") or {}
        try:
            return {"jsonrpc": "2.0", "id": req_id, "result": get_prompt(params.get("name", ""), params.get("arguments") or {})}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": str(exc)}}
    if method == "tools/call":
        params = req.get("params") or {}
        tool_name = params.get("name", "")
        tool_args = params.get("arguments") or {}
        try:
            payload, preview_png = dispatch_tool(tool_name, tool_args)
            content: list[dict[str, Any]] = [{"type": "text", "text": json.dumps(payload, indent=2)}]
            if preview_png is not None:
                img_block = _encode_image_content(preview_png)
                if img_block is not None:
                    content.append(img_block)
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": content, "isError": False}}
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}\nCheck tool arguments. For asset review call forge_audit(action='craft_guide')."}],
                    "isError": True,
                },
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> int:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
