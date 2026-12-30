"""Tests for the local Roblox Studio Play-client EditableMesh GLB previewer."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from PIL import Image

from mcp.roblox_forge_mcp import dispatch_tool, read_resource
from toolkit import cli, craft
from toolkit.mesh_generator import build_mesh, write_glb
from toolkit.roblox_auditor import run_roblox_audit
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


def test_styled_sentry_glb_packs_pbr_animations_sockets_and_valid_luau(tmp_path: Path):
    glb = tmp_path / "sentry.glb"
    mesh = build_mesh("realistic_industrial_defense_turret")
    write_glb(mesh, glb)
    expected_sha = hashlib.sha256(glb.read_bytes()).hexdigest()

    data = extract_glb_preview_data(glb, texture_size=48)
    assert data["asset_sha256"] == expected_sha
    assert data["_stats"]["triangles"] == len(mesh.indices) // 3
    assert data["_stats"]["mesh_parts"] >= 3
    assert data["_stats"]["animated_channels"] >= 3
    assert "Socket_Ground" in data["_stats"]["sockets"]
    assert len(data["materials"]) == 1
    mat = data["materials"][0]
    assert mat["color_rgb_b64"] and mat["normal_rgb_b64"] and mat["rough_l_b64"] and mat["metal_l_b64"]

    out_luau = tmp_path / "preview.luau"
    res = generate_studio_preview_luau(glb, out_luau, texture_size=48)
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

    # CLI stage
    out_cli = tmp_path / "cli_preview.luau"
    rc = cli.main(["craft", "studio-preview", str(rev_dir), "-o", str(out_cli), "--texture-size", "32"])
    assert rc == 0
    cli_payload = json.loads(capsys.readouterr().out)
    assert cli_payload["asset_sha256"] == rev["hashes"]["asset.glb"]
    assert cli_payload["camera_m"] == brief["camera_m"]
    assert out_cli.is_file()

    # MCP action & resource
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
