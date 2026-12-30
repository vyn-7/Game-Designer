"""Continuous sheet construction for roof tiles, arch mouldings and turbine blades."""
from math import cos, dist, pi, sin, sqrt, tau


def mill_course(b, y, profile, finishes, sides):
    """Turn a closed rail or gallery section with a true inner wall.

    Split the chart into stave widths. This gives a narrow moulding the
    same texel aspect as the walkable face of the gallery.
    """
    lengths = [0.]
    for p, q in zip(profile, profile[1:]+profile[:1]):
        lengths.append(lengths[-1]+dist(p, q))
    width = 2 * max(r for r, _ in profile) * sin(pi/sides)
    span = max(width, lengths[-1])
    rings = [[(r*cos(tau*j/sides), y+h, r*sin(tau*j/sides)) for j in range(sides)]
             for r, h in profile]
    for i, (lower, upper) in enumerate(zip(rings, rings[1:]+rings[:1])):
        v, w = lengths[i]/span, lengths[i+1]/span
        u = width/span
        for j in range(sides):
            b._face((lower[j-1],upper[j-1],upper[j],lower[j]), finishes[i],
                    ((0,v),(0,w),(u,w),(u,v)))


def shell(b, rows, offset, finish, edge=3):
    """Close a sampled surface with reveals and a backing. UVs span the entire patch.

    Rows follow the U direction. Points within each row follow V. Twisted panels
    need distinct normals on either side of the diagonal of each quad.
    """
    m, n = len(rows)-1, len(rows[0])-1
    back = [[(x+offset[0],y+offset[1],z+offset[2]) for x,y,z in row] for row in rows]
    for i in range(m):
        for j in range(n):
            a, c = (i/m, j/n), ((i+1)/m, (j+1)/n)
            d, f = (c[0], a[1]), (a[0], c[1])
            for grid, color, outer in ((rows, finish(i,j), True), (back, 0, False)):
                p, q = grid[i][j], grid[i+1][j]
                r, t = grid[i+1][j+1], grid[i][j+1]
                if outer:
                    b._face((p,q,r), color, (a,d,c))
                    b._face((p,r,t), color, (a,c,f))
                else:
                    b._face((p,r,q), color, (a,c,d))
                    b._face((p,t,r), color, (a,f,c))
    rim = ([(i,0) for i in range(m)] + [(m,j) for j in range(n)]
           + [(i,n) for i in range(m,0,-1)] + [(0,j) for j in range(n,0,-1)])
    for k,(i,j) in enumerate(rim):
        u,v = rim[k-1]
        b._face((rows[u][v],back[u][v],back[i][j],rows[i][j]), edge)


def roof(b, y, half, depth, z, controls, *, mill=False):
    """Sample a continuous sweep. The roof plan and transverse section vary independently."""
    style = b.style
    eastern = style in ("mythic_eastern", "anime_action")
    stepped = style in ("voxel_craft", "pixel_3d_hd2d")
    metal = style in ("realistic_industrial", "mecha_scifi", "cyberpunk_neon")
    membrane = style == "desert_nomad"
    # Abrupt risers need a little horizontal run to keep the eave reveal closed.
    profile = []
    for x, rise in controls:
        if profile and x == profile[-1][0]:
            profile[-1] = (x-.019, profile[-1][1])
        profile.append((x, rise))
    if style == "cel_cartoon":
        profile = [(u/8, .55*sqrt(1-(u/8.1)**2)) for u in range(9)]
    if style == "realistic_industrial":
        profile = [(0,.37),(.22,.365),(.46,.329),(.65,.274),(.82,.188),(.94,.095),(1,0)]
    if style == "dark_fantasy":
        profile = [(0,1.04),(.23,.66),(.52,.32),(.78,.093),(1,.028)]
    if style == "medieval_fantasy":
        profile = [(0,.81),(.32,.51),(.56,.32),(.71,.11),(1,.01)]
    if style == "desert_nomad":
        profile = [(u/7, .36-.68*(u/7)+.55*(u/7)**2) for u in range(8)]

    def sample(u):
        for (a, h), (c, t) in zip(profile, profile[1:]):
            if u <= c:
                return h+(u-a)*(t-h)/(c-a)
        return profile[-1][1]

    def point(u, v, lift=0):
        t = abs(u)
        x, h, d = u, sample(t), v
        if eastern:
            # Flared hip corners, bell-cast eaves, and an upturned ridge.
            h += (.30*t**3 + .075*(1-t)**4)*abs(v)**3
            x *= .93+.11*v*v
            d *= .84+.18*t
        elif membrane:
            h += .19*(v*v-1)*t-.035*sin(pi*t)
            d *= 1-.09*sin(pi*t)
        elif style == "retro_psx_horror":
            h += .062*u*v-.044*u
        elif style == "stylized_adventure":
            h += .08*v*v-.035*sin(pi*t)
            d *= 1+.07*t
        elif style == "cyberpunk_neon":
            d += .19*u
        elif style == "mecha_scifi":
            d *= 1-.25*max(0, (t-.7)/.3)
        return (half*x, y+.075+half*h+lift, z+d*depth*.5)

    # Raised seam and half-round tile courses run down both slopes.
    count = 4 if b.retro else 6 if stepped or membrane else 8
    corrugated = metal or eastern or style == "medieval_fantasy"
    stations = [-p[0] for p in reversed(profile[1:])] + [p[0] for p in profile]
    def row(u):
        return [point(u, 1-2*j/count, (.022 if j%2 else 0) if corrugated else 0)
                for j in range(count+1)]
    shell(b, [row(u) for u in stations], (0,-.119,0),
          lambda i,j: (2 if j%2 else 5) if membrane else (1 if metal and i%3 == 0 else 2))
    # The bottom chord carries the roof to the posts. Two trusses sit inside
    # the gables so the front ornamentation follows the true roof silhouette.
    b.beam((-.91*half,y,z),(.91*half,y,z),.15,.77*depth,0)
    for v in (-.60,.60):
        start = point(0,v,-.063)
        b.beam((0,y,start[2]), start, .11,.11,1)
        for s in (-1,1):
            base = (s*half*.71,y,start[2])
            b.beam(base,start,.089,.10,1)
            a = point(s*.65,v,-.06)
            if abs(a[1]-y) > .07:
                b.beam((s*.37*half,y,start[2]),a,.08,.08,3)
    if not b.retro:
        for v in (-1,1):
            for x1,x2 in zip(stations, stations[1:]):
                b.beam(point(x1,v,-.02),point(x2,v,-.02),.125,.10,3)
    if corrugated or membrane:
        for j in range(1,count,2):
            v = 1-2*j/count
            for x1,x2 in zip(stations,stations[1:]):
                b.beam(point(x1,v,.025),point(x2,v,.025),.048,.061,3 if metal or membrane else 1)
    if eastern:
        for s in (-1,1):
            for v in (-1,1):
                tip = point(s,v)
                b.rod(point(s*.9,v*.85),tip,.058,3,6,.104)
                x,h,d = tip
                b.rod(tip,(x,h-.35,d),.021,3,6)
                b.gem((x,h-.43,d),(.16,.27,.16),4)
    if metal or b.retro:
        for s in (-1,1):
            b.beam(point(.11*s,1,.02),point(.44*s,1,.02),.055,.13,4)
        if style != "cyberpunk_neon":
            # Project the exhaust collar through the crown and into the deck.
            b.lathe((0,y, z), [(.23,0),(.22,half*profile[0][1]+.15),
                    (.27,half*profile[0][1]+.20),(.27,half*profile[0][1]+.25),
                    (.18,half*profile[0][1]+.25),(.18,half*profile[0][1]+.15)],0,8)
    else:
        if mill:
            b.rod(point(0,-1),point(0,1),.083,3,8)
            # Plank gables behind the verge boards, with an open louvred vent.
            for v in (-.9,.9):
                for i in range(-6,7):
                    u = i/7.3
                    x, h, d = point(u,v)
                    sill = y+.50 if abs(i)<2 else y
                    b.beam((x,sill,d),(x,h-.025,d),half*.132,.08,1)
                for i in range(3):
                    level = y+.13+.13*i
                    b.beam((-.29,level,d),(.29,level,d),.065,.126,3)
                for side in (-1,1):
                    b.beam((side*.28,y,d),(side*.28,y+.55,d),.065,.12,2)
        else:
            for i in range(4):
                b.rod(point(0,-1+i*.5),point(0,-.5+i*.5),.083,3,6)
        if style in ("medieval_fantasy","stylized_adventure","pixel_3d_hd2d"):
            x,h,d = point(-.52,-.44)
            b.lathe((x,y,d),[(.23,0),(.23,h-y+.38),(.28,h-y+.4),(.28,h-y+.53),
                             (.18,h-y+.53),(.18,h-y+.40)],1,4)
        elif not membrane:
            b.gem(point(0,1),(.30,.40,.19),4)


def arch(b, x, y, z, half, rise, depth, width, color=3):
    """Hollow archivolt with a continuous soffit and a recessed second moulding."""
    style = b.style
    if style in ("realistic_industrial","mecha_scifi","retro_psx_horror","cyberpunk_neon"):
        shoulder = .74 if style == "realistic_industrial" else .47
        path = [(1,0), (shoulder,1), (0,1)]
    elif style in ("medieval_fantasy", "dark_fantasy"):
        path = [(1-(j/6)**2, (j/6)*(1.45-.45*j/6)) for j in range(7)]
    elif style in ("pixel_3d_hd2d", "voxel_craft"):
        path = [(1,0), (.98,.50), (.57,.52), (.55,.98), (0,1)]
    elif style == "desert_nomad":
        path = [(.84,0),(.99,.29),(.98,.48),(.87,.63),(.47,.86),(0,1)]
    else:
        path = [(cos(i*pi/14),sin(i*pi/14)) for i in range(8)]
    arc = [(-u,v) for u,v in path[:-1]] + path[::-1]
    for radius, w, front, thick, finish in ((half,width,z,depth,color),(half-width,.038,z-.025,depth*.81,1)):
        rows = [[(x+u*(radius-t),y+v*(rise+radius-half-t),front) for t in (w,0)]
                for u,v in arc]
        shell(b,rows,(0,0,-thick),lambda i,j: finish if i%2 else color)
