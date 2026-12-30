"""Fitted helmet shells, visor contours, articulated neck guards and swept crests."""
from math import copysign, cos, dist, pi, sin, tau

# Meridian count, skull width, depth, crown height and cross-section exponent.
_CUTS = {
    "realistic_industrial": (36, .76, .84, .67, .87),
    "dark_fantasy": (32, .69, .78, .93, 1.0),
    "medieval_fantasy": (36, .70, .85, .78, 1.0),
    "mythic_eastern": (32, .78, .83, .59, 1.0),
    "anime_action": (24, .67, .81, .74, .87),
    "cyberpunk_neon": (32, .71, .86, .59, .72),
    "mecha_scifi": (24, .81, .79, .63, .56),
    "retro_psx_horror": (12, .64, .81, .68, .87),
    "desert_nomad": (32, .67, .79, .78, 1.0),
    "cel_cartoon": (28, .86, .87, .83, 1.0),
    "stylized_adventure": (30, .81, .85, .72, 1.0),
    "lowpoly_vibrant": (14, .73, .80, .84, .89),
    "voxel_craft": (8, .76, .81, .59, .28),
    "pixel_3d_hd2d": (16, .70, .76, .69, .61),
}


def _band(b, rows, colors, vents=False):
    """Map the sweep to U. Split twisted patches on the diagonal for accurate normals."""
    for j, (lo, hi) in enumerate(zip(rows, rows[1:])):
        for i in range(len(lo)-1):
            u, v = i/(len(lo)-1), (i+1)/(len(lo)-1)
            t, w = j/(len(rows)-1), (j+1)/(len(rows)-1)
            if vents and j == 3 and .5 < abs(i+.5-(len(lo)-1)/2) < 6:
                # Recessed breaths with a narrow bevel and visible inner walls.
                edge = [lo[i],lo[i+1],hi[i+1],hi[i]]
                center = tuple(sum(coords)/4 for coords in zip(*edge))
                hole = [tuple(c+(v-c)*f for v,c,f in zip(p,center,(.46,.77,.46))) for p in edge]
                back = [(x*.93,y,z*.93) for x,y,z in hole]
                for k in range(4):
                    for outer,inner,slot in [(edge,hole,2),(hole,back,1)]:
                        b._face((outer[k-1],outer[k],inner[k]),slot)
                        b._face((outer[k-1],inner[k],inner[k-1]),slot)
                b._face((back[0],back[1],back[2]),0)
                b._face((back[0],back[2],back[3]),0)
                continue
            b._face((lo[i], lo[i+1], hi[i+1]), colors[j], ((u,t),(v,t),(v,w)))
            b._face((lo[i], hi[i+1], hi[i]), colors[j], ((u,t),(v,w),(u,w)))


def _plume(b, path, color, sides=8):
    """Sweep elliptical cross sections along an XY spine, curling back in depth."""
    rows = []
    for i, (x,y,z,r) in enumerate(path):
        a, c = path[max(i-1,0)], path[min(i+1,len(path)-1)]
        dx, dy = c[0]-a[0], c[1]-a[1]
        length = (dx*dx + dy*dy)**.5
        rows.append([(x+dy*r*cos(k*tau/sides)/length, y-dx*r*cos(k*tau/sides)/length,
                      z+.8*r*sin(k*tau/sides)) for k in range(sides+1)])
    _band(b, [row[::-1] for row in rows], [color]*(len(rows)-1))
    for row, sign in ((rows[0], -1), (rows[-1], 1)):
        pts = row[:-1] if sign < 0 else row[-2::-1]
        for j in range(2, len(pts)):
            b._face((pts[0],pts[j-1],pts[j]),color)


def _pixel(b, voxel):
    # Front and rear share a pixel lattice. Sweep only the exterior boundary
    # around the head so adjoining pixels never generate internal walls.
    pattern = (
        '      ggg      ',
        '    ggaAagg    ',
        '  ggppgAgppgg  ',
        ' gppppgggppppg ',
        ' gpppppgpppppg ',
        'ggggpppgpppgggg',
        'pdddgggggggdddp',
        'pgdddppgppdddgp',
        'ppgaadpgpdaagpp',
        'gppppdpgpdppppg',
        ' ggppppgppppgg ',
        '  pggppgppggp  ',
        '  pdpgpgpgpdp  ',
        '  pppppgppppp  ',
        '   ggpppppgg   ',
        '     ggggg     ',
    )
    colors = {'g':3, 'p':2, 'd':0, 'a':4, 'A':5}
    step = .105
    # Face, rim, temple band, neck and occipital plate. The side wall
    # tapers at the rear so the silhouette also reads in profile.
    sections = [(1,.51), (1.04,.315), (1.04,.16), (1.02,-.04),
                (.98,-.32), (.80,-.53), (.61,-.67)]
    if voxel:
        sections = [(1,.54), (1,.25), (1,.075), (1,-.12),
                    (1,-.49), (.86,-.49), (.86,-.62)]

    base_y = .84 * max(s for s, _ in sections)

    def point(i, j, band):
        scale, z = sections[band]
        x, y = (i-7.5)*step, (8-j)*step
        if band == 0 and not voxel:
            z += .23 - .22*x*x - .14*y*y
        return x*scale, base_y+y*scale, z

    def panel(quad, slot, uv):
        # Sloped temple and cheek patches need their own face normals.
        b._face(quad[:3],slot,uv[:3])
        b._face((quad[0],quad[2],quad[3]),slot,(uv[0],uv[2],uv[3]))

    def bridge(base, raised, slot):
        for k in range(4):
            edge = (base[k-1],base[k],raised[k],raised[k-1])
            u = dist(edge[0],edge[1])
            v = dist(edge[0],edge[3])
            panel(edge,slot,((0,0),(u,0),(u,v),(0,v)))

    for row,pixels in enumerate(pattern):
        for col,ch in enumerate(pixels):
            if ch == ' ':
                continue
            corners = [(col,row),(col,row+1),(col+1,row+1),(col+1,row)]
            uv = [(i/16,j/16) for i,j in corners]
            front = [point(i,j,0) for i,j in corners]
            back = [point(i,j,-1) for i,j in corners]
            rear_slot = 3 if row in (4,12) or col==7 else 0 if row==11 else 1
            panel(back[::-1],rear_slot,uv[::-1])
            if ch != 'p':
                # Reveal the eye slits and raise the brass filigree without
                # interrupting the step contour around each pixel.
                rise = {'d':-.065, 'a':-.035, 'g':.065, 'A':.115}[ch]
                center = tuple(sum(axis)/4 for axis in zip(*front))
                inset = [(x*.88+center[0]*.12, y*.88+center[1]*.12, z+rise) for x,y,z in front]
                bridge(front,inset,0 if rise<0 else 2)
                front = inset
            panel(front,colors[ch],uv)
            for k,(dc,dr) in enumerate(((0,-1),(-1,0),(0,1),(1,0))):
                i,j = col+dc,row+dr
                if 0<=i<15 and 0<=j<16 and pattern[j][i]!=' ':
                    continue
                for index in range(len(sections)-1):
                    a,c = corners[k-1],corners[k]
                    edge = [point(*c,index),point(*a,index),point(*a,index+1),point(*c,index+1)]
                    shade = (3,2,1,1,2,3)[index]
                    if 5<=row<=9 and dc and index==2:
                        # The wing grows out of a single temple course. Its
                        # underside replaces the side panel at the root.
                        envelope = (.32,.43,.36,.27,.19)[row-5]
                        if voxel:
                            tip = [(x+dc*round(envelope*8)/8,y,z) for x,y,z in edge]
                        else:
                            tip = [(x+dc*envelope,y+envelope*.87,z-.29) for x,y,z in edge]
                        # Keep the end cap shorter than the root around the
                        # shared steps between feathers.
                        mid = tuple(sum(axis)/4 for axis in zip(*tip))
                        tip = [(x,.48*y+.52*mid[1],.4*z+.6*mid[2]) for x,y,z in tip]
                        bridge(edge,tip,5 if row%2 else 3)
                        edge = tip
                        shade = 3
                    depth = dist(edge[0],edge[3])
                    panel(edge,shade,((0,0),(step,0),(step,depth),(0,depth)))


def build(b):
    style = b.style
    if style in ('pixel_3d_hd2d','voxel_craft'):
        _pixel(b, style=='voxel_craft')
        return
    n, width, depth, rise, exponent = _CUTS[style]
    pilot = style in ('realistic_industrial','cyberpunk_neon','mecha_scifi')
    knight = style in ('medieval_fantasy','dark_fantasy')
    eastern = style == 'mythic_eastern'
    nomad = style == 'desert_nomad'
    angles = [tau*(i/n-.5) for i in range(n+1)]

    def power(v):
        return copysign(abs(v)**exponent,v)

    def section(a, y, r, nose=0, bias=0, flute=0):
        front = max(0,cos(a))
        r *= 1+flute*cos(a*12)
        return (width*r*power(sin(a)),y+bias*front**4,
                depth*r*power(cos(a))+nose*front**5)

    # Continuous rolled rim, chin, recessed optical band, brow and skull.
    lip = .28 if knight else .15 if pilot else .10
    eye = .075 if knight else .265 if pilot else .19
    jaw = .78 if pilot else .93 if knight else .85
    meridians = [
        (.09,.63,0,0),(.02,jaw,0,0),(.095,jaw+.045,0,0),
        (.30,.96,lip*.7,-.049),(.55,1,lip,-.09),(.61,1.01,lip,-.08),
        (.645,.935,.018,-.07),(.65+eye,.94,.026,-.12),
        (.67+eye,1.047,.094,-.11),(.74+eye,1.046,.085,-.11),
    ]
    colors = [0,3,1,2,3,0,0 if not pilot else 4,0,3]
    top = .74+eye
    for i in range(1,9 if not b.retro else 5):
        t = i/(8 if not b.retro else 4)
        radius = (.996*cos(t*1.51)**(.76 if pilot else 1.0))
        meridians.append((top+rise*sin(t*1.51),radius,.060*(1-t),-.11*(1-t)))
        colors.append(2 if eastern or pilot else 1)
    rows = []
    for j, args in enumerate(meridians):
        channels = .036 if (knight or eastern) and j>=10 else 0
        rows.append([section(a,*args,channels) for a in angles])
    _band(b,rows,colors,vents=knight)
    if not b.retro and style != "lowpoly_vibrant":
        # Average matching split normals across the crown, including the UV seam.
        # Preserve stamped edges and changes of material.
        from .mesh_workshop import _unit
        groups = {}
        mesh = b.mesh
        for i, (point, color) in enumerate(zip(mesh.positions, mesh.colors)):
            key = tuple(round(value, 6) for value in point), color
            groups.setdefault(key, []).append(i)
        for group in groups.values():
            normals = [mesh.normals[i] for i in group]
            for i, normal in zip(group, normals):
                close = [v for v in normals if sum(a*d for a,d in zip(normal,v)) > .88]
                mesh.normals[i] = _unit(tuple(map(sum, zip(*close))))
    # Crown plates close the small polar opening; keep the neck opening hollow.
    for i in range(n):
        b._face((rows[-1][i],rows[-1][i+1],(0,top+rise+.02,0)),3)

    if knight:
        # A forged keel running over the crown and a breathing grille on each cheek.
        seam = []
        for j in range(9,len(rows)):
            x,y,z = rows[j][n//2]
            seam.append((x,y+.025,z+.012))
        for a,c in zip(seam,seam[1:]):
            b.beam(a,c,.075,.068,3)
        for s in (-1,1):
            if style == 'dark_fantasy':
                _plume(b,[(s*x,y,z,r) for x,y,z,r in
                         [(.53,1.04,-.1,.19),(.78,1.19,-.16,.185),(.96,1.42,-.27,.154),
                          (1,1.69,-.26,.108),(.94,1.98,-.16,.064),(.78,2.18,.04,.009)]],2,10)
                for i in range(3):
                    _plume(b,[(s*(.25+i*.14),1.33-i*.05,.23,.083),
                              (s*(.32+i*.18),1.70-i*.08,.14,.055),
                              (s*(.37+i*.23),1.99-i*.12,.04,.006)],3,5)
            else:
                b.rod((s*.62,.72,0),(s*.79,.72,0),.15,3,14)
                b.rod((s*.78,.72,0),(s*.825,.72,0),.072,0,8)
        if style == 'medieval_fantasy':
            # Segmented flaring neck defence.
            for k in range(3):
                _band(b,[[section(a,.015+k*.104+h,r-.077*k,0,.025) for a in angles]
                         for h,r in [(0,1.23),(.032,1.23),(.145,1.05)]],[3,2])
    elif pilot:
        for s in (-1,1):
            for x, r, c in ((.88,.255,0),(.925,.203,2),(.95,.127,3)):
                b.rod((s*(x-.16),.74,-.04),(s*x,.74,-.04),r,c,12)
            if style == "realistic_industrial":
                # Angled bayonet filter housings around the respirator.
                for t, r, color in ((0,.21,1),(.10,.207,0),(.135,.186,3),(.15,.136,0)):
                    b.rod((s*.36,.28,.56),(s*(.49+t*.5),.26,.77+t),r,color,14)
                for i in range(5):
                    b.beam((s*.46,.18+i*.04,.977),(s*.65,.18+i*.04,.887),.014,.021,2)
            elif style == "mecha_scifi":
                b.fin([(s*.46,.09),(s*.88,.25),(s*.91,.77),(s*.65,.65)],.49,.22,2)
                b.fin([(s*.75,.88),(s*1.23,1.86),(s*.94,1.73),(s*.64,1.1)],0,.16,3)
            else:
                for i in range(3):
                    b.fin([(s*.68,.64+i*.14),(s*1.24,.85+i*.19),
                           (s*.86,.84+i*.14)],-.13,.12,3 if i==1 else 2)
        if style=='realistic_industrial':
            b.fin([(-.26,.18),(.26,.18),(.19,.42),(0,.6),(-.19,.42)],.813,.26,0)
            for k in range(4):
                b.beam((-.17,.22+k*.055,.955),(.17,.22+k*.055,.955),.021,.025,3)
        elif style=='cyberpunk_neon':
            for i in range(5):
                _band(b,[[section(a,.682+i*.045+h,.96,.03,-.09) for a in angles]
                         for h in (0,.014)],[0])
    elif eastern:
        # Overlapping lacquered lames around the back; the open arc frames the face.
        for k in range(4):
            arc = [.83+i*(tau-1.66)/(n-1) for i in range(n)]
            _band(b, [[section(a,.09+k*.168+h,r-k*.096) for a in arc]
                      for h,r in ((0,1.45),(.036,1.45),(.20,1.24))],[3,2 if k%2 else 1])
        for s in (-1,1):
            _plume(b,[(s*x,y,.87-.18*x,r) for x,y,r in
                     [(0,1.03,.13),(.37,1.15,.14),(.70,1.37,.105),(.95,1.68,.054),(1.04,1.93,.006)]],3)
        b.gem((0,1.06,.91),(.29,.47,.23),4)
    elif nomad:
        for k in range(4):
            _band(b,[[section(a,.91+k*.134+h+.107*sin(a+k*1.24),r-.056*k) for a in angles]
                     for h,r in ((0,.98),(.049,1.12),(.138,1.10),(.195,.98))],[1,5,3])
        b.gem((0,1.13,.865),(.36,.49,.22),4)
    elif style in ("cel_cartoon","stylized_adventure","retro_psx_horror"):
        for s in (-1,1):
            center = (s*.306,.74,.736)
            b.rod((s*.306,.74,.39),center,.236,0,12 if not b.retro else 5)
            b.ring(center,.232,.043,3,'z',16)
            if style == "cel_cartoon":
                b.gem((s*.306,.74,.756),(.32,.29,.09),4)
        if b.retro:
            b.rod((0,.31,.49),(0,.31,1.19),.23,0,6,.12)
        else:
            for s in (-1,1):
                for k in range(3):
                    _plume(b,[(s*.67,.85+.1*k,0,.10),(s*.96,1.04+k*.18,-.16,.15),
                              (s*(1.37-.09*k),1.11+.33*k,-.36,.012)],5 if k%2 else 3,6)
    else:
        for s in (-1,1):
            for k in range(3 if style=='anime_action' else 1):
                b.fin([(s*.12,.94),(s*.42,.87),(s*(1.27-.22*k),1.59+.23*k)],
                      .78-.043*k,.076,3 if k==0 else 5)
        b.gem((0,.94,.844),(.24,.44,.21),4)
