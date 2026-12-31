"""Production Planner: decompose any Roblox game or feature request into a traceable DAG.

Converts natural-language requests (from a single creature or HUD to a complete multi-system
Roblox game) into an ordered, parallelizable production plan containing:
  - Required production domains & dependencies (topological execution waves)
  - Domain-specific design specs, Roblox constraints, and failure playbooks
  - Optimal provider selection + fallback chain per task
  - Matched repo skills (from `tools/select_skills.py`) and approved craft references
  - Concrete acceptance criteria, evaluator bindings, and Studio verification steps
"""

from __future__ import annotations

import datetime as dt
import re
from pathlib import Path
from typing import Any

from . import craft
from .production_intelligence import (
    DOMAIN_INTELLIGENCE,
    PRODUCTION_DOMAINS,
    ROBLOX_ENGINE_METRICS,
    _select_repo_skills,
    get_domain_intelligence,
)
from .providers import discover_providers, select_provider
from .style_profiles import STYLE_PROFILES, get_style_profile

# Keyword signals mapping natural-language requests to production domains.
_DOMAIN_SIGNALS: dict[str, tuple[str, ...]] = {
    "gui_ui": (
        "ui", "gui", "hud", "menu", "inventory", "hotbar", "shop", "button",
        "screen", "screengui", "health bar", "healthbar", "stamina bar",
        "minimap", "scoreboard", "dialog", "dialogue", "tooltip", "settings",
        "lobby ui", "heartbeat ui", "battery ui", "craft ui", "interface",
        "uis", "guis", "huds", "menus", "screenguis", "interfaces",
    ),
    "character_mob": (
        "monster", "creature", "mob", "boss", "enemy", "npc", "character",
        "stalker", "killer", "demon", "knight", "paladin", "golem", "dragon",
        "zombie", "ghost", "vendor", "merchant", "pet", "guard", "trooper",
        "avatar", "entity", "beast", "chaser",
        "monsters", "creatures", "mobs", "bosses", "enemies", "npcs", "characters",
    ),
    "rig_animation": (
        "rig", "rigged", "skeleton", "bone", "skinned", "animation", "animate",
        "animated", "walk cycle", "idle", "attack animation", "chase animation",
        "locomotion", "emote", "recoil", "turret", "hinge", "lid", "r15", "s15",
        "animations", "rigs", "rigging",
    ),
    "mesh_prop": (
        "mesh", "prop", "weapon", "sword", "katana", "gun", "rifle", "turret",
        "chest", "crate", "door", "vehicle", "car", "bike", "ship", "furniture",
        "lantern", "lamp", "cabin", "house", "building", "bridge", "tree",
        "rock", "pillar", "statue", "flashlight", "key", "item", "tool", "model",
        "meshes", "meshpart", "meshparts", "props", "weapons", "models", "glb",
    ),
    "vfx_particles": (
        "vfx", "particle", "particles", "explosion", "fire", "flame", "smoke",
        "slash", "lightning", "portal", "fog", "mist", "petals", "snow", "spark",
        "sparks", "aura", "glow", "beam", "trail", "impact", "blood", "magic",
        "distortion", "effect", "effects", "flipbook", "flipbooks", "particleemitter", "particleemitters",
    ),
    "material_texture": (
        "material", "materials", "texture", "textures", "pbr", "roughness",
        "normal map", "surfaceappearance", "shader", "skin texture", "bark",
        "metal", "wood", "stone", "fabric", "cloth", "tileable",
    ),
    "map_environment": (
        "map", "level", "environment", "biome", "arena", "dungeon", "hospital",
        "forest", "island", "town", "village", "desert", "oasis", "shrine",
        "corridor", "hallway", "room", "building interior", "terrain", "lighting",
        "world", "scene", "lobby", "obby", "course", "dungeon room", "stage",
        "maps", "levels", "environments", "biomes", "arenas", "dungeons", "worlds", "scenes",
    ),
    "audio_ambience": (
        "audio", "sound", "sfx", "music", "ambience", "ambient", "footstep",
        "footsteps", "heartbeat", "roar", "scream", "stinger", "voice", "foley",
        "soundscape", "sound effect", "whispers", "chime",
    ),
    "gameplay_system": (
        "gameplay", "mechanic", "mechanics", "combat", "system", "script",
        "luau", "interact", "interaction", "proximityprompt", "inventory system",
        "shop system", "currency", "economy", "datastore", "save", "chase",
        "ai", "pathfinding", "stealth", "stamina", "battery", "damage", "health",
        "round", "wave", "quest", "crafting", "leaderboard", "door lock", "puzzle",
        "controller", "server", "remote",
    ),
}

_FULL_GAME_TRIGGERS = (
    "complete game",
    "full game",
    "entire game",
    "roblox horror game",
    "horror game",
    "rpg game",
    "shooter game",
    "survival game",
    "playable game",
    "playable experience",
    "end-to-end game",
    "complete feature",
    "full feature",
)

_GENRE_HINTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("survival_horror", ("horror", "stalker", "scary", "haunted", "hospital", "asylum", "dread", "jumpscare", "flashlight", "monster", "backrooms")),
    ("arena_shooter", ("shooter", "fps", "gun", "rifle", "turret", "arena", "cyberpunk", "mecha", "blaster", "pvp")),
    ("dungeon_rpg", ("rpg", "dungeon", "boss", "paladin", "knight", "sword", "katana", "dragon", "demon", "loot", "chest", "magic", "fantasy", "quest")),
    ("town_sim", ("town", "village", "shop", "tycoon", "simulator", "farm", "craft", "merchant", "cafe", "pet", "cozy", "cabin")),
    ("obby_platformer", ("obby", "parkour", "platformer", "checkpoint", "jump", "obstacle")),
)

_STYLE_HINTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("retro_psx_horror", ("psx", "ps1", "retro horror", "backrooms", "vhs")),
    ("dark_fantasy", ("horror", "abyss", "demon", "dark fantasy", "gothic", "cursed", "undead", "asylum", "haunted")),
    ("cyberpunk_neon", ("cyberpunk", "neon", "synthwave", "futuristic city")),
    ("mecha_scifi", ("scifi", "sci-fi", "mecha", "orbital", "space", "laser", "robot")),
    ("mythic_eastern", ("sakura", "shrine", "katana", "samurai", "oni", "japanese", "eastern", "pagoda", "torii")),
    ("desert_nomad", ("desert", "oasis", "sand", "cactus", "canyon", "pyramid", "egypt", "nomad")),
    ("medieval_fantasy", ("medieval", "castle", "knight", "paladin", "tavern", "dock", "kingdom", "rpg", "dungeon")),
    ("anime_action", ("anime", "cel-shaded", "shonen", "manga")),
    ("voxel_craft", ("voxel", "blocky", "minecraft", "cube")),
    ("pixel_3d_hd2d", ("pixel", "hd2d", "hd-2d", "retro pixel")),
    ("cel_cartoon", ("cartoon", "toon", "comic", "colorful")),
    ("stylized_adventure", ("stylized", "cozy", "adventure", "island", "meadow", "forest")),
    ("realistic_industrial", ("realistic", "industrial", "hospital", "tactical", "military", "warehouse", "factory", "turret")),
)

# Canonical DAG dependency rules between domains when both are present in a plan.
_DOMAIN_DEPS: dict[str, tuple[str, ...]] = {
    "material_texture": (),
    "mesh_prop": ("material_texture",),
    "character_mob": ("material_texture",),
    "rig_animation": ("character_mob", "mesh_prop"),
    "vfx_particles": (),
    "audio_ambience": (),
    "map_environment": ("material_texture", "mesh_prop"),
    "gui_ui": (),
    "gameplay_system": ("character_mob", "mesh_prop", "rig_animation", "map_environment", "vfx_particles", "audio_ambience", "gui_ui"),
    "integrated_feature": (
        "material_texture",
        "mesh_prop",
        "character_mob",
        "rig_animation",
        "vfx_particles",
        "audio_ambience",
        "map_environment",
        "gui_ui",
        "gameplay_system",
    ),
}


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return (s[:48] or "game_feature")


def _infer_genre(text_low: str) -> str:
    for genre, words in _GENRE_HINTS:
        if any(w in text_low for w in words):
            return genre
    return "dungeon_rpg"


def _infer_style(text_low: str, genre: str) -> str:
    for style, words in _STYLE_HINTS:
        if any(w in text_low for w in words):
            return style
    default_by_genre = {
        "survival_horror": "dark_fantasy",
        "arena_shooter": "realistic_industrial",
        "dungeon_rpg": "medieval_fantasy",
        "town_sim": "stylized_adventure",
        "obby_platformer": "lowpoly_vibrant",
    }
    return default_by_genre.get(genre, "stylized_adventure")


def _detect_domains(text_low: str, explicit_domains: list[str] | None = None) -> list[str]:
    if explicit_domains:
        out = list(dict.fromkeys(d for d in explicit_domains if d in PRODUCTION_DOMAINS))
        if not out:
            raise ValueError(f"No valid domains in {explicit_domains}. Valid: {list(PRODUCTION_DOMAINS)}")
        if len(out) >= 2 and "integrated_feature" not in out:
            out.append("integrated_feature")
        return out

    found: list[str] = []
    if any(trig in text_low for trig in _FULL_GAME_TRIGGERS):
        found.extend([
            "map_environment",
            "character_mob",
            "rig_animation",
            "mesh_prop",
            "vfx_particles",
            "audio_ambience",
            "gui_ui",
            "gameplay_system",
        ])
    else:
        for dom, signals in _DOMAIN_SIGNALS.items():
            for sig in signals:
                if re.search(rf"\b{re.escape(sig)}\b", text_low):
                    found.append(dom)
                    break

    # Implicit production intelligence coupling:
    # A creature/monster request usually needs materials and animation/rig planning too.
    if "character_mob" in found:
        if "rig_animation" not in found and any(w in text_low for w in ("walk", "chase", "attack", "stalk", "boss", "monster", "npc", "enemy", "enemies", "creature")):
            found.append("rig_animation")
        if "material_texture" not in found and any(w in text_low for w in ("realistic", "horrifying", "detailed", "flesh", "armor", "metal", "scales")):
            found.append("material_texture")
    if "gui_ui" in found and any(w in text_low for w in ("shop", "inventory", "buy", "equip", "health", "stamina", "battery", "craft", "score", "working", "functional")):
        if "gameplay_system" not in found:
            found.append("gameplay_system")

    if not found:
        # Sensible default for ambiguous build requests: gameplay + 3D + integrated check
        found = ["mesh_prop", "gameplay_system"]

    # Preserve canonical domain order and append integrated_feature when multi-domain.
    ordered = [d for d in PRODUCTION_DOMAINS if d in set(found) and d != "integrated_feature"]
    if len(ordered) >= 2:
        ordered.append("integrated_feature")
    return ordered


def _compute_waves(tasks: list[dict[str, Any]]) -> list[list[str]]:
    """Compute parallel execution waves via topological levels."""
    by_id = {t["id"]: t for t in tasks}
    done: set[str] = set()
    waves: list[list[str]] = []
    remaining = list(by_id.keys())
    while remaining:
        wave = [tid for tid in remaining if all(dep in done for dep in by_id[tid]["depends_on"])]
        if not wave:
            wave = [remaining[0]]
        waves.append(wave)
        for tid in wave:
            done.add(tid)
            remaining.remove(tid)
            by_id[tid]["wave"] = len(waves)
    return waves


def build_production_plan(
    request: str,
    *,
    style: str | None = None,
    genre: str | None = None,
    device: str = "mobile",
    camera_m: float | None = None,
    domains: list[str] | None = None,
    review_dir: Path | None = None,
    allow_paid_external: bool = False,
    config_dir: Path | None = None,
    probe_runtime: bool = True,
) -> dict[str, Any]:
    """Decompose a game-development request into an actionable, traceable Production Plan DAG."""
    if not isinstance(request, str) or not request.strip():
        raise ValueError("Provide a non-empty game or feature request")

    text_low = request.lower()
    resolved_genre = genre or _infer_genre(text_low)
    resolved_style = style if (style and style in STYLE_PROFILES) else _infer_style(text_low, resolved_genre)
    prof = get_style_profile(resolved_style)
    resolved_camera = float(camera_m) if camera_m is not None else (4.5 if resolved_genre == "survival_horror" else 6.0)
    active_domains = _detect_domains(text_low, explicit_domains=domains)

    # Pull approved references if a project review archive exists.
    approved_refs: list[dict[str, Any]] = []
    if review_dir and Path(review_dir).is_dir():
        try:
            approved_refs = craft.references(Path(review_dir))
        except Exception:
            approved_refs = []

    needs_rigged = any(w in text_low for w in ("walk", "chase", "run", "stalk", "humanoid", "locomotion", "rig", "skinned", "combat", "attack"))
    custom_sil = not any(w in text_low for w in ("quick blockout", "greybox", "graybox", "placeholder"))

    domain_to_task_id: dict[str, str] = {}
    for idx, dom in enumerate(active_domains, start=1):
        domain_to_task_id[dom] = f"T{idx:02d}_{dom}"

    tasks: list[dict[str, Any]] = []
    for dom in active_domains:
        tid = domain_to_task_id[dom]
        intel = get_domain_intelligence(dom, style=resolved_style, genre=resolved_genre, query=f"{request} {dom.replace('_', ' ')}")
        deps = [domain_to_task_id[d] for d in _DOMAIN_DEPS.get(dom, ()) if d in domain_to_task_id and d != dom]
        prov = select_provider(
            dom,
            prefer_deterministic=True,
            allow_paid_external=allow_paid_external,
            needs_rigged_deformation=needs_rigged,
            custom_silhouette=custom_sil,
            config_dir=config_dir,
            probe_runtime=probe_runtime,
        )

        # Pre-populate actionable spec contract for the agent
        perf_budget = prof.get("perf_budget", {})
        tri_budget = (
            int(perf_budget.get("npc_tris", ROBLOX_ENGINE_METRICS["mobile_hero_triangles"]))
            if dom == "character_mob"
            else int(perf_budget.get("prop_tris", ROBLOX_ENGINE_METRICS["mobile_prop_triangles"]))
        )
        spec_contract: dict[str, Any] = {
            "feature_request": request.strip(),
            "domain": dom,
            "style": resolved_style,
            "genre": resolved_genre,
            "platform": "roblox",
            "device": device,
            "camera_m": resolved_camera,
            "required_fields_to_lock": intel["required_spec_fields"],
        }
        if dom in ("mesh_prop", "character_mob"):
            spec_contract["max_triangles"] = min(9500, tri_budget)
            spec_contract["lighting_mood"] = prof["mood"]
        if dom == "vfx_particles":
            spec_contract["vfx_palette"] = prof.get("vfx_palette")
            spec_contract["max_live_particles"] = 60 if device == "mobile" else 120
        if dom == "gui_ui":
            spec_contract["min_touch_target_px"] = ROBLOX_ENGINE_METRICS["min_touch_target_px"]
            spec_contract["min_contrast_ratio"] = ROBLOX_ENGINE_METRICS["min_contrast_ratio_normal"]
        if dom == "map_environment":
            spec_contract["lighting_mood"] = prof["mood"]
            spec_contract["min_doorway_studs"] = [
                ROBLOX_ENGINE_METRICS["min_doorway_width_studs"],
                ROBLOX_ENGINE_METRICS["min_doorway_height_studs"],
            ]
            spec_contract["max_jump_studs"] = ROBLOX_ENGINE_METRICS["r15_jump_height_studs"]

        eval_cmd = f"uv run python gds.py produce evaluate --run-dir <run_dir> --task {tid} --artifact <path>"
        studio_hint = intel["studio_verification"]
        tasks.append(
            {
                "id": tid,
                "domain": dom,
                "title": intel["title"],
                "purpose": intel["purpose"],
                "depends_on": deps,
                "wave": 0,
                "status": "planned",
                "spec_contract": spec_contract,
                "production_steps": intel["production_steps"],
                "selected_provider": prov["recommended"],
                "fallback_providers": prov["fallbacks"],
                "quality_standards": intel["quality_standards"],
                "roblox_constraints": intel["roblox_constraints"],
                "common_ai_failures": intel["common_ai_failures"],
                "matched_skills": intel["matched_skills"],
                "evaluator": intel["evaluator"],
                "evaluation_command": eval_cmd,
                "studio_verification": studio_hint,
            }
        )

    waves = _compute_waves(tasks)
    top_skills = _select_repo_skills(request, genre=resolved_genre, platform="roblox")
    env_providers = discover_providers(config_dir=config_dir, probe_runtime=probe_runtime)
    studio_live = next((p for p in env_providers if p["id"] == "roblox_studio_mcp"), None)
    blender_live = next((p for p in env_providers if p["id"] == "blender_forge_bpy"), None)

    return {
        "schema_version": 1,
        "plan_id": f"plan_{_slug(request)}",
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "request": request.strip(),
        "context": {
            "platform": "roblox",
            "genre": resolved_genre,
            "style": resolved_style,
            "style_name": prof["label"],
            "art_direction": {key: prof[key] for key in (
                "description", "proportion_guide", "map_kit_guide", "pbr_presets", "ambient_weather", "geometry_style"
            )},
            "lighting_mood": prof["mood"],
            "vfx_palette": prof.get("vfx_palette"),
            "device": device,
            "camera_m": resolved_camera,
            "roblox_metrics": dict(ROBLOX_ENGINE_METRICS),
        },
        "environment_capabilities": {
            "blender_available": bool(blender_live and blender_live["available"]),
            "blender_info": blender_live["availability_reason"] if blender_live else "Unknown",
            "roblox_studio_mcp_available": bool(studio_live and studio_live["available"]),
            "roblox_studio_info": studio_live["availability_reason"] if studio_live else "Unknown",
        },
        "domains": active_domains,
        "execution_waves": [
            {
                "wave": i + 1,
                "parallelizable": len(w) > 1,
                "task_ids": w,
            }
            for i, w in enumerate(waves)
        ],
        "tasks": tasks,
        "matched_skills": top_skills,
        "approved_references": approved_refs,
        "cross_domain_contracts": {
            "required_remotes": [],
            "required_ui_signals": [],
            "required_assets": [],
            "notes": "Populate concrete RemoteEvent names, UI state keys, and asset paths as Wave 1 specs lock down so evaluate_integrated_feature verifies exact wiring.",
        },
        "next_actions": [
            "Initialize a tracked run workspace via `forge_production(action='init_run', ...)` or `gds.py produce init`.",
            "Execute Wave 1 tasks (independent tasks can run in parallel), evaluating every artifact with `forge_production(action='evaluate', ...)`.",
            "Fix every reported defect using the returned corrective_actions and re-evaluate to verify before/after resolution.",
            "Verify final UI, 3D assets, and integrated scripts live in Roblox Studio (`studio_verify_ui`, `craft_studio_verify --playtest`).",
        ],
    }
