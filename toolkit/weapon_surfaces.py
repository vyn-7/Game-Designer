"""Blade grinds, recurve laminations and articulated bow limbs."""
from math import cos, dist, hypot, pi, sin, tau

# (distance along blade, half-width, deflection) from tang to point.
_PROFILES = {
    "realistic_industrial": [(0,.39,0),(.1,.86,0),(.19,.89,0),(.23,.65,0),(.31,.87,0),(.75,.76,0),(1,.018,.14)],
    "anime_action": [(0,.36,0),(.16,1.14,-.21),(.29,.64,0),(.57,.86,.34),(.71,.50,.46),(1,.014,1.32)],
    "dark_fantasy": [(0,.45,0),(.14,.63,0),(.19,1.23,0),(.32,.59,0),(.4,.94,0),(.53,.51,0),(.66,.61,0),(1,.012,0)],
    "cyberpunk_neon": [(0,.26,0),(.11,.66,-.15),(.45,.66,-.15),(.5,.36,.15),(.71,.36,.15),(.76,.44,.23),(1,.016,.94)],
    "stylized_adventure": [(0,.31,0),(.13,.8,0),(.25,1.07,.04),(.44,1.09,.18),(.65,.81,.22),(.82,.42,.12),(1,.02,0)],
    "lowpoly_vibrant": [(0,.31,0),(.29,1.16,0),(.7,.52,0),(1,.012,0)],
    "retro_psx_horror": [(0,.42,0),(.26,.81,-.2),(.58,.52,.16),(1,.022,-.12)],
    "voxel_craft": [(0,.39,0),(.14,.39,0),(.15,1,0),(.53,1,0),(.54,.68,0),(.77,.68,0),(.78,.34,0),(1,.34,0)],
    "mecha_scifi": [(0,.38,0),(.16,1.23,0),(.24,1.23,0),(.25,.67,0),(.62,.67,0),(.71,.92,0),(1,.025,0)],
    "cel_cartoon": [(0,.3,0),(.14,1.27,0),(.31,1.12,0),(.48,.68,0),(.69,.85,0),(.84,.62,0),(1,.02,0)],
    "pixel_3d_hd2d": [(0,.25,0),(.16,.91,0),(.2,.91,0),(.21,.69,0),(.59,.69,0),(.6,.47,0),(.86,.47,0),(1,.06,0)],
    "medieval_fantasy": [(0,.34,0),(.09,.58,0),(.19,.66,0),(.49,.52,0),(.8,.29,0),(1,.013,0)],
    "mythic_eastern": [(0,.25,0),(.10,.84,-.22),(.24,.69,-.11),(.43,.81,.12),(.63,.63,.51),(.79,.4,.71),(1,.014,.88)],
    "desert_nomad": [(0,.34,0),(.21,.61,-.22),(.46,.75,-.2),(.64,.93,.06),(.77,.76,.4),(.9,.44,.99),(1,.017,1.74)],
}


def _skin(b, rings, colors):
    """Continuous wrap UVs around a swept section. Cap the two exposed ends."""
    n = len(rings[0])
    for j,(a,c) in enumerate(zip(rings,rings[1:])):
        v, w = j/(len(rings)-1), (j+1)/(len(rings)-1)
        for i in range(n):
            k = (i+1)%n
            u, r = i/n, (i+1)/n
            b._face((a[i],c[i],c[k]),colors[i],((u,v),(u,w),(r,w)))
            b._face((a[i],c[k],a[k]),colors[i],((u,v),(r,w),(r,v)))
    for row in (rings[0],rings[-1][::-1]):
        center = tuple(sum(x)/n for x in zip(*row))
        for i in range(n):
            b._face((center,row[i-1],row[i]),2)


def blade(b, x, y, length, width, lean):
    # Raised central arris, recessed channels, bevels and a bright cutting edge.
    section = [(-1,0),(-.73,.22),(-.28,.15),(0,.34),(.28,.15),(.73,.22),(1,0),
               (.73,-.22),(.28,-.15),(0,-.34),(-.28,-.15),(-.73,-.22)]
    slots = [5,2,3,3,2,5]*2
    if b.retro:
        section,slots = [(-1,0),(0,.26),(1,0),(0,-.26)], [5,2,2,5]
    rings = []
    for t,scale,bend in _PROFILES[b.style]:
        mid = x + lean*t + width*bend*(-1 if x<0 else 1)
        thick = width*(.23+.77*scale)
        rings.append([(mid+u*scale*width,y+t*length,v*thick) for u,v in section])
    _skin(b,rings,slots)


def reaper(b,c,h):
    # The concave grind follows the belly and narrows toward the outside hook.
    rings = []
    profile = _PROFILES[b.style]
    steps = 7 if b.retro else 22
    for i in range(steps+1):
        t = i/steps
        u = min(t,.999)
        a, d = next((a,d) for a,d in zip(profile,profile[1:]) if a[0]<=u<d[0])
        shape = a[1]+(d[1]-a[1])*(u-a[0])/(d[0]-a[0])
        x = -1.78*c.span*t
        y = h + (.20+c.sweep*.39)*sin(pi*t) - (.49+c.sweep)*t*t + .04
        w = (.30+.24*shape)*(1-t)**.72 + .008
        r = .083*(1-.88*t)
        # Local Y follows the spine toward -X; local X points up.
        rings.append([(x,y-w*j,r*k) for j,k in
                      [(1,0),(.68,-.50),(.25,-.7),(.12,-1),(0,-.7),(0,.7),(.12,1),(.25,.7),(.68,.5)]])
    # The blade and the spine lie in different projection planes. Keeping a
    # common scale on both avoids squeezing the grain through the hooked tip.
    span = 1.78*c.span
    colors = [5,2,1,3,3,3,1,2,5]
    for a, d in zip(rings, rings[1:]):
        for j, color in enumerate(colors):
            k = (j+1) % len(colors)
            points = a[j], d[j], d[k], a[k]
            uv = [(-x/span, .5+(z if j == 4 else y-h+.30)/span) for x,y,z in points]
            b._face(points[:3], color, uv[:3])
            b._face((points[0],points[2],points[3]), color, (uv[0],uv[2],uv[3]))
    for ring in (rings[0],rings[-1][::-1]):
        center = tuple(sum(coords)/len(ring) for coords in zip(*ring))
        for i, point in enumerate(ring):
            tri = (center, ring[i-1], point)
            b._face(tri, 2, [(.5+y-center[1], .5+z) for _,y,z in tri])


def _turned(b, path, *, yaw=0., sides=12):
    """Sweep turned fittings along a planar curve. Rows give x, y, radius, finish."""
    rings, lengths = [], [0.]
    for i, (x,y,r,_) in enumerate(path):
        prev, nxt = path[max(0,i-1)], path[min(len(path)-1,i+1)]
        dx, dy = nxt[0]-prev[0], nxt[1]-prev[1]
        tangent = hypot(dx,dy)
        if i:
            lengths.append(lengths[-1]+dist((x,y),prev[:2]))
        row = []
        for k in range(sides):
            u, v = r*cos(k*tau/sides), r*sin(k*tau/sides)
            radial = x+u*dy/tangent
            row.append((radial*cos(yaw)-v*sin(yaw), y-u*dx/tangent, radial*sin(yaw)+v*cos(yaw)))
        rings.append(row)
    circumference = tau*max(p[2] for p in path)
    span = max(circumference,lengths[-1])
    for i,(a,d) in enumerate(zip(rings,rings[1:])):
        v, w = lengths[i]/span, lengths[i+1]/span
        for j in range(sides):
            k = (j+1)%sides
            u, r = circumference*j/(span*sides), circumference*(j+1)/(span*sides)
            color = path[i+1][3]
            b._face((a[j],d[j],d[k]),color,((u,v),(u,w),(r,w)))
            b._face((a[j],d[k],a[k]),color,((u,v),(r,w),(r,v)))
    for ring, color in ((rings[0],path[0][3]),(rings[-1][::-1],path[-1][3])):
        center = tuple(sum(coords)/sides for coords in zip(*ring))
        uv = [(.5+.48*cos(i*tau/sides),.5+.48*sin(i*tau/sides)) for i in range(sides)]
        for i in range(sides):
            b._face((center,ring[i-1],ring[i]),color,((.5,.5),uv[i-1],uv[i]))


def horned_haft(b, h):
    """Fluted butt, bound grip stations, offset snath handle and curled counterhook."""
    shaft = [(0,.061,3),(.026,.087,2),(.104,.123,3),(.164,.104,2),(.216,.064,3)]
    for base in (.26,1.22):
        shaft.extend([(base-.016,.065,1),(base,.092,3),(base+.022,.092,3)])
        for i in range(5):
            y = base+.022+i*.087
            shaft.extend([(y+.012,.078,0),(y+.068,.083,2),(y+.087,.075,0)])
        shaft.extend([(base+.47,.092,3),(base+.49,.092,3),(base+.51,.065,1)])
    shaft += [(h-.46,.061,1),(h-.40,.094,3),(h-.36,.094,0),
              (h-.20,.118,2),(h-.15,.149,3),(h-.05,.149,2),(h+.046,.075,3)]
    _turned(b, [(0,y,r,slot) for y,r,slot in shaft])
    # The off-hand grip rises out of the blade plane, leaving room for knuckles.
    _turned(b, [(0,1.07,.082,3),(.08,1.06,.083,3),(.14,1.04,.060,1),
                (.18,1.04,.075,3),(.23,1.05,.061,0),(.46,1.135,.055,2),
                (.50,1.16,.072,3),(.54,1.20,.065,1),(.56,1.23,.041,3)], yaw=-.86)
    _turned(b, [(0,h-.12,.147,3),(.12,h-.115,.156,3),(.22,h-.095,.13,2),
                (.29,h-.067,.142,3),(.36,h-.018,.109,1),(.43,h+.066,.105,2),
                (.478,h+.16,.079,3),(.49,h+.265,.06,5),(.46,h+.39,.037,5),(.37,h+.52,.004,5)])


def limb(b,c,point,cross):
    """Vary camber and section thickness continuously, including the recurved tips."""
    mechanical = b.style in ("mecha_scifi","cyberpunk_neon","realistic_industrial")
    start = .02 if cross else .25
    sweep = c.sweep
    def path(t):
        bend = (.22+sweep)*(.5-.5*cos(pi*t)) - .14*sin(2*pi*t) - .13*t**9
        if mechanical:
            bend = max(0,t-.23)*(.48+sweep) - max(0,t-.77)*1.25
        elif b.style == "mythic_eastern":
            bend += .16*sin(pi*t*2.6)
        elif b.style in ("pixel_3d_hd2d","voxel_craft"):
            bend = round(bend*9)/9
        return point(start+t*(1.27-start),bend)

    rings = []
    steps = 7 if b.retro else 16
    for i in range(steps+1):
        t = i/steps
        x,y,_ = path(t)
        x0,y0,_ = path(max(0,t-.02))
        x1,y1,_ = path(min(1,t+.02))
        length = hypot(x1-x0,y1-y0)
        r = (.1-.062*t+.023*sin(3*pi*t))*c.weight
        u,v = r*(y1-y0)/length, r*(x0-x1)/length
        section = [(-1,-.66),(-.68,-1),(.68,-1),(1,-.66),(1,.66),(.68,1),(-.68,1),(-1,.66)]
        if b.retro:
            section = [(-1,-1),(1,-1),(1,1),(-1,1)]
        rings.append([(x+u*a,y+v*a,r*z) for a,z in section])
    _skin(b,rings, [3,1,3,2,3,1,3,2] if not b.retro else [1,3,1,2])
    if mechanical:
        p = path(.89)
        b.ring(p,.103,.027,3,'z',12)
        b.rod((*p[:2],-.101),(*p[:2],.101),.042,4,6)
    return path(.58), path(1)
