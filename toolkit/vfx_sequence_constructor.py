"""Agentic Cinematic VFX Timeline Constructor (`construct_vfx_sequence`).

Lets AI agents author Moon-Animator-grade, multi-beat Roblox Studio VFX sequences declaratively
via `vfx_spec` (or starter archetypes: `chromatic_opus`, `crimson_reaper_cleave`, `void_singularity`,
`celestial_pillar`) combining:
  - 6 sculpted 3D EditableMesh VFX primitives (`vfx_mesh_forge`)
  - 1-EditableImage 6-texture Cinematic VFX Atlas (`vfx_studio_runtime`: prism curtain, ground shockwave,
    impact starburst flare, screen-edge chromatic aberration vignette, void eclipse core, slash streak)
  - 60 FPS Luau timeline sequencer (`kits/roblox/ForgeVfxSequencer.luau`)
  - Automatic Pro VFX Director quality gate (`evaluate_vfx_sequence`)!
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from .production_evaluators import evaluate_vfx_sequence
from .studio_preview import _luau_long_string
from .vfx_mesh_forge import build_vfx_mesh_pack
from .vfx_studio_runtime import build_cinematic_vfx_textures

REPO_ROOT = Path(__file__).resolve().parents[1]

VFX_SEQUENCE_ARCHETYPES: tuple[str, ...] = (
    "chromatic_opus",
    "crimson_reaper_cleave",
    "void_singularity",
    "celestial_pillar",
)

VFX_SEQUENCE_SPEC_SCHEMA: dict[str, Any] = {
    "description": "Declarative 4-beat cinematic Roblox VFX timeline for ForgeVfxSequencer (anticipation -> impact frame -> 3D mesh/prism burst -> ground smoke dissipation).",
    "required_keys": ["name", "style", "duration", "meshes", "whips", "surfaces", "bursts", "shards", "lights", "impactFrames"],
    "mesh_primitives": ["vfx_halo_ring", "vfx_sky_pillar", "vfx_impact_crown", "vfx_slash_crescent", "vfx_vortex_ribbon", "vfx_prism_shard", "void_sphere"],
    "surface_kinds": ["ground_disc", "prism_curtain", "cross_flare", "void_eclipse"],
    "whip_paths": ["arc_over", "sky_vortex", "diagonal_lash", "orbit_ring"],
    "burst_kinds": ["smoke_ring", "smoke_plume", "prism_sparks", "void_ink"],
    "easings": ["OutExpo", "OutQuint", "OutCubic", "InExpo", "InQuad", "InOutQuad", "OutBack", "Linear"],
}


def build_chromatic_opus_spec(name: str = "ChromaticOpus") -> dict[str, Any]:
    """Full 4-Act 'Chromatic Opus' cinematic sequence (4.6s):
      Beat 1 (0.00-0.85s): Parabolic Ink/Prism Whip Arc + Descending Helical Sky Vortex
      Beat 2 (0.82-1.36s): Pitch-Black Void Singularity Implosion + FOV Tighten Anticipation
      Beat 3 (1.38-2.95s): 2-Frame Monochrome Impact Flash + Magenta/Cyan Chromatic Aberration +
                           Dual Stacked White Halo Rings + Fluted Chromatic Prism Sky Pillar +
                           Counter-Rotated White & Void-Ink Jagged Spike Crowns + 3D Slash Crescents +
                           Rippling Ground Shockwave Disc + 20 Obsidian/Emerald/Prism Debris Shards +
                           Orbiting Rainbow Streak Trails!
      Beat 4 (1.42-4.50s): Wide Rolling Ground Smoke Shockwave Ring + Rising Mist Dissipation!
    """
    return {
        "name": name,
        "style": "chromatic_opus",
        "duration": 4.6,
        "meshes": [
            # BEAT 1: Descending swirling ink & white vortex ribbon spiral
            {
                "id": "ChargeVortexInk",
                "mesh": "vfx_vortex_ribbon",
                "material": "SmoothPlastic",
                "startTime": 0.12,
                "duration": 0.78,
                "easing": "InQuad",
                "offset0": [0, 14, 0],
                "offset1": [0, 0.5, 0],
                "scale0": [4.6, 5.5, 4.6],
                "scale1": [0.9, 1.4, 0.9],
                "rotDeg0": [0, 0, 0],
                "rotDeg1": [0, 420, 0],
                "spinDegPerSec": [0, 260, 0],
                "color0": [8, 8, 12],
                "color1": [4, 4, 8],
                "trans0": 0.08,
                "trans1": 1.0,
                "fadeInFrac": 0.12,
                "holdFrac": 0.65,
            },
            # BEAT 2: Pitch-black Void Singularity Implosion Sphere (snaps wide then collapses tight before detonation!)
            {
                "id": "VoidImplosionExpand",
                "mesh": "void_sphere",
                "material": "SmoothPlastic",
                "startTime": 0.80,
                "duration": 0.24,
                "easing": "OutExpo",
                "offset0": [0, 5.5, 0],
                "offset1": [0, 5.5, 0],
                "scale0": [0.4, 0.4, 0.4],
                "scale1": [7.2, 7.2, 7.2],
                "color0": [3, 3, 6],
                "color1": [2, 2, 5],
                "trans0": 0.0,
                "trans1": 0.0,
                "fadeInFrac": 0.05,
                "holdFrac": 0.95,
            },
            {
                "id": "VoidImplosionCollapse",
                "mesh": "void_sphere",
                "material": "SmoothPlastic",
                "startTime": 1.04,
                "duration": 0.34,
                "easing": "InExpo",
                "offset0": [0, 5.5, 0],
                "offset1": [0, 5.2, 0],
                "scale0": [7.2, 7.2, 7.2],
                "scale1": [0.25, 0.25, 0.25],
                "color0": [2, 2, 5],
                "color1": [255, 255, 255],
                "trans0": 0.0,
                "trans1": 0.1,
                "fadeInFrac": 0.02,
                "holdFrac": 0.88,
            },
            # BEAT 3: SIGNATURE DUAL STACKED RAZOR-THIN LUMINOUS WHITE HALO RINGS (Matches thumb_maxres.jpg!)
            {
                "id": "HaloRingLower",
                "mesh": "vfx_halo_ring",
                "material": "Neon",
                "startTime": 1.38,
                "duration": 1.45,
                "easing": "OutExpo",
                "offset0": [0, 3.8, 0],
                "offset1": [0, 4.8, 0],
                "scale0": [1.5, 6.0, 1.5],
                "scale1": [19.5, 4.2, 19.5],
                "spinDegPerSec": [0, 65, 0],
                "color0": [255, 255, 255],
                "color1": [232, 240, 255],
                "trans0": 0.0,
                "trans1": 1.0,
                "fadeInFrac": 0.03,
                "holdFrac": 0.50,
            },
            {
                "id": "HaloRingUpper",
                "mesh": "vfx_halo_ring",
                "material": "Neon",
                "startTime": 1.41,
                "duration": 1.55,
                "easing": "OutExpo",
                "offset0": [0, 10.0, 0],
                "offset1": [0, 17.5, 0],
                "scale0": [1.2, 6.0, 1.2],
                "scale1": [17.8, 4.4, 17.8],
                "spinDegPerSec": [0, -55, 0],
                "color0": [255, 255, 255],
                "color1": [235, 232, 255],
                "trans0": 0.0,
                "trans1": 1.0,
                "fadeInFrac": 0.03,
                "holdFrac": 0.52,
            },
            # BEAT 3: DARK TRANSLUCENT OBSIDIAN SKY COLUMN + RAZOR-THIN WHITE CENTRAL LIGHTNING CORE!
            {
                "id": "SkyPillarWhiteNeedle",
                "mesh": "vfx_sky_pillar",
                "material": "Neon",
                "startTime": 1.38,
                "duration": 1.30,
                "easing": "OutQuint",
                "offset0": [0, 0.0, 0],
                "offset1": [0, 0.0, 0],
                "scale0": [1.4, 2.0, 1.4],
                "scale1": [0.42, 18.0, 0.42],
                "spinDegPerSec": [0, 180, 0],
                "color0": [255, 255, 255],
                "color1": [228, 238, 255],
                "trans0": 0.04,
                "trans1": 1.0,
                "fadeInFrac": 0.03,
                "holdFrac": 0.42,
            },
            {
                "id": "SkyPillarObsidianGlass",
                "mesh": "vfx_sky_pillar",
                "material": "SmoothPlastic",
                "startTime": 1.39,
                "duration": 1.45,
                "easing": "OutExpo",
                "offset0": [0, 0.0, 0],
                "offset1": [0, 0.0, 0],
                "scale0": [2.0, 1.5, 2.0],
                "scale1": [4.4, 17.0, 4.4],
                "spinDegPerSec": [0, -65, 0],
                "color0": [6, 7, 11],
                "color1": [12, 14, 20],
                "trans0": 0.54,
                "trans1": 1.0,
                "fadeInFrac": 0.05,
                "holdFrac": 0.46,
            },
            # BEAT 3: SOARING RAZOR-NEEDLE IMPACT SPEARS (White Inner + Obsidian Outer piercing up through Upper Halo!)
            {
                "id": "ImpactCrownWhite",
                "mesh": "vfx_impact_crown",
                "material": "Neon",
                "startTime": 1.38,
                "duration": 1.10,
                "easing": "OutExpo",
                "offset0": [0, 0.2, 0],
                "offset1": [0, 0.4, 0],
                "scale0": [1.2, 1.4, 1.2],
                "scale1": [7.8, 9.6, 7.8],
                "rotDeg0": [0, 0, 0],
                "rotDeg1": [0, 22, 0],
                "color0": [255, 255, 255],
                "color1": [228, 236, 252],
                "trans0": 0.04,
                "trans1": 1.0,
                "fadeInFrac": 0.03,
                "holdFrac": 0.42,
            },
            {
                "id": "ImpactCrownInk",
                "mesh": "vfx_impact_crown",
                "material": "SmoothPlastic",
                "startTime": 1.41,
                "duration": 1.05,
                "easing": "OutExpo",
                "offset0": [0, 0.2, 0],
                "offset1": [0, 0.3, 0],
                "scale0": [1.6, 1.6, 1.6],
                "scale1": [9.2, 7.6, 9.2],
                "rotDeg0": [0, 28, 0],
                "rotDeg1": [0, -14, 0],
                "color0": [5, 6, 10],
                "color1": [12, 14, 20],
                "trans0": 0.14,
                "trans1": 1.0,
                "fadeInFrac": 0.04,
                "holdFrac": 0.38,
            },
            # BEAT 3: SLEEK RAZOR-THIN SWEEPING SLASH CRESCENTS!
            {
                "id": "SlashCrescentA",
                "mesh": "vfx_slash_crescent",
                "material": "Neon",
                "startTime": 1.40,
                "duration": 0.78,
                "easing": "OutExpo",
                "offset0": [0, 5.4, 0],
                "offset1": [0, 7.2, 0],
                "scale0": [2.4, 1.4, 2.4],
                "scale1": [15.5, 2.2, 15.5],
                "rotDeg0": [14, -40, 10],
                "rotDeg1": [14, 185, 10],
                "color0": [255, 255, 255],
                "color1": [210, 232, 255],
                "trans0": 0.10,
                "trans1": 1.0,
                "fadeInFrac": 0.05,
                "holdFrac": 0.38,
            },
            {
                "id": "SlashCrescentB",
                "mesh": "vfx_slash_crescent",
                "material": "SmoothPlastic",
                "startTime": 1.44,
                "duration": 0.82,
                "easing": "OutExpo",
                "offset0": [0, 8.2, 0],
                "offset1": [0, 10.4, 0],
                "scale0": [2.6, 1.4, 2.6],
                "scale1": [16.8, 1.9, 16.8],
                "rotDeg0": [-16, 140, -12],
                "rotDeg1": [-16, -90, -12],
                "color0": [7, 8, 12],
                "color1": [16, 18, 24],
                "trans0": 0.16,
                "trans1": 1.0,
                "fadeInFrac": 0.06,
                "holdFrac": 0.36,
            },
        ],
        "whips": [
            # BEAT 1: High curved ink-and-white parabolic whip arc + descending sky vortex
            {"id": "IntroWhipArc", "path": "arc_over", "startTime": 0.02, "duration": 0.56, "radius": 18, "height": 18, "yawDeg": 25, "width": 1.4, "palette": "mono_white", "trailLifetime": 0.42},
            {"id": "SkyVortexWhip", "path": "sky_vortex", "startTime": 0.16, "duration": 0.68, "radius": 11, "height": 34, "yawDeg": 0, "width": 1.6, "palette": "chromatic_opus", "trailLifetime": 0.45},
            # BEAT 3: Razor-fast orbiting prismatic rainbow light streaks whipping around the detonation pillar!
            {"id": "PrismOrbitA", "path": "orbit_ring", "startTime": 1.38, "duration": 0.95, "radius": 20, "height": 10, "yawDeg": 0, "width": 1.3, "palette": "chromatic_opus", "trailLifetime": 0.48},
            {"id": "PrismOrbitB", "path": "orbit_ring", "startTime": 1.42, "duration": 0.95, "radius": 24, "height": 14, "yawDeg": 160, "width": 1.1, "palette": "chromatic_opus", "trailLifetime": 0.45},
            {"id": "DiagonalChromaticLash", "path": "diagonal_lash", "startTime": 1.40, "duration": 0.62, "radius": 22, "height": 12, "yawDeg": -35, "width": 1.8, "palette": "chromatic_opus", "trailLifetime": 0.40},
        ],
        "surfaces": [
            # BEAT 2: Pitch-black Void Eclipse Corona during implosion anticipation!
            {
                "id": "VoidEclipseCore",
                "kind": "void_eclipse",
                "texture": "void_core",
                "startTime": 0.82,
                "duration": 0.56,
                "easing": "InExpo",
                "offset": [0, 5.5, 0],
                "size0": [19, 19, 1],
                "size1": [1.2, 1.2, 1],
                "spinDegPerSec": 180,
                "brightness": 2.4,
                "trans0": 0.02,
                "holdFrac": 0.72,
            },
            # BEAT 3: DELICATE TRANSLUCENT VERTICAL GLASSY PRISM CURTAINS + FLOATING OPTICAL DISPERSION HALOS!
            {
                "id": "PrismSkyCurtainMain",
                "kind": "prism_curtain",
                "texture": "prism_curtain",
                "startTime": 1.38,
                "duration": 1.65,
                "easing": "OutExpo",
                "offset": [0, 16.0, 0],
                "size0": [6, 10, 1],
                "size1": [22, 42, 1],
                "spinDegPerSec": 18,
                "brightness": 2.2,
                "trans0": 0.18,
                "holdFrac": 0.48,
            },
            {
                "id": "PrismBokehGlowLeft",
                "kind": "cross_flare",
                "texture": "impact_flare",
                "startTime": 1.41,
                "duration": 1.25,
                "easing": "OutExpo",
                "offset": [-11.5, 8.2, 2.5],
                "size0": [6, 6, 1],
                "size1": [28, 28, 1],
                "spinDegPerSec": 18,
                "brightness": 1.75,
                "trans0": 0.52,
                "holdFrac": 0.40,
            },
            {
                "id": "PrismBokehGlowRight",
                "kind": "cross_flare",
                "texture": "impact_flare",
                "startTime": 1.43,
                "duration": 1.25,
                "easing": "OutExpo",
                "offset": [12.5, 11.4, -1.8],
                "size0": [6, 6, 1],
                "size1": [30, 30, 1],
                "spinDegPerSec": -20,
                "brightness": 1.75,
                "trans0": 0.52,
                "holdFrac": 0.40,
            },
            # BEAT 3: EXPANDING CONCENTRIC RIPPLING GROUND SHOCKWAVE DISCS (100% flat on floor, zero z-fighting!)
            {
                "id": "GroundRipplePrimary",
                "kind": "ground_disc",
                "texture": "shockwave_ring",
                "startTime": 1.38,
                "duration": 1.35,
                "easing": "OutExpo",
                "offset": [0, 0.22, 0],
                "size0": [4, 1, 4],
                "size1": [48, 1, 48],
                "spinDegPerSec": 14,
                "brightness": 2.1,
                "trans0": 0.14,
                "holdFrac": 0.42,
            },
            {
                "id": "GroundRippleEcho",
                "kind": "ground_disc",
                "texture": "shockwave_ring",
                "startTime": 1.54,
                "duration": 1.48,
                "easing": "OutQuint",
                "offset": [0, 0.34, 0],
                "size0": [3, 1, 3],
                "size1": [56, 1, 56],
                "spinDegPerSec": -18,
                "brightness": 1.8,
                "trans0": 0.26,
                "holdFrac": 0.36,
            },
            # BEAT 3: BLINDING 3-PLANE STARBURST IMPACT FLARE FLASH AT GROUND ZERO!
            {
                "id": "DetonationStarburst",
                "kind": "cross_flare",
                "texture": "impact_flare",
                "startTime": 1.38,
                "duration": 0.52,
                "easing": "OutExpo",
                "offset": [0, 6.2, 0],
                "size0": [6, 6, 1],
                "size1": [36, 36, 1],
                "spinDegPerSec": 48,
                "brightness": 3.0,
                "trans0": 0.04,
                "holdFrac": 0.26,
            },
        ],
        "bursts": [
            {"kind": "void_ink", "startTime": 0.84, "count": 26, "offset": [0, 5.2, 0], "emitterSize": [4, 4, 4]},
            # BEAT 3 + BEAT 4: Rich multi-wave volumetric ground shockwave smoke ring + rising plumes + velocity-stretched sparks!
            {"kind": "smoke_ring", "startTime": 1.38, "count": 72, "offset": [0, 1.1, 0], "emitterSize": [7, 0.8, 7]},
            {"kind": "smoke_ring", "startTime": 1.52, "count": 48, "offset": [0, 1.8, 0], "emitterSize": [12, 1.2, 12]},
            {"kind": "prism_sparks", "startTime": 1.38, "count": 56, "offset": [0, 4.5, 0], "emitterSize": [4, 4, 4], "palette": "chromatic_opus"},
            {"kind": "smoke_plume", "startTime": 1.50, "count": 42, "offset": [0, 2.5, 0], "emitterSize": [14, 1.8, 14]},
        ],
        "shards": [
            {"startTime": 1.39, "count": 20},
        ],
        "lights": [
            {"startTime": 1.38, "duration": 0.85, "brightness": 8.0, "range": 68, "color": [255, 255, 255], "offset": [0, 8, 0]},
        ],
        "impactFrames": [
            # Anticipation FOV tighten during Void Singularity implosion!
            {"startTime": 0.84, "duration": 0.52, "fovDelta": -12, "fovSmooth": True, "shake": 0.12, "caIntensity": 0.18},
            # 2-Frame stark high-contrast monochrome Anime Impact Flash + intense Magenta/Cyan Chromatic Aberration!
            {"startTime": 1.38, "duration": 0.11, "contrast": 1.35, "brightness": 0.24, "saturation": -0.75, "bloom": 2.4, "caIntensity": 0.92, "fovDelta": 14, "shake": 1.15},
            # Aftershock prismatic bloom & lingering screen-edge Chromatic Aberration decay!
            {"startTime": 1.49, "duration": 0.55, "contrast": 0.25, "saturation": 0.35, "bloom": 1.3, "caIntensity": 0.62, "fovDelta": 8, "shake": 0.55},
        ],
    }


def _retheme_spec(base: dict[str, Any], *, name: str, style: str, palette: str, accent_rgb: list[int], core_rgb: list[int]) -> dict[str, Any]:
    spec = json.loads(json.dumps(base))
    spec["name"] = name
    spec["style"] = style
    for w in spec.get("whips", []):
        if w.get("palette") == "chromatic_opus":
            w["palette"] = palette
    for b in spec.get("bursts", []):
        if b.get("palette") == "chromatic_opus":
            b["palette"] = palette
    for m in spec.get("meshes", []):
        if m.get("material") == "Neon":
            m["color0"] = core_rgb
            m["color1"] = accent_rgb
    for l in spec.get("lights", []):
        l["color"] = accent_rgb
    return spec


def build_preset_vfx_spec(archetype: str, *, name: str | None = None) -> dict[str, Any]:
    base = build_chromatic_opus_spec(name=name or "ChromaticOpus")
    if archetype == "chromatic_opus":
        return base
    if archetype == "crimson_reaper_cleave":
        return _retheme_spec(base, name=name or "CrimsonReaperCleave", style="crimson_reaper", palette="crimson", accent_rgb=[255, 48, 72], core_rgb=[255, 240, 224])
    if archetype == "void_singularity":
        return _retheme_spec(base, name=name or "VoidSingularity", style="void_singularity", palette="void", accent_rgb=[156, 52, 255], core_rgb=[246, 228, 255])
    if archetype == "celestial_pillar":
        return _retheme_spec(base, name=name or "CelestialPillar", style="celestial_pillar", palette="mono_white", accent_rgb=[255, 212, 92], core_rgb=[255, 252, 236])
    raise ValueError(f"Unknown VFX sequence archetype '{archetype}'. Valid: {VFX_SEQUENCE_ARCHETYPES} or 'custom'")


def construct_vfx_sequence(
    archetype: str,
    out_dir: Path,
    *,
    name: str | None = None,
    style: str | None = None,
    vfx_spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Construct a complete, evaluated cinematic VFX sequence bundle (3D meshes + 1-atlas textures + Luau sequencer)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    if archetype == "custom":
        if not isinstance(vfx_spec, dict) or not vfx_spec:
            raise ValueError("archetype='custom' requires a non-empty vfx_spec dict")
        spec = dict(vfx_spec)
        spec.setdefault("name", name or "CustomVfxSequence")
        spec.setdefault("style", style or "chromatic_opus")
    else:
        spec = build_preset_vfx_spec(archetype, name=name)
        if style:
            spec["style"] = style

    tex_style = str(spec.get("style") or "chromatic_opus")
    mesh_res = build_vfx_mesh_pack(out / "meshes", export_glbs=True)
    atlas_res = build_cinematic_vfx_textures(out / "textures", style=tex_style)

    # Chunk the 1-EditableImage Cinematic Atlas cleanly into <= 110 KB Luau modules (under Roblox 200 KB cap!)
    atlas_raw = Path(atlas_res["bundle_path"]).read_text(encoding="utf-8")
    chunks_dir = out / "ForgeVfxAtlasChunks"
    chunks_dir.mkdir(parents=True, exist_ok=True)
    for old in chunks_dir.glob("ForgeVfxAtlasChunk_*.luau"):
        old.unlink()
    chunks = [atlas_raw[i : i + 110_000] for i in range(0, len(atlas_raw), 110_000)]
    chunk_paths: list[str] = []
    for idx, ch in enumerate(chunks, 1):
        cp = chunks_dir / f"ForgeVfxAtlasChunk_{idx}.luau"
        cp.write_text(f"--!strict\nreturn {_luau_long_string(ch)}\n", encoding="utf-8")
        chunk_paths.append(str(cp.resolve()))

    concat_lines = "\n".join(
        f'\tparts[{idx}] = require(folder:WaitForChild("ForgeVfxAtlasChunk_{idx}") :: ModuleScript)'
        for idx in range(1, len(chunks) + 1)
    )
    atlas_loader_path = out / "ForgeVfxCinematicAtlas.luau"
    atlas_loader_path.write_text(
        "--!strict\n"
        f"-- Packed 1-EditableImage Cinematic VFX Atlas ({tex_style})\n"
        'local HttpService = game:GetService("HttpService")\n'
        "return function()\n"
        '\tlocal folder = script.Parent:WaitForChild("ForgeVfxAtlasChunks")\n'
        "\tlocal parts: { string } = {}\n"
        + concat_lines
        + "\n\treturn HttpService:JSONDecode(table.concat(parts))\nend\n",
        encoding="utf-8",
    )

    # Copy reusable runtime ForgeVfxSequencer.luau alongside the sequence
    seq_kit_src = REPO_ROOT / "kits" / "roblox" / "ForgeVfxSequencer.luau"
    seq_kit_dst = out / "ForgeVfxSequencer.luau"
    shutil.copy2(seq_kit_src, seq_kit_dst)

    # Save declarative spec JSON + ready-to-require Luau sequence module
    spec_json = json.dumps(spec, indent=2)
    spec_path = out / "vfx_sequence_spec.json"
    spec_path.write_text(spec_json, encoding="utf-8")

    compact_spec = json.dumps(spec, separators=(",", ":"))
    seq_mod_path = out / f"{spec['name']}Sequence.luau"
    seq_mod_path.write_text(
        "--!strict\n"
        f"-- Declarative Cinematic VFX Sequence: {spec['name']} ({tex_style})\n"
        'local HttpService = game:GetService("HttpService")\n'
        'local ForgeVfxSequencer = require(script.Parent:WaitForChild("ForgeVfxSequencer") :: ModuleScript)\n'
        'local meshPackMod = script.Parent:WaitForChild("ForgeVfxMeshPack") :: ModuleScript\n'
        'local atlasMod = script.Parent:WaitForChild("ForgeVfxCinematicAtlas") :: ModuleScript\n'
        f"local SPEC_JSON = {_luau_long_string(compact_spec)}\n"
        "local SPEC = HttpService:JSONDecode(SPEC_JSON)\n"
        "local Sequence = {}\n"
        "Sequence.Spec = SPEC\n"
        "function Sequence.Play(originCf: CFrame)\n"
        "\treturn ForgeVfxSequencer.Play(originCf, SPEC, meshPackMod, atlasMod)\n"
        "end\n"
        "return Sequence\n",
        encoding="utf-8",
    )

    ev = evaluate_vfx_sequence(spec_path, script_path=seq_kit_dst)
    return {
        "ok": ev["passed"],
        "name": spec["name"],
        "archetype": archetype,
        "style": tex_style,
        "evaluation": ev,
        "files": {
            "spec_json": str(spec_path.resolve()),
            "sequence_module": str(seq_mod_path.resolve()),
            "sequencer_runtime": str(seq_kit_dst.resolve()),
            "mesh_pack_module": mesh_res["module_path"],
            "atlas_loader_module": str(atlas_loader_path.resolve()),
            "atlas_chunks": chunk_paths,
            "atlas_png": atlas_res["atlas_png"],
            "mesh_glbs": mesh_res["glbs"],
        },
        "budget": {
            "editable_meshes": mesh_res["mesh_count"],
            "editable_images": 1,
            "total_mesh_triangles": mesh_res["total_triangles"],
            "mesh_pack_kb": mesh_res["module_kb"],
            "atlas_kb": atlas_res["bundle_kb"],
        },
    }
