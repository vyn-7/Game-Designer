"""Zero-API-key real rigged 3D Character, Monster & Modular CC0 Kit Library.

Integrates two free, zero-API-key public 3D game asset catalogs fetched on demand
(cached locally; never redistributed inside this repository):
  1. OpenGame Game Character Database (https://characters.opengame.io):
     - 2,375 artist-sculpted, Mixamo-rigged 3D NPCs, Knights, Warriors, Merchants,
       Monsters, Demons, Bosses & Cyberpunk characters across 15 art styles
       (Photoreal AAA PBR, Painterly realism, Creature realism, Stylized AAA PBR,
       Anime Cel-Shaded 3D, Bold Comic Inked 3D, Retro low poly, etc.)
     - 168 matching Mixamo animations (idle, walk, run, combat, spellcast).
     - Free for commercial games (no redistribution in asset packs).
  2. Quaternius CC0 3D Asset Library (1,545 CC0 .glb models):
     - Modular medieval buildings, dungeons, sci-fi corridors, cyberpunk props,
       RPG weapons/armor, animals, dinosaurs, mechs & nature.

Every downloaded model can be automatically decimated under Roblox's 10,000-triangle
MeshPart limit (or kept full-res for Unity/Godot/Unreal), exported with an automatic
30%-tri LOD1, optionally restyled (`voxel_craft`, `cel_cartoon`, `retro_psx_horror`),
and rendered with a 3-panel Studio Sheet (Hero 3/4 | Upper-Body Close-Up | Reverse 3/4).
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from .blender_forge import convert_gltf_to_roblox_glb, render_mesh_preview

USER_AGENT = "GameDesignerSkills/0.7 (+https://github.com/vyn-7/Game-Designer-Skills)"
OPENGAME_CACHE = Path.home() / ".cache" / "game-designer-forge" / "opengame"
QUATERNIUS_CACHE = Path.home() / ".cache" / "game-designer-forge" / "quaternius"

OPENGAME_CATALOG_URL = "https://characters.opengame.io/catalogue.json"
QUATERNIUS_TREE_URL = "https://api.github.com/repos/trebeljahr/quaternius-showcase/git/trees/main?recursive=1"
QUATERNIUS_RAW_BASE = "https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/main/"

# Curated verified high-craft rigged characters mapped to our 14 Forge visual styles
STYLE_CHARACTER_RECOMMENDATIONS: dict[str, dict[str, str]] = {
    "dark_fantasy": {"knight": "istra-bastion-of-tideland", "monster": "istra-rime-of-quarry"},
    "medieval_fantasy": {"knight": "istra-bastion-of-tideland", "boss": "oni-warlord-kurogane-tusk"},
    "mythic_eastern": {"boss": "oni-warlord-kurogane-tusk"},
    "realistic_industrial": {"mentor": "meenakshi-sundaram", "knight": "istra-bastion-of-tideland"},
    "anime_action": {"boss": "oni-warlord-kurogane-tusk"},
}


def _http_get_bytes(url: str, timeout: int = 45) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _load_opengame_catalogue(refresh: bool = False) -> dict[str, Any]:
    OPENGAME_CACHE.mkdir(parents=True, exist_ok=True)
    cache_file = OPENGAME_CACHE / "catalogue.json"
    if not refresh and cache_file.is_file() and cache_file.stat().st_size > 10000:
        return json.loads(cache_file.read_text(encoding="utf-8"))
    raw = _http_get_bytes(OPENGAME_CATALOG_URL, timeout=30)
    tmp = cache_file.with_suffix(".part")
    tmp.write_bytes(raw)
    tmp.replace(cache_file)
    return json.loads(raw.decode("utf-8"))


def search_characters(
    query: str = "",
    style: str | None = None,
    role: str | None = None,
    genre: str | None = None,
    limit: int = 12,
) -> list[dict[str, Any]]:
    """Search 2,375 free rigged 3D NPCs, Knights, Monsters & Bosses from OpenGame DB (zero API keys)."""
    cat = _load_opengame_catalogue()
    tokens = [t.lower() for t in query.split() if t.strip()]
    style_f = style.lower().strip() if style else None
    role_f = role.lower().strip() if role else None
    genre_f = genre.lower().strip() if genre else None

    scored: list[tuple[int, dict[str, Any]]] = []
    for c in cat.get("characters", []):
        styles = [s.lower() for s in (c.get("s") or [])]
        roles = [r.lower() for r in (c.get("r") or [])]
        genres = [g.lower() for g in (c.get("g") or [])]
        tags = [t.lower() for t in (c.get("t") or [])]
        body = [b.lower() for b in (c.get("b") or [])]

        if style_f and not any(style_f in s for s in styles):
            continue
        if role_f and not any(role_f in r for r in roles):
            continue
        if genre_f and not any(genre_f in g for g in genres):
            continue

        hay = " ".join([c.get("i", ""), c.get("n", ""), *styles, *roles, *genres, *tags, *body]).lower()
        score = 0
        for tok in tokens:
            if tok in c.get("i", "").lower():
                score += 4
            elif any(tok in r for r in roles):
                score += 3
            elif tok in hay:
                score += 2
        if tokens and score == 0:
            continue
        # Slight preference for higher-detail curated models when query matches equally
        scored.append((score, c))

    scored.sort(key=lambda x: (-x[0], -int(x[1].get("q", 0)), x[1].get("i", "")))
    out = []
    for _, c in scored[:limit]:
        u_hash = c["u"][0] if isinstance(c.get("u"), list) and c["u"] else c.get("m")
        out.append({
            "provider": "opengame",
            "id": c["i"],
            "name": c.get("n", c["i"]),
            "art_styles": c.get("s", []),
            "genres": c.get("g", []),
            "roles": c.get("r", []),
            "body_types": c.get("b", []),
            "tags": c.get("t", []),
            "joints": c.get("j", 52),
            "source_polygons": c.get("p", 0),
            "model_url": f"https://characters.opengame.io/p/{c['i']}.{u_hash}.glb?via=api",
            "license": "Free for commercial games (no asset-pack redistribution)",
        })
    return out


def list_character_animations(query: str = "", limit: int = 20) -> list[dict[str, Any]]:
    """Search the 168 Mixamo-compatible rigged character animations from OpenGame DB."""
    cat = _load_opengame_catalogue()
    tokens = [t.lower() for t in query.split() if t.strip()]
    out = []
    for a in cat.get("animations", []):
        hay = f"{a.get('i', '')} {a.get('n', '')} {a.get('c', '')}".lower()
        if tokens and not all(t in hay for t in tokens):
            continue
        out.append({
            "id": a["i"],
            "name": a.get("n", a["i"]),
            "category": a.get("c", ""),
            "looping": bool(a.get("l", False)),
            "duration_sec": a.get("d", 0),
            "glb_url": f"https://characters.opengame.io/a/{a['i']}.{a['h']}.glb?via=api",
        })
        if len(out) >= limit:
            break
    return out


def fetch_character(
    char_id: str,
    out_dir: Path,
    max_tris: int | None = 9500,
    make_preview: bool = True,
    closeup: bool = True,
) -> dict[str, Any]:
    """Download a real rigged 3D character/monster GLB from OpenGame DB, optimize for Roblox/Unity & render 3-panel preview."""
    cat = _load_opengame_catalogue()
    entry = next((c for c in cat.get("characters", []) if c["i"] == char_id), None)
    if entry is None:
        raise ValueError(f"Unknown OpenGame character id {char_id!r}. Run search_characters() first.")

    u_hash = entry["u"][0] if isinstance(entry.get("u"), list) and entry["u"] else entry.get("m")
    model_url = f"https://characters.opengame.io/p/{entry['i']}.{u_hash}.glb?via=api"

    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    cached_glb = OPENGAME_CACHE / "models" / f"{char_id}.glb"
    if not cached_glb.is_file() or cached_glb.stat().st_size == 0:
        cached_glb.parent.mkdir(parents=True, exist_ok=True)
        raw = _http_get_bytes(model_url, timeout=90)
        tmp = cached_glb.with_suffix(".part")
        tmp.write_bytes(raw)
        tmp.replace(cached_glb)

    final_glb = out_dir / f"{char_id}.glb"
    opt_meta: dict[str, Any] = {}
    if max_tris is not None:
        opt_meta = convert_gltf_to_roblox_glb(cached_glb, final_glb, max_tris=int(max_tris))
        if not opt_meta.get("ok"):
            final_glb.write_bytes(cached_glb.read_bytes())
    else:
        final_glb.write_bytes(cached_glb.read_bytes())

    prev_path = None
    prev_meta: dict[str, Any] = {}
    if make_preview and final_glb.is_file():
        prev_path = out_dir / f"{char_id}_preview.png"
        prev_meta = render_mesh_preview(final_glb, prev_path, label=entry.get("n", char_id), closeup=closeup)

    return {
        "ok": final_glb.is_file(),
        "provider": "opengame",
        "id": char_id,
        "name": entry.get("n", char_id),
        "art_styles": entry.get("s", []),
        "genres": entry.get("g", []),
        "roles": entry.get("r", []),
        "rigged_mixamo_joints": entry.get("j", 52),
        "glb": str(final_glb),
        "original_triangles": opt_meta.get("original_triangles", entry.get("p")),
        "triangles": opt_meta.get("triangles") or prev_meta.get("triangles"),
        "roblox_10k_ok": (opt_meta.get("triangles") or prev_meta.get("triangles") or 0) <= 10000,
        "preview": str(prev_path) if prev_path and prev_path.is_file() else None,
        "license": "Free for commercial games (do not redistribute in standalone asset packs)",
    }


def _load_quaternius_index(refresh: bool = False) -> list[dict[str, str]]:
    QUATERNIUS_CACHE.mkdir(parents=True, exist_ok=True)
    cache_file = QUATERNIUS_CACHE / "index.json"
    if not refresh and cache_file.is_file() and cache_file.stat().st_size > 1000:
        return json.loads(cache_file.read_text(encoding="utf-8"))
    tree = json.loads(_http_get_bytes(QUATERNIUS_TREE_URL, timeout=30).decode("utf-8"))
    items = []
    for node in tree.get("tree", []):
        p = node.get("path", "")
        if p.startswith("public/glb/") and p.lower().endswith(".glb"):
            parts = p.split("/")
            items.append({
                "path": p,
                "pack": parts[2] if len(parts) >= 4 else "misc",
                "name": Path(p).stem,
            })
    cache_file.write_text(json.dumps(items), encoding="utf-8")
    return items


def search_quaternius(query: str = "", pack: str | None = None, limit: int = 15) -> list[dict[str, Any]]:
    """Search 1,545 CC0 Quaternius .glb modular buildings, dungeons, sci-fi, cyberpunk, weapons & nature."""
    items = _load_quaternius_index()
    tokens = [t.lower() for t in query.split() if t.strip()]
    pack_f = pack.lower().strip() if pack else None
    scored: list[tuple[int, dict[str, str]]] = []
    for it in items:
        if pack_f and pack_f not in it["pack"].lower():
            continue
        hay = f"{it['pack']} {it['name']}".lower().replace("_", " ")
        score = sum(3 if t in it["name"].lower() else (2 if t in hay else 0) for t in tokens)
        if tokens and score == 0:
            continue
        scored.append((score, it))
    scored.sort(key=lambda x: (-x[0], x[1]["pack"], x[1]["name"]))
    return [
        {
            "provider": "quaternius_cc0",
            "id": it["path"],
            "pack": it["pack"],
            "name": it["name"],
            "license": "CC0",
        }
        for _, it in scored[:limit]
    ]


def fetch_quaternius_model(
    asset_id: str,
    out_dir: Path,
    max_tris: int = 9500,
    make_preview: bool = True,
) -> dict[str, Any]:
    """Download an individual CC0 Quaternius .glb model, optimize for Roblox & render studio preview."""
    rel = asset_id.lstrip("/")
    if not rel.startswith("public/glb/"):
        # Allow shorthand like 'medieval_weapons_pack/Sword.glb'
        rel = f"public/glb/{rel}"
    url = QUATERNIUS_RAW_BASE + urllib.parse.quote(rel)
    stem = Path(rel).stem

    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    cached = QUATERNIUS_CACHE / "models" / rel
    if not cached.is_file() or cached.stat().st_size == 0:
        cached.parent.mkdir(parents=True, exist_ok=True)
        raw = _http_get_bytes(url, timeout=60)
        tmp = cached.with_suffix(".part")
        tmp.write_bytes(raw)
        tmp.replace(cached)

    final_glb = out_dir / f"{stem}.glb"
    opt = convert_gltf_to_roblox_glb(cached, final_glb, max_tris=int(max_tris))
    if not opt.get("ok"):
        final_glb.write_bytes(cached.read_bytes())

    prev_path = None
    if make_preview and final_glb.is_file():
        prev_path = out_dir / f"{stem}_preview.png"
        render_mesh_preview(final_glb, prev_path, label=stem)

    return {
        "ok": final_glb.is_file(),
        "provider": "quaternius_cc0",
        "id": rel,
        "name": stem,
        "glb": str(final_glb),
        "triangles": opt.get("triangles"),
        "roblox_10k_ok": (opt.get("triangles") or 0) <= 10000,
        "preview": str(prev_path) if prev_path and prev_path.is_file() else None,
        "license": "CC0",
    }
