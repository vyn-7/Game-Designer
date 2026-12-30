"""Optional Roblox Open Cloud Assets API batch uploader with SHA-256 caching & AssetRegistry.luau generator.

Zero external pip dependencies. Strictly opt-in via `--api-key` or `ROBLOX_OPEN_CLOUD_KEY`
(all offline Game-Forge generation works 100% without any API keys).
Supports `--dry-run` for deterministic CI validation and offline registry previews.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any

OPEN_CLOUD_ASSETS_URL = "https://apis.roblox.com/assets/v1/assets"
OPEN_CLOUD_OPS_BASE = "https://apis.roblox.com/assets/v1/"

_EXT_ASSET_TYPE = {
    ".png": ("Decal", "image/png"),
    ".wav": ("Audio", "audio/wav"),
    ".ogg": ("Audio", "audio/ogg"),
    ".glb": ("Model", "model/gltf-binary"),
    ".fbx": ("Model", "model/fbx"),
}


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _classify_asset(rel_path: Path) -> tuple[str, str]:
    parts = [p.lower() for p in rel_path.parts]
    stem = rel_path.stem
    if "vfx" in parts:
        return "Vfx", stem
    if "ui" in parts:
        return "Ui", stem
    if "audio" in parts or "sfx" in parts or rel_path.suffix.lower() in (".wav", ".ogg"):
        return "Audio", stem
    if "pbr" in parts:
        parent = rel_path.parent.name
        return "Pbr", f"{parent}_{stem}"
    return "Meshes", stem


def _encode_multipart(request_json: dict[str, Any], file_path: Path, mime_type: str) -> tuple[bytes, str]:
    boundary = f"----GameForgeBoundary{uuid.uuid4().hex}"
    body = bytearray()
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(b'Content-Disposition: form-data; name="request"\r\n')
    body.extend(b"Content-Type: application/json\r\n\r\n")
    body.extend(json.dumps(request_json).encode("utf-8"))
    body.extend(b"\r\n")

    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="fileContent"; filename="{file_path.name}"\r\n'.encode())
    body.extend(f"Content-Type: {mime_type}\r\n\r\n".encode())
    body.extend(file_path.read_bytes())
    body.extend(f"\r\n--{boundary}--\r\n".encode())
    return bytes(body), f"multipart/form-data; boundary={boundary}"


def _upload_single_open_cloud(
    file_path: Path,
    asset_type: str,
    mime_type: str,
    api_key: str,
    creator_id: str,
    is_group: bool = False,
    poll_timeout: float = 45.0,
) -> dict[str, Any]:
    creator = {"groupId": str(creator_id)} if is_group else {"userId": str(creator_id)}
    meta = {
        "assetType": asset_type,
        "displayName": file_path.stem[:50],
        "description": f"Uploaded by game-forge ({file_path.name})",
        "creationContext": {"creator": creator},
    }
    body, content_type = _encode_multipart(meta, file_path, mime_type)

    op_data: dict[str, Any] = {}
    wait = 1.0
    for attempt in range(4):
        req = urllib.request.Request(
            OPEN_CLOUD_ASSETS_URL,
            data=body,
            headers={"x-api-key": api_key, "Content-Type": content_type},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                op_data = json.loads(resp.read().decode("utf-8"))
                break
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(wait)
                wait *= 2.0
                continue
            detail = exc.read().decode("utf-8", errors="replace")[:260]
            return {"ok": False, "error": f"HTTP {exc.code}: {detail}"}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    op_path = op_data.get("path")
    if not op_path:
        aid = (op_data.get("response") or {}).get("assetId")
        if aid:
            return {"ok": True, "asset_id": f"rbxassetid://{aid}"}
        return {"ok": False, "error": f"Unexpected Open Cloud response: {op_data}"}

    # Poll long-running operation path until done.
    deadline = time.monotonic() + poll_timeout
    while time.monotonic() < deadline:
        poll_req = urllib.request.Request(
            OPEN_CLOUD_OPS_BASE + op_path.lstrip("/"),
            headers={"x-api-key": api_key},
            method="GET",
        )
        try:
            with urllib.request.urlopen(poll_req, timeout=20) as resp:
                st = json.loads(resp.read().decode("utf-8"))
            if st.get("done"):
                if st.get("error"):
                    return {"ok": False, "error": str(st["error"])}
                aid = (st.get("response") or {}).get("assetId")
                if aid:
                    return {"ok": True, "asset_id": f"rbxassetid://{aid}"}
                return {"ok": False, "error": f"Completed without assetId: {st}"}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
        time.sleep(1.5)
    return {"ok": False, "error": "Operation poll timed out"}


def generate_asset_registry_luau(records: list[dict[str, Any]], out_luau: Path) -> Path:
    """Write a --!strict AssetRegistry.luau mapping uploaded/cached assets by category & key."""
    groups: dict[str, list[tuple[str, str]]] = {"Meshes": [], "Vfx": [], "Ui": [], "Audio": [], "Pbr": []}
    for rec in sorted(records, key=lambda r: (r["group"], r["key"])):
        groups.setdefault(rec["group"], []).append((rec["key"], rec.get("asset_id") or ""))

    lines = [
        "--!strict",
        "-- Auto-generated by game-forge Roblox Open Cloud Asset Registry.",
        "-- Safe to re-generate after uploading new assets via `gds.py upload-roblox`.",
        "",
        "local AssetRegistry = {",
    ]
    for gname in ("Meshes", "Vfx", "Ui", "Audio", "Pbr"):
        lines.append(f"\t{gname} = table.freeze({{")
        for key, aid in groups.get(gname, []):
            safe_key = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in key)
            lines.append(f'\t\t{safe_key} = "{aid}",')
        lines.append("\t}),")
    lines.append("}")
    lines.append("")
    lines.append("return table.freeze(AssetRegistry)")

    out_luau = Path(out_luau)
    out_luau.parent.mkdir(parents=True, exist_ok=True)
    out_luau.write_text("\n".join(lines) + "\n")
    return out_luau


def upload_roblox_assets(
    assets_dir: Path,
    creator_id: str | None = None,
    api_key: str | None = None,
    is_group: bool = False,
    cache_path: Path | None = None,
    registry_luau: Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Scan an assets folder, reuse SHA-256 cached IDs, upload new files via Open Cloud, and write AssetRegistry.luau."""
    root = Path(assets_dir).resolve()
    if not root.is_dir():
        return {"ok": False, "reason": f"Assets directory not found: {root}"}

    resolved_key = api_key or os.environ.get("ROBLOX_OPEN_CLOUD_KEY", "").strip()
    resolved_creator = creator_id or os.environ.get("ROBLOX_CREATOR_ID", "").strip()
    if not dry_run and (not resolved_key or not resolved_creator):
        return {
            "ok": False,
            "reason": "Pass --api-key / ROBLOX_OPEN_CLOUD_KEY and --creator-id / ROBLOX_CREATOR_ID, or use --dry-run.",
        }

    cache_file = Path(cache_path) if cache_path else (root / "ASSET_IDS.json")
    cache: dict[str, dict[str, Any]] = {}
    if cache_file.is_file():
        try:
            cache = json.loads(cache_file.read_text())
        except Exception:
            cache = {}

    files = sorted(
        p for p in root.rglob("*")
        if p.is_file()
        and p.suffix.lower() in _EXT_ASSET_TYPE
        and not p.name.endswith("_preview.png")
        and p.name not in ("preview.png", "ui_preview.png", "sfx_preview.png")
    )

    records: list[dict[str, Any]] = []
    uploaded = 0
    cached_hits = 0
    errors: list[dict[str, str]] = []

    for fpath in files:
        rel = fpath.relative_to(root)
        sha = _sha256_file(fpath)
        group, key = _classify_asset(rel)
        asset_type, mime_type = _EXT_ASSET_TYPE[fpath.suffix.lower()]

        if sha in cache and cache[sha].get("asset_id"):
            cached_hits += 1
            records.append({
                "file": str(rel),
                "group": group,
                "key": key,
                "asset_type": asset_type,
                "sha256": sha,
                "asset_id": cache[sha]["asset_id"],
                "status": "cached",
            })
            continue

        if dry_run:
            records.append({
                "file": str(rel),
                "group": group,
                "key": key,
                "asset_type": asset_type,
                "sha256": sha,
                "asset_id": "",
                "status": "planned",
            })
            continue

        res = _upload_single_open_cloud(
            fpath, asset_type, mime_type, resolved_key, resolved_creator, is_group=is_group
        )
        if res.get("ok"):
            uploaded += 1
            aid = res["asset_id"]
            cache[sha] = {"file": str(rel), "asset_id": aid, "asset_type": asset_type}
            records.append({
                "file": str(rel),
                "group": group,
                "key": key,
                "asset_type": asset_type,
                "sha256": sha,
                "asset_id": aid,
                "status": "uploaded",
            })
        else:
            errors.append({"file": str(rel), "error": str(res.get("error", "upload failed"))})

    if not dry_run:
        cache_file.write_text(json.dumps(cache, indent=2) + "\n")

    reg_path = Path(registry_luau) if registry_luau else (root / "AssetRegistry.luau")
    generate_asset_registry_luau(records, reg_path)

    return {
        "ok": len(errors) == 0,
        "dry_run": dry_run,
        "assets_scanned": len(files),
        "uploaded": uploaded,
        "cached": cached_hits,
        "errors": errors,
        "cache_file": str(cache_file),
        "registry_luau": str(reg_path),
    }
