"""Pluggable generation, construction, and verification provider registry.

Discovers local deterministic & Blender/Roblox tools at runtime plus optional external
generative providers declared via `.game-forge/providers.json` or environment variables
(zero API keys required, zero vendor lock-in). Ranks providers per task domain, quality
requirements, determinism, compatibility, availability, and cost.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .blender_bridge import blender_version, find_blender
from .production_intelligence import PRODUCTION_DOMAINS
from .studio_mcp_client import find_studio_mcp_command

REPO_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class ProviderSpec:
    id: str
    name: str
    kind: str  # "deterministic" | "blender_procedural" | "cc0_library" | "engine_live" | "generative_external"
    domains: tuple[str, ...]
    cost: str  # "free_local" | "free_cc0" | "paid_api"
    determinism: float  # 0.0..1.0
    quality_ceiling: float  # 0.0..1.0
    roblox_compatibility: float  # 0.0..1.0
    strengths: tuple[str, ...]
    limitations: tuple[str, ...]
    invocation_hint: str
    env_key: str | None = None
    requires_blender: bool = False
    requires_studio_mcp: bool = False
    extra: dict[str, Any] = field(default_factory=dict)


BUILTIN_PROVIDERS: tuple[ProviderSpec, ...] = (
    ProviderSpec(
        id="blender_forge_bpy",
        name="Blender 4.5 Bespoke Modeling & Sculpting (`forge_bpy`)",
        kind="blender_procedural",
        domains=("mesh_prop", "character_mob", "rig_animation", "material_texture", "map_environment"),
        cost="free_local",
        determinism=0.92,
        quality_ceiling=0.95,
        roblox_compatibility=0.95,
        strengths=(
            "Full artistic & geometric control over silhouette, bevels, Metaballs/Voxel-Remesh, UVs, Cycles AO, and pivots",
            "Reproducible Python recipes allow surgical revision of individual defects without losing untouched parts",
            "Exports Roblox-ready GLB < 10k tris with baked PBR maps and LOD1",
        ),
        limitations=(
            "Requires local Blender 4.5+ installation",
            "Complex bipedal skeletal animation deformation takes careful rigging or OpenGame rigged base",
        ),
        invocation_hint="forge_blender(action='run_script', code=...) -> forge_audit(action='craft_inspect')",
        requires_blender=True,
    ),
    ProviderSpec(
        id="blender_studio_craft",
        name="Blender 4.5 Authored Hero/Nature/World Bases",
        kind="blender_procedural",
        domains=("character_mob", "mesh_prop", "map_environment"),
        cost="free_local",
        determinism=0.96,
        quality_ceiling=0.88,
        roblox_compatibility=0.95,
        strengths=(
            "37 audited Blender bases (trees with falling petals, desert/buildings, 9 zero-finding hero mobs) ready for rapid iteration or kitbashing",
            "Consistent Roblox scale, grounded contacts, outward normals, and PBR maps",
        ),
        limitations=(
            "Fixed preset families; custom game-specific silhouettes should use `blender_forge_bpy` or kitbashing",
        ),
        invocation_hint="forge_blender(action='generate_mob'|'generate_nature'|'generate_world') -> forge_audit(action='craft_inspect')",
        requires_blender=True,
    ),
    ProviderSpec(
        id="cc0_rigged_library",
        name="OpenGame Mixamo-Rigged Characters + Quaternius + Poly Haven / ambientCG CC0",
        kind="cc0_library",
        domains=("character_mob", "rig_animation", "material_texture", "mesh_prop", "map_environment"),
        cost="free_cc0",
        determinism=0.95,
        quality_ceiling=0.92,
        roblox_compatibility=0.92,
        strengths=(
            "2,375 artist-sculpted, Mixamo-rigged characters + 168 animations for real deforming locomotion/combat",
            "Photoreal scanned PBR textures (Poly Haven, ambientCG) and modular CC0 Quaternius packs",
        ),
        limitations=(
            "Requires internet access to fetch uncached assets and manual license/provenance verification before acceptance",
        ),
        invocation_hint="forge_cc0(action='search_characters'|'fetch_character'|'fetch_pbr'|'fetch_model')",
    ),
    ProviderSpec(
        id="deterministic_luau_kits",
        name="Strict `--!strict` Roblox Luau Systems, UI & `.rbxlx` Scaffold",
        kind="deterministic",
        domains=("gui_ui", "gameplay_system", "map_environment", "integrated_feature", "audio_ambience", "vfx_particles"),
        cost="free_local",
        determinism=1.0,
        quality_ceiling=0.94,
        roblox_compatibility=1.0,
        strengths=(
            "Zero-ambiguity server-authoritative `--!strict` Luau kits (CombatKit, DataKit, InteractKit, UiKit, VfxKit, AudioKit, TerrainRig, LightingRig)",
            "Passes static Roblox security and deprecation checks out of the box",
        ),
        limitations=(
            "Gameplay rules and custom HUDs still need bespoke domain logic authored to match the feature brief",
        ),
        invocation_hint="forge_project(action='init_roblox'|'export_rbxlx') + bespoke `--!strict` Luau + evaluate_gameplay_system/gui_ui",
    ),
    ProviderSpec(
        id="blender_vfx_and_audio_forge",
        name="Blender Shader VFX, Procedural Flipbooks, UI 9-Slice & Layered WAV Synth",
        kind="deterministic",
        domains=("vfx_particles", "audio_ambience", "gui_ui", "material_texture"),
        cost="free_local",
        determinism=0.97,
        quality_ceiling=0.87,
        roblox_compatibility=0.95,
        strengths=(
            "Produces padded transparent flipbooks (no border clipping), crisp 9-slice HUD kits, and zero-clipping WAV SFX offline",
            "Blender shader VFX adds bloom, directional slashes, and pixel-art grids when Blender is present",
        ),
        limitations=(
            "Complex vocal acting or orchestral scores benefit from optional external audio providers",
        ),
        invocation_hint="forge_vfx(action='render_blender_vfx'|'gen_flipbook_pack') / forge_project(action='gen_ui_kit'|'gen_sfx_pack')",
    ),
    ProviderSpec(
        id="procedural_mesh_catalog",
        name="Offline Parametric Stylized Mesh & Turret Generator",
        kind="deterministic",
        domains=("mesh_prop", "map_environment"),
        cost="free_local",
        determinism=1.0,
        quality_ceiling=0.72,
        roblox_compatibility=0.93,
        strengths=(
            "Zero-dependency instant greyboxing, calibrated sockets, baked palette baseColorTexture, and rebuilt articulated turrets",
            "Ideal for fast level blockouts and stylized hard-surface prototypes when Blender is unavailable",
        ),
        limitations=(
            "Lower organic/hero detail than bespoke Blender sculpting; hero monsters and flagship props should prefer Blender or rigged CC0",
        ),
        invocation_hint="forge_audit(action='craft_build') or forge_blender(action='generate_mesh')",
    ),
    ProviderSpec(
        id="roblox_studio_mcp",
        name="Live Roblox Studio Edit & Play-Client Verification Runtime",
        kind="engine_live",
        domains=PRODUCTION_DOMAINS,
        cost="free_local",
        determinism=0.90,
        quality_ceiling=1.0,
        roblox_compatibility=1.0,
        strengths=(
            "Live Edit & Play Client execution without cloud publishing: EditableMesh + SurfaceAppearance preview, live ScreenGui layout metrics, StudioInspect telemetry, console output, and real screenshots",
        ),
        limitations=(
            "Requires Roblox Studio open locally with Studio MCP enabled; Play Client EditableMesh requires Experience Settings -> Allow Mesh/Image APIs",
        ),
        invocation_hint="forge_audit(action='craft_studio_verify', playtest=True) / forge_production(action='studio_verify_ui')",
        requires_studio_mcp=True,
    ),
    # Optional pluggable external generative backends (auto-enabled only if API key / config is present).
    ProviderSpec(
        id="external_tripo_3d",
        name="External 3D Concept/Mesh Generator (Tripo API)",
        kind="generative_external",
        domains=("character_mob", "mesh_prop"),
        cost="paid_api",
        determinism=0.45,
        quality_ceiling=0.90,
        roblox_compatibility=0.78,
        strengths=(
            "Fast high-complexity organic concepts and creature base meshes from text/image prompts before Blender retopology/cleanup",
        ),
        limitations=(
            "Requires TRIPO_API_KEY, non-deterministic, always requires Blender decimation/UV/pivot cleanup and craft_inspect before Roblox import",
        ),
        invocation_hint="Generate base mesh -> optimize/clean in Blender -> forge_audit(action='craft_inspect')",
        env_key="TRIPO_API_KEY",
    ),
    ProviderSpec(
        id="external_gemini_image",
        name="External 2D Concept, UI Art & Texture Reference Generator (Gemini Image API)",
        kind="generative_external",
        domains=("gui_ui", "material_texture", "character_mob", "map_environment"),
        cost="paid_api",
        determinism=0.45,
        quality_ceiling=0.91,
        roblox_compatibility=0.85,
        strengths=(
            "Concept art turnaround sheets, custom UI emblems/backgrounds, decals, and stylised material reference plates",
        ),
        limitations=(
            "Requires GEMINI_API_KEY; concept images must still be turned into real responsive Luau UI or clean PBR textures",
        ),
        invocation_hint="Generate concept/decal plate -> integrate into Luau UI or PBR pack -> evaluate",
        env_key="GEMINI_API_KEY",
    ),
    ProviderSpec(
        id="external_elevenlabs_audio",
        name="External Audio, Voice & Foley Generator (ElevenLabs API)",
        kind="generative_external",
        domains=("audio_ambience",),
        cost="paid_api",
        determinism=0.50,
        quality_ceiling=0.94,
        roblox_compatibility=0.92,
        strengths=(
            "Rich creature vocals, realistic foley, dialogue TTS, and cinematic horror ambience loops",
        ),
        limitations=(
            "Requires ELEVENLABS_API_KEY; exported audio must still pass peak headroom & loop seam checks in evaluate_audio_ambience",
        ),
        invocation_hint="Generate audio -> convert to normalized WAV/OGG -> evaluate_audio_ambience",
        env_key="ELEVENLABS_API_KEY",
    ),
)


def _load_custom_providers(config_dir: Path | None = None) -> list[ProviderSpec]:
    """Load optional user/team custom providers from `.game-forge/providers.json`."""
    candidates = []
    if config_dir is not None:
        candidates.append(Path(config_dir) / "providers.json")
        candidates.append(Path(config_dir) / ".game-forge" / "providers.json")
    candidates.append(Path.cwd() / ".game-forge" / "providers.json")
    candidates.append(REPO_ROOT / ".game-forge" / "providers.json")

    loaded: list[ProviderSpec] = []
    seen_ids: set[str] = set()
    for path in candidates:
        if not path.is_file():
            continue
        try:
            raw = json.loads(path.read_text())
        except Exception:
            continue
        items = raw.get("providers", []) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
        for item in items:
            if not isinstance(item, dict) or not item.get("id") or item["id"] in seen_ids:
                continue
            domains = tuple(d for d in item.get("domains", []) if d in PRODUCTION_DOMAINS)
            if not domains:
                continue
            seen_ids.add(item["id"])
            loaded.append(
                ProviderSpec(
                    id=str(item["id"]),
                    name=str(item.get("name") or item["id"]),
                    kind=str(item.get("kind") or "generative_external"),
                    domains=domains,
                    cost=str(item.get("cost") or "paid_api"),
                    determinism=float(item.get("determinism", 0.5)),
                    quality_ceiling=float(item.get("quality_ceiling", 0.8)),
                    roblox_compatibility=float(item.get("roblox_compatibility", 0.8)),
                    strengths=tuple(str(s) for s in item.get("strengths", ())),
                    limitations=tuple(str(s) for s in item.get("limitations", ())),
                    invocation_hint=str(item.get("invocation_hint") or "Custom provider command"),
                    env_key=item.get("env_key"),
                    requires_blender=bool(item.get("requires_blender", False)),
                    requires_studio_mcp=bool(item.get("requires_studio_mcp", False)),
                    extra={k: v for k, v in item.items() if k not in {"id", "name", "kind", "domains"}},
                )
            )
    return loaded


def discover_providers(
    *,
    config_dir: Path | None = None,
    probe_runtime: bool = True,
) -> list[dict[str, Any]]:
    """Return all built-in and custom providers with live availability status."""
    blender_exe = find_blender() if probe_runtime else None
    blender_ver = blender_version(blender_exe) if blender_exe else None
    studio_cmd = find_studio_mcp_command() if probe_runtime else None

    all_specs = list(BUILTIN_PROVIDERS) + _load_custom_providers(config_dir)
    out: list[dict[str, Any]] = []
    for spec in all_specs:
        available = True
        reason = "Ready locally"
        if spec.requires_blender:
            available = blender_exe is not None
            reason = f"Blender {blender_ver or 'detected'} at {blender_exe}" if available else "Blender not found on PATH"
        elif spec.requires_studio_mcp:
            available = studio_cmd is not None
            reason = f"Studio MCP binary ready ({' '.join(studio_cmd)})" if available else "Roblox Studio MCP binary not detected"
        elif spec.env_key:
            available = bool(os.environ.get(spec.env_key, "").strip())
            reason = f"{spec.env_key} configured" if available else f"Optional: set {spec.env_key} to enable"
        elif spec.kind == "cc0_library":
            reason = "Available (requires network for uncached downloads)"

        out.append(
            {
                "id": spec.id,
                "name": spec.name,
                "kind": spec.kind,
                "domains": list(spec.domains),
                "available": available,
                "availability_reason": reason,
                "cost": spec.cost,
                "determinism": spec.determinism,
                "quality_ceiling": spec.quality_ceiling,
                "roblox_compatibility": spec.roblox_compatibility,
                "strengths": list(spec.strengths),
                "limitations": list(spec.limitations),
                "invocation_hint": spec.invocation_hint,
            }
        )
    return out


def select_provider(
    domain: str,
    *,
    prefer_deterministic: bool = True,
    allow_paid_external: bool = False,
    needs_rigged_deformation: bool = False,
    custom_silhouette: bool = True,
    config_dir: Path | None = None,
    probe_runtime: bool = True,
) -> dict[str, Any]:
    """Rank available providers for a task domain and explain the selection + fallbacks."""
    if domain not in PRODUCTION_DOMAINS:
        raise ValueError(f"Unknown production domain '{domain}'")

    discovered = discover_providers(config_dir=config_dir, probe_runtime=probe_runtime)
    candidates = [p for p in discovered if domain in p["domains"] and p["kind"] != "engine_live"]
    verifier = next((p for p in discovered if p["id"] == "roblox_studio_mcp"), None)

    scored: list[tuple[float, dict[str, Any], list[str]]] = []
    for p in candidates:
        reasons: list[str] = []
        if not p["available"]:
            scored.append((-10.0, p, [f"Unavailable: {p['availability_reason']}"]))
            continue
        if p["cost"] == "paid_api" and not allow_paid_external:
            scored.append((-5.0, p, ["Skipped paid external API (set allow_paid_external=True to enable)"]))
            continue

        score = (
            p["quality_ceiling"] * 0.45
            + p["roblox_compatibility"] * 0.35
            + p["determinism"] * (0.25 if prefer_deterministic else 0.10)
        )
        if p["cost"] in ("free_local", "free_cc0"):
            score += 0.08
            reasons.append("Zero API cost")

        # Domain-aware expertise biases
        if domain in ("gui_ui", "gameplay_system", "integrated_feature") and p["id"] == "deterministic_luau_kits":
            score += 0.30
            reasons.append("Strict deterministic Luau is far more reliable for UI/gameplay systems")
        if domain == "rig_animation" and needs_rigged_deformation and p["id"] == "cc0_rigged_library":
            score += 0.32
            reasons.append("Mixamo-rigged character library supplies verified deforming skeletons & animation clips")
        if domain == "character_mob":
            if needs_rigged_deformation and p["id"] == "cc0_rigged_library":
                score += 0.28
                reasons.append("Real skeletal deformation needed for locomotion/combat")
            elif custom_silhouette and p["id"] == "blender_forge_bpy":
                score += 0.24
                reasons.append("Bespoke Blender sculpting/remeshing supports custom horror/hero silhouettes")
        if domain == "mesh_prop":
            if custom_silhouette and p["id"] == "blender_forge_bpy":
                score += 0.22
                reasons.append("Bespoke Blender modeling beats generic primitive assembly on custom silhouettes")
            elif not custom_silhouette and p["id"] == "blender_studio_craft":
                score += 0.18
                reasons.append("Audited Blender preset base gives fast high-detail starting geometry")
        if domain == "vfx_particles" and p["id"] == "blender_vfx_and_audio_forge":
            score += 0.22
            reasons.append("Padded flipbooks + Roblox emitter configs avoid square border clipping and default sparkles")
        if domain == "audio_ambience":
            if allow_paid_external and p["id"] == "external_elevenlabs_audio":
                score += 0.24
                reasons.append("Generative foley/vocals excels for organic creature sounds & dialogue")
            elif p["id"] == "blender_vfx_and_audio_forge":
                score += 0.22
                reasons.append("Deterministic normalized WAV synth works offline with zero latency")
        if domain == "material_texture" and p["id"] == "cc0_rigged_library":
            score += 0.18
            reasons.append("Studio-scanned Poly Haven / ambientCG CC0 maps deliver authentic surface response")

        scored.append((round(score, 4), p, reasons))

    scored.sort(key=lambda item: item[0], reverse=True)
    ranked = [
        {
            "id": p["id"],
            "name": p["name"],
            "kind": p["kind"],
            "available": p["available"],
            "score": sc,
            "reasons": rs,
            "invocation_hint": p["invocation_hint"],
        }
        for sc, p, rs in scored
    ]
    primary = next((r for r in ranked if r["available"] and r["score"] > 0), None)
    fallbacks = [r for r in ranked if r["available"] and r["score"] > 0 and (primary is None or r["id"] != primary["id"])]
    return {
        "domain": domain,
        "recommended": primary,
        "fallbacks": fallbacks[:3],
        "ranked_all": ranked,
        "live_verifier": {
            "id": verifier["id"],
            "available": verifier["available"],
            "reason": verifier["availability_reason"],
            "invocation_hint": verifier["invocation_hint"],
        }
        if verifier
        else None,
    }


def invoke_custom_provider(
    provider_id: str,
    *,
    prompt: str,
    out_dir: Path,
    asset_name: str = "generated_asset",
    config_dir: Path | None = None,
    timeout: int = 180,
) -> dict[str, Any]:
    """Execute a custom pluggable provider configured with a list `command` template in `.game-forge/providers.json`.

    Safe list-argument execution (no shell=True). Template tokens `{prompt}`, `{out_dir}`, and
    `{asset_name}` are substituted per argv item. Newly written files in `out_dir` are returned.
    """
    import subprocess

    customs = _load_custom_providers(config_dir)
    spec = next((c for c in customs if c.id == provider_id), None)
    if spec is None:
        raise ValueError(f"Custom provider `{provider_id}` not found in `.game-forge/providers.json`")
    if spec.env_key and not os.environ.get(spec.env_key, "").strip():
        raise RuntimeError(f"Provider `{provider_id}` requires environment variable `{spec.env_key}`")
    cmd_tpl = spec.extra.get("command")
    if not isinstance(cmd_tpl, list) or not cmd_tpl or not all(isinstance(x, str) for x in cmd_tpl):
        raise ValueError(f"Custom provider `{provider_id}` has no executable string-list `command` template")

    out_p = Path(out_dir)
    out_p.mkdir(parents=True, exist_ok=True)
    before = {p.resolve() for p in out_p.rglob("*") if p.is_file()}
    tokens = {"prompt": prompt, "out_dir": str(out_p.resolve()), "asset_name": asset_name}
    argv = [arg.format_map(tokens) for arg in cmd_tpl]

    proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
    after = {p.resolve() for p in out_p.rglob("*") if p.is_file()}
    created = sorted(str(p) for p in (after - before))
    return {
        "ok": proc.returncode == 0,
        "provider_id": provider_id,
        "returncode": proc.returncode,
        "created_files": created,
        "stdout_tail": proc.stdout[-600:],
        "stderr_tail": proc.stderr[-600:],
    }
