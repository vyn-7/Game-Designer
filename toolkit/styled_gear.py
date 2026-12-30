"""Handhelds, wearables and traversal gear, presented upright facing +Z."""

from math import cos, pi, sin, tau
from typing import NamedTuple

from . import gear_utilities, helmet_shells, weapon_surfaces

FAMILIES = {
    "longbow": "Braced recurve bow with split tips, nocking string and wrapped riser",
    "crossbow": "Vertical stock with laminated limbs, cocked string and seated bolt",
    "spear": "Socketed spear with reinforced blade, wing lugs and a counterweight",
    "scythe": "Crescent reaper with a swept cutting edge, heel and side handle",
    "trident": "Three-pronged polearm with diverging tines and fork guards",
    "war_helm": "Flared helmet with brow, slotted face guard and cheek plates",
    "gauntlet": "Articulated armored glove with knuckle studs and plated cuff",
    "expedition_pack": "Framed field pack with cinch straps, pouches and rolled bedding",
    "quiver": "Flared arrow case with harness, decorative mouth and fletched arrows",
    "glider": "Segmented personal glider with sail ribs, a keel and a hand bar",
    "battle_harp": "Portable lyre with a stepped soundbox and graduated strings",
    "spellbook": "Bound grimoire with ridged spine, clasp, metal corners and cover seal",
}


class _Cut(NamedTuple):
    span: float    # limb spread or armor width
    sweep: float   # offset of the tips from the center of the profile
    weight: float  # stock, stave and binding thickness
    ribs: int      # structural divisions
    crest: str


_CUTS = {
    "realistic_industrial": _Cut(.92, .10, 1.08, 4, "bracket"),
    "anime_action": _Cut(1.14, .48, .85, 3, "feathers"),
    "dark_fantasy": _Cut(1.08, .37, 1.04, 5, "horn"),
    "cyberpunk_neon": _Cut(.93, .32, .81, 3, "rails"),
    "stylized_adventure": _Cut(1.06, .30, 1.12, 4, "leaf"),
    "lowpoly_vibrant": _Cut(1.17, .18, 1.03, 3, "facet"),
    "retro_psx_horror": _Cut(.85, .21, .95, 3, "thorn"),
    "voxel_craft": _Cut(.98, .06, 1.24, 3, "steps"),
    "mecha_scifi": _Cut(1.12, .16, 1.20, 5, "vent"),
    "cel_cartoon": _Cut(1.20, .44, 1.29, 4, "star"),
    "pixel_3d_hd2d": _Cut(.89, .26, 1.16, 3, "prism"),
    "medieval_fantasy": _Cut(.96, .19, 1.02, 5, "crown"),
    "mythic_eastern": _Cut(1.10, .52, .82, 6, "cloud"),
    "desert_nomad": _Cut(1.02, .41, .91, 4, "crescent"),
}


def _crest(b, cut, anchor, side, size):
    """Build an outward-facing terminal, mirrored on left and right fittings."""
    x, y, z = anchor

    def p(u, v):
        return x + side * u * size, y + v * size, z

    def panel(points, color=2, thick=.23):
        b.fin([p(u, v)[:2] for u, v in points], z, thick * size, color)

    def bar(a, end, width, color):
        b.beam(p(*a), p(*end), width * size, .24 * size, color)

    kind = cut.crest
    if kind == "bracket":
        panel([(-.06, -.26), (.48, -.22), (.72, -.04), (.72, .22), (.42, .34), (-.06, .28)], 1, .28)
        panel([(.08, -.16), (.44, -.13), (.56, .02), (.56, .16), (.34, .23), (.08, .19)], 0, .34)
        bar((.04, .26), (.46, .31), .11, 3)
        bar((.04, -.24), (.48, -.20), .11, 3)
        b.box(p(.58, .08), (.16*size, .18*size, .38*size), 4)
    elif kind == "feathers":
        for i in range(3):
            h = .35 * i
            panel([(-.1, 0), (.46, -.17 + h*.55), (.85 + .24*i, .12 + h), (.08, .24 + h*.45)],
                  (3, 2, 5)[i], .18 + i*.055)
    elif kind == "horn":
        b.rod(p(-.12, 0), p(.50, .03), .31*size, 3, 8, .25*size)
        b.rod(p(.39, -.01), p(.83, .44), .25*size, 2, 8, .175*size)
        b.rod(p(.76, .34), p(.88, 1.22), .18*size, 5, 8, .012*size)
    elif kind == "rails":
        for i in range(2):
            v = i * .29
            bar((0, v), (1.12 - v, v + .36), .15, 4 if i else 0)
        bar((0, 0), (0, .38), .22, 3)
    elif kind == "leaf":
        panel([(-.1, 0), (.42, -.25), (1.06, .36), (.40, .46)])
        panel([(-.06, .03), (.3, .45), (.2, .96), (-.2, .49)], 3)
        bar((0, 0), (.81, .29), .065, 5)
    elif kind == "facet":
        panel([(-.16, 0), (.52, -.34), (1.03, .1), (.49, .55)], 4, .38)
        panel([(0, .035), (.78, .13), (.47, .4)], 5, .4)
    elif kind == "thorn":
        bar((0, 0), (.62, .34), .22, 0)
        for i in range(3):
            u = .2 + .19 * i
            panel([(u-.16, u*.54), (u+.07, u*.54), (u+.19, .6 + i*.25)], 3, .16)
    elif kind == "steps":
        for i in range(3):
            b.box(p(.14 + i*.27, i*.23), (.42*size, .44*size, .42*size), (0, 3, 4)[i])
    elif kind == "vent":
        panel([(-.12, -.2), (.7, -.24), (1, .44), (.1, .44)], 0)
        for i in range(3):
            u = i*.22 + .16
            bar((u, -.13), (u+.17, .31), .10, 4)
    elif kind == "star":
        for i in range(5):
            a = tau*i/5
            b.rod(p(.42, .03), p(.42 + .65*sin(a), .03 + .65*cos(a)), .24*size, 3, 5, .018*size)
        b.gem(p(.42, .03), (.65*size, .65*size, .68*size), 4)
    elif kind == "prism":
        for i in range(2):
            b.gem(p(.16 + i*.39, .09 + i*.20), (.53*size, (1.16-.42*i)*size, .42*size), 3+i, 4)
    elif kind == "crown":
        bar((0, 0), (.86, 0), .21, 3)
        for i in range(3):
            u = .15 + .3*i
            panel([(u-.18, 0), (u+.18, 0), (u, .85 if i == 1 else .5)], 3, .17)
    elif kind == "cloud":
        panel([(-.08, -.16), (.64, -.12), (.98, .26), (.62, .38), (-.04, .18)], 2, .14)
        panel([(.08, -.06), (.62, .00), (.92, .56), (.48, .58), (.06, .22)], 3, .10)
        b.ring(p(.42, .16), .24*size, .072*size, 3, "z", 12)
        b.gem(p(.42, .16), (.32*size, .36*size, .28*size), 4, 6)
        b.rod(p(.58, .36), p(1.02, .74), .095*size, 3, 6, .014*size)
    elif kind == "crescent":
        def arc(i):
            return .62 - .60*cos(i*pi/10), .12 + .56*sin(i*pi/10)
        for i in range(-5, 5):
            bar(arc(i), arc(i+1), .20 - abs(i+.5)*.032, 3)
        bar((-.04, .12), (.54, .12), .12, 3)
        b.gem(p(.48, .12), (.42*size, .64*size, .32*size), 4)


def _seal(b, cut, center, radius):
    """Recessed settings with a contrasting cabochon and perimeter inlay."""
    x, y, z = center
    b.rod((x, y, z-radius*.3), (x, y, z+radius*.14), radius, 0, b.sides, radius*.91)
    b.ring((x, y, z+radius*.13), .82*radius, .105*radius, 3, "z", b.sides*2)
    b.gem((x, y, z+radius*.18), (radius*1.04, radius*1.33, radius*.66), 4, b.sides)
    if b.retro:
        return
    for i in range(cut.ribs):
        a = tau*i/cut.ribs
        b.gem((x + .83*radius*sin(a), y + .83*radius*cos(a), z + .22*radius), (.16*radius,)*3, 5)


def _pole(b, c, family):
    h = 2.5 if family == "scythe" else 2.16
    if family == "scythe" and b.style == "dark_fantasy":
        weapon_surfaces.horned_haft(b, h)
        weapon_surfaces.reaper(b, c, h)
        _seal(b, c, (0, h-.10, .164), .13)
        return
    r = .067*c.weight
    b.lathe((0, 0, 0), [(1.35*r, 0), (1.8*r, .09), (r, .21), (.89*r, h-.27),
                        (1.54*r, h-.19), (1.54*r, h-.08), (1.16*r, h)], 1)
    for base in (.26, 1.22):
        b.rod((0, base, 0), (0, base+.48, 0), r*1.12, 0, b.sides)
        for i in range(c.ribs+1):
            y = base + .48*i/c.ribs
            b.rod((0, y-.012, 0), (0, y+.012, 0), r*1.23, 3 if i in (0, c.ribs) else 2, b.sides)
    if family == "scythe":
        weapon_surfaces.reaper(b, c, h)
        b.rod((0, 1.07, 0), (.42, 1.21, 0), .058*c.weight, 1, b.sides, .048*c.weight)
        b.rod((0, 1.05, 0), (0, 1.13, 0), r*1.32, 3, b.sides)
        b.gem((.43, 1.215, 0), (.14, .14, .14), 3, b.sides)
        _crest(b, c, (0, h-.12, 0), 1, .57)
    else:
        fork = family == "trident"
        weapon_surfaces.blade(b, 0, h-.11, .98 if fork else 1.23, (.14 if fork else .24)*c.weight, 0)
        for side in (-1, 1):
            x = side*c.span*(.46 if fork else .23)
            joint = (x, h+.10, 0)
            b.beam((0, h-.21, 0), joint, .12, .15, 3)
            if fork:
                weapon_surfaces.blade(b, x, h+.05, .66, .118*c.weight, side*(c.sweep-.2))
            _crest(b, c, joint, side, .27 if fork else .39)
    _seal(b, c, (0, h-.10, .09), .13)


def _archery(b, c, family):
    cross = family == "crossbow"
    if cross:
        b.lathe((0, 0, 0), [(.14, 0), (.17, .1), (.095, .51), (.11, .79), (.08, 1.9)], 1)
        b.box((0, 1.38, .11), (.23, 1.24, .11), 2)
        b.rod((0, .71, .20), (0, 2.05, .20), .026, 3)
        b.fin([(-.09, 1.91), (0, 2.19), (.09, 1.91)], .20, .046, 5)
        b.ring((.10, .55, 0), .12, .026, 3, "z", 12)
    else:
        b.lathe((0, .99, 0), [(.065, 0), (.08, .06), (.06, .31), (.08, .56), (.065, .62)], 0)
        for i in range(c.ribs + 1):
            y = 1.06 + .48*i/c.ribs
            if b.retro:
                b.rod((0,y-.018,0), (0,y+.018,0), .087, 3)
            else:
                b.ring((0,y,0), .07, .014, 3, segments=10)
    for side in (-1, 1):
        def point(u, v):
            return (side*u*c.span, 1.64-v, 0) if cross else (v, 1.325+side*u, 0)
        shoulder, tip = weapon_surfaces.limb(b, c, point, cross)
        _crest(b, c, shoulder, side if cross else -1, .26)
        b.rod(tip, (0, .79, .04) if cross else (.39+c.sweep, 1.325, 0), .009, 5, 5)
    _seal(b, c, (0, 1.61, .108) if cross else (0, 1.055, .074), .112)


def build(b, family):
    cut = _CUTS[b.style]
    if family in ("spear", "trident", "scythe"):
        _pole(b, cut, family)
    elif family in ("longbow", "crossbow"):
        _archery(b, cut, family)
    elif family == "war_helm":
        helmet_shells.build(b)
    else:
        gear_utilities.build(b, family, cut)
