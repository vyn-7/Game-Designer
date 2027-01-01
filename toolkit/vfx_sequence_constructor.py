"""Build Roblox combat VFX bundles from custom timelines or starter presets.

The emitted Luau modules coordinate caster poses, hit reactions, mesh tracks,
trails, smoke and camera cues. Each sequence uses at most six mesh prototypes
and one shared image atlas.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any

from .production_evaluators import evaluate_vfx_sequence
from .studio_preview import _luau_long_string
from .vfx_mesh_forge import VFX_MESH_PRIMITIVES, build_vfx_mesh_pack, select_sequence_primitives
from .vfx_studio_runtime import build_cinematic_vfx_textures

REPO_ROOT = Path(__file__).resolve().parents[1]

VFX_SEQUENCE_ARCHETYPES: tuple[str, ...] = (
    "chromatic_opus",
    "anime_vortex_nova",
    "crimson_reaper_cleave",
    "void_singularity",
    "celestial_pillar",
)

VFX_SEQUENCE_SPEC_SCHEMA: dict[str, Any] = {
    "description": "Author an independent combat timeline. All times are seconds from cast start, distances are studs and rotations are degrees.",
    "required_keys": ["duration", "casterAnimation", "meshes", "surfaces", "impactFrames"],
    "combat_checks": [
        "Use at least three timed caster poses and a homingBlasts or targetReactions track.",
        "Use three distinct mesh primitives and a ground_disc. Maximum six prototypes including vfx_prism_shard when shards are used.",
        "Telegraph before impact. Include an impactFrame at least 0.25s in with contrast > 0.3, caIntensity >= 0.4 or shake >= 0.4.",
        "Use at least three combined animeSmoke and bursts tracks, with two distinct smoke layers.",
    ],
    "anchors": ["caster", "midpoint", "target"],
    "palettes": ["gold", "crimson", "void", "mono_white", "chromatic_opus"],
    "tracks": {
        "casterAnimation": "Increasing t with anticipation, contact, follow-through and recovery. Parent-space XYZ degrees, +X raises arms forward. Elbows X 0..135, knees X -135..0, both Y/Z zero. R6 uses rigid limbs. Supply rootPos in studs and joint XYZ angles (torso, head, armR, forearmR, armL, forearmL, legR, legL, shinR, shinL).",
        "meshes": "mesh, anchor, startTime, duration, scale0/1, offset0/1, rotDeg0/1, color0/1 (RGB 0-255), trans0/1, easing.",
        "animeSmoke": "kind, anchor, startTime, duration, count, scale, r0 and r1 (starting and ending radius), palette. Pair ground_ring with ground_plume_flat for overhead views.",
        "homingBlasts": "launchTime, flightDuration, hand, curveStyle, lateralCurve, arcHeight, palette, impactRadius, hitReaction.",
        "targetReactions": "startTime and kind (stagger_left, stagger_right or launch).",
        "surfaces": "kind, texture, anchor, startTime, duration, offset, size0/1, tint, brightness.",
        "whips": "path, anchor, startTime, duration, width, radius, height, palette, trailLifetime.",
        "bursts": "kind, anchor, startTime, count, palette.",
        "shards": "anchor, startTime, count.",
        "lights": "anchor, startTime, duration, color, brightness, range.",
        "impactFrames": "startTime, duration, contrast, caIntensity, bloom, shake, fovDelta.",
    },
    "mesh_primitives": list(VFX_MESH_PRIMITIVES),
    "surface_textures": ["shockwave_ring", "crater_ring", "prism_curtain", "impact_flare", "void_core"],
    "anime_smoke_kinds": ["ground_ring", "ground_plume_flat", "billow_burst", "cel_cards", "impact_puff"],
    "surface_kinds": ["ground_disc", "prism_curtain", "cross_flare", "void_abyss"],
    "whip_paths": ["arc_over", "sky_vortex", "diagonal_lash", "orbit_ring", "ground_sweep", "caster_to_target"],
    "homing_curves": ["high_arc", "loop_left", "loop_right", "ground_right", "ground_left"],
    "burst_kinds": [
        "void_abyss_cloud",
        "prism_floor_glints",
        "prism_sparks",
    ],
    "easings": ["OutExpo", "OutQuint", "OutCubic", "InExpo", "InQuad", "InOutQuad", "OutBack", "Linear"],
}


def build_amber_fault_spec() -> dict[str, Any]:
    """Return a fresh editable example shared by the CLI and the agent handoff."""
    path = REPO_ROOT / "kits" / "roblox" / "AmberFault.json"
    return json.loads(path.read_text(encoding="utf-8"))


def build_chromatic_opus_spec(name: str = "ChromaticOpus") -> dict[str, Any]:
    """Full 5-Act 'Chromatic Opus' cinematic combat sequence (6.4s) matching Plebarae's choreography:
      Act 1 (0.00-1.45s): Animated Caster launches 3 distinct curved target-tracking detailed Homing Blasts
                          (1: High soaring parabolic ink-and-white arc; 2: Wide left loop-the-loop corkscrew lance;
                           3: Low ground-skimming chromatic prism surge) that track & SLAM the Target Mob with
                          swirling silver/black shockwave domes, slash crescents, sparks & mob stagger reactions!
      Act 2 (1.42-2.28s): Caster whips arms wide in cruciform surge, then drops to one knee while a twisting
                          black-and-white sky vortex spirals straight down from the heavens with starburst glint!
      Act 3 (2.18-2.92s): Kneeling caster charges inside a velvety MATTE pitch-black negative-space Void Abyss
                          cloud (ZERO specular plastic ball!) with drifting rainbow floor glints & FOV tighten!
      Act 4 (2.94-4.75s): Caster lunges forward -> 2-frame stark anime monochrome flash + magenta/cyan Chromatic
                          Aberration + FOV punch + radiant starburst light rays + Dual Stacked Pure-White Halo Rings
                          + Dark Outer Halo Echo Rim + Translucent Glassy Obsidian/Prism Sky Pillar + Sculpted
                          Fluted Blast Shock-Dome + Sweeping Ink & Foreground Rainbow Floor Laser Streaks +
                          Concentric Glassy Ground Ripples + 26 Tumbling Dark-Emerald & Obsidian Shards +
                          Target Mob violently blasted backward!
      Act 5 (3.00-6.40s): 4-Layer Rolling Volumetric Ground Smoke (silver floor wave + shadowed dark underbelly
                          + bright core vapor + lingering grey mist) fading cleanly with full rig/camera restoration!
    """
    return {
        "name": name,
        "style": "chromatic_opus",
        "kind": "combat_ability",
        "duration": 6.4,
        # ACT 1-5 PROCEDURAL R15/R6 CASTER CHOREOGRAPHY (Motor6D.Transform keyframes!)
        "casterAnimation": [
            # Ready combat coil
            {"t": 0.00, "rootPos": [0, -0.15, 0], "rootRot": [8, -22, 0], "torso": [6, -18, 0], "head": [0, 28, 0], "armR": [32, -16, 18], "forearmR": [52, 0, 0], "armL": [24, 14, -22], "forearmL": [46, 0, 0], "legR": [-14, 0, 8], "shinR": [-18, 0, 0], "legL": [16, 0, -8], "shinL": [-12, 0, 0]},
            # Blast 1 Cast: Right arm sweeps high overhead releasing the soaring parabolic ink arc!
            {"t": 0.16, "easing": "InOutQuad", "rootPos": [0, 0.05, -0.35], "rootRot": [-10, 26, 0], "torso": [-8, 28, 0], "head": [-8, -22, 0], "armR": [152, -12, 18], "forearmR": [18, 0, 0], "armL": [-18, 18, -32], "forearmL": [38, 0, 0], "legR": [20, 0, 8], "shinR": [-14, 0, 0], "legL": [-22, 0, -8], "shinL": [-24, 0, 0]},
            # Blast 2 Cast: Left arm whips wide outward unleashing the aerial loop-the-loop homing lance!
            {"t": 0.44, "easing": "InOutQuad", "rootPos": [-0.2, -0.10, -0.20], "rootRot": [6, -34, -4], "torso": [8, -32, 0], "head": [0, 34, 0], "armR": [-22, -14, 28], "forearmR": [44, 0, 0], "armL": [108, 32, -62], "forearmL": [14, 0, 0], "legR": [-20, 0, 10], "shinR": [-22, 0, 0], "legL": [24, 0, -10], "shinL": [-16, 0, 0]},
            # Blast 3 Cast: Low forward sweeping right-hand flick sending the ground-skimming prism surge!
            {"t": 0.74, "easing": "InOutQuad", "rootPos": [0.15, -0.45, -0.55], "rootRot": [22, 32, 4], "torso": [18, 26, 0], "head": [-14, -26, 0], "armR": [86, 22, 12], "forearmR": [12, 0, 0], "armL": [-34, 16, -36], "forearmL": [52, 0, 0], "legR": [38, 0, 8], "shinR": [-46, 0, 0], "legL": [-32, 0, -8], "shinL": [-36, 0, 0]},
            # Act 2 Power Surge (frame_14.png!): Arms spread wide in commanding cruciform stance!
            {"t": 1.38, "easing": "InOutQuad", "rootPos": [0, 0.12, 0.10], "rootRot": [-14, 0, 0], "torso": [-16, 0, 0], "head": [-18, 0, 0], "armR": [78, -28, 72], "forearmR": [16, 0, 0], "armL": [78, 28, -72], "forearmL": [16, 0, 0], "legR": [12, 0, 12], "shinR": [-12, 0, 0], "legL": [12, 0, -12], "shinL": [-12, 0, 0]},
            # Act 2-3 Drop to One Knee (frame_07.png & frame_08.png!): Low coiled crouch inside Sky Vortex & Void Abyss!
            {"t": 1.78, "easing": "InOutQuad", "rootPos": [0, -1.18, 0.35], "rootRot": [-6, 6, 0], "torso": [-18, 8, 0], "head": [18, -6, 0], "armR": [56, 26, -12], "forearmR": [78, 0, 0], "armL": [44, -22, 16], "forearmL": [72, 0, 0], "legR": [74, 0, 10], "shinR": [-108, 0, 0], "legL": [34, 0, -10], "shinL": [-92, 0, 0]},
            # Hold intense coiled crouch right before Void Abyss snaps!
            {"t": 2.80, "easing": "InOutQuad", "rootPos": [0, -1.26, 0.45], "rootRot": [-8, 8, 0], "torso": [-22, 10, 0], "head": [22, -8, 0], "armR": [64, 32, -16], "forearmR": [88, 0, 0], "armL": [52, -26, 20], "forearmL": [82, 0, 0], "legR": [78, 0, 10], "shinR": [-114, 0, 0], "legL": [38, 0, -10], "shinL": [-96, 0, 0]},
            # Act 4 Explosive Detonation Release Lunge (frame_09.png!): Forward driving double-palm unleash!
            {"t": 2.98, "easing": "InOutQuad", "rootPos": [0, -0.32, -1.35], "rootRot": [-6, -10, 0], "torso": [-10, -14, 0], "head": [-12, 12, 0], "armR": [104, -12, 26], "forearmR": [10, 0, 0], "armL": [96, 18, -32], "forearmL": [14, 0, 0], "legR": [42, 0, 8], "shinR": [-48, 0, 0], "legL": [-38, 0, -8], "shinL": [-24, 0, 0]},
            # Hold dramatic release brace watching the Chromatic Opus shockwave!
            {"t": 4.20, "easing": "OutCubic", "rootPos": [0, -0.42, -1.05], "rootRot": [-4, -6, 0], "torso": [-8, -8, 0], "head": [-10, 6, 0], "armR": [82, -10, 22], "forearmR": [20, 0, 0], "armL": [74, 14, -24], "forearmL": [24, 0, 0], "legR": [34, 0, 8], "shinR": [-38, 0, 0], "legL": [-30, 0, -8], "shinL": [-20, 0, 0]},
            # Smooth stand-up recovery
            {"t": 5.55, "easing": "InOutQuad", "rootPos": [0, -0.08, -0.25], "rootRot": [4, 0, 0], "torso": [4, 0, 0], "head": [0, 0, 0], "armR": [16, 0, 10], "forearmR": [18, 0, 0], "armL": [14, 0, -10], "forearmL": [18, 0, 0], "legR": [8, 0, 4], "shinR": [-8, 0, 0], "legL": [-6, 0, -4], "shinL": [-8, 0, 0]},
            {"t": 6.30, "easing": "OutCubic"},
        ],
        # ACT 1: THREE DISTINCT CURVED TARGET-TRACKING DETAILED HOMING BLASTS (frame_02, frame_03, frame_11!)
        "homingBlasts": [
            {
                "id": "HighInkArcBlast",
                "launchTime": 0.14,
                "flightDuration": 0.56,
                "hand": "right",
                "curveStyle": "high_arc",
                "arcHeight": 14.5,
                "lateralCurve": 4.2,
                "palette": "mono_white",
                "coreScale": 1.25,
                "trailWidth": 1.55,
                "impactRadius": 6.8,
                "hitReaction": "stagger_left",
            },
            {
                "id": "LeftLoopLanceBlast",
                "launchTime": 0.42,
                "flightDuration": 0.62,
                "hand": "left",
                "curveStyle": "loop_left",
                "arcHeight": 11.5,
                "lateralCurve": 10.5,
                "palette": "chromatic_opus",
                "coreScale": 1.30,
                "trailWidth": 1.65,
                "impactRadius": 7.6,
                "hitReaction": "stagger_right",
            },
            {
                "id": "GroundPrismSurgeBlast",
                "launchTime": 0.72,
                "flightDuration": 0.56,
                "hand": "right",
                "curveStyle": "ground_right",
                "arcHeight": 3.0,
                "lateralCurve": 11.5,
                "palette": "chromatic_opus",
                "coreScale": 1.45,
                "trailWidth": 1.95,
                "impactRadius": 9.2,
                "hitReaction": "stagger_left",
            },
        ],
        # ACT 4: TARGET MOB VIOLENT DETONATION LAUNCH + RECOVERY!
        "targetReactions": [
            {"startTime": 2.94, "kind": "launch"},
        ],
        "meshes": [
            # ACT 2: Tight swirling halo-coil rings descending straight onto the kneeling caster (frame_07!)
            {
                "id": "SkyVortexRingInk",
                "anchor": "caster",
                "mesh": "vfx_slash_crescent",
                "material": "SmoothPlastic",
                "startTime": 1.54,
                "duration": 0.74,
                "easing": "InQuad",
                "offset0": [0, 16.0, 0],
                "offset1": [0, 0.8, 0],
                "scale0": [6.5, 1.8, 6.5],
                "scale1": [1.8, 1.2, 1.8],
                "rotDeg0": [18, 0, 12],
                "rotDeg1": [18, 640, 12],
                "spinDegPerSec": [0, 320, 0],
                "color0": [8, 9, 14],
                "color1": [3, 4, 8],
                "trans0": 0.12,
                "trans1": 1.0,
                "fadeInFrac": 0.10,
                "holdFrac": 0.68,
            },
            {
                "id": "SkyVortexRingSilver",
                "anchor": "caster",
                "mesh": "vfx_slash_crescent",
                "material": "Neon",
                "startTime": 1.58,
                "duration": 0.70,
                "easing": "InQuad",
                "offset0": [0, 17.0, 0],
                "offset1": [0, 1.2, 0],
                "scale0": [5.2, 1.4, 5.2],
                "scale1": [1.2, 1.0, 1.2],
                "rotDeg0": [-16, 120, -14],
                "rotDeg1": [-16, 780, -14],
                "spinDegPerSec": [0, 380, 0],
                "color0": [255, 255, 255],
                "color1": [210, 224, 245],
                "trans0": 0.20,
                "trans1": 1.0,
                "fadeInFrac": 0.10,
                "holdFrac": 0.66,
            },
            # ACT 4: SIGNATURE DUAL STACKED RAZOR-THIN LUMINOUS WHITE HALO RINGS (Matches thumb_maxres.jpg!)
            {
                "id": "HaloRingLower",
                "anchor": "target",
                "mesh": "vfx_halo_ring",
                "material": "Neon",
                "startTime": 2.94,
                "duration": 0.72,
                "easing": "OutExpo",
                "offset0": [0, 3.8, 0],
                "offset1": [0, 5.2, 0],
                "scale0": [1.8, 2.2, 1.8],
                "scale1": [23.5, 0.55, 23.5],
                "spinDegPerSec": [0, 60, 0],
                "color0": [255, 255, 255],
                "color1": [238, 244, 255],
                "trans0": 0.29,
                "trans1": 1.0,
                "fadeInFrac": 0.03,
                "holdFrac": 0.15,
            },
            {
                "id": "HaloRingUpper",
                "anchor": "target",
                "mesh": "vfx_halo_ring",
                "material": "Neon",
                "startTime": 2.97,
                "duration": 0.9,
                "easing": "OutExpo",
                "offset0": [0, 10.5, 0],
                "offset1": [0, 19.2, 0],
                "scale0": [1.5, 2.4, 1.5],
                "scale1": [20.2, 0.65, 20.2],
                "spinDegPerSec": [0, -52, 0],
                "color0": [255, 255, 255],
                "color1": [240, 238, 255],
                "trans0": 0.16,
                "trans1": 1.0,
                "fadeInFrac": 0.03,
                "holdFrac": 0.24,
            },
            # ACT 4: SILKY DARK TRANSLUCENT OBSIDIAN GLASS SKY COLUMN + SUBTLE INNER LIGHT VEIN!
            {
                "id": "SkyPillarWhiteVein",
                "anchor": "target",
                "mesh": "vfx_sky_pillar",
                "material": "Neon",
                "startTime": 2.94,
                "duration": 0.52,
                "easing": "OutQuint",
                "offset0": [0, 0.0, 0],
                "offset1": [0, 0.0, 0],
                "scale0": [1.2, 2.5, 1.2],
                "scale1": [0.24, 19.5, 0.24],
                "spinDegPerSec": [0, 165, 0],
                "color0": [255, 255, 255],
                "color1": [232, 240, 255],
                "trans0": 0.68,
                "trans1": 1.0,
                "fadeInFrac": 0.04,
                "holdFrac": 0.36,
            },
            {
                "id": "SkyPillarObsidianGlass",
                "anchor": "target",
                "mesh": "vfx_sky_pillar",
                "material": "SmoothPlastic",
                "startTime": 2.95,
                "duration": 0.66,
                "easing": "OutExpo",
                "offset0": [0, 0.0, 0],
                "offset1": [0, 0.0, 0],
                "scale0": [2.2, 2.0, 2.2],
                "scale1": [4.8, 19.0, 4.8],
                "spinDegPerSec": [0, -52, 0],
                "color0": [5, 6, 10],
                "color1": [12, 14, 20],
                "trans0": 0.88,
                "trans1": 1.0,
                "fadeInFrac": 0.05,
                "holdFrac": 0.48,
            },
            # ACT 4: LOW TRANSLUCENT MATTE ANIME SHOCKWAVE DUST COLLAR (subtle dimensional rim beneath the cel smoke cards!)
            {
                "id": "AnimeSmokeCollarLit",
                "anchor": "target",
                "mesh": "vfx_anime_smoke_ring",
                "material": "SmoothPlastic",
                "startTime": 2.94,
                "duration": 0.48,
                "easing": "OutExpo",
                "offset0": [0, 0.04, 0],
                "offset1": [0, 0.14, 0],
                "scale0": [2.2, 0.9, 2.2],
                "scale1": [19.5, 1.8, 19.5],
                "spinDegPerSec": [0, 24, 0],
                "color0": [228, 234, 246],
                "color1": [122, 130, 148],
                "trans0": 0.9,
                "trans1": 1.0,
                "fadeInFrac": 0.04,
                "holdFrac": 0.1,
            },
            # ACT 4: RAZOR-THIN DIAGONAL SWEEPING ENERGY SLASH CRESCENTS (sleek anime wind blades!)
            {
                "id": "SlashCrescentSilver",
                "anchor": "target",
                "mesh": "vfx_slash_crescent",
                "material": "Neon",
                "startTime": 2.96,
                "duration": 0.90,
                "easing": "OutExpo",
                "offset0": [0, 5.2, 0],
                "offset1": [0, 7.6, 0],
                "scale0": [2.8, 0.75, 2.8],
                "scale1": [20.5, 0.85, 20.5],
                "rotDeg0": [34, -35, 26],
                "rotDeg1": [34, 215, 26],
                "color0": [255, 255, 255],
                "color1": [216, 232, 255],
                "trans0": 0.42,
                "trans1": 1.0,
                "fadeInFrac": 0.05,
                "holdFrac": 0.28,
            },
            {
                "id": "SlashCrescentPrism",
                "anchor": "target",
                "mesh": "vfx_slash_crescent",
                "material": "Neon",
                "startTime": 3.00,
                "duration": 0.94,
                "easing": "OutExpo",
                "offset0": [0, 8.6, 0],
                "offset1": [0, 11.4, 0],
                "scale0": [3.0, 0.70, 3.0],
                "scale1": [22.0, 0.80, 22.0],
                "rotDeg0": [-38, 150, -28],
                "rotDeg1": [-38, -105, -28],
                "color0": [180, 238, 255],
                "color1": [255, 130, 215],
                "trans0": 0.50,
                "trans1": 1.0,
                "fadeInFrac": 0.06,
                "holdFrac": 0.30,
            },
        ],
        # ACT 4-5: Rolling upright billows and a low dust layer for overhead views.
        "animeSmoke": [
            {"id": "GroundRingCelInner", "anchor": "target", "kind": "ground_ring", "startTime": 2.94, "duration": 1.65, "count": 16, "r0": 3.5, "r1": 18.5, "scale": 9.5, "palette": "mono_white"},
            {"id": "GroundRingCelOuter", "anchor": "target", "kind": "ground_plume_flat", "startTime": 2.96, "duration": 1.7, "count": 14, "r0": 4.2, "r1": 21.0, "scale": 14.5, "palette": "mono_white"},
            {"id": "CoreBillowCel", "anchor": "target", "kind": "billow_burst", "startTime": 2.95, "duration": 1.45, "count": 9, "r0": 1.5, "r1": 12.0, "scale": 7.2, "palette": "mono_white"},
        ],
        "whips": [
            # ACT 2: Descending twisting black-and-white tornado funnel directly onto the kneeling caster (frame_07!)
            {"id": "SkyVortexWhipInk", "anchor": "caster", "path": "sky_vortex", "startTime": 1.54, "duration": 0.72, "radius": 6.5, "height": 24, "yawDeg": 0, "width": 1.9, "palette": "mono_white", "trailLifetime": 0.56},
            {"id": "SkyVortexWhipPrism", "anchor": "caster", "path": "sky_vortex", "startTime": 1.58, "duration": 0.68, "radius": 5.0, "height": 22, "yawDeg": 180, "width": 1.3, "palette": "chromatic_opus", "trailLifetime": 0.52},
            # ACT 4: Iconic vivid foreground rainbow floor laser streaks shooting from Caster into the Explosion (frame_09 & frame_12!)
            {"id": "ForegroundPrismLaserLeft", "anchor": "caster", "path": "caster_to_target", "startTime": 2.95, "duration": 0.46, "lateralOffset": -6.0, "height": 1.35, "width": 2.1, "palette": "chromatic_opus", "trailLifetime": 0.68, "noInkCore": True},
            {"id": "ForegroundPrismLaserRight", "anchor": "caster", "path": "caster_to_target", "startTime": 2.98, "duration": 0.48, "lateralOffset": 5.6, "height": 1.15, "width": 1.65, "palette": "chromatic_opus", "trailLifetime": 0.64, "noInkCore": True},
            # ACT 4: Sweeping curved rainbow-core + ink-edged wind ribbons licking horizontally through the center smoke (thumb_maxres + frame_04!)
            {"id": "PrismOrbitMidA", "anchor": "target", "path": "orbit_ring", "startTime": 2.95, "duration": 1.15, "radius": 21, "height": 8.5, "yawDeg": 10, "width": 1.65, "palette": "chromatic_opus", "trailLifetime": 0.62},
            {"id": "PrismOrbitMidB", "anchor": "target", "path": "orbit_ring", "startTime": 2.99, "duration": 1.15, "radius": 24, "height": 12.8, "yawDeg": 175, "width": 1.45, "palette": "chromatic_opus", "trailLifetime": 0.58},
            {"id": "PrismOrbitMidC", "anchor": "target", "path": "orbit_ring", "startTime": 3.04, "duration": 1.08, "radius": 18, "height": 6.2, "yawDeg": 95, "width": 0.65, "palette": "chromatic_opus", "trailLifetime": 0.56},
            {"id": "GroundRainbowWave", "anchor": "target", "path": "ground_sweep", "startTime": 2.98, "duration": 1.02, "radius": 22, "height": 1.6, "yawDeg": -45, "width": 0.95, "palette": "chromatic_opus", "trailLifetime": 0.32, "noInkCore": True},
            {"id": "DiagonalInkSlash", "anchor": "target", "path": "diagonal_lash", "startTime": 2.96, "duration": 0.78, "radius": 26, "height": 13, "yawDeg": -32, "width": 1.85, "palette": "mono_white", "trailLifetime": 0.52},
        ],
        "surfaces": [
            # ACT 2: Crisp white anamorphic starburst glint right above kneeling caster's head during Sky Vortex (frame_07!)
            {
                "id": "VortexCrownGlint",
                "anchor": "caster",
                "kind": "cross_flare",
                "texture": "impact_flare",
                "startTime": 1.78,
                "duration": 0.48,
                "easing": "OutExpo",
                "offset": [0, 5.2, 0],
                "size0": [1.5, 1.5, 1],
                "size1": [12.5, 12.5, 1],
                "spinDegPerSec": 24,
                "brightness": 3.0,
                "trans0": 0.06,
                "holdFrac": 0.35,
            },
            # ACT 3: VELVETY MATTE PITCH-BLACK NEGATIVE-SPACE VOID ABYSS (ZERO GLOSSY SPECULAR BALL! Matches frame_08.png!)
            {
                "id": "VoidAbyssExpand",
                "anchor": "caster",
                "kind": "void_abyss",
                "texture": "void_core",
                "startTime": 2.16,
                "duration": 0.48,
                "easing": "OutExpo",
                "offset": [0, 5.2, -4.5],
                "size0": [3.5, 3.5, 1],
                "size1": [22.0, 20.0, 1],
                "spinDegPerSec": 12,
                "brightness": 1.0,
                "trans0": 0.02,
                "fadeInFrac": 0.14,
                "holdFrac": 0.96,
            },
            {
                "id": "VoidAbyssImplode",
                "anchor": "caster",
                "kind": "void_abyss",
                "texture": "void_core",
                "startTime": 2.64,
                "duration": 0.30,
                "easing": "InExpo",
                "offset": [0, 5.2, -4.5],
                "size0": [22.0, 20.0, 1],
                "size1": [1.2, 1.2, 1],
                "spinDegPerSec": 45,
                "brightness": 1.0,
                "trans0": 0.02,
                "fadeInFrac": 0.02,
                "holdFrac": 0.85,
            },
            # ACT 4: SILKY DARK GLASSY SKY COLUMN WITH DELICATE INTERNAL VERTICAL PRISM REFRACTION VEINS!
            {
                "id": "PrismSkyCurtainMain",
                "anchor": "target",
                "kind": "prism_curtain",
                "texture": "prism_curtain",
                "startTime": 2.94,
                "duration": 0.82,
                "easing": "OutExpo",
                "offset": [0, 28.0, 0],
                "size0": [7, 12, 1],
                "size1": [24, 46, 1],
                "spinDegPerSec": 14,
                "brightness": 2.3,
                "trans0": 0.52,
                "holdFrac": 0.15,
            },
            # ACT 4: RADIANT FEATHERED WHITE-HOT STARBURST LIGHT RAYS (frame_12.png & frame_13.png — ZERO rainbow bullseyes!)
            {
                "id": "DetonationLightRays",
                "anchor": "target",
                "kind": "cross_flare",
                "texture": "impact_flare",
                "startTime": 2.94,
                "duration": 0.26,
                "easing": "OutExpo",
                "offset": [0, 7.8, 0],
                "size0": [10, 10, 1],
                "size1": [56, 48, 1],
                "spinDegPerSec": 22,
                "brightness": 3.0,
                "trans0": 0.32,
                "holdFrac": 0.12,
            },
            # ACT 4: CRISP DARK-INK IMPACT CRATER FRACTURE RING (grounds the slam with weight, inspired by JJK / Smile_Dev!)
            {
                "id": "GroundCraterFracture",
                "anchor": "target",
                "kind": "ground_disc",
                "texture": "crater_ring",
                "startTime": 2.94,
                "duration": 2.45,
                "easing": "OutExpo",
                "offset": [0, 0.16, 0],
                "size0": [4, 1, 4],
                "size1": [34, 1, 34],
                "spinDegPerSec": 0,
                "brightness": 1.25,
                "trans0": 0.06,
                "holdFrac": 0.68,
            },
            # ACT 4: EXPANDING CONCENTRIC ANIME SWIRL & GLASSY GROUND SHOCKWAVE DISCS!
            {
                "id": "GroundRipplePrimary",
                "anchor": "target",
                "kind": "ground_disc",
                "texture": "shockwave_ring",
                "startTime": 2.94,
                "duration": 0.61,
                "easing": "OutExpo",
                "offset": [0, 0.24, 0],
                "size0": [5, 1, 5],
                "size1": [56, 1, 56],
                "spinDegPerSec": 26,
                "brightness": 2.2,
                "trans0": 0.44,
                "holdFrac": 0.15,
            },
            {
                "id": "GroundRippleEcho",
                "anchor": "target",
                "kind": "ground_disc",
                "texture": "shockwave_ring",
                "startTime": 3.12,
                "duration": 0.64,
                "easing": "OutQuint",
                "offset": [0, 0.34, 0],
                "size0": [4, 1, 4],
                "size1": [66, 1, 66],
                "spinDegPerSec": -22,
                "brightness": 1.9,
                "trans0": 0.55,
                "holdFrac": 0.16,
            },
        ],
        "bursts": [
            # ACT 3: Matte black churning abyssal void clouds + subtle drifting prism floor glints (frame_08.png!)
            {"kind": "void_abyss_cloud", "anchor": "caster", "startTime": 2.18, "count": 38, "offset": [0, 5.2, -4.5], "emitterSize": [8, 7, 6]},
            {"kind": "prism_floor_glints", "anchor": "caster", "startTime": 2.20, "count": 34, "offset": [0, 0.6, -2.0], "emitterSize": [18, 0.6, 18], "palette": "chromatic_opus"},
            # ACT 4: Razor velocity-stretched directional prism sparks + sharp dark ink flecks (NO blurry Roblox smoke_main.dds wall!)
            {"kind": "prism_sparks", "anchor": "target", "startTime": 2.94, "count": 84, "offset": [0, 4.8, 0], "emitterSize": [5, 4, 5], "palette": "chromatic_opus"},
            {"kind": "prism_sparks", "anchor": "target", "startTime": 3.06, "count": 48, "offset": [0, 2.2, 0], "emitterSize": [12, 1.5, 12], "palette": "mono_white"},
        ],
        "shards": [
            {"anchor": "target", "startTime": 2.95, "count": 28},
        ],
        "lights": [
            {"anchor": "target", "startTime": 2.94, "duration": 1.05, "brightness": 9.0, "range": 74, "color": [255, 255, 255], "offset": [0, 8, 0]},
        ],
        "impactFrames": [
            # Subtle Chromatic Aberration edge flash on Blast 3 climax strike!
            {"startTime": 1.26, "duration": 0.24, "caIntensity": 0.44, "fovDelta": 4, "shake": 0.38},
            # Act 3 Anticipation FOV tighten during Matte Void Abyss implosion!
            {"startTime": 2.18, "duration": 0.74, "fovDelta": -12, "fovSmooth": True, "shake": 0.14, "caIntensity": 0.24},
            # Act 4: 2-Frame stark high-contrast Anime Impact Flash + deep Magenta/Cyan Chromatic Aberration!
            {"startTime": 2.94, "duration": 0.12, "contrast": 1.40, "brightness": 0.26, "saturation": -0.78, "bloom": 2.5, "caIntensity": 0.94, "fovDelta": 15, "shake": 1.25},
            # Lingering prismatic bloom & Chromatic Aberration decay!
            {"startTime": 3.06, "duration": 0.68, "contrast": 0.24, "saturation": 0.32, "bloom": 1.35, "caIntensity": 0.64, "fovDelta": 8, "shake": 0.56},
        ],
    }


def _retheme_spec(base: dict[str, Any], *, name: str, style: str, palette: str, accent_rgb: list[int], core_rgb: list[int]) -> dict[str, Any]:
    spec = json.loads(json.dumps(base))
    spec["name"] = name
    spec["style"] = style
    for h in spec.get("homingBlasts", []):
        if h.get("palette") == "chromatic_opus":
            h["palette"] = palette
    for w in spec.get("whips", []):
        if w.get("palette") == "chromatic_opus":
            w["palette"] = palette
    for a in spec.get("animeSmoke", []):
        a["palette"] = palette
    for b in spec.get("bursts", []):
        if b.get("palette") == "chromatic_opus":
            b["palette"] = palette
    for m in spec.get("meshes", []):
        if m.get("material") == "Neon":
            m["color0"] = core_rgb
            m["color1"] = accent_rgb
    for s in spec.get("surfaces", []):
        if s.get("kind") in ("prism_curtain", "ground_disc", "cross_flare") and s.get("texture") != "crater_ring":
            s["tint"] = accent_rgb
    for l in spec.get("lights", []):
        l["color"] = accent_rgb
    return spec


def build_preset_vfx_spec(archetype: str, *, name: str | None = None) -> dict[str, Any]:
    base = build_chromatic_opus_spec(name=name or "ChromaticOpus")
    if archetype == "chromatic_opus":
        return base
    if archetype == "anime_vortex_nova":
        # Inspired by Smile_Dev's swirling purple/white anime wind vortex & crisp anime ground smoke bursts!
        return _retheme_spec(base, name=name or "AnimeVortexNova", style="anime_vortex_nova", palette="void", accent_rgb=[178, 72, 255], core_rgb=[248, 232, 255])
    if archetype == "crimson_reaper_cleave":
        return _retheme_spec(base, name=name or "CrimsonReaperCleave", style="crimson_reaper", palette="crimson", accent_rgb=[255, 48, 72], core_rgb=[255, 240, 224])
    if archetype == "void_singularity":
        return _retheme_spec(base, name=name or "VoidSingularity", style="void_singularity", palette="void", accent_rgb=[156, 52, 255], core_rgb=[246, 228, 255])
    if archetype == "celestial_pillar":
        return _retheme_spec(base, name=name or "CelestialPillar", style="celestial_pillar", palette="gold", accent_rgb=[255, 212, 92], core_rgb=[255, 252, 236])
    raise ValueError(f"Unknown VFX sequence archetype '{archetype}'. Valid: {VFX_SEQUENCE_ARCHETYPES} or 'custom'")


def construct_vfx_sequence(
    archetype: str,
    out_dir: Path,
    *,
    name: str | None = None,
    style: str | None = None,
    vfx_spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Construct a complete, evaluated cinematic combat VFX sequence bundle (animator + homing blasts + 3D meshes + 1-atlas textures)."""
    out = Path(out_dir)

    if archetype == "custom":
        if not isinstance(vfx_spec, dict) or not vfx_spec:
            raise ValueError("archetype='custom' requires a non-empty vfx_spec dict")
        spec = dict(vfx_spec)
        spec.setdefault("name", name or "CustomVfxSequence")
        spec.setdefault("style", style or "chromatic_opus")
        spec.setdefault("kind", "combat_ability")
    else:
        if vfx_spec is not None:
            raise ValueError("Use archetype='custom' when supplying vfx_spec")
        spec = build_preset_vfx_spec(archetype, name=name)
        if style:
            spec["style"] = style

    # Both values appear in filenames and generated Luau comments.
    for key in ("name", "style"):
        value = spec[key]
        if not isinstance(value, str) or not re.fullmatch(r"[\w .-]+", value) or not value.strip(" ."):
            raise ValueError(f"Invalid VFX {key}: use letters, digits, spaces, underscores, dots or hyphens")
    tex_style = spec["style"]
    if archetype == "custom":
        primitives = select_sequence_primitives(spec)
        mesh_res = build_vfx_mesh_pack(out / "meshes", primitives=primitives)
    else:
        mesh_res = build_vfx_mesh_pack(out / "meshes")
    atlas_res = build_cinematic_vfx_textures(out / "textures", style=tex_style)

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

    # Copy reusable runtime ForgeVfxSequencer.luau + ForgeCombatAnimator.luau alongside the sequence
    seq_kit_src = REPO_ROOT / "kits" / "roblox" / "ForgeVfxSequencer.luau"
    seq_kit_dst = out / "ForgeVfxSequencer.luau"
    shutil.copy2(seq_kit_src, seq_kit_dst)

    anim_kit_src = REPO_ROOT / "kits" / "roblox" / "ForgeCombatAnimator.luau"
    anim_kit_dst = out / "ForgeCombatAnimator.luau"
    shutil.copy2(anim_kit_src, anim_kit_dst)

    spec_json = json.dumps(spec, indent=2)
    spec_path = out / "vfx_sequence_spec.json"
    spec_path.write_text(spec_json, encoding="utf-8")

    compact_spec = json.dumps(spec, separators=(",", ":"))
    seq_mod_path = out / f"{spec['name']}Sequence.luau"
    seq_mod_path.write_text(
        "--!strict\n"
        f"-- Declarative Cinematic Combat VFX Sequence: {spec['name']} ({tex_style})\n"
        'local HttpService = game:GetService("HttpService")\n'
        'local ForgeVfxSequencer = require(script.Parent:WaitForChild("ForgeVfxSequencer") :: ModuleScript)\n'
        'local meshFolder = script.Parent:FindFirstChild("meshes") or script.Parent\n'
        'local meshPackMod = meshFolder:WaitForChild("ForgeVfxMeshPack") :: ModuleScript\n'
        'local atlasMod = script.Parent:WaitForChild("ForgeVfxCinematicAtlas") :: ModuleScript\n'
        f"local SPEC_JSON = {_luau_long_string(compact_spec)}\n"
        "local SPEC = HttpService:JSONDecode(SPEC_JSON)\n"
        "local Sequence = {}\n"
        "Sequence.Spec = SPEC\n"
        "function Sequence.Play(originCf: CFrame, casterRig: Model?, targetRig: Model?)\n"
        "\treturn ForgeVfxSequencer.Play(originCf, SPEC, meshPackMod, atlasMod, casterRig, targetRig)\n"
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
            "combat_animator": str(anim_kit_dst.resolve()),
            "mesh_pack_module": mesh_res["module_path"],
            "atlas_loader_module": str(atlas_loader_path.resolve()),
            "atlas_chunks": chunk_paths,
            "atlas_png": atlas_res["atlas_png"],
            "anime_smoke_flipbook_png": atlas_res["anime_smoke_flipbook_png"],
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
