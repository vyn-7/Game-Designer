"""Motion and sampling checks for generated combat effects."""
from toolkit.vfx_generator import VFX_PACK_ITEMS, _render_flipbook_4x4


def test_small_flipbooks_respect_both_sides_of_every_gutter():
    for kind in VFX_PACK_ITEMS:
        if kind.endswith("_4x4"):
            alpha = _render_flipbook_4x4(kind, 64, 2).getchannel("A")
            assert alpha.getextrema()[1] > 140, kind
            assert not any(alpha.getpixel((x, y)) for x in range(64) for y in range(64)
                           if x % 16 not in range(2, 14) or y % 16 not in range(2, 14)), kind


def test_lightning_loop_keeps_a_visible_trunk_and_has_distinct_seeded_frames():
    bolt = _render_flipbook_4x4("lightning_arc_4x4", 128, 2)
    assert bolt.tobytes() == _render_flipbook_4x4("lightning_arc_4x4", 128, 2).tobytes()
    assert bolt.tobytes() != _render_flipbook_4x4("lightning_arc_4x4", 128, 2, seed=45).tobytes()
    frames = [bolt.getchannel("A").crop((x, y, x + 32, y + 32))
              for y in range(0, 128, 32) for x in range(0, 128, 32)]
    assert len({im.tobytes() for im in frames}) == 16
    for frame in frames:
        for y in range(5, 27):
            assert max(frame.getpixel((x, y)) for x in range(32)) > 100


def test_impact_clears_center_before_trailing_sparks_fade():
    alpha = _render_flipbook_4x4("impact_burst_4x4", 256, 2).getchannel("A")
    assert alpha.getpixel((32, 32)) == 255
    assert alpha.getpixel((32, 160)) == 0
    assert alpha.crop((0, 128, 64, 192)).getextrema()[1] > 200
    assert alpha.crop((192, 192, 256, 256)).getbbox() is None
