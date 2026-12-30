"""Sculpted MMORPG, simulation, survival, horror and pixel world props."""
from __future__ import annotations

from math import cos, pi, sin, tau

from .creature_surfaces import curl, sections
from .furniture_surfaces import carved_panel
from .roof_surfaces import shell
from .styled_vehicles import _CAB, _FAIRING, _HULL, _body


def _steps(b, hi, lo=5):
    if b.retro:
        return lo
    if b.style == "lowpoly_vibrant":
        return max(lo + 2, hi // 2)
    return hi


def _supply_crate(b, s):
    """Ribbed Pelican tactical weapon case (tech/horror) or vaulted iron-strapped treasure chest."""
    sx = s.scale_x
    if s.archetype in ("tech", "horror"):
        # Molded Pelican-style heavy tactical supply container with recessed handles & ribbed lid.
        _body(b, [
            (-1.08*sx, .08, .76, .54), (-.94*sx, .04, .82, .62),
            (.94*sx, .04, .82, .62), (1.08*sx, .08, .76, .54),
        ], _CAB, (0, 1, 2, 1, 2))
        # Structural corner bumper boots resting solidly on Y=0.
        for x in (-.94*sx, .94*sx):
            for z in (-.54, .54):
                sections(b, [(0, x, z, .16, .16), (.14, x, z, .14, .14)], 0, _steps(b, 8, 4))
        # Molded stepped top lid with reinforcing ribs.
        _body(b, [
            (-1.04*sx, .78, .98, .52), (-.88*sx, .78, 1.06, .60),
            (.88*sx, .78, 1.06, .60), (1.04*sx, .78, .98, .52),
        ], _FAIRING, (0, 3, 2, 2, 1))
        ribs = 3 if b.retro else min(6, s.ribs)
        for k in range(ribs):
            t = (k / (ribs - 1) - .5) * 1.48 * sx if ribs > 1 else 0
            b.beam((t, 1.05, -.46), (t, 1.05, .46), .075, .048, 3)
        # Front heavy latches, status LED bar and side recessed carry handles.
        for x in (-.48*sx, .48*sx):
            b.box((x, .78, .62), (.18, .26, .09), 3)
            b.box((x, .78, .66), (.10, .14, .05), 0)
        b.box((0, .54, .63), (.44*sx, .16, .06), 0)
        b.box((0, .54, .665), (.34*sx, .07, .03), 4)
        for side in (-1, 1):
            b.rod((side * 1.04 * sx, .52, -.24), (side * 1.04 * sx, .52, .24), .042, 3, _steps(b, 8, 4))
            for z in (-.22, .22):
                b.beam((side * .96 * sx, .52, z), (side * 1.06 * sx, .52, z), .06, .06, 0)
        return

    # Fantasy / Eastern / Desert / Pixel: barrel-vaulted curved-lid treasure chest.
    stepped = s.archetype == "pixel"
    w, d, h = 1.06 * sx, .62, .72
    # Flared bracket feet + tapered chest tub.
    for x in (-.84*w, .84*w):
        for z in (-.68*d, .68*d):
            sections(b, [(0, x, z, .15, .15), (.14, x, z, .12, .12)], 3, 4 if stepped else _steps(b, 8, 4))
    _body(b, [
        (-w, .14, h, d * .88), (-.92*w, .12, h, d),
        (.92*w, .12, h, d), (w, .14, h, d * .88),
    ], _HULL, (0, 1, 2, 3, 1))
    # Continuous curved arched barrel lid built via lofted shell surface + solid end tympanums.
    arcs = 4 if b.retro or stepped else 10
    rows = []
    for i in range(arcs + 1):
        a = pi * i / arcs
        z = -d * cos(a)
        y = h + .46 * s.flare * sin(a)
        rows.append([(-w, y, z), (0, y, z), (w, y, z)])
    shell(b, rows, (0, -.075, 0), lambda i, j: 2 if i % 2 else 1, 3)
    for side in (-1, 1):
        x_end = side * (w - .01)
        hub = (x_end, h, 0)
        for i in range(arcs):
            a0, a1 = pi * i / arcs, pi * (i + 1) / arcs
            p0 = (x_end, h + .44 * s.flare * sin(a0), -d * .98 * cos(a0))
            p1 = (x_end, h + .44 * s.flare * sin(a1), -d * .98 * cos(a1))
            tri = (hub, p0, p1) if side > 0 else (hub, p1, p0)
            b._face(tri, 1, ((.5, 0), (.5 - .48 * cos(a0), sin(a0)), (.5 - .48 * cos(a1), sin(a1))))
    # Curved iron/brass straps following the arched lid contour.
    straps = 2 if b.retro else min(4, s.ribs)
    for k in range(straps):
        x = w * (1.76 * k / (straps - 1) - .88) if straps > 1 else 0
        for i in range(arcs):
            a0, a1 = pi * i / arcs, pi * (i + 1) / arcs
            p0 = (x, h + .475 * s.flare * sin(a0), -d * 1.02 * cos(a0))
            p1 = (x, h + .475 * s.flare * sin(a1), -d * 1.02 * cos(a1))
            b.beam(p0, p1, .095, .055, 3)
        b.beam((x, .24, d * .84), (x, h + .02, d * 1.01), .095, .055, 3)
    # Ornate front escutcheon lockplate with gem & side forged drop-rings.
    b.fin([(-.18, h - .28), (.18, h - .28), (.22, h + .06), (0, h + .18), (-.22, h + .06)],
          d * 1.03, .08, 3)
    b.gem((0, h - .05, d * 1.08), (.18, .24, .10), 4, _steps(b, 8, 4))
    for side in (-1, 1):
        b.ring((side * (w + .04), .48, 0), .13, .032, 3, "x", _steps(b, 12, 6))


def _vintage_terminal(b, s):
    """Curved-bezel CRT security/hack terminal or carved runic scrying console."""
    sx, sy = s.scale_x, s.scale_y
    stepped = s.archetype == "pixel"
    if s.archetype in ("tech", "horror", "pixel"):
        # Tapered pedestal console base + ventilated CRT monitor hood + recessed screen.
        _body(b, [
            (-.72*sx, 0, .92*sy, .46), (-.66*sx, 0, .98*sy, .54),
            (.66*sx, 0, .98*sy, .54), (.72*sx, 0, .92*sy, .46),
        ], _CAB, (0, 1, 2, 1, 0))
        # Angled keyboard deck extending forward cleanly.
        _body(b, [
            (-.70*sx, .86*sy, 1.04*sy, .56), (-.62*sx, .84*sy, 1.08*sy, .68),
            (.62*sx, .84*sy, 1.08*sy, .68), (.70*sx, .86*sy, 1.04*sy, .56),
        ], _CAB, (0, 2, 3, 2, 1))
        # Sculpted keyboard key rows on the sloped desk.
        rows = 2 if b.retro else 3
        for r in range(rows):
            z = .34 + r * .10
            y = (1.07 - r * .03) * sy
            b.beam((-.52*sx, y, z), (.28*sx, y, z), .068, .048, 0 if r % 2 else 3)
        b.box((.46*sx, 1.05*sy, .44), (.22*sx, .07, .24), 4)
        # Sloped upper CRT monitor hood with deeply recessed curved glass screen.
        cols = 4 if b.retro else 8
        mrows = 4 if b.retro else 6
        def monitor(i, j):
            u = 2 * i / cols - 1
            v = j / mrows
            x = .68 * sx * u * (1 - .08 * v * v)
            y = (1.06 + .96 * v) * sy
            recess = -.14 * (1 - u * u) * sin(pi * v) if 0 < i < cols and 0 < j < mrows else 0
            z_front = .32 - .14 * v + recess
            z_back = -.54 + .18 * v * v
            return (x, y, z_front), (x, y, z_back)
        def screen(i, j):
            if 0 < i < cols - 1 and 0 < j < mrows - 1:
                return 4
            return 3 if j == mrows - 1 else 1
        carved_panel(b, cols, mrows, monitor, screen, 2)
        # Recessed drive bay slots on lower cabinet + coiled side data conduit.
        for dy in (.44, .64):
            b.box((-.22*sx, dy*sy, .52), (.56*sx, .11, .06), 0)
            b.box((.34*sx, dy*sy, .53), (.16*sx, .08, .05), 4 if dy > .5 else 3)
        curl(b, [(.68*sx, .74*sy, -.12), (.88*sx, .58*sy, -.12), (.92*sx, .28*sy, -.12), (.68*sx, .12*sy, -.12)],
             [.042, .042, .042, .042], 3, _steps(b, 6, 4))
        return

    # Fantasy / Eastern / Desert: carved runic scrying desk with recessed mirror basin & dials.
    sections(b, [
        (0, 0, 0, .74*sx, .56), (.14, 0, 0, .68*sx, .50), (.30, 0, 0, .42*sx, .34),
        (.96*sy, 0, 0, .38*sx, .32), (1.10*sy, 0, 0, .66*sx, .52),
    ], lambda k, a: (0, 3, 1, 2)[k], _steps(b, 12, 6))
    # Angled scrying cradle & glowing mirror orb basin.
    _body(b, [
        (-.82*sx, 1.06*sy, 1.24*sy, .52), (-.68*sx, 1.04*sy, 1.32*sy, .62),
        (.68*sx, 1.04*sy, 1.32*sy, .62), (.82*sx, 1.06*sy, 1.24*sy, .52),
    ], _HULL, (1, 2, 3, 2, 1))
    sections(b, [
        (1.24*sy, 0, -.02, .42, .34), (1.36*sy, 0, -.02, .48, .38),
        (1.42*sy, 0, -.02, .38, .30),
    ], lambda k, a: (3, 4)[k], _steps(b, 14, 6))
    # Back arched astrolabe hood rising over the scrying mirror.
    for side in (-1, 1):
        curl(b, [(side*.62*sx, 1.24*sy, -.28), (side*.70*sx, 1.68*sy, -.34), (side*.24*sx, 2.02*sy, -.32), (0, 2.08*sy, -.30)],
             [.065, .058, .052, .048], 3, _steps(b, 8, 4))
    b.ring((0, 1.72*sy, -.28), .34, .038, 3, "z", _steps(b, 16, 6))
    b.gem((0, 1.72*sy, -.26), (.24, .34, .18), 4, _steps(b, 8, 4))


def _forge_anvil(b, s):
    """Sculpted continuous-profile blacksmith anvil on a hooped oak stump with hammer."""
    sx = s.scale_x
    stepped = s.archetype == "pixel"
    n = 4 if stepped else _steps(b, 14, 6)
    # Multi-faceted iron-banded timber stump (or bolted steel press pedestal for tech).
    if s.archetype == "tech":
        sections(b, [
            (0, 0, 0, .92*sx, .62), (.16, 0, 0, .86*sx, .58), (.26, 0, 0, .68*sx, .46),
            (.74, 0, 0, .66*sx, .44), (.86, 0, 0, .78*sx, .52),
        ], lambda k, a: (0, 3, 1, 2)[k], _steps(b, 12, 6), smooth=False)
    else:
        sections(b, [
            (0, 0, 0, .82*sx, .66), (.14, 0, 0, .72*sx, .58), (.46, 0, 0, .67*sx, .54),
            (.76, 0, 0, .71*sx, .57), (.86, 0, 0, .69*sx, .55),
        ], lambda k, a: (1, 2, 1, 2)[k], n, stepped=stepped, smooth=not stepped)
        for y in (.22, .68):
            if stepped:
                sections(b, [(y - .04, 0, 0, .74*sx, .60), (y + .04, 0, 0, .74*sx, .60)], 3, 4, smooth=False)
            else:
                b.ring((0, y, 0), .70 * sx, .042, 3, "y", _steps(b, 16, 6))

    # Continuous sculpted anvil body along X: heel -> hardy face -> table -> tapered conical bick horn!
    # Anvil footed base + concave waist.
    _body(b, [
        (-.74*sx, .84, 1.00, .38), (-.62*sx, .84, 1.08, .44),
        (-.36*sx, .86, 1.24, .26), (.28*sx, .86, 1.24, .26),
        (.56*sx, .84, 1.08, .42), (.68*sx, .84, 1.00, .36),
    ], _CAB, (0, 1, 1, 2, 1))
    # Broad flat work face, stepped cutting table and tapering conical horn extending to +X.
    _body(b, [
        (-.92*sx, 1.38, 1.56, .26), (-.82*sx, 1.24, 1.58, .32),
        (-.44*sx, 1.20, 1.58, .33), (.34*sx, 1.20, 1.58, .33),
        (.48*sx, 1.22, 1.52, .27), (.68*sx, 1.28, 1.50, .23),
        (1.06*sx, 1.36, 1.49, .14), (1.36*sx, 1.42, 1.48, .045),
    ], _FAIRING, (0, 2, 3, 5, 5))
    # Recessed hardy hole & pritchel hole accents on the heel face.
    b.box((-.64*sx, 1.585, 0), (.11, .025, .11), 0)
    b.rod((-.44*sx, 1.57, 0), (-.44*sx, 1.60, 0), .035, 0, 6)
    # Cross-peen blacksmith hammer resting cleanly on the anvil face!
    b.rod((-.22*sx, 1.64, -.32), (.16*sx, 1.64, .34), .036, 2, _steps(b, 8, 4))
    _body(b, [
        (-.24*sx, 1.57, 1.72, .085), (-.08*sx, 1.56, 1.74, .105),
        (.10*sx, 1.56, 1.74, .105), (.22*sx, 1.59, 1.71, .055),
    ], _CAB, (0, 3, 0, 3, 0))
    # Resting forged iron tongs hooked flush onto the stump band.
    if not b.retro:
        tx = -.38 * sx if stepped else -.54 * sx
        tz = .55 if stepped else .52
        b.rod((tx - .06, .34, tz), (tx, .78, tz - .02), .024, 0, 5)
        b.rod((tx + .06, .34, tz), (tx, .78, tz - .02), .024, 0, 5)


def _alchemy_cauldron(b, s):
    """Hollow spherical-bellied lathed cauldron on curved legs over an ember hearth."""
    sy = s.scale_y
    stepped = s.archetype == "pixel"
    n = 4 if stepped else _steps(b, 18, 6)
    # Glowing ember hearth / induction burner bed on Y=0.
    sections(b, [
        (0, 0, 0, .86, .86), (.11, 0, 0, .82, .82), (.17, 0, 0, .66, .66), (.22, 0, 0, .58, .58),
    ], lambda k, a: (0, 3, 4)[k], n, stepped=stepped, smooth=not stepped)
    # Three curved forged tripod legs rising cleanly into the cauldron belly.
    for i in range(3):
        a = tau * i / 3 + pi / 6
        c, sn = cos(a), sin(a)
        path = [(.74 * c, .04, .74 * sn), (.80 * c, .28, .80 * sn), (.62 * c, .56, .62 * sn)]
        for p, q in zip(path, path[1:]):
            b.beam(p, q, .12, .12, 0)
    # Hollow spherical cauldron shell returning down inside the mouth.
    outer_inner = [
        (.32, 0, 0, .38, .38), (.46, 0, 0, .74, .74), (.74*sy, 0, 0, .94, .94),
        (1.06*sy, 0, 0, .90, .90), (1.30*sy, 0, 0, .70, .70),
        (1.42*sy, 0, 0, .82 * s.flare, .82 * s.flare),
        (1.48*sy, 0, 0, .78 * s.flare, .78 * s.flare),
        (1.42*sy, 0, 0, .64, .64), (1.20*sy, 0, 0, .62, .62),
    ]
    sections(b, outer_inner, lambda k, a: (0, 1, 1, 2, 3, 3, 0, 0)[k], n, stepped=stepped, smooth=not stepped)
    # Glowing potion liquid meniscus + floating surface bubbles.
    sections(b, [(1.22*sy, 0, 0, .63, .63), (1.28*sy, 0, 0, .61, .61)], 4, n)
    for dx, dz, r in ((-.20, .14, .11), (.18, -.16, .09), (.04, .22, .08)):
        b.gem((dx, 1.31*sy, dz), (r * 1.6, r * 1.4, r * 1.6), 5, _steps(b, 8, 4))
    # Forged side drop-ring handles + angled wooden/brass ladle resting in the brew.
    for side in (-1, 1):
        b.rod((side * .88, 1.02*sy, 0), (side * .96, 1.02*sy, 0), .095, 3, _steps(b, 8, 4))
        b.ring((side * .98, .92*sy, 0), .15, .036, 3, "x", _steps(b, 12, 6))
    with b.part("ladle", pivot=(0.0, 1.26*sy, 0.0)):
        b.rod((-.12, 1.24*sy, .04), (.54, 1.98*sy, -.12), .038, 3, _steps(b, 8, 4))
        b.gem((.56, 2.00*sy, -.13), (.11, .13, .11), 2, 6)


def _guild_banner(b, s):
    """Ceremonial war standard / MOBA lane flag with billowing S-curved fabric pennant."""
    sy = s.scale_y
    stepped = s.archetype == "pixel"
    n = 4 if stepped else _steps(b, 12, 6)
    # Weighted carved stone/metal pedestal base + fluted standard pole.
    sections(b, [
        (0, 0, 0, .74, .74), (.16, 0, 0, .68, .68), (.34, 0, 0, .44, .44),
        (.52, 0, 0, .24, .24), (2.78*sy, 0, 0, .095, .095),
        (2.94*sy, 0, 0, .14, .14), (3.32*sy, 0, 0, .016, .016),
    ], lambda k, a: (0, 3, 1, 2, 3, 4)[k], n, stepped=stepped, smooth=not stepped)
    # Ornate horizontal crossbar with turned finial caps.
    bar_y = 2.66 * sy
    half_w = .84 * s.scale_x
    b.rod((-half_w, bar_y, .11), (half_w, bar_y, .11), .055, 3, _steps(b, 10, 4))
    for side in (-1, 1):
        b.gem((side * (half_w + .10), bar_y, .11), (.22, .22, .22), 4, _steps(b, 8, 4))
    # Continuous S-curved billowing cloth pennant hanging from the crossbar (`shell`).
    cols = 4 if b.retro else 8
    rows_n = 5 if b.retro else 10
    swallowtail = s.archetype in ("fantasy", "eastern", "desert")
    grid = []
    for j in range(rows_n + 1):
        v = j / rows_n  # 0 at top crossbar -> 1 at bottom hem
        row = []
        for i in range(cols + 1):
            u = 2 * i / cols - 1  # -1..1 across width
            taper = 1 - .14 * v * v
            x = half_w * .84 * u * taper
            notch = .36 * (1 - abs(u)) if swallowtail else -.24 * (1 - abs(u))
            y = bar_y - .04 - v * (1.88 * sy - notch * v)
            wave = .15 + .16 * sin(v * pi * 1.65) + .045 * cos(u * pi) * v
            row.append((x, y, wave))
        grid.append(row)
    def cloth_color(j, i):
        if i in (0, cols - 1) or j == rows_n - 1:
            return 3
        if abs(i - cols / 2 + .5) < 1.2 and 2 <= j <= rows_n - 3:
            return 4
        return 2 if (j + i) % 2 or s.archetype != "pixel" else 1
    with b.part("cloth", pivot=(0.0, bar_y, .11)):
        shell(b, grid, (0, 0, -.038), cloth_color, 3)


def _vending_kiosk(b, s):
    """Chamfered vending/medkit kiosk or stocked apothecary vendor cabinet."""
    sx, sy = s.scale_x, s.scale_y
    w = .84 * sx
    # Sculpted chamfered cabinet hull with recessed lower compressor & upper display bay.
    _body(b, [
        (-w, .06, 2.28*sy, .46), (-.88*w, 0, 2.34*sy, .54),
        (.88*w, 0, 2.34*sy, .54), (w, .06, 2.28*sy, .46),
    ], _CAB, (0, 1, 2, 1, 2))
    # Curved top header marquee / shop awning canopy (ordered +Z -> -Z so outer face points +Y).
    arcs = 4 if b.retro else 8
    rows = []
    for i in range(arcs + 1):
        t = i / arcs
        x = w * (2 * t - 1) * 1.06
        lift = .16 * sin(pi * t)
        rows.append([(x, 2.24*sy + lift * .6, .74), (x, 2.34*sy + lift, .56), (x, 2.34*sy + lift, -.48)])
    shell(b, rows, (0, -.07, 0), lambda i, j: 4 if j == 0 and 1 <= i < arcs - 1 else (3 if j == 0 else 2), 1)
    # Recessed display frame housing 3 tiers of stocked 3D items (bottles/medpacks/cans).
    b.box((-.16*w, 1.44*sy, .46), (1.16*w, 1.24*sy, .16), 0)
    shelf_count = 2 if b.retro else 3
    item_count = 3 if b.retro else 4
    for sh in range(shelf_count):
        y = (.98 + sh * .36) * sy
        b.beam((-.72*w, y, .50), (.40*w, y, .50), .045, .14, 3)
        for it in range(item_count):
            x = (-.58 + it * (0.86 / max(1, item_count - 1))) * w
            sections(b, [
                (y + .02, x, .50, .065, .065), (y + .18, x, .50, .068, .068),
                (y + .24, x, .50, .038, .038),
            ], 4 if (sh + it) % 2 else 5, _steps(b, 8, 4))
    # Side selection keypad panel & recessed lower pickup chute.
    b.box((.62*w, 1.44*sy, .54), (.36*w, .82*sy, .08), 0)
    for k in range(3):
        b.box((.62*w, (1.22 + k * .18)*sy, .585), (.24*w, .09, .04), 4 if k == 2 else 3)
    b.box((-.06*w, .48*sy, .50), (1.22*w, .38*sy, .12), 0)
    b.beam((-.64*w, .64*sy, .56), (.52*w, .64*sy, .56), .06, .06, 3)


def _cargo_barrel(b, s):
    """55-gallon ribbed steel oil/hazmat drum OR bilge-curved hooped oak tavern keg."""
    sy = s.scale_y
    stepped = s.archetype == "pixel"
    n = 4 if stepped else _steps(b, 20, 6)
    if s.archetype in ("tech", "horror"):
        # Authentic ribbed steel industrial drum with raised rolling hoops & recessed chime lid.
        profile = [
            (0, 0, 0, .58, .58), (.07, 0, 0, .61, .61), (.12, 0, 0, .58, .58),
            (.52*sy, 0, 0, .58, .58), (.57*sy, 0, 0, .64, .64), (.62*sy, 0, 0, .58, .58),
            (1.02*sy, 0, 0, .58, .58), (1.07*sy, 0, 0, .64, .64), (1.12*sy, 0, 0, .58, .58),
            (1.52*sy, 0, 0, .58, .58), (1.60*sy, 0, 0, .61, .61), (1.62*sy, 0, 0, .56, .56),
            (1.54*sy, 0, 0, .54, .54),
        ]
        colors = (3, 1, 1, 3, 3, 2, 3, 3, 1, 3, 0, 0)
        sections(b, profile, lambda k, a: colors[k], n, smooth=not b.retro)
        # Dual threaded bung plugs on the recessed drum lid + center hazard emblem.
        b.rod((.24, 1.54*sy, .16), (.24, 1.63*sy, .16), .085, 3, _steps(b, 10, 4))
        b.rod((-.26, 1.54*sy, -.12), (-.26, 1.61*sy, -.12), .055, 4, _steps(b, 8, 4))
        b.gem((0, .82*sy, .60), (.30, .30, .06), 4, 4)
        return

    # Fantasy / Eastern / Desert / Pixel: bilge-curved oak barrel with 4 iron hoops & brass tap.
    profile = [
        (0, 0, 0, .52, .52), (.08, 0, 0, .56, .56), (.22*sy, 0, 0, .62, .62),
        (.48*sy, 0, 0, .70, .70), (.82*sy, 0, 0, .74, .74), (1.16*sy, 0, 0, .70, .70),
        (1.42*sy, 0, 0, .62, .62), (1.56*sy, 0, 0, .56, .56), (1.62*sy, 0, 0, .54, .54),
        (1.53*sy, 0, 0, .49, .49),
    ]
    sections(b, profile, lambda k, a: 0 if k == 8 else (2 if int(a * 4) % 2 else 1),
             n, stepped=stepped, smooth=not stepped)
    for y, r in ((.18*sy, .61), (.52*sy, .71), (1.12*sy, .71), (1.46*sy, .61)):
        if stepped:
            sections(b, [(y - .035, 0, 0, r + .03, r + .03), (y + .035, 0, 0, r + .03, r + .03)],
                     0 if y < .8*sy else 3, 4, smooth=False)
        else:
            b.ring((0, y, 0), r, .032, 0 if y < .8*sy else 3, "y", _steps(b, 18, 6))
    # Carved brass dispensing tap spigot & top wooden bung stopper.
    b.rod((0, .46*sy, .66), (0, .46*sy, .92), .055, 3, _steps(b, 10, 4), .045)
    b.rod((0, .46*sy, .89), (0, .34*sy, .91), .036, 3, _steps(b, 8, 4))
    b.beam((-.09, .54*sy, .82), (.09, .54*sy, .82), .045, .045, 4)
    b.rod((.14, 1.52*sy, .08), (.14, 1.62*sy, .08), .07, 2, _steps(b, 8, 4))


def _workbench(b, s):
    """Heavy crafting/weapon-modding bench with front vise, pegboard tools and work lamp."""
    w = 1.38 * s.scale_x
    h = 1.02 * s.scale_y
    # Flared A-frame trestle legs with mortised cross-stretchers & lower slatted shelf.
    for side in (-1, 1):
        x = side * .86 * w
        for z in (-.46, .46):
            sections(b, [(0, x * 1.06, z * 1.12, .09, .09), (.07, x * 1.06, z * 1.12, .08, .08)], 0, 4)
            b.beam((x * 1.06, .04, z * 1.12), (x, h - .05, z), .12, .12, 1)
        b.beam((x, .32, -.52), (x, .32, .52), .10, .10, 0)
    for z in (-.32, 0, .32):
        b.beam((-.86*w, .34, z), (.86*w, .34, z), .06, .22, 2)
    # Thick chamfered scarred worktop (`_body` for crisp beveled overhang).
    _body(b, [
        (-w, h - .06, h + .08, .54), (-.94*w, h - .08, h + .10, .58),
        (.94*w, h - .08, h + .10, .58), (w, h - .06, h + .08, .54),
    ], _CAB, (0, 2, 2, 3, 2))
    # Front machinist/woodworking vise with twin guide rods & T-bar screw handle.
    vx = -.62 * w
    b.box((vx, h - .02, .62), (.42, .20, .14), 0)
    for dx in (-.13, .13):
        b.rod((vx + dx, h - .02, .48), (vx + dx, h - .02, .72), .024, 3, 6)
    b.rod((vx, h - .02, .58), (vx, h - .02, .80), .036, 3, _steps(b, 8, 4))
    b.rod((vx - .16, h - .02, .79), (vx + .16, h - .02, .79), .022, 4, 6)
    # Slotted pegboard backsplash with hanging sculpted saw, hammer & wrench.
    for side in (-1, 1):
        b.beam((side * .88 * w, h, -.48), (side * .88 * w, h + 1.06, -.48), .10, .10, 1)
    b.box((0, h + .62, -.48), (1.76 * w, .78, .08), 1)
    b.beam((-.92*w, h + 1.04, -.44), (.92*w, h + 1.04, -.44), .10, .24, 3)
    # Hanging saw blade & handle on left of pegboard.
    b.fin([(-.62*w, h + .86), (-.44*w, h + .86), (-.50*w, h + .34), (-.60*w, h + .34)], -.41, .03, 5)
    b.box((-.53*w, h + .90, -.40), (.20, .10, .06), 3)
    # Hanging mallet/hammer in center + open wrench on right.
    b.rod((-.08*w, h + .42, -.41), (-.08*w, h + .88, -.41), .026, 2, 6)
    b.box((-.08*w, h + .88, -.40), (.22, .09, .08), 0)
    b.beam((.38*w, h + .42, -.41), (.38*w, h + .86, -.41), .055, .035, 3)
    b.ring((.38*w, h + .86, -.41), .075, .022, 3, "z", _steps(b, 10, 6))
    # Unrolled crafting blueprint / scroll on the benchtop + curved overhead work lamp.
    b.box((.22*w, h + .11, .06), (.68*w, .025, .48), 5)
    b.rod((-.12*w, h + .13, -.18), (-.12*w, h + .13, .30), .04, 3, 6)
    curl(b, [(.78*w, h + .08, -.32), (.88*w, h + .62, -.32), (.74*w, h + 1.06, -.10), (.48*w, h + 1.08, .08)],
         [.036, .032, .028, .024], 0, _steps(b, 6, 4))
    sections(b, [
        (h + 1.06, .48*w, .08, .05, .05), (h + .96, .48*w, .08, .17, .17),
        (h + .92, .48*w, .08, .19, .19),
    ], lambda k, a: (3, 4)[k], _steps(b, 10, 6))


BUILDERS = {
    "supply_crate": _supply_crate,
    "vintage_terminal": _vintage_terminal,
    "forge_anvil": _forge_anvil,
    "alchemy_cauldron": _alchemy_cauldron,
    "guild_banner": _guild_banner,
    "vending_kiosk": _vending_kiosk,
    "cargo_barrel": _cargo_barrel,
    "workbench": _workbench,
}
