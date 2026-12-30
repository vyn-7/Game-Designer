"""Interactive set dressing. The front is +Z, with each base on Y=0."""

from __future__ import annotations

from math import cos, sin, pi, tau, hypot
from typing import NamedTuple

from .furniture_surfaces import carved_panel, seating


FAMILIES = {
    "armillary": "Meridian cradle and planetary orbits around a faceted sun",
    "candelabrum": "Standing candelabrum with a radial crown of flame cups",
    "garden_fountain": "Open stepped basin with elevated spill bowls and arcing jets",
    "hanging_bell": "Flared bell and clapper hanging from a braced two-post frame",
    "pendulum_clock": "Freestanding clock with raised hour markers and exposed pendulum",
    "concert_harp": "Standing harp with a sloping resonator and graduated strings",
    "book_lectern": "Open bound volume on a reading stand with a raised page stop",
    "park_bench": "Contoured garden seat with pierced back and wraparound elbow rails",
    "throne": "Carved ceremonial seat with a sculpted crown and inset back panel",
    "apothecary_table": "Mixing counter with a raised shelf of stoppered sample bottles",
    "flower_planter": "Fluted planter filled with individually branching flowers",
    "training_dummy": "Practice dummy with a tapered torso, padded arms and target boss",
}


class _Design(NamedTuple):
    frame: str
    spread: float
    thickness: float
    rays: int


# The same construction system carries through furniture legs, stands and crowns.
_DESIGNS = {
    "realistic_industrial": _Design("truss", 1.06, .90, 6),
    "anime_action": _Design("wing", 1.15, .75, 5),
    "dark_fantasy": _Design("spire", .86, .93, 7),
    "cyberpunk_neon": _Design("split", 1.08, .82, 4),
    "stylized_adventure": _Design("vine", .93, 1.23, 5),
    "lowpoly_vibrant": _Design("facet", 1.05, 1.14, 3),
    "retro_psx_horror": _Design("wreck", .82, .78, 3),
    "voxel_craft": _Design("block", 1.0, 1.28, 4),
    "mecha_scifi": _Design("piston", 1.18, 1.05, 6),
    "cel_cartoon": _Design("bulb", 1.11, 1.34, 3),
    "pixel_3d_hd2d": _Design("step", .90, 1.06, 4),
    "medieval_fantasy": _Design("keep", 1.02, 1.13, 8),
    "mythic_eastern": _Design("eave", 1.21, .81, 6),
    "desert_nomad": _Design("sun", .94, 1.02, 5),
}


def _post(b, d, base, h, r):
    """Load-bearing supports. Use local dimensions so even short legs keep their feet."""
    x, y, z = base
    w = r * d.thickness
    f = d.frame

    def point(t, dx=0):
        return x + dx*w, y + t*h, z

    if f in ("truss", "split"):
        for side in (-1, 1):
            b.beam(point(0, side*.74), point(1, side*.74), .58*w, 1.4*w, 1)
        if f == "truss":
            for i in range(4):
                s = (-1)**i
                b.beam(point(.05+i*.225, .7*s), point(.05+(i+1)*.225, -.7*s), .32*w, .61*w, 3)
        else:
            b.beam(point(.07), point(.93), .36*w, 1.27*w, 4)
        for t in (.05, .95):
            b.box(point(t), (2.55*w, .10*h, 2*w), 0)
    elif f in ("block", "step", "keep"):
        b.beam(point(0), point(1), 1.6*w, 1.6*w, 1)
        for i in range(2 if f == "step" else 1):
            size = (2.65 - .54*i)*w
            for t in (.07+.11*i, .93-.11*i):
                b.box(point(t), (size, .14*h, size), 3 if i else 2)
        if f == "keep":
            for s in (-1, 1):
                b.beam(point(.70, .68*s), point(.96, 1.9*s), .47*w, .7*w, 3)
    elif f == "wreck":
        b.beam(point(0), point(.18), w*1.55, w*1.6, 1)
        b.beam(point(.16), point(.57, -.62), w*1.55, w*1.6, 1)
        b.beam(point(.57, -.62), point(1), w*1.55, w*1.6, 1)
        b.beam(point(.44, .1), point(.72, .2), w*.64, w*1.72, 3)
    else:
        profiles = {
            "piston": [(1.35, 0), (1.35, .39), (.64, .42), (.64, .74), (1.2, .78), (1.2, 1)],
            "wing": [(1.42, 0), (.63, .28), (.69, .88), (1.56, 1)],
            "spire": [(1.5, 0), (.76, .18), (.56, .67), (1.08, .88), (1.08, 1)],
            "vine": [(1.2, 0), (1.34, .12), (.79, .49), (1.02, .8), (1.22, 1)],
            "facet": [(1.22, 0), (.78, .62), (1.16, 1)],
            "bulb": [(.92, 0), (1.48, .17), (1.28, .36), (.69, .66), (1.15, 1)],
            "eave": [(1.49, 0), (1.49, .08), (.93, .13), (.93, .84), (1.64, 1)],
            "sun": [(1.53, 0), (1.47, .1), (.96, .16), (.71, .75), (1.53, 1)],
        }
        b.lathe(base, [(radius*w, t*h) for radius, t in profiles[f]], 1)
        if f != "facet":
            b.rod(point(.80), point(.88), 1.23*w, 4 if f == "piston" else 3, b.sides)
        if f == "spire":
            for s in (-1, 1):
                b.rod(point(.05, s), point(.49, 1.24*s), .53*w, 0, 5, .045*w)
        elif f == "vine":
            def knot(n):
                return x + .94*w*cos(n*.67), y + (.17+.079*n)*h, z + .94*w*sin(n*.67)
            for i in range(8):
                b.rod(knot(i), knot(i+1), .17*w, 3, 5)


def _crown(b, d, pos, r):
    """Style-specific finial anchored at its centerline foot."""
    x, y, z = pos
    f = d.frame
    if f in ("wing", "eave", "spire"):
        rise = {"wing": 1.15, "eave": .62, "spire": 1.94}[f]
        for s in (-1, 1):
            tip = (x + s*r*(1.8 if f == "eave" else 1.12), y + rise*r, z)
            b.rod(pos, tip, .3*r, 3, 5, .07*r)
            if f == "eave":
                b.rod(tip, (tip[0], tip[1]-.76*r, z), .088*r, 3, 5)
                b.gem((tip[0], tip[1]-.92*r, z), (.46*r, .69*r, .46*r), 4)
        b.gem((x, y+.42*r, z), (r, rise*1.48*r, r), 4)
    elif f in ("block", "step", "keep"):
        b.box((x, y+.26*r, z), (1.82*r, .6*r, 1.44*r), 3)
        if f == "keep":
            for s in (-1, 1):
                b.box((x+s*.62*r, y+.82*r, z), (.55*r, .69*r, 1.4*r), 2)
        else:
            b.box((x, y+.98*r, z), (r, r, r), 4)
    elif f in ("sun", "vine"):
        b.ring((x, y+.82*r, z), .83*r, .14*r, 3, "z", 12)
        b.gem((x, y+.81*r, z), (1.06*r, 1.64*r, .86*r), 4)
    elif f in ("truss", "piston", "split"):
        b.box((x, y+.43*r, z), (1.8*r, .94*r, 1.24*r), 0)
        for j in (-1, 0, 1):
            b.box((x+j*.50*r, y+.43*r, z+.63*r), (.27*r, .52*r, .11*r), 4)
    elif f == "bulb":
        b.lathe(pos, [(.5*r, 0), (r, .55*r), (.91*r, 1.19*r), (.43*r, 1.59*r)], 4, 8)
    else:
        b.gem((x, y+.52*r, z), (1.43*r, 1.76*r, 1.43*r), 4, 4)


def _stand(b, d, h, r):
    b.lathe((0, 0, 0), [(r, 0), (r, .1), (.83*r, .16), (.61*r, .18)], 2)
    _post(b, d, (0, .16, 0), h-.16, .22*r)
    b.rod((0, h-.06, 0), (0, h+.04, 0), r*.56, 3, b.sides)


# Each entry defines the order of a radial carving, flute depth, rim lift and
# angular drift as the carving climbs. An industrial socket has straight ribs,
# whereas the growing or flame-shaped forms spiral toward the mouth.
_CARVINGS = {
    "truss": (8, .045, .00, 0),
    "wing": (5, .12, .12, .42),
    "spire": (7, .09, .18, 0),
    "split": (6, .12, .03, .24),
    "vine": (5, .10, .08, .72),
    "facet": (3, .16, .07, 0),
    "wreck": (4, .05, .09, .16),
    "block": (4, .0, .0, 0),
    "piston": (10, .08, .0, .10),
    "bulb": (6, .12, .10, .13),
    "step": (4, .13, .0, 0),
    "keep": (8, .06, .03, 0),
    "eave": (6, .12, .14, .53),
    "sun": (9, .08, .06, .32),
}


def _vessel(b, d, y0, profile):
    """Closed fluted casting. The cross section returns through its lining.

    Profile columns are radius, height, rim weight and finish of the strip
    leading to the next station. A hollow mouth has no cap across its opening.
    """
    order, groove, lift, drift = _CARVINGS[d.frame]
    n = 4 if d.frame == "block" else order*(2 if b.retro or d.frame == "step" else 4)
    if b.retro:
        n = 6
    h = max(y for r,y,w,c in profile)
    rings = []
    for radius,y,weight,_ in profile:
        ring = []
        for j in range(n):
            a = tau*j/n
            lobe = cos(a*order)
            r = radius*(1 - groove*(1-lobe)*.5)
            level = y + lift*weight*(1-lobe)*.5
            angle = a + drift*y/h
            ring.append((r*cos(angle), y0+level, r*sin(angle)))
        rings.append(ring)
    for k,(lower,upper) in enumerate(zip(rings,rings[1:])):
        low, high = k/(len(profile)-1), (k+1)/(len(profile)-1)
        for j in range(n):
            nxt = (j+1)%n
            u, v = j/n, (j+1)/n
            color = profile[k][3]
            b._face((lower[j],upper[j],upper[nxt]), color, ((u,low),(u,high),(v,high)))
            b._face((lower[j],upper[nxt],lower[nxt]), color, ((u,low),(v,high),(v,low)))
    for k,sign in ((0,1),(-1,-1)):
        for j in range(n):
            a, c = tau*j/n, tau*(j+sign)/n
            b._face(((0,y0+profile[k][1],0),rings[k][j],rings[k][(j+sign)%n]),profile[k][3],
                    ((.5,.5),(.5+.5*cos(a),.5+.5*sin(a)),(.5+.5*cos(c),.5+.5*sin(c))))


def _sweep(b, angle, path, color, cuts=6):
    """Continuous round or faceted section swept in the radial plane."""
    ca, sa = cos(angle), sin(angle)
    rings = []
    for i,(x,y,r) in enumerate(path):
        x0, y0, _ = path[max(0,i-1)]
        x1, y1, _ = path[min(len(path)-1,i+1)]
        length = hypot(x1-x0,y1-y0)
        dx,dy = (x1-x0)/length, (y1-y0)/length
        ring = []
        for j in range(cuts):
            a = tau*j/cuts
            u, z = x+r*dy*cos(a), r*sin(a)
            ring.append((u*ca-z*sa, y-r*dx*cos(a), u*sa+z*ca))
        rings.append(ring)
    b._loft(rings, color)


def _armillary(b, d):
    r = .82*d.spread
    h = .81 + r
    _stand(b, d, .83, .64)
    # Inclined orbital planes rotating independently around the central celestial hub.
    tilt = {"split": .73, "step": .0, "block": .0, "piston": .49}.get(d.frame, .24*d.spread)
    part_names = {"z": "ring_outer", "x": "ring_inner", "y": "ring_equator"}
    for axis, size, color in [("z", r, 3), ("x", .89*r, 2), ("y", .68*r, 4)]:
        with b.part(part_names[axis], pivot=(0.0, h, 0.0)):
            start = len(b.mesh.positions)
            b.ring((0, h, 0), size, .046*d.thickness, color, axis, 9 if b.retro else 20)
            if axis == "x":
                for values in (b.mesh.positions, b.mesh.normals):
                    for idx in range(start, len(values)):
                        x,y,z = values[idx]
                        values[idx] = (x*cos(tilt)-z*sin(tilt), y, x*sin(tilt)+z*cos(tilt))
            if axis == "y":
                if not b.retro:
                    ticks = 4*d.rays
                    for j in range(ticks):
                        a = tau*j/ticks
                        limit = r*(.87 if j%d.rays == 0 else .77)
                        b.beam((r*.66*cos(a),h,r*.66*sin(a)),(limit*cos(a),h,limit*sin(a)),.024,.027,3)
                for i in range(d.rays):
                    a = tau*i / d.rays
                    b.gem((r*.68*cos(a), h, r*.68*sin(a)), (.17, .19, .17), 5, 4)
    b.rod((0, h-r, 0), (0, h+r, 0), .027, 3, 6)
    b.rod((-r, h, 0), (r, h, 0), .022, 3, 5)
    with b.part("sun_core", pivot=(0.0, h, 0.0)):
        b.gem((0, h, 0), (.62, .76, .62), 4, b.sides)
    _crown(b, d, (0, h+r, 0), .15)


def _candelabrum(b, d):
    _stand(b, d, 1.24, .52)
    for i in range(d.rays+1):
        a = tau*i / d.rays
        x = .59*d.spread*cos(a) if i else 0
        z = .59*d.spread*sin(a) if i else 0
        y = 1.65 if i else 2.02
        if not i:
            b.rod((0, 1.13, 0), (0, y, 0), .053, 3, 6)
        else:
            reach = .59*d.spread
            if d.frame in ("truss", "split", "block", "piston", "step"):
                arm = [(0,1.15,.051),(.24,1.15,.064),(reach,1.29,.048),(reach,y,.053)]
            else:
                drop = .26 if d.frame in ("spire", "sun", "vine") else .1
                arm = [(0,1.16,.056),(.17,1.1,.052),(.32,1.1-drop,.038),
                       (reach*.91,1.05,.037),(reach,1.27,.055),(reach,y,.041)]
            _sweep(b,a,arm,3,4 if b.retro else 6)
        b.lathe((x, y, z), [(.063, -.06), (.17, .054), (.16, .08)], 2, 6)
        b.rod((x, y+.07, z), (x, y+.31, z), .068, 5, 6)
        b.gem((x, y+.4, z), (.12, .24, .12), 4, 5)


def _garden_fountain(b, d):
    r = 1.34*d.spread
    _vessel(b,d,0,[(.8*r,0,0,0),(.83*r,.08,0,3),(.82*r,.11,0,1),
                   (.97*r,.24,.1,2),(r,.30,.4,3),(r,.38,.5,3),(.88*r,.38,.5,1),
                   (.84*r,.29,0,1),(.81*r,.23,0,0)])
    b.rod((0, .23, 0), (0, .31, 0), .88*r, 4, b.sides)
    _post(b, d, (0, .28, 0), .91, .22)
    _vessel(b,d,1.10,[(.19,0,0,1),(.33,.08,0,2),(.54,.13,.1,2),(.61,.26,.5,3),
                      (.61,.32,.5,3),(.51,.32,.5,1),(.47,.23,0,0)])
    b.rod((0, 1.33, 0), (0, 1.39, 0), .51, 4, b.sides)
    _crown(b, d, (0, 1.37, 0), .27)
    for j in range(d.rays):
        a = tau*j/d.rays
        reach = min(.81*r,.98)
        path = [(.45,1.38,.048),(.64,1.57,.04),(.73,1.47,.032),
                (reach,1.09,.029),(reach+.045,.29,.041)]
        _sweep(b, a, path, 4, 4 if b.retro else 6)


def _hanging_bell(b, d):
    w = 1.03*d.spread
    for x in (-w, w):
        b.box((x, .1, 0), (.46, .2, 1.04), 0)
        _post(b, d, (x, .15, 0), 2.21, .135)
        _crown(b, d, (x, 2.45, 0), .15)
        for z in (-.44, .44):
            b.beam((x, .14, z), (x, .78, 0), .1, .1, 2)
    b.beam((-w-.23, 2.36, 0), (w+.23, 2.36, 0), .21, .21, 2)
    with b.part("bell", pivot=(0.0, 2.36, 0.0)):
        b.rod((0, 1.8, 0), (0, 2.36, 0), .098, 0, 6)
        # Start inside the bell to leave its mouth open around the clapper.
        _vessel(b,d,.65,[(.12,1.05,0,0),(.29,.93,0,0),(.43,.28,.15,0),
                          (.59,.04,.51,3),(.67,0,.51,3),(.71,.074,.51,3),
                          (.64,.15,.32,2),(.51,.3,.21,2),(.48,.37,.13,3),
                          (.47,.43,.08,2),(.38,.95,0,2),(.39,.97,0,3),
                          (.39,1.04,0,3),(.32,1.18,0,2),(.12,1.29,0,3)])
        with b.part("clapper", pivot=(0.0, 1.81, 0.0)):
            b.rod((0, .35, 0), (0, 1.81, 0), .055, 2, 6)
            b.gem((0, .38, 0), (.29, .32, .29), 4)


def _pendulum_clock(b, d):
    w = .57*d.spread
    b.box((0, .12, 0), (w*2.49, .24, .76), 2)
    for x in (-w, w):
        _post(b, d, (x, .21, 0), 2.04, .1)
    # Pierced case wraps behind the escapement. The forward opening keeps
    # the bob and both counterweights readable from the front.
    steps = 4 if b.retro else 8
    def case(i, j):
        u = 2*i/steps-1
        t = j/steps
        if d.frame in ("keep", "spire"):
            crest = 1-abs(u)
        elif d.frame in ("split","truss","piston","step","block"):
            crest = min(1, (1-abs(u))*3)
        else:
            crest = 1-u*u
        y = .20+t*(2.18+w*crest)
        x = u*w*(1.09 - .23*sin(t*pi)**2)
        z = -.09 + .22*u*u + .06*cos(2*pi*t)
        return (x,y,z), (x,y,-.30)
    def finish(i,j):
        if 0 < i < steps-1 and 0 < j < steps*.68:
            return None
        return 3 if j in (0, steps-1) else 2
    carved_panel(b, steps, steps, case, finish, 3)
    b.beam((-w, 2.16, 0), (w, 2.16, 0), .34, .34, 2)
    if not b.retro:
        for x,y in ((-.36*w,1.13),(.36*w,1.29)):
            b.rod((x,y,-.09),(x,1.96,-.09),.012,3,5)
            b.lathe((x,y,-.09),[(.045,-.26),(.07,-.21),(.07,.03),(.041,.08)],3,6)
    with b.part("pendulum", pivot=(0.0, 2.07, 0.0)):
        b.rod((0, 2.07, .0), (0.0, .61, .0), .037, 3, 6)
        b.gem((0.0, .61, 0), (.49, .51, .19), 4)
    b.rod((0, 2.16, .08), (0, 2.16, .4), w, 5, b.sides*2)
    b.ring((0, 2.16, .4), w, .062, 3, "z", 12 if d.frame == "wreck" else 24)
    for i in range(12):
        a = tau*i/12
        if d.frame == "wreck" and i % 3:
            continue
        b.beam((.75*w*sin(a), 2.16+.75*w*cos(a), .41),
               (.87*w*sin(a), 2.16+.87*w*cos(a), .41), .034, .034, 0)
    for x, y in [(-.3, .16), (.16, .32)]:
        b.beam((0, 2.16, .43), (x, 2.16+y, .43), .044, .044, 0)
    _crown(b, d, (0, 2.16+w, .4), .19)


def _concert_harp(b, d):
    w = .88*d.spread
    b.box((-w*.52, .105, 0), (w*1.44, .21, .72), 2)
    b.box((-w*.56, .23, 0), (w*1.16, .07, .58), 3)
    _post(b, d, (-w, .21, 0), 2.11, .107)
    _crown(b, d, (-w, 2.32, 0), .24)
    # The pin rail and strings share one curved scale, so even the shortest
    # strings terminate on the rail when the neck changes its profile.
    bend = .16*d.thickness
    def rail(x):
        t = (x/w+1)/1.94
        return 2.24-.06*t - bend*sin(t*pi) + .07*sin(t*2*pi)

    n = 6 if b.retro else 16
    def neck(i,j):
        x = w*(1.94*i/n-1)
        y = rail(x) + .09*(j-1)
        return (x,y,.1), (x,y,-.1)
    carved_panel(b, n, 2, neck, lambda i,j: 1 if j else 3, 1)

    # A broad soundbox at the foot tapers to the end of the neck.
    count = 4 if b.retro else 10
    stations = [(0,.20),(.18,.23),(.76,.13),(1,.10)]
    rings = []
    for t,r in stations:
        x, y = w*(-.62+1.56*t), .22+1.96*t
        rings.append([(x + r*cos(tau*j/count),y,r*1.23*sin(tau*j/count)) for j in range(count)])
    b._loft(rings, 2)
    if not b.retro:
        for side in (-1,1):
            b.beam((-.62*w,.22,side*.24),(.94*w,2.18,side*.12),.042,.062,3)
    for j in range(2*d.rays+1):
        t = j/(2*d.rays)
        x = w*(-.54 + 1.24*t)
        y = rail(x)
        base_y = .22 + 1.96*(x + w*.62)/(1.56*w)
        b.rod((x, base_y, 0), (x, y, 0), .015, 3 if j%2 else 5, 4)
        b.rod((x, y, .06), (x, y, .15), .038, 3, 5)


def _book_lectern(b, d):
    _stand(b, d, 1.11, .63)
    w = .83*d.spread
    b.box((0, 1.15, 0), (w*2.16, .13, 1.04), 2)
    # The paper curls up from the spine, leaving a separate relief for
    # the cover and the gilded edges of the page block.
    n = 4 if b.retro else 10
    def page(x,z):
        t = abs(x/w)
        return 1.36 + .10*sin(pi*t)**.75 + .044*t - z*.08
    def leaves(i,j):
        x,z = w*(i/n-1), .41-j*.41
        return (x,page(x,z),z), (x,1.21,z)
    carved_panel(b, 2*n, 2, leaves, lambda i,j: 5, 3)
    if not b.retro:
        for side in (-1,1):
            for line in range(5):
                z = line*.12-.24
                end = n-3 if line == 0 else n-1
                for i in range(1,end):
                    x, q = side*w*i/n, side*w*(i+1)/n
                    b.beam((x,page(x,z),z), (q,page(q,z),z), .014,.016, 3 if line==4 else 0)
    b.rod((0, 1.33, -.48), (0, 1.33, .48), .079, 1, 8)
    b.beam((-w, 1.24, .485), (w, 1.24, .485), .14, .14, 3)
    _crown(b, d, (0, 1.18, .53), .14)


def _seat_base(b, d, width, depth, h):
    for s in (-1, 1):
        x = s*width*.87
        for z in (-depth*.78, depth*.78):
            _post(b, d, (x, 0, z), h, .073)
        b.beam((x, h-.055, -depth), (x, h-.055, depth), .13, .13, 0)
    b.beam((-width*.87, h-.1, 0), (width*.87, h-.1, 0), .11, .11, 3)


def _park_bench(b, d):
    seating(b, d, bench=True)


def _throne(b, d):
    seating(b, d)


def _apothecary_table(b, d):
    w = 1.23*d.spread
    _seat_base(b, d, w, .51, 1)
    if d.frame == "wreck":
        b.beam((-w, 1.02, 0), (w, 1.02, 0), .12, 1.08, 2)
    else:
        b.box((0, 1.02, 0), (2*w, .12, 1.08), 2)
    for x in (-w*.88, w*.88):
        b.beam((x, 1.07, -.35), (x, 1.66, -.35), .11, .11, 1)
    b.beam((-w, 1.62, -.34), (w, 1.62, -.34), .1, .41, 3)
    # Recessed drawer faces and a scalloped apron under the worktop.
    count = 2 if b.retro else 3
    for j in range(count):
        left = w*(j/count-.5)*1.53
        width = 1.53*w/count
        def drawer(i,k):
            x = left+width*(.02+.96*i/4)
            y = .7+.125*k-.06*sin(i*pi*.25)*(1-k*.5)
            z = .46 if k==1 and 0<i<4 else .5
            return (x,y,z), (x,y,.28)
        if b.retro:
            b.beam((left,.83,.38),(left+width,.83,.38),.29,.25,1)
        else:
            carved_panel(b,4,2,drawer,lambda i,k: 1 if i in (1,2) else 2,3)
        x = left+width*.5
        b.rod((x,.8,.43),(x,.8,.55),.045,3,6,.062)
    count = 2 if d.frame == "wreck" else min(d.rays+1, 7)
    for j in range(count):
        x = 1.55*w*(j/(count-1)-.5)
        h = .26+.08*(j%3)
        sides = 4 if d.frame == "wreck" else 6
        b.lathe((x, 1.665, -.34), [(.092, 0), (.12, .35*h), (.053, .77*h), (.053, h)], 4+j%2, sides)
        b.rod((x, 1.66+h, -.34), (x, 1.72+h, -.34), .059, 0, sides)
    b.lathe((-.41, 1.07, .18), [(.12, 0), (.22, .24), (.22, .30), (.17, .30), (.13, .105)], 1)
    b.rod((-.42, 1.22, .18), (-.16, 1.55, .18), .07, 3, b.sides, .046)
    b.lathe((.54, 1.075, .23), [(.14, 0), (.21, .14), (.057, .31), (.07, .47)], 4)
    b.rod((.54, 1.54, .23), (.54, 1.62, .23), .065, 2, 6)


def _flower_planter(b, d):
    _stand(b, d, .39, .58)
    w = .82*d.spread
    _vessel(b,d,.36,[(.37,0,0,2),(.46,.07,0,3),(.8*w,.29,.2,2),
                     (w,.54,.34,1),(.96*w,.61,.50,3),(w,.67,.50,3),
                     (.91*w,.67,.50,1),(.83*w,.49,0,0)])
    b.rod((0, .85, 0), (0, .98, 0), .91*w, 0, b.sides)
    for j in range(d.rays+1):
        a = tau*j/d.rays
        r = .65*w if j else 0
        x, z = r*cos(a), r*sin(a)
        y = 1.55+.36*cos(2*a)**2 if j else 2.16
        b.rod((x*.45, .94, z*.45), (x, y, z), .045, 1, 5, .025)
        b.gem((x, y, z), (.26, .34, .26), 3, 5)
        for k in range(5 if d.frame != "wreck" else 3):
            angle = tau*k/(5 if d.frame != "wreck" else 3)
            b.rod((x, y-.08, z), (x+.18*cos(angle), y+.12, z+.18*sin(angle)),
                  .047, 4 if j%2 else 5, 4, .091)


def _training_dummy(b, d):
    _stand(b, d, 1.30, .72)
    # A continuous elliptical torso rises through the waist, pectorals and
    # shoulder line. Keep the recessed throat narrow under the padded mask.
    n = 6 if b.retro else 2*b.sides
    shoulder = .52*d.spread
    profile = [(1.18,.27,.26),(1.24,.33,.31),(1.33,.30,.29),
               (1.51,.38,.34),(1.73,shoulder,.39),(1.86,shoulder,.32),
               (1.98,.26,.22),(2.03,.15,.16),(2.13,.15,.16)]
    def section(y,w,r,forward=0):
        return [(w*cos(tau*i/n), y, r*sin(tau*i/n)+forward) for i in range(n)]
    b._loft([section(*row) for row in profile],2)
    b._loft([section(*row) for row in [(2.09,.12,.15,.06),(2.19,.205,.27,.04),
                                       (2.36,.265,.265),(2.54,.25,.24),(2.62,.12,.16)]],1)
    if not b.retro:
        for sign in (-1,1):
            b.beam((0,2.40,.26),(sign*.185,2.445,.19),.044,.064,3)
            b.beam((sign*.20,1.25,.235),(sign*.38,1.84,.21),.082,.079,0)
    for s in (-1, 1):
        x = s*d.spread
        y = 1.78 + (s*.18 if d.frame == "wreck" else .07)
        b.rod((0, 1.80, 0), (x*1.12, y, 0), .09, 1, 8)
        b.rod((x*.73, y, 0), (x*1.13, y, 0), .178, 3, b.sides)
        if d.frame != "wreck":
            b.rod((x*.83, y, 0), (x*.89, y, 0), .19, 0, b.sides)
    for j in range(4):
        z = .33 + j*.04
        b.rod((0, 1.68, z-.06), (0, 1.68, z+.035), .355-j*.087, 4 if j%2 else 5, b.sides)
    _crown(b, d, (0, 2.61, 0), .16)


_BUILDERS = {
    "armillary": _armillary,
    "candelabrum": _candelabrum,
    "garden_fountain": _garden_fountain,
    "hanging_bell": _hanging_bell,
    "pendulum_clock": _pendulum_clock,
    "concert_harp": _concert_harp,
    "book_lectern": _book_lectern,
    "park_bench": _park_bench,
    "throne": _throne,
    "apothecary_table": _apothecary_table,
    "flower_planter": _flower_planter,
    "training_dummy": _training_dummy,
}


def build(b, family):
    _BUILDERS[family](b, _DESIGNS[b.style])
