from PIL import Image

from toolkit import sprite_forge as sprites


def test_pixel_tiles_share_palette_and_keep_crisp_edges():
    frames = []
    for offset in (0, 72):
        frame = Image.new("RGBA", (16, 16))
        for y in range(3, 13):
            for x in range(3, 13):
                frame.putpixel((x, y), (offset + 7 * x, 6 * y, 25, 255))
        frames.append(frame)
    tiles = sprites._pixel_tiles(frames, 16, 8)
    colors = {color for tile in tiles for _, color in tile.getcolors()}
    assert {c[3] for c in colors} == {0, 255}
    assert len(colors) <= 10  # Eight material colors, ink and empty space.
    for tile in tiles:
        assert tile.getpixel((2, 6)) == (20, 16, 28, 255)
        assert tile.getpixel((1, 6))[3] == 0


def test_cel_shading_separates_rim_and_flattens_midtones():
    frame = Image.new("RGBA", (10, 10))
    frame.paste((65, 65, 65, 255), (1, 1, 9, 9))
    frame.putpixel((4, 4), (70, 70, 70, 255))
    tile = sprites._shade_sprite(frame, pixel=False)
    mid = tile.getpixel((3, 3))[0]
    assert 65 < mid < tile.getpixel((1, 1))[0]
    assert 0 <= tile.getpixel((4, 4))[0] - mid < 5
    assert tile.getpixel((0, 0)) == (0, 0, 0, 0)
