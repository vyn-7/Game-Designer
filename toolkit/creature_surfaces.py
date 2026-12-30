"""Anatomical sections with continuous contour normals and a cylindrical UV seam."""

from math import atan2, cos, sin, tau

from .mesh_workshop import _cross, _sub, _unit


def _surface(b, rings, paint, smooth, *, wraps=1):
    """Join successive anatomical rings, averaging only across the curved surface.

    Split corners at changes of pigment and the UV seam without introducing a
    lighting seam. Ends have separate planar UVs and hard normals.
    """
    n = len(rings[0])
    m = b.mesh
    faces = []
    normals = {}
    for k in range(len(rings)-1):
        for j in range(n):
            quad = ((k,j), (k,j+1), (k+1,j+1), (k+1,j))
            color = paint(k, tau*(j+.5)/n) if callable(paint) else paint
            for corners in (quad[:3], (quad[0], quad[2], quad[3])):
                a, c, d = (rings[i][l%n] for i,l in corners)
                normal = _unit(_cross(_sub(c, a), _sub(d, a)))
                faces.append((corners, color, normal))
                if smooth:
                    for i, l in corners:
                        acc = normals.setdefault((i,l%n), [0., 0., 0.])
                        for axis in range(3):
                            acc[axis] += normal[axis]
    if smooth:
        normals = {p: _unit(v) for p,v in normals.items()}
    vertices = {}
    # Flared collars are much wider than tall. Repeat complete leaf panels
    # across the atlas and allow the hem its actual share of the chart.
    v_coord = [i/(len(rings)-1) for i in range(len(rings))]
    if wraps != 1:
        from math import dist
        v_coord = [0.]
        for lower, upper in zip(rings, rings[1:]):
            v_coord.append(v_coord[-1]+sum(dist(a,c) for a,c in zip(lower, upper))/n)
        v_coord = [v/v_coord[-1] for v in v_coord]
    for corners, color, face_normal in faces:
        # Place the UV cut on the back, leaving the face and breast continuous.
        start = min(j for _,j in corners)
        columns = n//wraps
        first = (start + n//2) % columns
        ids = []
        for i, j in corners:
            normal = normals.get((i,j%n), face_normal)
            # Retain a hard crease at tight bends in the path.
            if sum(x*y for x,y in zip(normal,face_normal)) < .25:
                normal = face_normal
            column = first + j - start
            key = i,j%n,column,color,normal
            if key not in vertices:
                vertices[key] = m.add_vertex(rings[i][j%n],normal,(column/columns,v_coord[i]))
                m.colors.append(b.palette[color])
            ids.append(vertices[key])
        t_idx = len(m.indices) // 3
        m.add_tri(*ids)
        b._record_tris(t_idx, t_idx + 1)
    for end, row in ((0, rings[0]), (len(rings)-2, rings[-1])):
        center = tuple(sum(axis)/n for axis in zip(*row))
        uv = [(.5+.49*sin(tau*j/n), .5+.49*cos(tau*j/n)) for j in range(n)]
        for j in range(n):
            a, c = (j-1,j) if row is rings[-1] else (j,j-1)
            color = paint(end, tau*(j-.5)/n) if callable(paint) else paint
            b._face((center,row[a],row[c]),color,((.5,.5),uv[a],uv[c]))


def sections(b, profile, color, sides, *, deform=None, front=False, stepped=False, smooth=True, wraps=1):
    """Loft (height, center X, center Z, radius X, radius Z) control rows.

    With front=True, height runs toward the viewer and center Z becomes center Y.
    Pixel cuts insert short, near-horizontal landings between contour changes.
    """
    pixel = b.style in ("pixel_3d_hd2d", "voxel_craft")
    armored = b.style in ("mecha_scifi", "cyberpunk_neon")
    power = .22 if pixel else .60 if armored else 1.
    rings = []
    band_map = []
    for i,(h,x,z,w,d) in enumerate(profile):
        row = []
        for j in range(sides):
            a = tau*j/sides
            sx, cz = sin(a), cos(a)
            u = 0 if abs(sx)<1e-9 else sx*abs(sx)**(power-1)
            v = 0 if abs(cz)<1e-9 else cz*abs(cz)**(power-1)
            dx, dz = w*u, d*v
            if deform:
                dx, dz = deform(i, sx, cz, dx, dz)
            row.append((x+dx,z-dz,h) if front else (x+dx,h,z+dz))
        if pixel and stepped and i and not front:
            prev = rings[-1]
            rise = h-profile[i-1][0]
            rings.append([(a, h-rise*.54, c) for a,_,c in prev])
            rings.append([(a, h-rise*.46, c) for a,_,c in row])
            band_map.extend([i-1,i-1])
        rings.append(row)
        if i:
            band_map.append(i-1)
    paint = (lambda k,a: color(band_map[k],a)) if callable(color) else color
    _surface(b, rings, paint, smooth and not (pixel or b.retro or b.style=="lowpoly_vibrant"), wraps=wraps)


def curl(b, path, radius, color, sides):
    """Sweep a tapered brush or limb along a nonvertical path in the XY plane."""
    rings = []
    for i,(x,y,z) in enumerate(path):
        dx,dy,_ = _sub(path[min(i+1,len(path)-1)], path[max(i-1,0)])
        ux,uy,_ = _unit((dy,-dx,0))
        r = radius[i]
        rings.append([(x+ux*r*sin(tau*j/sides), y+uy*r*sin(tau*j/sides), z+r*cos(tau*j/sides))
                      for j in range(sides)])
    _surface(b, rings, color, b.style not in ("pixel_3d_hd2d", "voxel_craft","lowpoly_vibrant","retro_psx_horror"))


# Torso stature, skull breadth, snout length, ear rake, and wing/brush fan.
_BODY = {
    "realistic_industrial": (1.18,.89,1.08,.07,.78),
    "anime_action": (.93,1.09,.89,.30,1.19),
    "dark_fantasy": (1.24,.88,1.10,.18,1.23),
    "cyberpunk_neon": (.98,.94,1.07,.41,.95),
    "stylized_adventure": (.94,1.06,.95,.10,1.02),
    "lowpoly_vibrant": (.90,1.04,.92,.27,1.14),
    "retro_psx_horror": (1.18,.81,1.29,.13,.88),
    "voxel_craft": (.89,.98,.94,.08,.86),
    "mecha_scifi": (1.12,1.02,1.16,.25,.91),
    "cel_cartoon": (.75,1.21,.75,.24,1.30),
    "pixel_3d_hd2d": (.83,1.07,.85,.15,1.13),
    "medieval_fantasy": (1.07,1.01,1.04,.03,.97),
    "mythic_eastern": (1.06,.95,.94,.32,1.24),
    "desert_nomad": (.88,.92,1.12,.47,.87),
}


def _eye(b, x, y, z, radius, side, n, owl):
    """Convex cornea, outlined iris and catchlight, tilted toward the temple."""
    r = radius
    def eyelid(k, u, v, dx, dy):
        slope = .04 if owl else .25
        return dx, dy - side*dx*slope
    sections(b, [(z-r*.89,x,y,r*.85,r*.85), (z,x,y,r,r*.92),
                 (z+r*.16,x,y,r*.81,r*.81), (z+r*.26,x,y,r*.51,r*.58),
                 (z+r*.31,x,y,r*.14,r*.19)], lambda k,a:(0,0,4,0)[k], n,
             front=True, deform=eyelid)
    b.gem((x-r*.21,y+r*.29,z+r*.27),(.31*r,.31*r,.14*r),5,4)


def _brush(b, lift, fan, n):
    # Weight falls away from the hips and curls toward the ear at the tip.
    if b.style == "stylized_adventure":
        # A heavy brush resting on the ground, curled around the forepaws.
        sections(b, [(-.53,.12,.42,.16,.16),(-.38,.49,.38,.25,.22),
                     (-.16,.77,.37,.26,.28),(.14,.87,.35,.31,.32),
                     (.47,.82,.37,.33,.33),(.72,.63,.37,.32,.32),
                     (.87,.38,.39,.29,.28),(1.00,.14,.45,.18,.21),
                     (1.045,-.13,.53,.026,.025)],
                 lambda k,a: 5 if k >= 5+.45*cos(4*a) else 2, n, front=True)
        return
    if b.style == "anime_action":
        # Split flame with an open hook and short, swept-back barbs.
        curl(b, [(.1,.43,-.45),(.61,.34,-.44),(1.05,.47,-.36),
                 (1.32,.86,-.31),(1.33,1.23,-.29),(1.14,1.60,-.3),
                 (1.03,1.90,-.29),(1.08,2.19,-.32),(1.36,2.51,-.29)],
             [.15,.26,.36,.39,.31,.23,.14,.084,.012],
             lambda k,a: (2,2,2,2,3,3,5,5)[k], n)
        for x,y,s in ((1.34,.87,1),(.96,.50,-1)):
            curl(b,[(x,y,-.3),(x+.25*s,y+.33,-.29),(x+.32*s,y+.64,-.27),
                    (x+.24*s,y+.92,-.27)], [.16,.18,.09,.009], lambda k,a: (2,3,5)[k], n)
        return
    path = [(.02,.44,-.48),(.40,.35,-.60),(.78,.37,-.64),(.98,.51,-.57),
            (1.16,.79,-.42),(1.27,1.12,-.34),(1.27,1.39,-.29),
            (1.16,1.63,-.22),(.94,1.92,-.18)]
    if b.retro:
        path = path[::2]
    radii = [.135,.18,.22,.28,.33,.34,.27,.17,.014]
    if b.retro:
        radii = radii[::2]
    count = 3 if b.style == "mythic_eastern" else 1
    for plume in range(count):
        points = [(x*(1+.13*plume)*(-1 if plume==1 else 1),
                   y*lift*(1-.19*plume),z-.19*plume) for x,y,z in path]
        widths = [r*(1-.18*plume)*fan**.5 for r in radii]
        curl(b, points, widths, lambda k,a: 5 if k >= (len(points)-1)*.69+.33*cos(a*3) else 2, n)


def fox(b, reach, motif, headpiece):
    stature, width, snout, rake, fan = _BODY[b.style]
    forest = b.style == "stylized_adventure"
    dy = 1.06*(stature-1)
    n = 8 if b.retro else 12 if b.sides<=6 or b.style=="pixel_3d_hd2d" else 24
    # The seated haunches flow into the rib cage, ruff, jaw and forehead.
    trunk = [(0,0,-.20,.38,.45),(.15,0,-.19,.54,.55),(.39,0,-.16,.55,.56),
             (.66,0,-.10,.43,.49),(.91,0,.025,.38,.42),(1.10,0,.08,.44,.43),
             (1.20,0,.13,.35,.34),(1.275,0,.155,.38,.39),
             (1.34,0,.16,.53,.44),(1.45,0,.145,.64,.48),
             (1.56,0,.14,.61,.51),(1.72,0,.12,.58,.51),
             (1.87,0,.105,.51,.44),(1.99,0,.09,.33,.29),(2.04,0,.08,.12,.14)]
    def contour(k,u,v,x,z):
        if k in (7,8,9,10,11):
            z += max(v,0)**8 * snout * (.16,.32,.29,.09,.01)[k-7]
            x += (.05 if k==8 else .12 if k==9 else 0)*u**7
        if k in (1,2,3):
            z += .085*u*u
        return x,z
    def fur(k,a):
        if forest and k >= 9:
            # Cream blaze follows the taper from the bridge to the brow.
            if cos(a) > .96 and k < 12:
                return 5
            if k == 10 and .49 < abs(sin(a)) < .67 and cos(a) > 0:
                return 1
        if k < 6:
            return 5 if cos(a) > (.95,.91,.81,.69,.61,.70)[k] else 1
        if k <= 8 and cos(a) > .035:
            return 5
        if k == 9 and abs(sin(a)) > .87:
            return 5
        return 2
    trunk = [(y+dy*min(1,y/1.22), x,z,w*(width if y>1.2 else 1),d) for y,x,z,w,d in trunk]
    # Split the shoulder and head around the pivot hidden by the mantle.
    sections(b, trunk[:7], fur, n, deform=contour, stepped=True)
    if forest:
        # Seat the head inside the shoulder. An inset, rounded neck clears
        # the edge of the collar throughout the pitch and yaw of the idle.
        neck = trunk[6][0]
        trunk[6] = (neck-.105,0,.13,.275,.272)
        # Scalloped leaf mantle and a fluted lantern pendant.
        def scallop(k, u, v, x, z):
            spread = 1 + (.14 if k < 2 else .025) * cos(8*atan2(u,v))
            return x*spread, z*spread
        sections(b,[(.87,0,.06,.54,.51),(.92,0,.06,.55,.51),
                    (1.04,0,.10,.48,.45),(1.14,0,.13,.40,.37),
                    (1.17,0,.14,.36,.36)],
                 lambda k,a: 3 if k in (0,3) else 2, 48, deform=scallop, wraps=8)
        sections(b,[(.59,0,.70,.046,.046),(.63,0,.70,.065,.065),
                    (.655,0,.70,.112,.11),(.692,0,.70,.114,.114),
                    (.756,0,.70,.151,.151),(.848,0,.70,.124,.124),
                    (.875,0,.70,.14,.14),(.902,0,.70,.139,.139),
                    (.95,0,.68,.056,.062),(.998,0,.64,.048,.055)],
                 lambda k,a: 3 if k not in (3,4) or cos(6*a)>.65 else 4, 24)
        # Two laces converge at the lantern cap.
        for s in (-1,1):
            curl(b,[(.29*s,1.095,.389),(.20*s,1.052,.516),(.095*s,1.02,.581),
                    (.025*s,.952,.664)], [.027,.024,.023,.031], 3, 6)
    for s in (-1,1):
        x = .22*s
        leg = [(0,x,.53,.152,.236),(.085,x,.55,.158,.22),(.15,x,.49,.129,.149),
               (.26,x,.42,.103,.11),(.47*stature,x,.37,.108,.13),
               (.75*stature,x,.29,.14,.163),(.97*stature,x,.16,.166,.16)]
        sections(b,leg,lambda k,a: (5,5,0,1,1,1)[k],4 if b.retro else 8)
        if not b.retro:
            for toe in (-1,0,1):
                sections(b,[(0,x+.088*toe,.69,.038,.079),
                            (.064,x+.088*toe,.68,.051,.097),
                            (.11,x+.088*toe,.645,.036,.058)],5,5)
    with b.part("head", pivot=(0.0, neck if forest else trunk[6][0], trunk[6][2])):
        sections(b, trunk[6:], lambda k, a: fur(k + 6, a), n,
                 deform=lambda k, u, v, x, z: contour(k + 6, u, v, x, z), stepped=True)
        sections(b, [(.55+.25*snout,0,1.412+dy,.107,.055),
                     (.624+.305*snout,0,1.411+dy,.107,.062),
                     (.649+.305*snout,0,1.403+dy,.063,.035)],0,6,front=True)
        for s in (-1,1):
            if forest:
                # Two swept tufts continue the cheek plane below the ear.
                for y, tip, lift in ((1.465,.80,.14),(1.38,.736,.028)):
                    y += dy
                    curl(b,[(s*.49,y,.25),(s*.59,y,.24),(s*.67,y+.036,.20),
                            (s*tip,y+lift,.115)], [.075,.096,.068,.008], 5, 8)
                curl(b,[(s*.166,1.736+dy,.615),(s*.263,1.775+dy,.56),
                        (s*.365,1.79+dy,.476)], [.012,.041,.01], 5, 8)
            if b.style == "anime_action":
                for j, (rise, flare) in enumerate(((.32,.50),(.08,.43),(-.15,.32))):
                    y = 1.55+dy-.093*j
                    curl(b,[(.48*s,y,.30),(.62*s,y+.02,.25),
                            ((.56+.61*flare)*s,y+.47*rise,.18),((.56+flare)*s,y+rise,.08)],
                         [.092,.123,.070,.006], 2 if j == 0 else 5, 8)
                curl(b,[(.16*s,1.70+dy,.621),(.32*s,1.78+dy,.57),(.50*s,1.86+dy,.42)],
                     [.009,.048,.006], 5, 8)
            ear = .40*s*width
            H = reach * (.94 if b.style == "desert_nomad" else .67)
            sections(b, [(1.76+dy,ear,.09,.24,.24),
                         (1.91+dy,ear+s*rake*.15,.08,.245,.19),
                         (1.91+dy+.43*H,ear+s*rake*.48,.036,.16,.12),
                         (1.91+dy+.84*H,ear+s*rake*.89,.012,.065,.055),
                         (1.91+dy+H,ear+s*rake,-.04,.014,.014)],
                     lambda k,a: 3 if cos(a)>.56 and k in (1,2) else 0 if k==3 else 2,
                     6 if b.retro else 12,stepped=True)
            _eye(b, .265*s*width,1.63+dy,.749 if b.style in ("pixel_3d_hd2d","voxel_craft") else .618,.103*(1.05 if b.retro else width),s,
                 6 if b.retro else 12,False)
        headpiece(b,2.018+dy,.10,.48*width,motif)
    with b.part("tail", pivot=(0.0, 0.44, -0.46)):
        _brush(b, (.86+.14*stature)*(.72+.28*reach), fan, n//2)


def owl(b, reach, motif, headpiece):
    stature, width, _, rake, fan = _BODY[b.style]
    dy = 1.10*(stature-1)
    n = 8 if b.retro else 12 if b.sides<=6 or b.style=="pixel_3d_hd2d" else 20
    body = [(.115,0,-.09,.26,.30),(.265,0,-.11,.46,.445),(.49,0,-.08,.54,.515),
            (.79,0,-.035,.585,.55),(1.035,0,0,.565,.49),(1.22,0,.042,.48,.438),
            (1.29,0,.064,.57,.49),(1.45,0,.055,.69,.555),(1.70,0,.042,.735,.572),
            (1.885,0,.011,.67,.52),(2.01,0,-.024,.465,.36),(2.06,0,-.04,.21,.18)]
    def paint(k,a):
        if k < 5:
            return 5 if cos(a)>.55 else 1
        return 2
    body = [(y+dy*min(1,y/1.24),x,z,w*(width if y>1.25 else 1),d) for y,x,z,w,d in body]
    # Perched body + talons stay grounded; head turns independently & wings rustle!
    sections(b, body[:6], paint, n, stepped=True)
    for s in (-1,1):
        # Tapered primaries fold behind the shoulder and overlap on the flank.
        count = 2 if b.retro else 4 if b.style=="lowpoly_vibrant" else 5
        with b.part("wing_r" if s > 0 else "wing_l", pivot=(s * .52, 1.22 * stature, .02)):
            for j in range(count):
                t = j/(count-1)
                side = s*(.61-.17*t*t)
                z = .24-.59*t
                end = .35-.21*t
                sections(b,[(end*stature,side*fan,z-.43,.021,.041),
                            ((end+.23)*stature,side*(.80+.27*fan),z-.24,.086,.131),
                            (.87*stature,side*1.066,z-.064,.123,.166),
                            (1.17*stature,side*.865,z+.04,.132,.155),
                            (1.29*stature,side*.71,z+.035,.082,.12)],
                         lambda k,a: (3,1,2,1)[k], 4 if b.retro else 8)
        for j in ((-1,1) if b.retro else (-1,0,1)):
            x = .207*s+.095*j
            sections(b,[(0,x,.283,.037,.122),(.061,x,.274,.054,.181),
                        (.128,x,.197,.049,.126),(.23,x,.108,.046,.091)],
                     lambda k,a:0 if k==0 and cos(a)>.5 else 3,3 if b.retro else 7)
    with b.part("head", pivot=(0.0, body[5][0], body[5][2])):
        sections(b, body[5:], lambda k, a: paint(k + 5, a), n, stepped=True)
        for s in (-1,1):
            x = s*.301*width
            def mask(k,u,v,dx,dz):
                return dx, dz - s*dx*.19 - .036*abs(u)
            sections(b,[(.24,x,1.62+dy,.39*width,.36),(.45,x,1.62+dy,.386*width,.371),
                        (.568,x,1.62+dy,.34*width,.327),(.635,x,1.62+dy,.25*width,.26),
                        (.594,x,1.62+dy,.172*width,.20)],
                     lambda k,a:(1,3,5,1)[k],5 if b.retro else 16,front=True,deform=mask)
            _eye(b,x,1.63+dy,.678,.207*width,s,5 if b.retro else 14,True)
            sections(b,[(1.77+dy,.49*s*width,-.03,.19,.235),(1.94+dy,.55*s*width,-.07,.163,.21),
                        (1.97+dy+.22*reach,(.56+rake*.5)*s*width,-.135,.084,.089),
                        (1.97+dy+.40*reach,(.58+rake)*s*width,-.21,.014,.013)],1,4 if b.retro else 8)
        sections(b,[(1.20+dy,0,.79,.014,.024),(1.325+dy,0,.829,.062,.079),
                    (1.455+dy,0,.711,.118,.148),(1.545+dy,0,.596,.054,.076)],
                 lambda k,a:0 if k==0 else 3,6 if b.retro else 10)
        headpiece(b,2.048+dy,-.04,.53*width,motif)


def jelly(b, reach, motif, headpiece):
    stature, width, _, _, fan = _BODY[b.style]
    arms = 5 if b.retro else 8 if b.sides<8 else 10
    sides = 4*arms
    # The scalloped margin, radial canals and bell share one uninterrupted skin.
    profile = [(1.30,.74),(1.37,.95),(1.49,.97),(1.56,.92),
               (1.81,.855),(2.05,.71),(2.25,.43),(2.31,.15)]
    rings = []
    for i,(y,r) in enumerate(profile):
        row = []
        for j in range(sides):
            a = tau*j/sides
            scallop = cos(arms*a)
            R = width*r*(1+.06*scallop*(1-i/7))
            row.append((R*cos(a),1.3+(y-1.3)*stature-.13*scallop*max(0,1-i/3),R*sin(a)))
        rings.append(row)
    _surface(b,rings,lambda k,a: (4,3,1,2,2,2,3)[k] if k<3 or cos(arms*a)>.0 else 1,
             not (b.retro or b.style in ("voxel_craft","pixel_3d_hd2d")))
    with b.part("tentacles", pivot=(0.0, 1.38, 0.0)):
        for i in range(arms):
            a = i*tau/arms
            w = .61*width
            path = []
            steps = 6 if b.retro else 12
            for j in range(steps+1):
                t = 1-j/steps
                bend = .18*t*fan*sin(8*t+a)
                r = w+t*.13*cos(6*t+a)
                y = 1.4-t*(.84+.13*cos(a*3))*reach
                size = .095-.079*t+.044*max(0,1-abs(t-.88)*10)
                path.append((y,r*cos(a)-bend*sin(a),r*sin(a)+bend*cos(a),size,size))
            sections(b,path,lambda k,a:4 if k<2 else 3 if k==steps-1 else 1,4 if b.retro else 7)
    for s in (-1,1):
        _eye(b,s*.25*width,1.32+.455*stature,.872*width,.127*width,s,6 if b.retro else 10,True)
    headpiece(b,1.30+1.01*stature-.02,0,.68*width,motif)


def dragonfly(b, reach, motif, headpiece):
    _, width, _, rake, fan = _BODY[b.style]
    n = 5 if b.retro else 12
    tail = [(-.44-.32*i,0,1+.008*i*i,.164-.014*i,.164-.014*i) for i in range(7,-1,-1)]
    sections(b,tail+[(-.24,0,1.02,.27,.32),(.13,0,1.06,.31,.38),(.43,0,1.08,.22,.21),
                     (.62,0,1.13,.46*width,.32),(.87,0,1.13,.45*width,.29),(1.08,0,1.09,.24,.15)],
             lambda k,a: (1+k%2) if k<7 else (3,1,2,0,2,1)[k-7],n,front=True)
    for s in (-1,1):
        _eye(b,.26*s*width,1.14,1.05,.22*width,s,n,True)
        for k in (-1,1):
            span = (1.97+.31*k)*reach
            rows = []
            for t,chord in [(0,.07),(.18,.154),(.55,.29),(.79,.25),(.94,.13),(1,.026)]:
                x = s*(.11+t*span)
                y = 1.17+t*(.19+rake)+.095*sin(2.9*t)
                z = k*(.19+t*(.45+.26*fan))
                # Paired, cambered membranes with a reinforced leading spar.
                rows.append([(x,y-s*chord*.22*sin(a)+chord*.34*cos(a),
                              z+chord*cos(a)) for a in (tau*j/8 for j in range(8))])
            wname = f"wing_{'f' if k > 0 else 'r'}{'r' if s > 0 else 'l'}"
            with b.part(wname, pivot=(s * .11, 1.17, k * .19)):
                _surface(b,rows,lambda band,a: 4 if band==4 else 3 if cos(a)>.63 else 2 if band%2 else 1,not b.faceted)
        for j in range(3):
            curl(b,[(s*.19,.94,.29*j-.34),(s*.44,.66,.35*j-.36),(s*.52,.49,.43*j-.25),
                    (s*.39,.35,.47*j-.12)],[.048,.046,.027,.012],0,3 if b.retro else 6)
    headpiece(b,1.40,.68,.51*width,motif)


def scarab(b, reach, motif, headpiece):
    _, width, _, rake, _ = _BODY[b.style]
    n = 5 if b.retro else 14
    sections(b,[(-1.12,0,.66,.25,.19),(-.84,0,.62,.57,.28),(-.36,0,.60,.74,.34),
                (.30,0,.61,.72,.34),(.52,0,.65,.58,.36),(.79,0,.69,.48,.34),
                (1.11,0,.65,.29,.175)],lambda k,a:0 if k<4 else 1,n,front=True)
    for s in (-1,1):
        _eye(b,s*.24,.76,1.09,.12*width,s,n,True)
        sections(b, [(-1.19, s*.155,.78,.135,.11),(-.91,s*.31,.85,.295,.24),
                     (-.53,s*.37,.91,.35,.34),(.015,s*.39,.94,.37,.32),
                     (.36,s*.36,.92,.342,.245),(.47,s*.30,.84,.284,.18)],
                 lambda k,a:3 if k in (0,4) else 2 if sin(a)*s<.66 else 1,n,front=True)
        for k in range(3):
            z = (k-1)*.55
            path=[(s*.38,.58,z),(s*.79*reach,.52,z*1.05),(s*1.02*reach,.71,z*1.38),
                  (s*1.19*reach,.56,z*1.53),(s*1.32*reach,.123,z*1.71),(s*1.49*reach,.033,z*1.88)]
            gait = "legs_a" if (k + (0 if s < 0 else 1)) % 2 == 0 else "legs_b"
            with b.part(gait, pivot=(0.0, .58, 0.0)):
                curl(b,path,[.132,.097,.122,.078,.05,.018],
                     lambda i,a:(0,2,3,1,0)[i],5 if b.retro else 8)
        with b.part("mandible_r" if s > 0 else "mandible_l", pivot=(s * .20, .54, .86)):
            sections(b,[(.86,s*.20,.54,.105,.116),(1.18,s*.36,.49,.121,.091),
                        (1.42,s*.405,.48,.084,.063),(1.53,s*.33,.52,.069,.052),
                        (1.57+rake*.25,s*.10,.60,.009,.014)],
                     lambda i,a:1 if i<2 else 3,n,front=True)
    headpiece(b,1.012,.66,.64*width,motif)


def warden(b, reach, motif, headpiece):
    stature, width, _, rake, _ = _BODY[b.style]
    n = 6 if b.retro else 10 if b.sides<8 else 16
    # Profile narrows into an inset waist before expanding to the breastplate.
    torso = [(.56,0,0,.36,.25),(.67,0,0,.49,.32),(.745,0,0,.49,.32),
             (.78,0,0,.39,.28),(.91,0,0,.41,.28),(1.09,0,0,.60,.43),
             (1.43,0,0,.73,.39),(1.58,0,0,.55,.32),(1.61,0,0,.31,.26),
             (1.68,0,0,.31,.26),(1.7,0,.06,.41,.33),(1.82,0,.08,.46,.36),
             (1.90,0,.08,.41,.31),(2.04,0,.08,.41,.31),(2.08,0,.08,.52,.43),
             (2.22,0,.05,.45,.32),(2.30,0,.03,.32,.27)]
    color = (1,3,1,0,1,2,1,3,0,3,1,1,0,3,2,2)
    # Heavy stone legs stay firmly planted in root; torso breathes, chest core spins, arms swing!
    for s in (-1,1):
        x = s*.30*width
        sections(b,[(h*stature,x,z,w,d) for h,z,w,d in
                    [(0,.104,.253,.34),(.12,.104,.253,.34),(.23,.055,.20,.265),
                     (.245,0,.155,.175),(.349,0,.155,.175),(.404,.005,.203,.236),
                     (.53,.01,.172,.175),(.71,.005,.18,.181)]],
                 lambda k,a:(0,2,3,0,2,1,0)[k],4 if b.retro else 8,smooth=not b.faceted)
    with b.part("torso", pivot=(0.0, .68 * stature, 0.0)):
        sections(b,[(y*stature,x,z,w*width,d) for y,x,z,w,d in torso],
                 lambda k,a:color[k],n,stepped=True,smooth=not b.faceted)
        with b.part("core", pivot=(0.0, 1.24 * stature, .40)):
            sections(b,[(.24,0,1.24*stature,.315,.285),(.435,0,1.24*stature,.28,.235),
                        (.473,0,1.24*stature,.235,.20),(.415,0,1.24*stature,.20,.163),
                        (.53,0,1.24*stature,.08,.06)],
                     lambda k,a:(0,3,0,4)[k],n,front=True,smooth=not b.faceted)
        for s in (-1,1):
            _eye(b,.2*s*width,1.97*stature,.40,.083,s,4 if b.retro else 8,True)
            def arm(h,x,z,w,d):
                return (stature*(1.36+(h-1.36)*reach),s*x*width,z,w,d)
            profile = [arm(.44,1.06,.23,.18,.21),arm(.55,1.07,.22,.22,.265),
                       arm(.67,1.07,.19,.196,.24),arm(.72,1.06,.17,.17,.195),
                       arm(.75,1.06,.16,.26,.24),arm(.92,1.02,.14,.30,.26),
                       arm(1.04,1.01,.12,.198,.17),arm(1.21,.92,.04,.153,.175),
                       arm(1.24,.85,.025,.30,.31),arm(1.41,.77,.012,.361,.349),
                       arm(1.55,.714,-.01,.24,.28),arm(1.68+rake*.19,.73,0,.089,.13)]
            with b.part("arm_r" if s > 0 else "arm_l", pivot=(s * .74 * width, 1.44 * stature, 0.0)):
                sections(b,profile,lambda k,a:(1,2,0,3,1,2,0,3,2,1,3)[k],4 if b.retro else 10,smooth=not b.faceted)
                for j in range(-1,2):
                    b.beam((s*1.06*width+.107*j,(1.36-.81*reach)*stature,.43),
                           (s*1.05*width+.107*j,(1.36-.71*reach)*stature,.4),.088,.14,3)
        headpiece(b,2.26*stature,.02,.79*width,motif)
