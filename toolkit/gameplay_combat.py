"""Sculpted combat, MOBA, shooter and horror meshes with continuous surfaces."""
from __future__ import annotations

from math import cos, pi, sin, tau

from .creature_surfaces import curl, sections
from .furniture_surfaces import carved_panel
from .roof_surfaces import arch, shell
from .styled_vehicles import _CAB, _FAIRING, _HULL, _body


def _steps(b, hi, lo=5):
    if b.retro:
        return lo
    if b.style == "lowpoly_vibrant":
        return max(lo + 2, hi // 2)
    return hi


def _tactical_rifle(b, s):
    """Rifle resting upright on a contoured display stand, long axis along X."""
    n = _steps(b, 12, 4)
    sx = s.scale_x
    # Sculpted display cradle keeping the firearm cleanly grounded at Y=0.
    sections(b, [(0, 0, 0, .58*sx, .24), (.08, 0, 0, .54*sx, .22), (.13, 0, 0, .42*sx, .16)], 0, _steps(b, 12, 6))
    for px, top in ((-.32*sx, .48), (.34*sx, .52)):
        sections(b, [(.10, px, 0, .065, .085), (.28, px, 0, .052, .072), (top, px, 0, .072, .092)], 3, _steps(b, 8, 4))

    if s.archetype in ("tech", "horror"):
        # Contoured milled receiver, ventilated handguard, buttstock, curved mag and optic.
        railgun = b.style in ("cyberpunk_neon", "mecha_scifi")
        _body(b, [
            (-1.24*sx, .44, .82, .078), (-1.08*sx, .46, .84, .092),
            (-.74*sx, .62, .83, .086), (-.46*sx, .58, .88, .112),
            (.18*sx, .56, .91, .118), (.44*sx, .60, .89, .105),
            (1.06*sx, .64, .87, .088), (1.18*sx, .68, .84, .072),
        ], _CAB, (0, 1, 2, 3, 1))
        # Upper Picatinny rail + holographic / thermal optic housing.
        if not b.retro:
            for k in range(s.ribs + 2):
                x = (-.28 + k * .18) * sx
                b.beam((x, .91, -.045), (x, .91, .045), .075, .038, 3)
        _body(b, [
            (-.28*sx, .92, 1.07, .068), (-.14*sx, .92, 1.13, .086),
            (.16*sx, .92, 1.13, .086), (.30*sx, .92, 1.06, .066),
        ], _FAIRING, (0, 3, 1, 2, 0))
        b.rod((-.26*sx, 1.02, 0), (.28*sx, 1.02, 0), .055, 4, _steps(b, 10, 4))
        # Pistol grip and curved 30-round magazine via smooth swept curves.
        curl(b, [(-.36*sx, .62, 0), (-.44*sx, .43, 0), (-.52*sx, .27, 0)],
             [.068, .062, .054], 0, _steps(b, 8, 4))
        curl(b, [(.10*sx, .58, 0), (.13*sx, .39, 0), (.20*sx, .22, 0), (.29*sx, .12, 0)],
             [.078, .076, .072, .066], 2, _steps(b, 8, 4))
        # Barrel assembly (twin electromagnetic rails or fluted ported barrel).
        if railgun:
            for dy in (-.048, .048):
                b.beam((1.04*sx, .76 + dy, 0), (1.76*sx, .76 + dy, 0), .054, .092, 2)
            b.rod((1.08*sx, .76, 0), (1.68*sx, .76, 0), .028, 4, _steps(b, 8, 4))
            for k in range(3):
                x = (1.18 + k * .18) * sx
                b.box((x, .76, 0), (.05, .145, .125), 3)
        else:
            b.rod((1.04*sx, .77, 0), (1.66*sx, .77, 0), .046, 0, n, .038)
            b.rod((1.56*sx, .77, 0), (1.76*sx, .77, 0), .058, 3, n, .052)
            b.rod((1.02*sx, .69, 0), (1.44*sx, .69, 0), .026, 3, _steps(b, 8, 4))
            b.beam((1.42*sx, .70, 0), (1.42*sx, .94, 0), .048, .052, 3)
        # Trigger guard loop.
        curl(b, [(-.32*sx, .56, 0), (-.20*sx, .48, 0), (-.04*sx, .56, 0)],
             [.018, .016, .018], 3, 4)
        return

    if s.archetype == "pixel":
        # Stepped pixel-3D blaster carbine with terraced stock, body and muzzle.
        _body(b, [
            (-1.14*sx, .42, .80, .09), (-.78*sx, .48, .80, .09),
            (-.74*sx, .62, .84, .11), (.42*sx, .62, .90, .12),
            (.46*sx, .66, .86, .10), (1.36*sx, .66, .86, .10),
        ], _CAB, (1, 2, 1, 3, 2))
        for k in range(3):
            b.box(((.62 + k * .24)*sx, .76, 0), (.11, .24, .22), 3 if k % 2 else 0)
        b.box((-.10*sx, .98, 0), (.42*sx, .14, .14), 0)
        b.box((-.10*sx, 1.00, 0), (.28*sx, .08, .17), 4)
        b.box((-.38*sx, .44, 0), (.16, .34, .14), 0)
        b.box((.14*sx, .40, 0), (.18, .38, .14), 3)
        b.rod((1.34*sx, .76, 0), (1.58*sx, .76, 0), .09, 4, 4, .12)
        return

    # Fantasy / Eastern / Desert: carved arcane carbine / dragon-bell blunderbuss.
    _body(b, [
        (-1.26*sx, .38, .76, .085), (-.98*sx, .46, .79, .098),
        (-.64*sx, .60, .81, .082), (-.34*sx, .55, .86, .115),
        (.22*sx, .54, .89, .122), (.68*sx, .61, .86, .102),
        (1.06*sx, .66, .83, .086),
    ], _HULL, (1, 2, 1, 3, 2))
    # Fluted flared brass blunderbuss barrel with arcane focus crystal chamber.
    b.rod((.24*sx, .80, 0), (1.36*sx, .80, 0), .078, 3, n, .064)
    b.rod((1.32*sx, .80, 0), (1.62*sx, .80, 0), .068, 3, n, .135 * s.flare)
    b.ring((1.60*sx, .80, 0), .132 * s.flare, .026, 2, "x", _steps(b, 14, 6))
    for x in (.52, .94):
        b.ring((x*sx, .79, 0), .095, .024, 3, "x", _steps(b, 12, 6))
    # Curved flint hammer / arcane conduit arc & glowing focus gem.
    curl(b, [(-.24*sx, .82, 0), (-.16*sx, 1.02, 0), (.02*sx, 1.05, 0), (.12*sx, .94, 0)],
         [.036, .032, .028, .020], 3, _steps(b, 6, 4))
    b.gem((.08*sx, .86, 0), (.24*sx, .18, .19), 4, _steps(b, 8, 4))
    curl(b, [(-.34*sx, .58, 0), (-.16*sx, .44, 0), (.08*sx, .54, 0)],
         [.022, .020, .022], 3, 4)


def _defense_turret(b, s):
    """Armored automated sentry gun (tech/horror) or MOBA crystal defense tower (fantasy)."""
    n = _steps(b, 16, 6)
    sy = s.scale_y
    if s.archetype == "tech":
        from .sentry import build
        return build(b)
    if s.archetype == "horror":
        # Tripod hydraulic chassis, ribbed slewing ring (static base grounded at Y=0).
        sections(b, [(0, 0, 0, .62, .62), (.18, 0, 0, .58, .58), (.42, 0, 0, .44, .44),
                     (.68, 0, 0, .38, .38), (.86, 0, 0, .46, .46), (.98, 0, 0, .42, .42)],
                 lambda k, a: (0, 1, 2, 3, 0)[k], n, smooth=not b.retro)
        for i in range(3):
            a = tau * i / 3 + pi / 6
            c, sn = cos(a), sin(a)
            foot = (1.16 * c, .10, 1.16 * sn)
            knee = (.72 * c, .48, .72 * sn)
            hip = (.34 * c, .56, .34 * sn)
            b.beam(hip, knee, .16, .18, 1)
            b.beam(knee, foot, .15, .16, 2)
            b.rod((.38 * c, .24, .38 * sn), (.86 * c, .24, .86 * sn), .055, 3, _steps(b, 8, 4))
            sections(b, [(0, 1.18 * c, 1.18 * sn, .22, .22), (.11, 1.18 * c, 1.18 * sn, .17, .17)], 0, _steps(b, 10, 6))
        # Articulated rotating gun-pod head pivoted on the slewing ring (base stays planted!).
        with b.part("turret_head", pivot=(0.0, 0.98, 0.0)):
            sections(b, [
                (-.72, 0, 1.38*sy, .34, .26), (-.46, 0, 1.40*sy, .54, .36),
                (.12, 0, 1.42*sy, .58, .38), (.52, 0, 1.38*sy, .46, .30),
                (.74, 0, 1.35*sy, .26, .18),
            ], lambda k, a: (0, 2, 1, 3)[k], _steps(b, 16, 6), front=True, smooth=not b.retro)
            # Hooded optical targeting sensor dome on top.
            sections(b, [
                (.08, 0, 1.82*sy, .19, .14), (.26, 0, 1.82*sy, .22, .16),
                (.38, 0, 1.82*sy, .15, .12),
            ], lambda k, a: (0, 4)[k], _steps(b, 14, 4), front=True, smooth=not b.retro)
            b.beam((0, 1.68*sy, -.04), (0, 1.84*sy, .10), .18, .22, 1)
            if not b.retro:
                b.rod((-.66, 1.28*sy, -.12), (-.42, 1.28*sy, -.12), .22, 2, 12)
                b.rod((.42, 1.28*sy, -.12), (.66, 1.28*sy, -.12), .22, 2, 12)
            # Twin shrouded autocannon barrels (child of turret_head: pitches & recoils independently!).
            with b.part("turret_barrels", pivot=(0.0, 1.36*sy, 0.42)):
                for side in (-1, 1):
                    x = side * .26
                    b.rod((x, 1.36*sy, .42), (x, 1.36*sy, 1.54), .068, 0, _steps(b, 12, 4), .058)
                    b.rod((x, 1.36*sy, .52), (x, 1.36*sy, 1.16), .092, 3, _steps(b, 10, 4))
                    b.rod((x, 1.36*sy, 1.46), (x, 1.36*sy, 1.64), .082, 3, _steps(b, 10, 4), .074)
        return

    # MOBA / Fantasy / Eastern / Desert / Pixel: sculpted lane defense tower with crystal gimbal.
    stepped = s.archetype == "pixel"
    sides = 4 if stepped else _steps(b, 14, 6)
    sections(b, [
        (0, 0, 0, 1.05, 1.05), (.22, 0, 0, .98, .98), (.42, 0, 0, .78, .78),
        (1.10*sy, 0, 0, .58, .58), (1.72*sy, 0, 0, .48, .48),
        (1.94*sy, 0, 0, .68, .68), (2.12*sy, 0, 0, .74*s.flare, .74*s.flare),
        (2.26*sy, 0, 0, .56, .56),
    ], lambda k, a: (0, 1, 2, 1, 3, 2, 3)[k], sides, stepped=stepped, smooth=not stepped)
    buttresses = 4 if stepped or b.retro else min(6, s.ribs)
    for i in range(buttresses):
        a = tau * i / buttresses + (pi / 4 if stepped else 0)
        c, sn = cos(a), sin(a)
        b.beam((.92 * c, .16, .92 * sn), (.48 * c, 1.45*sy, .48 * sn), .16, .20, 2)
        # Crown arms cradling the arcane crystal lens.
        b.beam((.56 * c, 2.18*sy, .56 * sn), (.64 * c, 2.84*sy, .64 * sn), .11, .14, 3)
        b.beam((.64 * c, 2.84*sy, .64 * sn), (.14 * c, 3.06*sy, .14 * sn), .09, .10, 3)
        b.beam((.52 * c, 2.52*sy, .52 * sn), (.16 * c, 2.58*sy, .16 * sn), .06, .06, 2)
    # Articulated arcane core crystal & orbiting gimbal ring inside the stationary tower crown.
    b.rod((0, 2.16*sy, 0), (0, 2.40*sy, 0), .12, 3, _steps(b, 8, 4))
    with b.part("crystal_core", pivot=(0.0, 2.66*sy, 0.0)):
        b.gem((0, 2.66*sy, 0), (.56, .84, .56), 4, _steps(b, 8, 4))
    if not b.retro:
        with b.part("gimbal_ring", pivot=(0.0, 2.66*sy, 0.0)):
            b.ring((0, 2.66*sy, 0), .52, .048, 3, "y", _steps(b, 20, 6))


def _nexus_obelisk(b, s):
    """MOBA nexus / inhibitor / MMORPG fast-travel waypoint shrine with braced core crystal."""
    sy = s.scale_y
    stepped = s.archetype == "pixel"
    sides = 4 if stepped else _steps(b, 12, 6)
    # Multi-tiered carved dais and tapered obelisk shaft.
    sections(b, [
        (0, 0, 0, 1.38, 1.38), (.16, 0, 0, 1.34, 1.34), (.22, 0, 0, 1.12, 1.12),
        (.38, 0, 0, 1.06, 1.06), (.46, 0, 0, .74, .74), (.92*sy, 0, 0, .54, .54),
        (1.12*sy, 0, 0, .62, .62), (1.20*sy, 0, 0, .42, .42),
    ], lambda k, a: (0, 3, 1, 2, 1, 3, 2)[k], sides, stepped=stepped, smooth=False)
    arms = 4 if b.retro or stepped else min(4, s.ribs)
    for i in range(arms):
        a = tau * i / arms + pi / 4
        c, sn = cos(a), sin(a)
        # Swept flying buttresses curving up around the crystal chamber.
        path = [
            (1.04 * c, .34, 1.04 * sn),
            (.82 * c, 1.24*sy, .82 * sn),
            (.96 * c, 2.10*sy, .96 * sn),
            (.52 * c, 2.94*sy, .52 * sn),
            (.14 * c, 3.24*sy, .14 * sn),
        ]
        if b.retro:
            for p, q in zip(path, path[1:]):
                b.beam(p, q, .15, .15, 2)
        else:
            for p, q in zip(path, path[1:]):
                b.beam(p, q, .16, .18, 2)
            b.beam((.82 * c, 1.24*sy, .82 * sn), (.38 * c, 1.10*sy, .38 * sn), .10, .10, 3)
            b.beam((.84 * c, 2.10*sy, .84 * sn), (.22 * c, 2.02*sy, .22 * sn), .07, .07, 3)
    # Articulated central nexus crystal + equatorial energy ring (buttresses stay planted!).
    b.rod((0, 1.14*sy, 0), (0, 1.54*sy, 0), .13, 3, _steps(b, 8, 4))
    with b.part("core", pivot=(0.0, 2.06*sy, 0.0)):
        b.gem((0, 2.06*sy, 0), (.78, 1.38*sy, .78), 4, _steps(b, 8, 4))
    b.gem((0, 3.34*sy, 0), (.34, .62, .34), 4, _steps(b, 6, 4))
    if not b.retro:
        with b.part("halo", pivot=(0.0, 2.06*sy, 0.0)):
            b.ring((0, 2.06*sy, 0), .76, .055, 3, "y", _steps(b, 20, 6))
        arch(b, 0, 1.44*sy, .14, .88, 1.35*sy, .28, .12, 3)


def _ward_totem(b, s):
    """MOBA vision ward / dungeon lantern / beacon totem with open carved cage."""
    sy = s.scale_y
    stepped = s.archetype == "pixel"
    sides = 4 if stepped else _steps(b, 12, 5)
    sections(b, [
        (0, 0, 0, .58, .58), (.12, 0, 0, .54, .54), (.24, 0, 0, .34, .34),
        (.96*sy, 0, 0, .20, .20), (1.36*sy, 0, 0, .18, .18),
        (1.52*sy, 0, 0, .38, .38), (1.62*sy, 0, 0, .44, .44),
    ], lambda k, a: (0, 3, 1, 2, 3, 1)[k], sides, stepped=stepped, smooth=not stepped)
    # Open curved cage ribs enclosing the glowing ward eye / lantern flame.
    ribs = 4 if b.retro or stepped else min(6, s.ribs)
    for i in range(ribs):
        a = tau * i / ribs
        c, sn = cos(a), sin(a)
        p0 = (.36 * c, 1.58*sy, .36 * sn)
        p1 = (.48 * c * s.flare, 1.98*sy, .48 * sn * s.flare)
        p2 = (.30 * c, 2.38*sy, .30 * sn)
        b.beam(p0, p1, .068, .068, 3)
        b.beam(p1, p2, .062, .062, 3)
    # Suspended ward crystal / eye orb rotating inside the open cage.
    b.rod((0, 1.58*sy, 0), (0, 1.82*sy, 0), .075, 3, _steps(b, 8, 4))
    with b.part("core", pivot=(0.0, 2.02*sy, 0.0)):
        b.gem((0, 2.02*sy, 0), (.42, .52, .42), 4, _steps(b, 8, 4))
    # Canopy hood shaped by style archetype.
    if s.archetype in ("eastern", "desert"):
        sections(b, [
            (2.34*sy, 0, 0, .64*s.flare, .64*s.flare),
            (2.44*sy, 0, 0, .54, .54), (2.68*sy, 0, 0, .24, .24), (2.88*sy, 0, 0, .05, .05),
        ], lambda k, a: (3, 2, 3)[k], sides, smooth=not stepped)
    elif s.archetype == "tech":
        sections(b, [
            (2.32*sy, 0, 0, .48, .48), (2.48*sy, 0, 0, .44, .44), (2.56*sy, 0, 0, .26, .26),
        ], lambda k, a: (1, 0)[k], sides, smooth=False)
        for side in (-1, 1):
            b.rod((side * .28, 2.46*sy, 0), (side * .38, 2.94*sy, 0), .024, 3, 4)
            b.gem((side * .38, 2.96*sy, 0), (.09, .12, .09), 4, 4)
    else:
        sections(b, [
            (2.34*sy, 0, 0, .52, .52), (2.56*sy, 0, 0, .34, .34), (2.86*sy, 0, 0, .06, .06),
        ], lambda k, a: (2, 3)[k], sides, stepped=stepped, smooth=not stepped)
    # Winged side fins for MOBA / anime readability.
    if not b.retro and s.archetype != "horror":
        for side in (-1, 1):
            b.fin([
                (side * .34, 1.84*sy), (side * .84 * s.flare, 2.18*sy),
                (side * .74 * s.flare, 2.38*sy), (side * .32, 2.14*sy),
            ], 0, .068, 2 if s.archetype == "tech" else 3)


def _field_generator(b, s):
    """Portable survival/horror/shooter generator or brass steam-arcane dynamo."""
    sx = s.scale_x
    n = _steps(b, 12, 4)
    # Anti-vibration rubber feet + base skid tray.
    for x in (-.78*sx, .78*sx):
        for z in (-.48, .48):
            sections(b, [(0, x, z, .11, .11), (.09, x, z, .095, .095)], 0, _steps(b, 8, 4))
    _body(b, [
        (-.92*sx, .08, .20, .52), (-.80*sx, .07, .22, .56),
        (.80*sx, .07, .22, .56), (.92*sx, .08, .20, .52),
    ], _CAB, (0, 1, 1, 3, 0))

    if s.archetype in ("tech", "horror", "pixel"):
        # Tubular steel roll-cage with continuous corners.
        for z in (-.52, .52):
            frame = [(-.86*sx, .16, z), (-.86*sx, 1.16, z), (.86*sx, 1.16, z), (.86*sx, .16, z)]
            for p, q in zip(frame, frame[1:]):
                b.rod(p, q, .048, 3, _steps(b, 8, 4))
        for x in (-.86*sx, .86*sx):
            b.rod((x, 1.16, -.52), (x, 1.16, .52), .048, 3, _steps(b, 8, 4))
            b.rod((x, .16, -.52), (x, .16, .52), .048, 3, _steps(b, 8, 4))
        # Contoured top fuel tank with filler cap.
        _body(b, [
            (-.74*sx, .84, 1.09, .36), (-.56*sx, .80, 1.14, .44),
            (.56*sx, .80, 1.14, .44), (.74*sx, .84, 1.09, .36),
        ], _CAB, (1, 2, 2, 3, 2))
        b.rod((-.38*sx, 1.12, .16), (-.38*sx, 1.22, .16), .085, 0, _steps(b, 10, 4))
        # Finned horizontal engine cylinder + cylindrical exhaust muffler.
        b.rod((-.66*sx, .48, -.06), (.16*sx, .48, -.06), .24, 1, n)
        for k in range(3 if b.retro else 5):
            x = (-.56 + k * .15) * sx
            b.rod((x, .48, -.06), (x + .04, .48, -.06), .29, 0, n)
        b.rod((-.58*sx, .64, -.34), (.18*sx, .64, -.34), .11, 0, _steps(b, 8, 4))
        b.rod((-.58*sx, .64, -.34), (-.72*sx, .74, -.42), .045, 3, 4)
        # Spinning alternator rotor drum + stationary front control gauge panel.
        with b.part("rotor", pivot=(.44*sx, .48, 0.0)):
            b.rod((.14*sx, .48, 0), (.74*sx, .48, 0), .26, 2, n, .22)
        b.box((.46*sx, .56, .42), (.56*sx, .48, .12), 0)
        for dx in (-.13, .13):
            b.rod(((.46 + dx)*sx, .64, .45), ((.46 + dx)*sx, .64, .51), .088, 3, _steps(b, 10, 4))
            b.rod(((.46 + dx)*sx, .64, .50), ((.46 + dx)*sx, .64, .52), .062, 4, _steps(b, 8, 4))
        b.box((.46*sx, .42, .49), (.38*sx, .10, .06), 3)
        return

    # Fantasy / Eastern / Desert: horizontal copper steam-arcane boiler dynamo with pressure dome.
    b.rod((-.76*sx, .58, 0), (.74*sx, .58, 0), .38, 1, n)
    for x in (-.72, -.24, .24, .70):
        b.rod((x*sx, .58, 0), ((x + .06)*sx, .58, 0), .41, 3, n)
    # Domed steam turret + glowing arcane furnace sight glass + curved exhaust stack.
    sections(b, [
        (.88, -.16*sx, 0, .24, .24), (1.16, -.16*sx, 0, .23, .23),
        (1.30, -.16*sx, 0, .14, .14), (1.36, -.16*sx, 0, .04, .04),
    ], lambda k, a: (3, 2, 3)[k], n)
    sections(b, [
        (.86, .42*sx, 0, .12, .12), (1.42, .42*sx, 0, .10, .10),
        (1.52, .42*sx, 0, .16, .16), (1.60, .42*sx, 0, .14, .14),
    ], lambda k, a: (0, 3, 0)[k], _steps(b, 10, 6))
    for sgn in (-1, 1):
        b.beam((-.52*sx, .18, sgn*.36), (-.52*sx, .44, sgn*.24), .14, .14, 0)
        b.beam((.52*sx, .18, sgn*.36), (.52*sx, .44, sgn*.24), .14, .14, 0)
    with b.part("rotor", pivot=(-.80*sx, .58, 0.0)):
        b.rod((-.74*sx, .58, 0), (-.86*sx, .58, 0), .24, 4, _steps(b, 10, 6))
        b.ring((-.82*sx, .58, 0), .25, .042, 3, "x", _steps(b, 14, 6))
    curl(b, [(-.16*sx, 1.08, .22), (.14*sx, 1.08, .34), (.42*sx, .86, .34), (.42*sx, .58, .36)],
         [.042, .042, .042, .042], 3, _steps(b, 6, 4))


def _iron_cage(b, s):
    """Forged ribbed dungeon gibbet cage or pressurized sci-fi containment pod."""
    sy = s.scale_y
    n = _steps(b, 14, 6)
    stepped = s.archetype == "pixel"
    if s.archetype == "tech":
        # Cylindrical pressurized cryo/specimen containment pod with external tanks.
        sections(b, [
            (0, 0, 0, .92, .92), (.18, 0, 0, .88, .88), (.34, 0, 0, .78, .78),
            (.46, 0, 0, .72, .72),
        ], lambda k, a: (0, 3, 1)[k], n, smooth=False)
        # Inner core glow pillar + reinforced curved rib mullions.
        sections(b, [
            (.42, 0, 0, .54, .54), (1.30*sy, 0, 0, .56, .56), (2.18*sy, 0, 0, .54, .54),
        ], 4, _steps(b, 14, 6))
        sections(b, [
            (2.14*sy, 0, 0, .76, .76), (2.32*sy, 0, 0, .88, .88),
            (2.50*sy, 0, 0, .76, .76), (2.62*sy, 0, 0, .48, .48),
        ], lambda k, a: (3, 1, 0)[k], n, smooth=False)
        for i in range(4):
            a = tau * i / 4 + pi / 4
            c, sn = cos(a), sin(a)
            b.beam((.72 * c, .34, .72 * sn), (.74 * c, 2.24*sy, .74 * sn), .13, .13, 1)
            b.beam((.78 * c, .94*sy, .78 * sn), (.78 * c, 1.64*sy, .78 * sn), .07, .07, 3)
        for side in (-1, 1):
            b.rod((side * .88, .44, 0), (side * .88, 1.72*sy, 0), .15, 2, _steps(b, 10, 6))
            b.rod((side * .88, 1.72*sy, 0), (side * .74, 2.18*sy, 0), .055, 3, 6)
            b.beam((side * .70, .96*sy, 0), (side * .88, .96*sy, 0), .12, .12, 0)
        return

    # Dungeon / Horror / Fantasy / Pixel: stepped plinth + forged curved iron gibbet cage.
    sides = 4 if stepped else _steps(b, 12, 6)
    sections(b, [(0, 0, 0, .94, .94), (.16, 0, 0, .86, .86), (.26, 0, 0, .74, .74)],
             lambda k, a: (0, 1)[k], sides, stepped=stepped, smooth=False)
    for y in (.30, 1.18*sy, 1.98*sy):
        b.ring((0, y, 0), .68 if y < 1.5*sy else .64, .052, 3 if y > 1.5*sy else 1, "y", _steps(b, 16, 6))
    bars = 6 if b.retro else min(10, s.ribs * 2)
    for i in range(bars):
        a = tau * i / bars
        c, sn = cos(a), sin(a)
        # Skip one front opening gap for the hinged latched cage gate.
        if abs(sin(a)) < .32 and cos(a) > 0:
            continue
        b.rod((.68 * c, .24, .68 * sn), (.65 * c, 2.02*sy, .65 * sn), .038, 0, _steps(b, 6, 4))
        # Curved arched dome ribs meeting at the suspension ring.
        b.beam((.64 * c, 2.00*sy, .64 * sn), (.36 * c, 2.38*sy, .36 * sn), .055, .055, 1)
        b.beam((.36 * c, 2.38*sy, .36 * sn), (0, 2.58*sy, 0), .055, .055, 1)
    # Hinged front barred door + heavy padlock clasp + top suspension shackle.
    for dx in (-.16, .16):
        b.rod((dx, .32, .68), (dx, 1.94*sy, .68), .034, 2, 4)
    b.beam((-.22, 1.14*sy, .72), (.22, 1.14*sy, .72), .08, .06, 3)
    b.box((.16, 1.04*sy, .76), (.16, .20, .09), 4)
    b.rod((0, 2.52*sy, 0), (0, 2.74*sy, 0), .085, 3, _steps(b, 8, 4))
    b.ring((0, 2.86*sy, 0), .16, .042, 3, "z", _steps(b, 12, 6))


BUILDERS = {
    "tactical_rifle": _tactical_rifle,
    "defense_turret": _defense_turret,
    "nexus_obelisk": _nexus_obelisk,
    "ward_totem": _ward_totem,
    "field_generator": _field_generator,
    "iron_cage": _iron_cage,
}
