"""Check studio lighting choices without needing Blender in CI."""

from toolkit import blender_forge
from toolkit.style_profiles import STYLE_PROFILES


def test_all_styles_have_distinct_studio_lighting():
    rigs = blender_forge._STUDIO_RIGS
    assert rigs.keys() == STYLE_PROFILES.keys()
    assert len(set(rigs.values())) == len(rigs)
    for rig in rigs.values():
        assert all(0 <= channel <= 1 for color in rig for channel in color)


def test_preview_uses_profile_and_preserves_neutral_default(monkeypatch, tmp_path):
    scripts = []

    def capture(script, timeout_sec):
        compile(script, "<preview>", "exec")
        scripts.append(script)
        return False, "", "renderer unavailable"

    monkeypatch.setattr(blender_forge, "_run_blender_script", capture)
    for style in (None, "unknown", "cyberpunk_neon"):
        blender_forge.render_mesh_preview(tmp_path / "hero.glb", tmp_path / "hero.png", style=style)
    neutral, fallback, cyber = scripts
    for script in (neutral, fallback):
        assert "(0.055, 0.065, 0.095, 1.0)" in script
        assert "radius * radius * 56, (1.0, 0.86, 0.68)" in script
    assert "(0.018, 0.036, 0.085, 1.0)" in cyber
    assert "radius * radius * 105, (0.03, 0.82, 1)" in cyber


def test_custom_build_passes_style_to_preview(monkeypatch, tmp_path):
    def export(script, timeout_sec):
        (tmp_path / "hero.glb").touch()
        return True, 'FORGE_JSON:{"ok": true, "files": {}}', ""

    captured = {}

    def preview(mesh_path, output_png, **kwargs):
        captured.update(kwargs)
        return {"ok": True}

    monkeypatch.setattr(blender_forge, "_run_blender_script", export)
    monkeypatch.setattr(blender_forge, "render_mesh_preview", preview)
    result = blender_forge.run_custom_blender_script(
        "pass", tmp_path, asset_name="hero", style="dark_fantasy", role="monster",
    )
    assert result["ok"]
    assert captured["style"] == "dark_fantasy" and captured["closeup"]
