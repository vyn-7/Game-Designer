import json

from PIL import Image

from toolkit import cli, vfx_generator as vfx
from toolkit.style_profiles import STYLE_PROFILES


def test_style_seals_have_distinct_silhouettes_even_in_one_palette():
    assert vfx._EFFECT_FORMS.keys() == STYLE_PROFILES.keys()
    masks = set()
    for form in vfx._EFFECT_FORMS.values():
        seal = vfx._render_magic_rune_circle(96, "gold", form)
        alpha = seal.getchannel("A")
        assert alpha.getextrema() == (0, 255)
        masks.add(alpha.tobytes())
    assert len(masks) == len(STYLE_PROFILES)


def test_style_cli_palette_override_keeps_shape(tmp_path, capsys):
    def pack(folder, *options):
        out = tmp_path / folder
        assert cli.main(["gen-vfx", "--size", "64", "-o", str(out), *options]) == 0
        manifest = json.loads(capsys.readouterr().out)
        assert manifest == json.loads((out / "vfx_manifest.json").read_text())
        return manifest, [Image.open(out / f"{name}.png").getchannel("A").tobytes()
                          for name in ("magic_rune_circle", "shockwave_ring", "slash_crescent")]

    anime, masks = pack("anime", "--style", "anime_action")
    override, recolored = pack("gold", "--style", "anime_action", "--palette", "gold")
    cyber, tech = pack("tech", "--style", "cyberpunk_neon")
    assert anime["style"] == "anime_action" and anime["palette"] == "sakura"
    assert override["palette"] == "gold" and recolored == masks
    assert cyber["palette"] == "cyber"
    assert all(a != b for a, b in zip(masks, tech))


def test_mcp_and_roblox_export_matching_effects(tmp_path):
    from mcp.roblox_forge_mcp import dispatch_tool
    from toolkit.roblox_scaffold import init_roblox_project

    style = "mythic_eastern"
    init_roblox_project(tmp_path / "project", style=style, texture_size=64,
                        pbr_presets=(), mesh_presets=())
    manifest, preview = dispatch_tool("forge_vfx", {
        "action": "gen_flipbook_pack", "style": style, "out_dir": str(tmp_path / "mcp"), "size": 64,
    })
    assert manifest["palette"] == "jade"
    assert preview.name == "magic_rune_circle.png"
    assert preview.read_bytes() == (tmp_path / "project/assets/vfx/magic_rune_circle.png").read_bytes()
