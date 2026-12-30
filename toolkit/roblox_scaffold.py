"""Scaffold a complete Rojo 7.7.1+ Roblox Studio project pre-wired with ForgeKit & studio assets.

Supports tiered asset sourcing:
  - `cc0`     : Downloads real CC0 studio-scanned PBR textures & artist-modeled 3D props
                from Poly Haven (with style-aware post-processing) + Blender-sculpted hero/VFX meshes.
  - `blender` : Uses local Blender 4.5 sculpted hero/VFX meshes (+ 3D previews) with offline PBR/VFX.
  - `offline` : Zero-network deterministic fallback (fast for CI/tests or airgapped setups).
  - `auto`    : Uses `blender` sculpting automatically when Blender is installed, else `offline`.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from .audio_forge import generate_sfx_pack
from .blender_bridge import find_blender
from .blender_forge import BLENDER_SCULPT_PRESETS, sculpt_mesh_in_blender
from .cc0_library import fetch_style_cc0_pack
from .mesh_generator import generate_mesh_asset
from .pbr_generator import generate_pbr_pack
from .roblox_cloud import upload_roblox_assets
from .roblox_rbxlx import ROBLOX_GENRES, build_genre_scripts, export_rbxlx_place
from .style_profiles import get_style_profile
from .ui_forge import generate_ui_kit
from .vfx_generator import generate_vfx_pack

REPO_ROOT = Path(__file__).resolve().parents[1]
ROBLOX_KIT_DIR = REPO_ROOT / "kits/roblox"

STARTER_SERVER_MAIN = """--!strict
-- Entry server bootstrapper applying studio-calibrated lighting on startup.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ForgeKit = ReplicatedStorage:WaitForChild("ForgeKit")
local LightingRig = require(ForgeKit:WaitForChild("LightingRig"))

LightingRig.Apply("{mood}")
"""

STARTER_CLIENT_MAIN = """--!strict
-- Entry client bootstrapper initializing camera feel, style profile, and VFX bindings.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ForgeKit = ReplicatedStorage:WaitForChild("ForgeKit")
local CameraFeel = require(ForgeKit:WaitForChild("CameraFeel"))
local StyleKit = require(ForgeKit:WaitForChild("StyleKit"))
local VfxKit = require(ForgeKit:WaitForChild("VfxKit"))

CameraFeel.Start()
VfxKit.SetDefaultPalette("{vfx_palette}")

local _styleConfig = StyleKit.GetConfig("{style}")

-- Replace empty strings after uploading generated PNGs from assets/vfx/ in Roblox Studio
-- (Asset Manager or Roblox Studio MCP `upload_image`).
VfxKit.Configure({{
	FireBurstFlipbook = "",
	SmokePlumeFlipbook = "",
	ImpactBurstFlipbook = "",
	LightningFlipbook = "",
	AnimeImpactFlipbook = "",
	PetalEmberFlipbook = "",
	SlashCrescent = "",
	FlameScrollTile = "",
	ShockwaveRing = "",
	SoftSpark = "",
	MagicRuneCircle = "",
	CausticEnergyTile = "",
}})
"""


def init_roblox_project(
    target_dir: Path,
    name: str = "RobloxForgeGame",
    style: str = "dark_fantasy",
    mood: str | None = None,
    vfx_palette: str | None = None,
    pbr_presets: tuple[str, ...] | None = None,
    mesh_presets: tuple[str, ...] | None = None,
    texture_size: int = 512,
    with_assets: bool = True,
    source: str = "auto",
    genre: str | None = None,
    biome: str | None = None,
    export_rbxlx: bool = False,
) -> dict[str, Any]:
    """Create a Rojo 7.7.1+ project with 11 --!strict ForgeKit Luau modules, Studio plugin, and studio assets."""
    if genre is not None and genre not in ROBLOX_GENRES:
        raise ValueError(f"Unknown genre '{genre}'. Choose from: {', '.join(ROBLOX_GENRES)}")
    profile = get_style_profile(style)
    resolved_mood = mood or profile["mood"]
    resolved_palette = vfx_palette or profile["vfx_palette"]
    resolved_pbr = tuple(pbr_presets) if pbr_presets is not None else tuple(profile["pbr_presets"])
    resolved_meshes = tuple(mesh_presets) if mesh_presets is not None else tuple(profile["mesh_presets"])

    target = Path(target_dir)
    shared_kit = target / "src/shared/ForgeKit"
    server_dir = target / "src/server"
    client_dir = target / "src/client"
    tools_dir = target / "studio_tools"
    for d in (shared_kit, server_dir, client_dir, tools_dir):
        d.mkdir(parents=True, exist_ok=True)

    proj = json.loads((ROBLOX_KIT_DIR / "default.project.json").read_text())
    proj["name"] = name
    (target / "default.project.json").write_text(json.dumps(proj, indent=2) + "\n")
    shutil.copy2(ROBLOX_KIT_DIR / "rokit.toml", target / "rokit.toml")

    kit_modules = (
        "LightingRig.luau",
        "TerrainRig.luau",
        "VfxKit.luau",
        "PbrBinder.luau",
        "CameraFeel.luau",
        "StyleKit.luau",
        "AudioKit.luau",
        "HudKit.luau",
        "CombatKit.luau",
        "InteractKit.luau",
        "DataKit.luau",
    )
    for mod in kit_modules:
        shutil.copy2(ROBLOX_KIT_DIR / mod, shared_kit / mod)
    shutil.copy2(ROBLOX_KIT_DIR / "StudioInspect.luau", tools_dir / "StudioInspect.luau")
    if (ROBLOX_KIT_DIR / "GameForgePlugin.luau").is_file():
        shutil.copy2(ROBLOX_KIT_DIR / "GameForgePlugin.luau", tools_dir / "GameForgePlugin.luau")

    server_main = server_dir / "Main.server.luau"
    client_main = client_dir / "Main.client.luau"
    if genre is not None:
        s_src, c_src = build_genre_scripts(genre, style, resolved_mood, resolved_palette, biome=biome)
        if not server_main.exists():
            server_main.write_text(s_src)
        if not client_main.exists():
            client_main.write_text(c_src)
    else:
        if not server_main.exists():
            server_main.write_text(STARTER_SERVER_MAIN.format(mood=resolved_mood))
        if not client_main.exists():
            client_main.write_text(
                STARTER_CLIENT_MAIN.format(style=style, vfx_palette=resolved_palette)
            )

    has_blender = find_blender() is not None
    use_blender_sculpt = has_blender and source in ("auto", "blender", "cc0")
    generated: dict[str, Any] = {"pbr": [], "vfx": None, "meshes": [], "cc0": None}

    if with_assets:
        if source == "cc0":
            generated["cc0"] = fetch_style_cc0_pack(
                style=style,
                out_dir=target / "assets/cc0",
                resolution="1k",
                size=texture_size,
            )
        else:
            for p in resolved_pbr:
                generated["pbr"].append(
                    generate_pbr_pack(p, target / "assets/pbr" / p, size=texture_size)
                )

        generated["vfx"] = generate_vfx_pack(
            target / "assets/vfx", size=texture_size, palette=resolved_palette, style=style
        )

        for m in resolved_meshes:
            if use_blender_sculpt and m in BLENDER_SCULPT_PRESETS:
                res = sculpt_mesh_in_blender(m, target / "assets/meshes", make_preview=False)
                if res.get("ok"):
                    generated["meshes"].append(res)
                    continue
            generated["meshes"].append(generate_mesh_asset(m, target / "assets/meshes"))

        if genre is not None:
            generated["ui"] = generate_ui_kit(
                target / "assets/ui", style=style, size=min(256, max(128, texture_size))
            )
            generated["audio"] = generate_sfx_pack(target / "assets/audio", style=style)
            upload_roblox_assets(
                target / "assets",
                registry_luau=shared_kit / "AssetRegistry.luau",
                dry_run=True,
            )

    rbxlx_info = None
    if export_rbxlx or genre is not None or biome is not None:
        rbxlx_path = target / f"{name}.rbxlx"
        rbxlx_info = export_rbxlx_place(
            rbxlx_path,
            style=style,
            genre=genre or "town_sim",
            name=name,
            biome=biome,
        )

    style_summary = {
        "name": name,
        "style": style,
        "genre": genre,
        "style_label": profile["label"],
        "asset_source": source,
        "mood": resolved_mood,
        "alt_moods": list(profile["alt_moods"]),
        "vfx_palette": resolved_palette,
        "outline_mode": profile["outline_mode"],
        "ambient_weather": profile["ambient_weather"],
        "pbr_presets": list(resolved_pbr),
        "mesh_presets": list(resolved_meshes),
        "rbxlx_place": rbxlx_info["file"] if rbxlx_info else None,
    }
    (target / "FORGE_STYLE_GUIDE.json").write_text(json.dumps(style_summary, indent=2) + "\n")

    return {
        "project_dir": str(target),
        "name": name,
        "style": style,
        "genre": genre,
        "asset_source": source,
        "mood": resolved_mood,
        "vfx_palette": resolved_palette,
        "kit_modules": list(kit_modules),
        "studio_inspect": str(tools_dir / "StudioInspect.luau"),
        "studio_plugin": str(tools_dir / "GameForgePlugin.luau"),
        "rbxlx_place": rbxlx_info["file"] if rbxlx_info else None,
        "style_guide": str(target / "FORGE_STYLE_GUIDE.json"),
        "generated": generated,
    }
