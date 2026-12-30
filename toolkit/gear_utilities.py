"""Contoured wearables, skins, planforms and fittings for the equipment catalog."""

from math import copysign, cos, pi, sin, tau
from typing import NamedTuple

from .furniture_surfaces import carved_panel


class _Profile(NamedTuple):
    # Superellipse exponent, cuff flare, cheek recess, wing elevation and trailing edge.
    power: float
    flare: float
    waist: float
    leading: tuple[float, ...]
    trailing: tuple[float, ...]


_PROFILES = {
    "bracket": _Profile(.36, 1.16, .94, (1.57,1.51,1.33,1.14,1.08), (.42,.41,.48,.56,.85)),
    "feathers": _Profile(.61, 1.48, .77, (1.58,1.87,1.95,1.86,2.03), (.42,.29,.67,1.33,1.98)),
    "horn": _Profile(.73, 1.73, .72, (1.31,1.95,2.03,1.28,.45), (.28,.71,.41,.59,.39)),
    "rails": _Profile(.25, 1.30, .87, (1.71,1.73,1.25,.88,1.04), (.23,.14,.36,.29,.89)),
    "leaf": _Profile(.95, 1.28, .69, (1.68,1.92,1.85,1.44,.85), (.38,.14,.08,.32,.80)),
    "facet": _Profile(.82, 1.25, .84, (1.79,1.48,1.17,.86,.55), (.25,.24,.17,.26,.49)),
    "thorn": _Profile(.66, 1.19, .79, (1.21,1.61,1.53,1.16,.65), (.38,.28,.67,.29,.61)),
    "steps": _Profile(.07, 1.30, .86, (1.54,1.54,1.30,1.30,.86), (.40,.40,.43,.72,.72)),
    "vent": _Profile(.34, 1.51, .81, (1.55,1.57,1.68,1.12,.57), (.17,.43,.51,.09,.34)),
    "star": _Profile(1, 1.26, .70, (1.32,1.92,2.08,1.77,.96), (.38,.14,.11,.28,.83)),
    "prism": _Profile(.49, 1.45, .78, (1.51,1.87,1.51,1.15,.79), (.21,.43,.18,.47,.54)),
    "crown": _Profile(.72, 1.53, .87, (1.83,1.66,1.35,1.07,.93), (.45,.08,.39,.33,.81)),
    "cloud": _Profile(.84, 1.68, .74, (1.38,1.66,1.67,1.68,2.17), (.53,.22,.47,.92,2.08)),
    "crescent": _Profile(.90, 1.36, .67, (1.49,1.79,1.85,1.65,1.14), (.16,.44,.65,.78,1.05)),
}
_TECH = ("bracket", "rails", "vent")
_TILE = ("steps", "prism")
_ORGANIC = ("feathers", "leaf", "cloud", "crescent")


def _sample(values, t):
    i = min(int(t*4), 3)
    return values[i] + (values[i+1]-values[i])*(t*4-i)


def _shell(b, stations, power, sides, tilt=None):
    """Skin sections (height, half-width, depth, x, z, finish) along Y.

    Offset sections follow the spine of an object. Draw each surface triangle
    independently so the normals follow twisting and tapered transitions.
    """
    def rounded(v):
        return copysign(abs(v)**power, v) if abs(v) > 1e-10 else 0

    # Rotate cut corners away from the centre of the broad faces.
    phase = .5 if power < .5 or sides == 4 else 0
    circle = [(rounded(cos(tau*(i+phase)/sides)), rounded(sin(tau*(i+phase)/sides)))
              for i in range(sides)]
    sx = max(abs(x) for x,z in circle)
    sz = max(abs(z) for x,z in circle)
    rings = []
    for y, w, d, x, z, _ in stations:
        slope = tilt(y) if tilt else 0
        rings.append([(x+w*u/sx, y-slope*w*u/sx, z+d*v/sz) for u,v in circle])
    for k,(lower, upper) in enumerate(zip(rings,rings[1:])):
        low, high = k/(len(rings)-1), (k+1)/(len(rings)-1)
        color = stations[k][-1]
        for i in range(sides):
            j = (i+1)%sides
            a, c = i/sides, (i+1)/sides
            b._face((lower[i],upper[i],upper[j]), color, ((a,low),(a,high),(c,high)))
            b._face((lower[i],upper[j],lower[j]), color, ((a,low),(c,high),(c,low)))
    for k,step in ((0,1),(-1,-1)):
        y,_,_,x,z,color = stations[k]
        for i in range(sides):
            j = (i+step)%sides
            a, c = circle[i], circle[j]
            b._face(((x,y,z),rings[k][i],rings[k][j]),color,
                    ((.5,.5),(.5+.5*a[0],.5+.5*a[1]),(.5+.5*c[0],.5+.5*c[1])))


def _inlay(b, c, center, r):
    """Inset ornaments built around a recessed bezel or mechanical latch."""
    x,y,z = center
    if c.crest in _TECH:
        for j in range(c.ribs):
            xp = x + r*(2*j+1-c.ribs)/c.ribs
            off = .2*r if c.crest == "rails" else 0
            b.beam((xp-off,y-.48*r,z), (xp+off,y+.48*r,z), 1.42*r/c.ribs, .52*r, 4)
    elif c.crest in _TILE:
        for i in range(3):
            b.box((x+(i-1)*r*.49,y,z),(.46*r,r*(1.87 if i==1 else .95),r*.3),3+i%2)
    else:
        n = 4 if b.retro else 8
        b.rod((x,y,z-.25*r),(x,y,z+.14*r),r,3,n,r*.84)
        b.gem((x,y,z+.16*r),(r*1.22,r*1.68,r*.48),4,n)
        if not b.retro:
            for s in (-1,1):
                b.fin([(x+s*r*.49,y),(x+s*r*1.65,y+c.sweep*r),
                       (x+s*r*.94,y-r*.47)],z,.13*r,3)


def _gauntlet(b, c, p):
    r = .42*c.span
    n = 6 if b.retro else 12
    # Rolled cuff, narrow wrist, thenar eminence and arched knuckle plate.
    _shell(b, [(0,r*p.flare,.40,0,0,3),(.07,r*p.flare,.41,0,0,1),
               (.14,r*1.19,.36,0,0,2),(.43,r*p.waist,.26,0,0,0),
               (.55,r*.81,.26,0,0,3),(.63,r*.84,.26,0,0,1),
               (.91,r*1.07,.285,r*.04,-.025,1),(1.14,r*1.02,.25,0,-.02,2),
               (1.27,r*.93,.20,0,-.02,0)], p.power, n)
    # Finger joints follow a separate flexion arc on each digit.
    for i, length in enumerate((.60,.71,.78,.66)):
        lateral = (i-1.5)*.49
        finger = []
        for t, w, color in [(0,1,2),(.21,.98,3),(.30,.92,0),(.36,.94,1),
                            (.60,.89,0),(.66,.88,2),(.87,.75,3),(1,.48,0)]:
            x = lateral*r*(1+.07*t)
            z = .025-.43*t*t*(.74+.84*c.sweep)
            finger.append((1.20+length*t,.243*r*w,.156*w,x,z,color))
        _shell(b, finger, p.power, 4 if b.retro else 8)
    _shell(b, [(.74,.10,.14,r*.76,0,1),(.91,.19,.195,r*1.12,-.075,2),
               (1.09,.16,.18,r*1.38,-.17,0),(1.15,.145,.16,r*1.40,-.23,3),
               (1.26,.10,.13,r*1.27,-.34,2)],p.power,n)
    # Bridge the back of the hand with overlapping lames.
    count = 2 if b.retro else c.ribs
    for j in range(count):
        y = .61 + .52*j/count
        w = r*(.67+.26*sin(j*pi/count))
        lift = (.15 if c.crest in _ORGANIC else .065)*sin((j+1)*pi/(count+1))
        b.fin([(-w,y),(0,y-lift),(w,y),(w,y+.56/count),
               (0,y+.56/count+.018),(-w,y+.56/count)], .206+j*.01,.108,2 if j%2 else 1)
    _inlay(b,c,(0,.88,.29),.135)
    if not b.retro:
        for s in (-1,1):
            if c.crest in _TECH:
                b.beam((r*p.flare*s,.04,0),(r*.81*s,.58,0),.133,.19,0)
            else:
                for j in range(3):
                    x = s*r*(p.flare-.17*j)
                    b.rod((x*.86,.085+j*.095,0),(x*1.13,.19+j*.14,.045),
                          .083,3,6,.016)


def _pack(b,c,p):
    r = .62*c.span
    n = 6 if b.retro else 12
    tech = c.crest in _TECH
    broad = p.power*.54
    _shell(b, [(0,.79*r,.28,0,0,0),(.11,.94*r,.32,0,0,3),
               (.16,r,.35,0,0,1),(.74,r,.38,0,0,1),
               (1.07,r*p.waist,.32,0,0,1),(1.39,r,.37,0,0,2),
               (1.53,.88*r,.31,0,0,0),(1.57,.68*r,.22,0,0,0)],broad,n)
    # Front bellows pocket and overhanging flap.
    _shell(b, [(.14,.72*r,.07,0,.33,0),(.22,.83*r,.14,0,.39,2),
               (.66,.83*r,.16,0,.39,3),(.71,.86*r,.17,0,.39,1),
               (.86,.82*r,.15,0,.39,0),(.91,.71*r,.06,0,.34,0)],broad,n)
    for s in (-1,1):
        x = .56*r*s
        # Pair of continuous padded shoulder loops.
        _shell(b, [(y,.061,.067,x,z,2) for y,z in
                   [(.12,-.27),(.29,-.48),(.83,-.63),(1.19,-.62),(1.45,-.41),(1.48,-.23)]],.36,4)
        xp = s*r*1.10
        _shell(b, [(.17,.123,.21,xp,0,0),(.26,.18,.25,xp,0,2),
                   (.85,.17,.26,xp,0,3),(.93,.19,.28,xp,0,1),
                   (1.05,.16,.22,xp,0,0)],broad,n)
        b.beam((x,.48,.54),(x,1.42,.34),.093,.081,0)
        b.beam((x,.60,.56),(x,.78,.53),.152,.10,3)
        if tech:
            b.rod((xp,.83,0),(xp,1.73,0),.125,0,8)
            b.rod((xp,1.59,0),(xp,1.68,0),.142,4,8)
        else:
            b.rod((x,1.33,-.22),(x,1.75,0),.073,1,6)
    if tech:
        b.beam((-.76*r,1.51,0),(-.52*r,1.83,0),.125,.15,3)
        b.beam((.76*r,1.51,0),(.52*r,1.83,0),.125,.15,3)
        b.beam((-.58*r,1.83,0),(.58*r,1.83,0),.125,.15,0)
    else:
        radius = .226*c.weight
        b.rod((-1.28*r,1.69,0),(1.28*r,1.69,0),radius,2,b.sides)
        for s in (-1,1):
            b.ring((s*r*.64,1.69,0),radius,.029,0,'x',12)
    _inlay(b,c,(0,1.27,.37),.18)


def _quiver(b,c,p):
    r = .35*c.span
    n = 6 if b.retro else b.sides*2
    # Tilt the lip and recess the interior for an actual open mouth.
    profile = [(0,.65,0),(.07,.83,3),(.15,.85,1),(.57,.88,1),
               (1.13,1,2),(1.34,1.08,3),(1.39,1.09,1),
               (1.57,p.flare,3),(1.64,p.flare,3),(1.64,p.flare-.16,0),(1.26,.88,0)]
    def slope(y):
        return c.sweep*.58*min(1,max(0,(y-1.15)/.22))

    _shell(b, [(y,r*w,r*w*.82,0,0,color) for y,w,color in profile], p.power,n,tilt=slope)
    for i in range(c.ribs+1):
        a = tau*i/(c.ribs+1)
        start = (.54*r*cos(a),1.24,.46*r*sin(a))
        x,y,z = (r+c.sweep*.7)*cos(a), 2.39+.16*sin(a*3+.4), (r+c.sweep*.7)*sin(a)
        b.rod(start,(x,y-.28,z),.023,3,6)
        b.rod((x,y-.28,z),(x,y,z),.023,3,6)
        for s in (-1,1):
            b.fin([(x,y),(x+s*.091,y-.17),(x+s*.09,y-.26),(x,y-.22)],
                  z,.025,4 if i%2 else 2)
    for s in (-1,1):
        b.beam((s*r*.48,.23,r*.52),(s*r*.72,1.48,r*.59),.037,.069,3)
    _shell(b,[(y,.051,.085,x,0,0) for y,x in
              [(.21,-r*.71),(.58,-r*1.63),(.85,-r*1.71),(1.25,-r*1.42),(1.46,-r*.89)]],.43,4)
    _inlay(b,c,(0,1.04,r*.81),.18)


def _glider(b,c,p):
    # Elliptical camber, outboard washout and a style-drawn leading edge.
    # The swept spar follows the planform instead of crossing the wing root.
    n = 6 if b.retro else 16
    m = 4 if b.retro else 7
    span = c.span*2.61
    angular = c.crest in _TECH + _TILE
    for side in (-1,1):
        def point(t,v):
            lead = _sample(p.leading,t)
            edge = _sample(p.trailing,t)
            if not angular:
                edge += .074*(1-t)*cos(tau*t*c.ribs)
            y = edge + v*(lead-edge)
            z = (.21+.14*c.sweep)*t*t + (0 if angular else .21*sin(v*pi)*(1-t))
            return side*span*t,y,z

        def wing(i,j):
            t = (i if side==1 else n-i)/n
            x,y,z = point(t,j/m)
            return (x,y,z+.032),(x,y,z-.035-.045*sin(pi*j/m)*(1-t))

        def sail(i,j):
            step = i if side==1 else n-1-i
            if j==m-1:
                return 3
            if j==0 or step==n-1:
                return 4
            if c.crest=="vent" and step in (6,10) and 1<=j<4:
                return None
            if c.crest=="rails" and step>=8 and j==2:
                return None
            return 1+(step*c.ribs//n)%2

        carved_panel(b,n,m,wing,sail,0)
        if not b.retro:
            for rib in range(1,c.ribs+1):
                t = rib/(c.ribs+1)
                for j in range(3):
                    start = point(t,j/3)
                    end = point(t,(j+1)/3)
                    b.beam(start,end,.044,.096,0)
        b.beam((0,1.27,.04),(.64*side,.45,.26),.08,.08,1)
    _shell(b,[(0,.04,.07,0,0,3),(.54,.14,.23,0,0,2),(1.26,.16,.22,0,0,1),
              (1.65,.118,.16,0,0,3),(1.95,.02,.02,0,0,4)],p.power,b.sides)
    b.beam((-.65,.45,.26),(.65,.45,.26),.09,.09,3)
    _inlay(b,c,(0,1.36,.22),.151)


def _harp(b,c,p):
    radius = .78*c.span
    count = 4 if b.retro else b.sides
    _shell(b, [(0,.43,.22,0,0,0),(.09,.48,.30,0,0,3),(.15,.42,.25,0,0,1),
               (.38,.61,.32,0,0,2),(.54,.56,.26,0,0,3),(.61,.44,.22,0,0,0)],
           p.power,count*2)
    for side in (-1,1):
        steps = 6 if b.retro else 12
        stations = []
        for k in range(steps+1):
            t = k/steps
            x = radius*(.5+.42*t+.50*sin(t*pi))+.13*(_sample(p.leading,t)-1)
            w = .09*c.weight + .055*cos(pi*(t+.1))**2
            stations.append((.34+t*1.68,w,w*1.3,side*x,.04*sin(t*pi),3 if k%4==0 else 2))
        _shell(b,stations,p.power,count)
        if not b.retro:
            x = stations[-1][3]
            b.gem((x,2.02,0),(.24,.57*c.sweep+.23,.27),4,b.sides)
    def arch(t):
        return 1.70+(.21+.22*c.sweep)*t*t
    width = radius*1.12
    n = 6 if b.retro else 12
    def rail(i,j):
        t = 2*i/n-1
        y = arch(t) + (j-1)*.077
        return (t*width,y,.12), (t*width,y,-.12)
    carved_panel(b,n,2,rail,lambda i,j: 1 if j else 3)
    for i in range(c.ribs+3):
        t = 2*i/(c.ribs+2)-1
        x = .69*radius*t
        h = arch(x/width)
        b.rod((.37*t,.49,.02),(x,h,.02),.011,5,5)
        b.rod((x,h,-.09),(x,h,.14),.041,0,6)
    _inlay(b,c,(0,.37,.31),.176)


def _book(b,c,p):
    w, depth = c.span*.68, .19*c.weight
    # Variable shoulder and spine heights create chased leather, metal-bound
    # codices and rigid tablet shells from the same registered page block.
    tech = c.crest in _TECH
    n = 6 if b.retro else 12
    rows = 4 if b.retro else 7
    def cover(i,j):
        t = i/n
        h = j/rows
        x = w*(2*t-1)
        rise = _sample(p.leading,abs(t*2-1))
        y = h*(1.69+.10*rise)
        offset = .039*sin(pi*h)*sin(pi*t)+.026*(i in (1,n-1) or j in (1,rows-1))
        if tech:
            offset += .02*(i%3==0)
        z = depth+.041+offset
        return (x,y,z),(x,y,-z)
    def paint(i,j):
        if i in (0,n-1) or j in (0,rows-1):
            return 3
        if i==1:
            return 0
        return 1
    carved_panel(b,n,rows,cover,paint,5)
    # Broad ridges on the binding, articulated as raised leather bands.
    bands = c.ribs
    profile = [(0,depth*.9)]
    for i in range(bands):
        h = .145 + i*1.41/(bands-1)
        profile.extend([(h-.049,depth*1.2),(h-.032,depth*1.42),
                        (h+.032,depth*1.42),(h+.049,depth*1.2)])
    profile.append((1.74,depth*.90))
    _shell(b,[(h,r*.65,r,-w,0,3 if i%4==2 else 2) for i,(h,r) in enumerate(profile)],
           p.power,4 if b.retro else 8)
    if tech:
        # Raised instrument housing with two banks of louvers.
        w2 = .63*w
        b.fin([(-w2,.57),(-w2+.12,.44),(w2-.12,.44),(w2,.57),
               (w2,1.22),(w2-.12,1.34),(-w2+.12,1.34),(-w2,1.22)],depth+.087,.072,0)
        for j in range(c.ribs):
            x = .82*w*(j/(c.ribs-1)-.5)
            for y in (.57,1.21):
                b.beam((x-.045,y-.027,depth+.134),(x+.045,y+.027,depth+.134),
                       .047,.032,3)
    elif c.crest in _TILE:
        # Stepped relief follows a square-cell border on the cover.
        def relief(i,j):
            x = w*.16*(i-4.5)
            y = .88+.106*(j-4.5)
            return (x,y,depth+.132),(x,y,depth+.054)

        def glyph(i,j):
            radius = abs(i-4)+abs(j-4)
            if radius in (3,4):
                return 3 if radius == 4 else 0
            return None
        carved_panel(b,9,9,relief,glyph,2)
    elif c.crest in _ORGANIC:
        # Mirrored curving stems rise from the clasp and terminate in leaves.
        for side in (-1,1):
            def stem(i,j):
                t = j/12
                x = side*(.10+.56*sin(pi*t))*w + (i-.5)*.043
                y = .28+t*1.23
                return (x,y,depth+.127),(x,y,depth+.045)
            carved_panel(b,1,12,stem,lambda i,j: 3)
            for j in range(1,5):
                t = j/6
                x = side*(.10+.56*sin(pi*t))*w
                y = .28+t*1.23
                dx = side*(.127 if j%2 else -.118)
                b.fin([(x,y),(x+dx,y+.054),(x+dx*1.19,y+.161),(x+dx*.3,y+.111)],
                      depth+.112,.043,2 if j%2 else 3)
    elif not b.retro:
        for j in range(2):
            z = depth+.072+.028*j
            r = (.74-.22*j)*w
            h = .53-.11*j
            for s in (-1,1):
                for t in (-1,1):
                    b.beam((0,.88+s*h,z),(t*r,.88,z),.027,.09,3 if j else 0)
    b.beam((w,.78,-depth-.052),(w,.78,depth+.063),.135,.20,3)
    _inlay(b,c,(0,.88,depth+(.169 if tech else .115)),.26)


def build(b, family, cut):
    builders = {"gauntlet": _gauntlet, "expedition_pack": _pack, "quiver": _quiver,
                "glider": _glider, "battle_harp": _harp, "spellbook": _book}
    builders[family](b,cut,_PROFILES[cut.crest])
