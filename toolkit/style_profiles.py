"""Cohesive cross-style visual profiles uniting lighting, PBR materials, VFX, and 3D meshes.

Allows developers and AI agents to pick a single target game style (e.g. `anime_action`,
`dark_fantasy`, `cyberpunk_neon`, `realistic_industrial`, `stylized_adventure`,
`lowpoly_vibrant`, `retro_psx_horror`, `voxel_craft`) and automatically scaffold a
matched LightingRig mood, VFX palette, curated PBR material packs, sculpted .glb meshes,
and StyleKit Luau highlight/weather configuration.
"""

from __future__ import annotations

from typing import Any

STYLE_PROFILES: dict[str, dict[str, Any]] = {
    "realistic_industrial": {
        "label": "Realistic / Tactical Industrial",
        "description": "Grounded industrial, tactical, and realistic environments with physical material wear, riveted steel, cracked concrete, and atmospheric dusk lighting.",
        "mood": "DuskCoast",
        "alt_moods": ("TacticalOvercast", "BlueHourRain"),
        "vfx_palette": "fire",
        "pbr_presets": ("weathered_painted_metal", "cracked_concrete", "rusted_corrugated_iron", "rubber_asphalt"),
        "mesh_presets": ("industrial_winch", "concrete_barrier", "framed_crate", "lantern_post", "hit_starburst"),
        "outline_mode": "none",
        "ambient_weather": "dust",
    },
    "anime_action": {
        "label": "Anime Battlegrounds / Cel-Shaded Shonen",
        "description": "Punchy anime combat arenas with crisp sky contrast, bold value-stepped masonry, sakura/void/gold slashes, impact frames, speed cones, and shrine landmarks.",
        "mood": "AnimeDaylight",
        "alt_moods": ("CrimsonEclipse", "GoldenMeadow"),
        "vfx_palette": "sakura",
        "pbr_presets": ("anime_cel_stone", "painted_plaster", "stylized_wood_planks"),
        "mesh_presets": ("slash_arc", "double_slash_x", "anime_speed_cone", "aura_pillar", "torii_gate"),
        "outline_mode": "anime_cel",
        "ambient_weather": "petals",
    },
    "dark_fantasy": {
        "label": "Dark Fantasy / Gothic Shrine & Souls-like",
        "description": "Atmospheric ruins and gothic temples with moonlight haze, carved obsidian runes, weathered masonry, flickering stone braziers, and void/ember spell VFX.",
        "mood": "TwilightShrine",
        "alt_moods": ("GothicMoonlight", "CrimsonEclipse"),
        "vfx_palette": "void",
        "pbr_presets": ("stone_masonry", "carved_obsidian_rune", "wet_slate_flagstone", "aged_brass"),
        "mesh_presets": ("stone_brazier", "gothic_pillar", "rune_obelisk", "beveled_arch", "fire_cone", "fresnel_dome"),
        "outline_mode": "subtle_rim",
        "ambient_weather": "embers",
    },
    "cyberpunk_neon": {
        "label": "Cyberpunk / Sci-Fi Neon District",
        "description": "Rain-slick neon streets and futuristic arenas with specular puddle asphalt, hex armor panels, holographic pylons, Fresnel shields, and cyan-magenta plasma VFX.",
        "mood": "NeonDistrict",
        "alt_moods": ("BlueHourRain",),
        "vfx_palette": "cyber",
        "pbr_presets": ("scifi_hex_panel", "wet_asphalt_neon", "brushed_steel"),
        "mesh_presets": ("holo_pylon", "fresnel_dome", "lightning_coil", "shockwave_ring", "framed_crate"),
        "outline_mode": "neon_rim",
        "ambient_weather": "rain_sparks",
    },
    "stylized_adventure": {
        "label": "Vibrant Stylized Fantasy / Cozy Open-World",
        "description": "Hand-painted fantasy islands and cozy adventure villages with sunlit golden haze, mossy cobbles, lush layered grass, sculpted pine trees, and glowing mana crystals.",
        "mood": "SunlitStylized",
        "alt_moods": ("GoldenMeadow",),
        "vfx_palette": "gold",
        "pbr_presets": ("stylized_handpainted_stone", "mossy_cobblestone", "lush_stylized_grass", "stylized_wood_planks"),
        "mesh_presets": ("stylized_pine_tree", "crystal_cluster", "lantern_post", "beveled_arch"),
        "outline_mode": "warm_rim",
        "ambient_weather": "fireflies",
    },
    "lowpoly_vibrant": {
        "label": "Polished Low-Poly / Arcade, Simulator & Lobby",
        "description": "Crisp vibrant low-poly worlds that avoid raw plastic by pairing faceted Voronoi cliff normals, glossy plaza tiles, sculpted trees, crystals, and trophy plinths.",
        "mood": "ArcadeCrisp",
        "alt_moods": ("SunlitStylized",),
        "vfx_palette": "gold",
        "pbr_presets": ("lowpoly_faceted_stone", "lush_stylized_grass", "ceramic_tile", "painted_plaster"),
        "mesh_presets": ("trophy_pedestal", "crystal_cluster", "stylized_pine_tree", "hit_starburst", "shockwave_ring"),
        "outline_mode": "clean_pop",
        "ambient_weather": "sparkles",
    },
    "retro_psx_horror": {
        "label": "Retro Survival Horror / Liminal & Backrooms",
        "description": "Oppressive indoor horror and liminal corridors with sodium-fluorescent fog, grimy pool/subway tile, peeling damp wallpaper, corroded iron, and toxic spore mist.",
        "mood": "HorrorInterior",
        "alt_moods": ("BackroomsFluorescent", "GothicMoonlight"),
        "vfx_palette": "poison",
        "pbr_presets": ("grimy_tile_wall", "peeling_wallpaper", "rusted_corrugated_iron", "cracked_concrete"),
        "mesh_presets": ("lantern_post", "concrete_barrier", "gothic_pillar", "framed_crate"),
        "outline_mode": "none",
        "ambient_weather": "spores",
    },
    "voxel_craft": {
        "label": "Voxel / Crisp Pixel-3D Adventure",
        "description": "Razor-crisp nearest-sampled 16x16 pixel-art PBR stone bricks, timber planks, and turf paired with clean blocky frames, crystals, and bright arcade lighting.",
        "mood": "SunlitStylized",
        "alt_moods": ("ArcadeCrisp",),
        "vfx_palette": "fire",
        "pbr_presets": ("pixel_stone_brick", "pixel_wood_planks", "pixel_grass_dirt"),
        "mesh_presets": ("framed_crate", "trophy_pedestal", "stone_brazier", "crystal_cluster", "hit_starburst"),
        "outline_mode": "voxel_ink",
        "ambient_weather": "sparkles",
    },
}


def get_style_profile(style: str) -> dict[str, Any]:
    """Return a validated style profile dictionary by name."""
    if style not in STYLE_PROFILES:
        raise ValueError(f"Unknown style {style!r}. Available: {', '.join(sorted(STYLE_PROFILES))}")
    return STYLE_PROFILES[style]
