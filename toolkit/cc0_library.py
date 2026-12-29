"""Real studio CC0 PBR texture & sculpted 3D model fetcher (Poly Haven + ambientCG).

Uses the official public REST APIs of Poly Haven (https://api.polyhaven.com, CC0) and
ambientCG (https://ambientcg.com/api/v2/full_json, CC0) with zero API keys required.
Downloads genuine studio-scanned 1K/2K PBR material packs and real artist-modeled
3D props, converts them into Roblox-ready SurfaceAppearance / MaterialVariant / MeshPart
formats (<= 10,000 tris), optionally applies style-aware post-processing (anime/painterly/
horror/pixel), and renders 2x2 or 3D Blender inspection previews.
"""

from __future__ import annotations

import io
import json
import shutil
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from .blender_forge import convert_gltf_to_roblox_glb, render_mesh_preview
from .noise import pack_orm_image

USER_AGENT = "GameDesignerSkills/0.6 (+https://github.com/vyn-7/Game-Designer-Skills)"
CACHE_DIR = Path.home() / ".cache" / "game-designer-forge" / "cc0"

# Verified real Poly Haven CC0 studio assets curated for all 14 visual styles.
STYLE_CC0_CURATION: dict[str, dict[str, Any]] = {
    "realistic_industrial": {
        "textures": ["corrugated_iron", "blue_metal_plate", "concrete_wall_001", "asphalt_03"],
        "models": ["concrete_road_barrier", "Barrel_01", "ammo_box", "wooden_crate_01"],
        "stylize": None,
    },
    "anime_action": {
        "textures": ["brick_wall_001", "clay_plaster", "wood_planks"],
        "models": ["Lantern_01", "boulder_01"],
        "stylize": "anime",
    },
    "dark_fantasy": {
        "textures": ["castle_wall_slates", "mossy_sandstone", "cobblestone_01", "rusty_metal_02"],
        "models": ["large_castle_door", "large_iron_gate", "Chandelier_01", "brass_candleholders"],
        "stylize": None,
    },
    "cyberpunk_neon": {
        "textures": ["asphalt_03", "anti_skid_tiles", "blue_metal_plate"],
        "models": ["concrete_road_barrier", "fire_hydrant", "modular_chainlink_fence"],
        "stylize": None,
    },
    "stylized_adventure": {
        "textures": ["mossy_sandstone", "cobblestone_01", "aerial_grass_rock", "wood_planks"],
        "models": ["boulder_01", "fir_tree_01", "Lantern_01", "fern_02"],
        "stylize": "painterly",
    },
    "lowpoly_vibrant": {
        "textures": ["checkered_pavement_tiles", "clay_plaster", "aerial_grass_rock"],
        "models": ["boulder_01", "wooden_crate_01"],
        "stylize": "painterly",
    },
    "retro_psx_horror": {
        "textures": ["dirty_tiles", "damaged_plaster", "corrugated_iron", "concrete_wall_001"],
        "models": ["barrel_stove", "GothicCabinet_01", "Lantern_01"],
        "stylize": "horror",
    },
    "voxel_craft": {
        "textures": ["brick_wall_001", "wood_planks", "aerial_grass_rock"],
        "models": ["wooden_crate_01", "Lantern_01"],
        "stylize": "pixel",
    },
    "mecha_scifi": {
        "textures": ["blue_metal_plate", "corrugated_iron", "anti_skid_tiles"],
        "models": ["ammo_box", "Barrel_01", "concrete_road_barrier"],
        "stylize": None,
    },
    "cel_cartoon": {
        "textures": ["clay_plaster", "wood_planks", "checkered_pavement_tiles"],
        "models": ["wooden_crate_01", "Barrel_01", "boulder_01"],
        "stylize": "anime",
    },
    "pixel_3d_hd2d": {
        "textures": ["brick_wall_001", "wood_planks", "cobblestone_01"],
        "models": ["Lantern_01", "wooden_crate_01", "boulder_01"],
        "stylize": "pixel",
    },
    "medieval_fantasy": {
        "textures": ["castle_wall_slates", "cobblestone_01", "wood_planks", "mossy_sandstone"],
        "models": ["large_castle_door", "Barrel_01", "wooden_crate_01", "Lantern_01"],
        "stylize": None,
    },
    "mythic_eastern": {
        "textures": ["clay_plaster", "wood_planks", "mossy_sandstone"],
        "models": ["Lantern_01", "boulder_01", "brass_candleholders"],
        "stylize": "painterly",
    },
    "desert_nomad": {
        "textures": ["mossy_sandstone", "clay_plaster", "damaged_plaster"],
        "models": ["boulder_01", "brass_candleholders", "wooden_crate_01"],
        "stylize": None,
    },
}


def _http_get_bytes(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _http_get_json(url: str, timeout: int = 20) -> Any:
    return json.loads(_http_get_bytes(url, timeout=timeout).decode("utf-8"))


def _download_cached(url: str, cache_rel: str, timeout: int = 45) -> Path:
    dest = CACHE_DIR / cache_rel
    if dest.is_file() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    data = _http_get_bytes(url, timeout=timeout)
    tmp.write_bytes(data)
    tmp.replace(dest)
    return dest


def search_polyhaven(query: str, asset_type: str = "textures", limit: int = 12) -> list[dict[str, Any]]:
    """Search Poly Haven's public CC0 library ('textures', 'models', or 'hdris')."""
    if asset_type not in ("textures", "models", "hdris"):
        raise ValueError(f"Unsupported Poly Haven asset_type: {asset_type}")
    data = _http_get_json(f"https://api.polyhaven.com/assets?t={asset_type}")
    tokens = [t.lower() for t in query.split() if t.strip()]
    scored: list[tuple[int, str, dict[str, Any]]] = []
    for aid, meta in data.items():
        hay = " ".join([
            aid,
            str(meta.get("name", "")),
            " ".join(meta.get("categories", []) or []),
            " ".join(meta.get("tags", []) or []),
        ]).lower()
        score = sum(3 if t in aid.lower() else (2 if t in hay else 0) for t in tokens)
        if not tokens or score > 0:
            scored.append((score, aid, meta))
    scored.sort(key=lambda x: (-x[0], -int(x[2].get("download_count", 0)), x[1]))
    return [
        {
            "provider": "polyhaven",
            "id": aid,
            "name": meta.get("name", aid),
            "type": asset_type,
            "categories": meta.get("categories", []),
            "tags": meta.get("tags", [])[:8],
            "downloads": meta.get("download_count", 0),
            "license": "CC0",
        }
        for _, aid, meta in scored[:limit]
    ]


def search_ambientcg(query: str, limit: int = 12) -> list[dict[str, Any]]:
    """Search ambientCG's public v2 CC0 PBR material library."""
    q = urllib.parse.quote(query.strip())
    url = f"https://ambientcg.com/api/v2/full_json?type=Material&include=tagData&limit={limit}&q={q}"
    data = _http_get_json(url)
    results = []
    for a in data.get("foundAssets", [])[:limit]:
        results.append({
            "provider": "ambientcg",
            "id": a.get("assetId"),
            "name": a.get("displayName") or a.get("assetId"),
            "type": "textures",
            "categories": [a.get("displayCategory", "")],
            "tags": (a.get("tags") or [])[:8],
            "license": "CC0",
        })
    return results


def _stylize_pbr_maps(
    albedo: Image.Image,
    normal: Image.Image,
    roughness: Image.Image,
    stylize: str | None,
) -> tuple[Image.Image, Image.Image, Image.Image]:
    """Optionally transform a real studio-scanned PBR pack to fit anime, painterly, horror, or pixel styles."""
    if not stylize or stylize == "none":
        return albedo, normal, roughness

    if stylize == "anime":
        # Edge-preserving brushstroke simplification + clean saturation pop + soft sculpted normals
        a = albedo.filter(ImageFilter.ModeFilter(size=5)).filter(ImageFilter.SMOOTH)
        a = ImageEnhance.Color(a).enhance(1.22)
        a = ImageEnhance.Contrast(a).enhance(1.12)
        # Blend normal 45% toward flat (128,128,255) so anime lighting reads cleanly without noisy micro-bump
        flat = Image.new("RGB", normal.size, (128, 128, 255))
        n = Image.blend(normal.filter(ImageFilter.GaussianBlur(radius=1.0)), flat, 0.42)
        r = ImageEnhance.Contrast(roughness.filter(ImageFilter.GaussianBlur(radius=1.2))).enhance(0.85)
        return a, n, r

    if stylize == "painterly":
        a = albedo.filter(ImageFilter.ModeFilter(size=5))
        a = ImageEnhance.Color(a).enhance(1.18)
        a = ImageEnhance.Brightness(a).enhance(1.04)
        flat = Image.new("RGB", normal.size, (128, 128, 255))
        n = Image.blend(normal.filter(ImageFilter.GaussianBlur(radius=0.8)), flat, 0.25)
        return a, n, roughness

    if stylize == "horror":
        a = ImageEnhance.Color(albedo).enhance(0.58)
        a = ImageEnhance.Contrast(a).enhance(1.18)
        a = ImageEnhance.Brightness(a).enhance(0.86)
        return a, normal, roughness

    if stylize == "pixel":
        w, h = albedo.size
        grid = 32
        a = albedo.resize((grid, grid), Image.Resampling.BOX).quantize(colors=20).convert("RGB").resize((w, h), Image.Resampling.NEAREST)
        flat = Image.new("RGB", (grid, grid), (128, 128, 255))
        n = Image.blend(normal.resize((grid, grid), Image.Resampling.BOX), flat, 0.35).resize((w, h), Image.Resampling.NEAREST)
        r = roughness.resize((grid, grid), Image.Resampling.BOX).resize((w, h), Image.Resampling.NEAREST)
        return a, n, r

    return albedo, normal, roughness


def _save_roblox_pbr_pack(
    out_dir: Path,
    asset_id: str,
    provider: str,
    albedo: Image.Image,
    normal: Image.Image,
    roughness: Image.Image,
    metalness: Image.Image,
    ao: Image.Image,
    size: int = 1024,
    stylize: str | None = None,
    source_url: str = "",
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    resample = Image.Resampling.NEAREST if stylize == "pixel" else Image.Resampling.LANCZOS

    albedo = albedo.convert("RGB").resize((size, size), resample)
    normal = normal.convert("RGB").resize((size, size), resample)
    roughness = roughness.convert("L").resize((size, size), resample)
    metalness = metalness.convert("L").resize((size, size), resample)
    ao = ao.convert("L").resize((size, size), resample)

    albedo, normal, roughness = _stylize_pbr_maps(albedo, normal, roughness, stylize)

    ao_f = [b / 255.0 for b in ao.tobytes()]
    r_f = [b / 255.0 for b in roughness.tobytes()]
    m_f = [b / 255.0 for b in metalness.tobytes()]
    orm = pack_orm_image(ao_f, r_f, m_f, size)

    albedo.save(out_dir / "albedo.png")
    normal.save(out_dir / "normal.png")
    roughness.save(out_dir / "roughness.png")
    metalness.save(out_dir / "metalness.png")
    ao.save(out_dir / "ao.png")
    orm.save(out_dir / "orm.png")

    half = min(256, size)
    sheet = Image.new("RGB", (half * 2, half * 2))
    sheet.paste(albedo.resize((half, half), resample), (0, 0))
    sheet.paste(normal.resize((half, half), resample), (half, 0))
    sheet.paste(roughness.convert("RGB").resize((half, half), resample), (0, half))
    sheet.paste(orm.resize((half, half), resample), (half, half))
    draw = ImageDraw.Draw(sheet)
    for label, pos in [
        (f"ALBEDO ({provider.upper()} CC0)", (8, 8)),
        ("NORMAL (OPENGL)", (half + 8, 8)),
        ("ROUGHNESS", (8, half + 8)),
        ("ORM (R=AO G=R B=M)", (half + 8, half + 8)),
    ]:
        draw.rectangle([pos[0] - 4, pos[1] - 2, pos[0] + len(label) * 7 + 4, pos[1] + 14], fill=(16, 18, 22))
        draw.text(pos, label, fill=(245, 245, 245))
    sheet.save(out_dir / "preview.png")

    manifest = {
        "preset": asset_id,
        "provider": provider,
        "license": "CC0-1.0 (Public Domain)",
        "source_url": source_url,
        "stylize": stylize,
        "size": size,
        "normal_convention": "opengl",
        "files": {
            "albedo": "albedo.png",
            "normal": "normal.png",
            "roughness": "roughness.png",
            "metalness": "metalness.png",
            "ao": "ao.png",
            "orm": "orm.png",
            "preview": "preview.png",
        },
        "roblox": {
            "SurfaceAppearance": {
                "ColorMap": "albedo.png",
                "NormalMap": "normal.png",
                "RoughnessMap": "roughness.png",
                "MetalnessMap": "metalness.png",
                "AlphaMode": "Overlay",
                "ResampleMode": "Pixelated" if stylize == "pixel" else "Default",
            },
            "MaterialVariant": {
                "Name": f"CC0_{asset_id}",
                "StudsPerTile": 10,
                "ColorMap": "albedo.png",
                "NormalMap": "normal.png",
                "RoughnessMap": "roughness.png",
                "MetalnessMap": "metalness.png",
            },
        },
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def fetch_polyhaven_pbr(
    asset_id: str,
    out_dir: Path,
    resolution: str = "1k",
    size: int = 1024,
    stylize: str | None = None,
) -> dict[str, Any]:
    """Download a real CC0 studio-scanned PBR texture pack from Poly Haven."""
    files_json = _http_get_json(f"https://api.polyhaven.com/files/{asset_id}")

    def _pick_map(keys: tuple[str, ...]) -> Image.Image | None:
        for k in keys:
            node = files_json.get(k)
            if not isinstance(node, dict):
                continue
            res_node = node.get(resolution) or node.get("1k") or node.get("2k")
            if not isinstance(res_node, dict):
                continue
            for fmt in ("png", "jpg"):
                entry = res_node.get(fmt)
                if isinstance(entry, dict) and entry.get("url"):
                    cached = _download_cached(entry["url"], f"polyhaven/tex/{asset_id}/{k}_{resolution}.{fmt}")
                    return Image.open(cached)
        return None

    albedo = _pick_map(("Diffuse", "diff", "albedo"))
    if albedo is None:
        raise RuntimeError(f"Poly Haven texture {asset_id!r} missing Diffuse map")
    normal = _pick_map(("nor_gl",)) or Image.new("RGB", albedo.size, (128, 128, 255))
    arm = _pick_map(("arm",))
    rough = _pick_map(("Rough", "roughness"))
    ao = _pick_map(("AO", "ao"))
    metal = _pick_map(("Metal", "metalness", "metallic"))

    if arm is not None:
        arm_rgb = arm.convert("RGB")
        r_ch, g_ch, b_ch = arm_rgb.split()
        ao = ao or r_ch
        rough = rough or g_ch
        metal = metal or b_ch

    rough = rough or Image.new("L", albedo.size, 180)
    ao = ao or Image.new("L", albedo.size, 255)
    metal = metal or Image.new("L", albedo.size, 0)

    return _save_roblox_pbr_pack(
        out_dir=out_dir,
        asset_id=asset_id,
        provider="polyhaven",
        albedo=albedo,
        normal=normal,
        roughness=rough,
        metalness=metal,
        ao=ao,
        size=size,
        stylize=stylize,
        source_url=f"https://polyhaven.com/a/{asset_id}",
    )


def fetch_ambientcg_pbr(
    asset_id: str,
    out_dir: Path,
    resolution: str = "1K",
    size: int = 1024,
    stylize: str | None = None,
) -> dict[str, Any]:
    """Download a real CC0 PBR material zip from ambientCG and unpack into Roblox PNG maps."""
    url = f"https://ambientcg.com/api/v2/full_json?id={urllib.parse.quote(asset_id)}&include=downloadData"
    data = _http_get_json(url)
    assets = data.get("foundAssets") or []
    if not assets:
        raise ValueError(f"ambientCG asset {asset_id!r} not found")
    zips = (
        assets[0]
        .get("downloadFolders", {})
        .get("default", {})
        .get("downloadFiletypeCategories", {})
        .get("zip", {})
        .get("downloads", [])
    )
    want_attrs = (f"{resolution}-PNG", f"{resolution}-JPG", "1K-PNG", "1K-JPG", "2K-PNG")
    dl_url = None
    chosen_attr = None
    for attr in want_attrs:
        for z in zips:
            if z.get("attribute") == attr and z.get("downloadLink"):
                dl_url = z["downloadLink"]
                chosen_attr = attr
                break
        if dl_url:
            break
    if not dl_url:
        raise RuntimeError(f"No suitable zip download found for ambientCG {asset_id!r}")

    zip_path = _download_cached(dl_url, f"ambientcg/{asset_id}_{chosen_attr}.zip", timeout=60)

    albedo = normal = rough = metal = ao = None
    with zipfile.ZipFile(zip_path) as zf:
        for name in zf.namelist():
            low = name.lower()
            if not low.endswith((".png", ".jpg", ".jpeg")):
                continue
            raw = io.BytesIO(zf.read(name))
            if "_color." in low:
                albedo = Image.open(raw).copy()
            elif "_normalgl." in low:
                normal = Image.open(raw).copy()
            elif "_roughness." in low:
                rough = Image.open(raw).copy()
            elif "_metalness." in low:
                metal = Image.open(raw).copy()
            elif "_ambientocclusion." in low:
                ao = Image.open(raw).copy()

    if albedo is None:
        raise RuntimeError(f"ambientCG zip for {asset_id!r} missing Color map")
    normal = normal or Image.new("RGB", albedo.size, (128, 128, 255))
    rough = rough or Image.new("L", albedo.size, 180)
    metal = metal or Image.new("L", albedo.size, 0)
    ao = ao or Image.new("L", albedo.size, 255)

    return _save_roblox_pbr_pack(
        out_dir=out_dir,
        asset_id=asset_id,
        provider="ambientcg",
        albedo=albedo,
        normal=normal,
        roughness=rough,
        metalness=metal,
        ao=ao,
        size=size,
        stylize=stylize,
        source_url=f"https://ambientcg.com/view?id={asset_id}",
    )


def fetch_polyhaven_model(
    asset_id: str,
    out_dir: Path,
    resolution: str = "1k",
    max_tris: int = 9500,
    make_preview: bool = True,
) -> dict[str, Any]:
    """Download a real artist-sculpted CC0 3D model from Poly Haven and pack to Roblox-ready .glb."""
    files_json = _http_get_json(f"https://api.polyhaven.com/files/{asset_id}")
    gltf_root = files_json.get("gltf")
    if not isinstance(gltf_root, dict):
        raise RuntimeError(f"Poly Haven model {asset_id!r} has no glTF export")

    res_entry = gltf_root.get(resolution) or gltf_root.get("1k") or gltf_root.get("2k")
    if not isinstance(res_entry, dict) or "gltf" not in res_entry:
        raise RuntimeError(f"Poly Haven model {asset_id!r} missing gltf entry for {resolution}")

    gltf_meta = res_entry["gltf"]
    stage_dir = CACHE_DIR / "polyhaven" / "models" / f"{asset_id}_{resolution}"
    stage_dir.mkdir(parents=True, exist_ok=True)

    main_url = gltf_meta["url"]
    main_name = Path(urllib.parse.urlparse(main_url).path).name
    gltf_local = stage_dir / main_name
    if not gltf_local.is_file():
        gltf_local.write_bytes(_http_get_bytes(main_url, timeout=45))

    for rel_path, inc in (gltf_meta.get("include") or {}).items():
        inc_url = inc.get("url")
        if not inc_url:
            continue
        dst = stage_dir / rel_path
        if not dst.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(_http_get_bytes(inc_url, timeout=60))

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    glb_out = out_dir / f"{asset_id}.glb"

    conv = convert_gltf_to_roblox_glb(gltf_local, glb_out, max_tris=max_tris)
    if not conv.get("ok"):
        # Fallback: copy staged gltf folder directly if Blender unavailable
        shutil.copy2(gltf_local, out_dir / main_name)
        return {
            "id": asset_id,
            "provider": "polyhaven",
            "license": "CC0-1.0",
            "source_url": f"https://polyhaven.com/a/{asset_id}",
            "gltf": str(out_dir / main_name),
            "blender_packed": False,
            "note": conv.get("reason"),
        }

    preview_info = None
    if make_preview:
        preview_info = render_mesh_preview(glb_out, out_dir / f"{asset_id}_preview.png")

    result = {
        "id": asset_id,
        "provider": "polyhaven",
        "license": "CC0-1.0",
        "source_url": f"https://polyhaven.com/a/{asset_id}",
        "glb": str(glb_out),
        "blender_packed": True,
        "triangles": conv.get("triangles"),
        "original_triangles": conv.get("original_triangles"),
        "decimated": conv.get("decimated", False),
        "roblox_10k_ok": bool((conv.get("triangles") or 0) <= 10000),
        "preview": str(out_dir / f"{asset_id}_preview.png") if (preview_info and preview_info.get("ok")) else None,
    }
    (out_dir / f"{asset_id}_manifest.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def fetch_style_cc0_pack(
    style: str,
    out_dir: Path,
    resolution: str = "1k",
    size: int = 1024,
    max_models: int = 3,
    max_textures: int = 3,
) -> dict[str, Any]:
    """Download a curated real CC0 PBR + 3D model bundle matched to one of the 8 visual styles."""
    if style not in STYLE_CC0_CURATION:
        raise ValueError(f"Unknown style {style!r}. Choose from: {', '.join(sorted(STYLE_CC0_CURATION))}")
    cur = STYLE_CC0_CURATION[style]
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    textures = []
    for tid in cur["textures"][:max_textures]:
        textures.append(
            fetch_polyhaven_pbr(
                tid,
                out_dir / "pbr" / tid,
                resolution=resolution,
                size=size,
                stylize=cur["stylize"],
            )
        )

    models = []
    for mid in cur["models"][:max_models]:
        models.append(
            fetch_polyhaven_model(
                mid,
                out_dir / "models",
                resolution=resolution,
            )
        )

    summary = {
        "style": style,
        "source": "polyhaven_cc0",
        "stylize": cur["stylize"],
        "textures": textures,
        "models": models,
    }
    (out_dir / "cc0_pack_manifest.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary
