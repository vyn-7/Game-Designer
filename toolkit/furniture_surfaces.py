"""Seat shells, carved backrests and side frames. All dimensions are in model units."""

from math import pi, sin
from typing import NamedTuple


class _Pattern(NamedTuple):
    height: float
    # Relative heights from the spine to one outer corner, traced in elevation.
    crest: tuple[float, ...]
    wrap: float
    rake: float
    foot: str
    arm: tuple[float, ...]


_PATTERNS = {
    "truss": _Pattern(1.48, (1, 1, .99, .94, .79, .77, .74, .7, .52), .23, .18, "runner", (.51,.39,.39,.37,.36)),
    "wing": _Pattern(1.85, (.89,.83,.69,.67,.72,.81,.94,1.08,1.26), .19, .29, "wing", (.64,.40,.34,.35,.55)),
    "spire": _Pattern(2.49, (1.12,.96,.82,.72,1,.74,.79,.88,1.17), .15, .10, "arch", (.80,.53,.43,.48,.67)),
    "split": _Pattern(1.74, (.81,.89,1,.97,.80,.64,.65,.89,1.08), .36, .31, "runner", (.69,.52,.32,.35,.47)),
    "vine": _Pattern(1.68, (1.15,1.11,1,.88,.83,.84,.94,.98,.92), .24, .21, "cabriole", (.74,.50,.40,.49,.51)),
    "facet": _Pattern(1.35, (.72,1,.92,.78,.55), .19, .25, "wing", (.61,.51,.43,.41,.46)),
    "wreck": _Pattern(1.72, (.79,.86,.80,.58,.91), .09, .17, "arch", (.49,.44,.43,.4,.36)),
    "block": _Pattern(1.73, (1,1,.87,.87,.72,.72,.85,.98,.98), .0, .0, "arch", (.54,.54,.39,.39,.51)),
    "piston": _Pattern(1.81, (.88,.87,.82,.70,.86,1.11,1.11,.88,.65), .34, .22, "runner", (.78,.52,.5,.48,.35)),
    "bulb": _Pattern(1.66, (.84,1.04,1.11,1.12,1.09,1.02,.92,.79,.57), .32, .28, "cabriole", (.63,.48,.43,.50,.48)),
    "step": _Pattern(1.85, (1,1,.86,.86,.75,.75,.65,.65,.83), .08, .09, "wing", (.55,.44,.44,.37,.37)),
    "keep": _Pattern(2.26, (1.05,.98,.86,.79,.72,.76,.97,.97,.78), .18, .11, "arch", (.64,.56,.48,.47,.52)),
    "eave": _Pattern(1.56, (.94,.86,.81,.79,.8,.84,.91,1,1.16), .15, .14, "wing", (.59,.4,.37,.44,.62)),
    "sun": _Pattern(1.96, (1.12,1.04,.99,.96,.91,.83,.7,.56,.65), .24, .21, "cabriole", (.64,.49,.38,.43,.53)),
}


def _sample(values, t):
    p = t*(len(values)-1)
    i = min(int(p), len(values)-2)
    return values[i] + (values[i+1]-values[i])*(p-i)


def carved_panel(b, columns, rows, surface, finish, edge=1):
    """Two curved skins joined around the silhouette and each through-cut.

    Local u cross v points toward the visible face. Sampling the skins together
    keeps their apertures aligned and gives each aperture its own return wall.
    """
    cells = {(i, j): finish(i, j) for i in range(columns) for j in range(rows)}
    points = {(i, j): surface(i, j) for i in range(columns+1) for j in range(rows+1)}
    for (i, j), paint in cells.items():
        if paint is None:
            continue
        corners = ((i,j), (i+1,j), (i+1,j+1), (i,j+1))
        uv = [(x/columns, y/rows) for x,y in corners]
        front, back = zip(*(points[p] for p in corners))
        # A diagonal can cross a curved crease. Give each triangle its own normal.
        for tri in ((0,1,2), (0,2,3)):
            b._face([front[k] for k in tri], paint, [uv[k] for k in tri])
            b._face([back[k] for k in reversed(tri)], 1, [uv[k] for k in reversed(tri)])
        for k, near in enumerate(((i,j-1),(i+1,j),(i,j+1),(i-1,j))):
            if cells.get(near) is None:
                n = (k+1) % 4
                b._face((back[k],back[n],front[n]), edge)
                b._face((front[n],front[k],back[k]), edge)


def _back(b, d, p, width, depth, base, bench):
    f = d.frame
    half = len(p.crest)-1
    height = .92 if bench else p.height
    rows = 6 if b.retro else (9 if f == "facet" else 12)
    crest = p.crest
    if f in ("step", "block"):
        # Narrow risers create near-vertical pixel steps rather than a sawtooth.
        xs = (0,.20,.215,.43,.445,.66,.675,.86,1)
    else:
        xs = tuple(i/half for i in range(half+1))

    def surface(i, j):
        u = i-half
        a, t = abs(u), j/rows
        x = xs[a]
        reach = crest[a]
        if bench:
            reach = .49 + reach*.53
        if f == "wreck" and u < 0:
            reach *= .74
        y = base + height*t*reach
        # Rise from a narrow waist to cupped shoulder wings. Rake determines
        # the load angle; the lumbar bulge returns toward the sitter.
        z = -.81*depth - p.rake*t + p.wrap*x*x*(.22+.78*t)
        rim = min(half-a, j, rows-j)
        pad = (.103 if not bench else .045)*min(1, rim/2)
        if f in ("keep","bulb","vine","sun"):
            pad += .057*sin(pi*t)*(1-x*x)
            if 1 < rim and not bench:
                pad -= .057 if (j+u)%4 == (j-u)%4 == 0 else 0
        elif f in ("truss","split","piston","wing"):
            pad += .079 if a == half-2 else .016*(j%2)
        elif f in ("block","step"):
            pad += .042 if a%2 == 0 and rim else 0
        if rim == 1:
            pad += .042
        x *= width * (-1 if u < 0 else 1)
        return (x, y, z+.065+pad), (x, y, z-.075)

    def finish(i, j):
        a = int(abs(i-half+.5))
        if bench:
            if f in ("truss","piston","split"):
                if j in (3,4,7,8) and 0 < a < half-1:
                    return None
            elif f == "wreck":
                if (j == 3 or i == 1 and j > 2) and 0 < a < half-1:
                    return None
            elif j in (2,6) and a < half-1:
                return None
        if f in ("spire","keep") and a%3 == 2 and 3 < j < rows-2:
            return None
        if f in ("truss","split","piston") and a in (2,3) and j in (rows-4,rows-3):
            return None
        if f in ("wing","eave","vine") and a == half-2 and 3 <= j < rows-2:
            return None
        if f in ("block","step") and not bench:
            if abs(a)+abs(j-7) == 3:
                return 3
            if a+abs(j-7) <= 1:
                return 4
        if a == half-1 or j in (0, rows-1):
            return 3
        if a == half-2 or j == rows-2:
            return 0 if p.foot == "runner" else 1
        return 4 if p.foot == "runner" and a == 0 else 2

    carved_panel(b, 2*half, rows, surface, finish, 1)
    if not bench and not b.retro and f not in ("block","step"):
        x, y, z = surface(half, rows-3)[0]
        if p.foot == "runner":
            for s in (-1,1):
                b.beam((x,y-.08,z), (s*.11,y+.029,z+.018), .026, .061, 4)
        else:
            b.gem((x,y,z+.04),(.31,.40,.105),3,4)
            b.gem((x,y,z+.078),(.15,.22,.077),4,4)


def _seat(b, d, width, depth, h, bench):
    n = 4 if b.retro else 8
    def surface(i, j):
        u, v = 2*i/n-1, 1-2*j/n
        # Turn the front corners under, preserving a broad bearing face.
        x = width*u*(1-.075*v**6)
        z = depth*v*(1-.065*u**6)
        shape = (1-u*u)*(1-v*v)
        top = h+.06 + (.05 if not bench else -.06)*shape
        if 0 < i < n and 0 < j < n:
            top += .03
        return (x,top,z), (x,h-.09,z)
    def finish(i,j):
        if j in (0,n-1) or i in (0,n-1):
            return 1
        return 2 if bench or d.frame in ("split","piston","truss") else 4
    carved_panel(b, n, n, surface, finish, 3)


def _frame(b, d, p, width, depth, h, bench):
    """Load path from rear shoulder through the elbow rail into a paired foot."""
    f = d.frame
    rise = .76 if bench else 1
    for s in (-1,1):
        x = s*.87*width
        # A side elevation with an integral hand rest. Hollow out the inside
        # for arm clearance and cut the ground stroke to form separated feet.
        n = 5 if b.retro else 10
        m = 4 if b.retro else 8
        def surface(i,j):
            t = i/n
            z = depth*(.88 - t*1.80)
            if j <= m//2:
                y = (h-.025)*j/(m//2)
                lift = sin(pi*j/(m//2))
                if p.foot == "cabriole":
                    z += .12*lift*(2*t-1)
                elif p.foot == "wing":
                    z += .12*(1-j/(m//2))*(1-2*t)
            else:
                y = h-.025 + (j-m//2)/(m//2)*(.025+rise*_sample(p.arm,1-t))
            wide = .088*d.thickness
            if j in (0,m) or j == m//2:
                wide *= 1.3
            lean = s*.068*sin(t*pi)*max(0,2*j/m-1)
            return (x+lean+wide,y,z), (x+lean-wide,y,z)

        def finish(i,j):
            t = (i+.5)/n
            if j < m//2:
                if p.foot == "runner":
                    if j in (1,2) and .19 < t < .81 and abs(i-j-2) > 1:
                        return None
                elif p.foot == "arch":
                    if .2 < t < .8 and j < (m//2-1)*(1-abs(t-.5)):
                        return None
                elif .2 < t < .8 and j < m//2-1:
                    return None
            elif m//2 < j < m-1 and .2 < t < .82:
                if p.foot != "runner" or abs(t-.5) > .11:
                    return None
            if j in (0,m-1):
                return 3
            if j == m//2:
                return 0
            return 1
        carved_panel(b, n, m, surface, finish, 3 if p.foot != "runner" else 0)
        if not b.retro:
            for t in (.12, .83):
                y = h + rise*_sample(p.arm,1-t) - .08
                z = depth*(.88-1.80*t)
                b.rod((x,y,z), (x+s*.151,y,z), .048, 4, 6)


def seating(b, d, bench=False):
    p = _PATTERNS[d.frame]
    w = (1.36 if bench else .72)*d.spread
    depth, h = (.47,.56) if bench else (.69,.71)
    _seat(b, d, w, depth, h, bench)
    _back(b, d, p, w, depth, h-.04, bench)
    _frame(b, d, p, w, depth, h, bench)
