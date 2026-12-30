"""Tests for the local Roblox Studio EditableMesh GLB previewer and live Studio MCP verifier."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import sys
from pathlib import Path

import pytest
from PIL import Image

from mcp.roblox_forge_mcp import dispatch_tool, read_resource
from toolkit import cli, craft
from toolkit.mesh_generator import build_mesh, write_glb
from toolkit.roblox_auditor import run_roblox_audit
from toolkit.studio_mcp_client import verify_asset_in_studio
from toolkit.studio_preview import RUNTIME_LUAU_PATH, extract_glb_preview_data, generate_studio_preview_luau

BRIEF = Path(__file__).parents[1] / "docs/sentry-brief.json"
LIGHTING_KIT = Path(__file__).parents[1] / "kits/roblox/LightingRig.luau"


def test_runtime_studio_preview_luau_passes_strict_audit(tmp_path: Path):
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "LightingRig.luau").write_text(LIGHTING_KIT.read_text())
    (proj / "StudioPreview.luau").write_text(RUNTIME_LUAU_PATH.read_text())
    report = run_roblox_audit(project_dir=proj)
    assert not report.errors, report.to_dict()
    assert not report.warnings, report.to_dict()
    assert report.metrics["script_count"] == 2


def test_styled_sentry_glb_packs_baked_color0_pbr_animations_and_valid_luau(tmp_path: Path):
    glb = tmp_path / "sentry.glb"
    mesh = build_mesh("realistic_industrial_defense_turret")
    write_glb(mesh, glb)
    expected_sha = hashlib.sha256(glb.read_bytes()).hexdigest()

    data = extract_glb_preview_data(glb, texture_size=72, pose_time=1.2)
    assert data["asset_sha256"] == expected_sha
    assert data["pose_time"] == 1.2
    assert data["_stats"]["triangles"] == len(mesh.indices) // 3
    assert data["_stats"]["mesh_parts"] >= 3
    assert data["_stats"]["animated_channels"] >= 3
    assert "Socket_Ground" in data["_stats"]["sockets"]
    assert len(data["materials"]) == 1
    mat = data["materials"][0]
    assert mat["color_rgb_b64"] and mat["normal_rgb_b64"] and mat["rough_l_b64"] and mat["metal_l_b64"]

    # Confirm COLOR_0 palette colors were baked into ColorMap (not un-tinted grayscale white!)
    rgb_bytes = base64.b64decode(mat["color_rgb_b64"])
    pixels = [(rgb_bytes[i], rgb_bytes[i + 1], rgb_bytes[i + 2]) for i in range(0, len(rgb_bytes), 3)]
    # Must contain dark charcoal/rubber pixels and saturated orange/yellow accent pixels
    assert any(max(p) < 110 for p in pixels), "Expected dark charcoal/rubber baked into ColorMap"
    assert any((p[0] - p[2]) > 60 for p in pixels), "Expected warm orange/yellow industrial accents baked into ColorMap"

    out_luau = tmp_path / "preview.luau"
    res = generate_studio_preview_luau(glb, out_luau, texture_size=72, pose_time=1.2)
    assert res["ok"] is True
    assert res["asset_sha256"] == expected_sha
    assert out_luau.is_file()
    src = out_luau.read_text()
    assert src.startswith("--!strict")
    assert expected_sha in src
    assert "CreateEditableMesh" in src
    assert "CreateEditableImage" in src
    assert "CreateSurfaceAppearanceAsync" in src

    audit_dir = tmp_path / "audit_check"
    audit_dir.mkdir()
    (audit_dir / "LightingRig.luau").write_text(LIGHTING_KIT.read_text())
    (audit_dir / "GeneratedPreview.luau").write_text(src)
    report = run_roblox_audit(project_dir=audit_dir)
    assert not report.errors, report.to_dict()
    assert not report.warnings, report.to_dict()


def test_revision_folder_hash_binding_cli_and_mcp(tmp_path: Path, monkeypatch, capsys):
    def fake_views(glb, out, *, size):
        im = Image.new("RGBA", (size, size))
        for x in range(size // 4, 3 * size // 4):
            im.paste((x * 255 // size, 120, 190, 255), (x, size // 4, x + 1, 3 * size // 4))
        for name in craft.VIEWS:
            im.save(out / f"{name}.png")
        return {v: f"{v}.png" for v in craft.VIEWS}

    monkeypatch.setattr(craft, "render_views", fake_views)
    brief = json.loads(BRIEF.read_text())
    lib = tmp_path / "reviews"
    rev = craft.build(lib, brief, size=128)
    rev_dir = Path(rev["folder"])

    out_cli = tmp_path / "cli_preview.luau"
    rc = cli.main(["craft", "studio-preview", str(rev_dir), "-o", str(out_cli), "--texture-size", "32"])
    assert rc == 0
    cli_payload = json.loads(capsys.readouterr().out)
    assert cli_payload["asset_sha256"] == rev["hashes"]["asset.glb"]
    assert cli_payload["camera_m"] == brief["camera_m"]
    assert out_cli.is_file()

    mcp_res, img = dispatch_tool(
        "forge_audit",
        {"action": "craft_studio_preview", "revision": str(rev_dir), "out_path": str(tmp_path / "mcp_prev.luau")},
    )
    assert img is None
    assert mcp_res["ok"] is True
    assert mcp_res["asset_sha256"] == rev["hashes"]["asset.glb"]
    assert Path(mcp_res["luau_script"]).is_file()

    resource = read_resource("forge://kits/studio-preview")
    assert "StudioPreview.Spawn" in resource["text"]

    # Tampered revision must be rejected
    (rev_dir / "asset.glb").write_bytes(b"corrupted")
    with pytest.raises(ValueError, match="changed"):
        generate_studio_preview_luau(rev_dir, tmp_path / "should_fail.luau")


def _write_mock_studio_mcp(script_path: Path, expected_sha: str, jpeg_b64: str) -> None:
    code = f"""#!{sys.executable}
import json, sys

EXPECTED_SHA = {expected_sha!r}
JPEG_B64 = {jpeg_b64!r}

for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        continue
    req = json.loads(raw)
    mid = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized" or mid is None:
        continue
    if method == "initialize":
        resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"serverInfo": {{"name": "MockStudio", "version": "1.0"}}}}}}
    elif method == "tools/call":
        name = req["params"]["name"]
        args = req["params"].get("arguments", {{}})
        if name == "list_roblox_studios":
            payload = {{"studios": [{{"id": "mock-studio-1", "name": "MockPlace", "placeId": 123, "mode": "Edit"}}]}}
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": json.dumps(payload)}}], "isError": False}}}}
        elif name == "execute_luau":
            luau = args.get("code", "")
            if "StudioPreview.Spawn" in luau:
                summary = {{
                    "ok": True,
                    "model_name": "GameForgeStudioPreview",
                    "asset_name": "sentry",
                    "asset_sha256": EXPECTED_SHA,
                    "mesh_parts": 3,
                    "total_triangles": 2712,
                    "materials_bound": 1,
                    "sockets": ["Socket_Ground"],
                    "bounds_size_studs": [8.5, 6.8, 10.7],
                    "ground_clearance_studs": 0.0,
                    "warnings": [],
                    "camera_shots": [
                        {{"label": "three_quarter", "position": [10, 8, 10], "look_at": [0, 3, 0]}},
                        {{"label": "front", "position": [0, 5, 14], "look_at": [0, 3, 0]}},
                    ],
                }}
                txt = json.dumps(summary)
            elif "sample_raw_plastic_parts" in luau:
                txt = json.dumps({{
                    "lighting": {{"has_atmosphere": True, "global_shadows": True, "style": "Enum.LightingStyle.Realistic"}},
                    "stats": {{"total_parts": 5, "mesh_parts": 3, "surface_appearances": 3, "raw_plastic_parts": 1, "default_sparkle_emitters": 0}},
                    "camera_shots": [],
                }})
            else:
                txt = "true"
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": txt}}], "isError": False}}}}
        elif name == "screen_capture":
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "Captured"}}, {{"type": "image", "data": JPEG_B64, "mimeType": "image/jpeg"}}], "isError": False}}}}
        else:
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "unknown"}}], "isError": True}}}}
    else:
        resp = {{"jsonrpc": "2.0", "id": mid, "error": {{"code": -32601, "message": "not found"}}}}
    sys.stdout.write(json.dumps(resp) + "\\n")
    sys.stdout.flush()
"""
    script_path.write_text(code)
    script_path.chmod(0o755)


def test_studio_verify_end_to_end_with_mock_mcp_and_sha_check(tmp_path: Path, capsys):
    glb = tmp_path / "sentry.glb"
    write_glb(build_mesh("realistic_industrial_defense_turret"), glb)
    expected_sha = hashlib.sha256(glb.read_bytes()).hexdigest()

    im = Image.new("RGB", (160, 120), (35, 52, 74))
    for x in range(40, 120):
        im.paste((x * 2, 130, 170), (x, 30, x + 1, 90))
    buf = io.BytesIO()
    im.save(buf, format="JPEG")
    jpeg_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    mock_bin = tmp_path / "mock_studio_mcp.py"
    _write_mock_studio_mcp(mock_bin, expected_sha, jpeg_b64)

    out_dir = tmp_path / "verify_out"
    res = verify_asset_in_studio(
        glb,
        out_dir,
        studio_mcp=str(mock_bin),
        texture_size=32,
        shots=("three_quarter", "front"),
    )
    assert res["ok"] is True
    assert res["quality_level"] == "prototype"
    assert res["asset_sha256"] == expected_sha
    assert res["cleaned_up"] is True
    assert Path(res["studio_dump"]).is_file()
    assert res["studio_audit"]["passed"] is True
    assert {"three_quarter", "front", "animated_pose"} <= set(res["captures"])
    # JPEG response from Studio must be converted to real PNG for craft integrate compatibility
    with Image.open(res["captures"]["three_quarter"]["path"]) as saved:
        assert saved.format == "PNG"

    # CLI & MCP dispatch
    cli_out = tmp_path / "cli_verify"
    assert cli.main(["craft", "studio-verify", str(glb), "-o", str(cli_out), "--studio-mcp", str(mock_bin), "--texture-size", "32"]) == 0
    cli_json = json.loads(capsys.readouterr().out)
    assert cli_json["asset_sha256"] == expected_sha

    mcp_res, preview_png = dispatch_tool(
        "forge_audit",
        {
            "action": "craft_studio_verify",
            "glb_path": str(glb),
            "out_path": str(tmp_path / "mcp_verify"),
            "studio_mcp": str(mock_bin),
            "texture_size": 32,
        },
    )
    assert mcp_res["ok"] is True
    assert preview_png is not None and preview_png.is_file()

    # SHA-256 mismatch from Studio must fail loudly
    bad_bin = tmp_path / "bad_studio_mcp.py"
    _write_mock_studio_mcp(bad_bin, "0" * 64, jpeg_b64)
    with pytest.raises(RuntimeError, match="SHA-256 mismatch"):
        verify_asset_in_studio(glb, tmp_path / "bad_out", studio_mcp=str(bad_bin), texture_size=32)
