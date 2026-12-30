"""Modular town, traversal and landmark meshes. Front elevations face +Z."""

from math import cos, pi, sin, tau

from .roof_surfaces import arch, mill_course, roof, shell

FAMILIES = {
    "waystation": "Open-front shelter with raised floor, slatted bench and rear screen",
    "market_stall": "Canopied trading counter with a split display and hanging sign",
    "garden_bridge": "Planked crossing with style-specific arches, suspension ropes or cable stays",
    "stair_flight": "Nine-step staircase with nosings, sloping handrails and newel posts",
    "wall_bay": "Modular wall with recessed panels, coping and flanking piers",
    "arcade_window": "Tall tripartite window with a raised central light and projecting sill",
    "lookout_platform": "Raised sentry deck on cross-braced stilts with a fixed ladder",
    "courtyard_well": "Covered water well with a recessed basin, spindle and crank",
    "signal_mast": "Tapered lattice beacon with a caged signal lamp and aerial",
    "shrine_altar": "Stepped ceremonial dais with a suspended disc and inlaid offering table",
    "windmill": "Profiled mill tower with a shaft, bearing and pitched sails or swept turbine blades",
    "ferry_pier": "Slatted landing with a covered waiting area, bollards and boarding ladder",
}

# Height multiplier, half-roof profile (horizontal fraction, rise as a fraction
# of half-width), and the number of sides on load-bearing columns.
_STYLES = {
    "realistic_industrial": (1.0, ((0, .22), (.7, .22), (1, .08)), 8),
    "anime_action": (1.04, ((0, .55), (.65, .08), (1, .13)), 8),
    "dark_fantasy": (1.26, ((0, 1.01), (.63, .23), (1, 0)), 8),
    "cyberpunk_neon": (.98, ((0, .12), (.52, .12), (.72, 0), (1, 0)), 6),
    "stylized_adventure": (1.03, ((0, .68), (.48, .28), (1, .03)), 7),
    "lowpoly_vibrant": (.92, ((0, .48), (1, 0)), 5),
    "retro_psx_horror": (.85, ((0, .04), (1, .04)), 6),
    "voxel_craft": (.96, ((0, .54), (.35, .54), (.35, .3), (.68, .3), (.68, .08), (1, .08)), 4),
    "mecha_scifi": (1.14, ((0, .27), (.55, .27), (.87, .06), (1, .06)), 6),
    "cel_cartoon": (.9, ((0, .55), (.4, .49), (.8, .30), (1, 0)), 10),
    "pixel_3d_hd2d": (.96, ((0, .65), (.6, .2), (.6, .1), (1, .1)), 4),
    "medieval_fantasy": (1.08, ((0, .81), (.84, .08), (1, .04)), 8),
    "mythic_eastern": (1.16, ((0, .75), (.36, .30), (.7, .1), (.9, .14), (1, .26)), 12),
    "desert_nomad": (1.05, ((0, .33), (.6, .06), (1, .22)), 10),
}


def _post(b, x, y, z, height, r=.15):
    """Fit a local support system between the footing and the lintel."""
    style = b.style
    sides = _STYLES[style][2]

    def slab(w, low, high, color, depth=1):
        b.box((x, y + height*(low+high)/2, z), (r*w, height*(high-low), r*w*depth), color)

    def shaft(profile, color):
        b.lathe((x, y, z), [(r*w, height*t) for w, t in profile], color, sides=sides)

    if style == "realistic_industrial":
        slab(.78, 0, 1, 0, 2)
        for s in (-1, 1):
            b.beam((x,y,z+s*r*.8), (x,y+height,z+s*r*.8), 1.9*r, .38*r, 2)
        slab(2.6, 0, .09, 3)
    elif style == "anime_action":
        shaft([(1.5, 0), (1.5, .1), (.88, .16), (.81, .94), (1.2, 1)], 1)
        slab(2.9, .86, .94, 3, .74)
    elif style == "dark_fantasy":
        shaft([(1.5, 0), (1.5, .09), (.87, .22), (.75, .89), (1.5, 1)], 1)
        for s in (-1, 1):
            b.rod((x+s*r*.9, y+.04*height, z), (x+s*r*.9, y+.95*height, z), .37*r, 3, 5)
    elif style == "cyberpunk_neon":
        slab(2.15, 0, 1, 0, .75)
        for s in (-1, 1):
            b.rod((x+s*r*.85, y+.1*height, z+r*.8), (x+s*r*.85, y+height, z+r*.8), .24*r, 4, 4)
        slab(2.5, 0, .18, 2)
    elif style == "stylized_adventure":
        shaft([(1.4, 0), (1.38, .12), (.92, .23), (.73, .68), (1.1, 1)], 2)
        slab(2.35, .77, .84, 3)
    elif style == "lowpoly_vibrant":
        shaft([(1.6, 0), (.84, .35), (1, .83), (1.46, 1)], 2)
    elif style == "retro_psx_horror":
        b.rod((x,y,z), (x,y+height,z), r, 1, 6)
        b.rod((x,y+.16*height,z), (x,y+.26*height,z), 1.23*r, 0, 6)
    elif style == "voxel_craft":
        slab(2.8, 0, .24, 1)
        slab(1.8, .24, .82, 2)
        slab(2.45, .82, 1, 3)
    elif style == "mecha_scifi":
        slab(1.6, 0, 1, 0, 1.35)
        for s in (-1, 1):
            b.beam((x+s*r*1.3, y, z), (x+s*r*.52, y+.55*height, z), r*.75, r*1.65, 2)
        slab(2.8, .82, .92, 4, .84)
    elif style == "cel_cartoon":
        shaft([(1.1, 0), (1.48, .13), (.94, .36), (.8, .8), (1.44, .93), (1.33, 1)], 2)
        slab(2.5, .21, .3, 3)
    elif style == "pixel_3d_hd2d":
        slab(2, 0, 1, 2)
        slab(2.45, .08, .19, 1)
        slab(3, .81, .91, 3)
    elif style == "medieval_fantasy":
        slab(2.15, 0, 1, 1)
        slab(2.95, 0, .32, 2)
        slab(2.64, .9, 1, 3)
    elif style == "mythic_eastern":
        shaft([(1.3, 0), (1.3, .07), (.96, .14), (.81, .93), (1.12, 1)], 2)
        slab(2.9, .82, .91, 3, .72)
        slab(4, .91, 1, 1, .5)
    elif style == "desert_nomad":
        shaft([(1.25, 0), (1.25, .14), (.95, .18), (.8, .69), (1.55, .92), (1.45, 1)], 1)
        shaft([(1.27, .12), (1.27, .17)], 3)


def _roof(b, y, half, depth, z=0):
    roof(b, y, half, depth, z, _STYLES[b.style][1])


def _shelter(b, h, market):
    top = 2.8*h
    b.box((0,.11,0), (3.85,.22,2.12),1)
    for s in (-1, 1):
        _post(b, 1.47*s, .22, 0, top-.22)
        b.beam((1.47*s,.22,0), (1.47*s,top,-.7), .13,.13,2)
    _roof(b,top,2.1,2.52)
    if market:
        b.box((0,.63,.53), (3.5,.84,.74),2)
        b.box((0,1.07,.53), (3.73,.13,.89),3)
        for i in (-1, 0, 1):
            b.box((i,1.17,.5), (.89,.1,.61),0)
            for dx in (-.25, 0, .25):
                b.gem((i+dx,1.27,.5), (.25,.27,.33),4+i)
        for x in (-.54, .54):
            b.rod((x,top,.91), (x,top-.48,.91), .03,3,6)
        b.box((0,top-.47,.91), (1.44,.36,.09),0)
        b.box((0,top-.47,.965), (1.2,.11,.04),4)
    else:
        for i in range(4):
            b.beam((-1.66, .52+.4*i, -.71), (1.66, .52+.4*i, -.71), .31,.08,1)
        for x in (-1.28, 1.28):
            b.box((x,.46,-.35), (.18,.49,.67),0)
            b.beam((x,.22,-.72), (x,top,-.72), .15,.15,2)
        for i in range(3):
            b.box((0,.73,-.63+.225*i), (2.96,.12,.21),3 if i == 0 else 2)


def _bridge(b, h):
    style = b.style
    stayed = style in ("realistic_industrial", "mecha_scifi", "cyberpunk_neon")
    east = style in ("mythic_eastern", "anime_action")
    rope = style in ("desert_nomad","retro_psx_horror","stylized_adventure")
    arch_height = .08 if stayed else 1.38 if east else -.31 if rope else .62
    y0 = .69 if rope else .34

    def deck(k):
        t = k/7
        return (-2.8 + 5.6*t, y0 + arch_height*h*4*t*(1-t))

    for i in range(7):
        x, y = deck(i)
        u, v = deck(i+1)
        for j in range(4):
            # Narrow spans and daylight between boards follow the deck's actual grade.
            t = j/4
            a, c = x+.8*t, y+(v-y)*t
            run = .18 if rope else .196
            d = c + (v-y)*run/.8
            b.fin([(a,c-.14),(a+run,d-.14),(a+run,d),(a,c)],0,2.06,1 if (i+j)%3 else 2)
        for z in (-.96,.96):
            b.beam((x,y-.12,z), (u,v-.12,z), .18,.17,2)
            if rope:
                b.rod((x,y+.72*h,z),(u,v+.72*h,z),.042,3,6)
                b.rod((x,y,z),(x,y+.72*h,z),.031,1,5)
            else:
                b.beam((x,y+.72*h,z),(u,v+.72*h,z), .11,.11,3)
                if east:
                    b.beam((x,y+.21,z),(u,v+.21,z),.084,.114,1)
                    for j in range(3):
                        t = (j+.5)/3
                        px,py = x+.8*t,y+(v-y)*t
                        b.beam((px,py+.21,z),(px,py+.72*h,z),.057,.069,2)
                else:
                    b.beam((x,y,z), (u,v+.72*h,z), .062,.062,2)
    for i in (0,3,4,7):
        x,y = deck(i)
        for z in (-.96,.96):
            _post(b,x,y-.08,z,.83*h,.105)
            if east:
                b.gem((x,y+.8*h,z),(.24,.32,.24),3)
    for s in (-1,1):
        b.box((s*2.74,(y0-.06)/2,0),(.57,y0-.06,2.34),0)
        if stayed:
            for z in (-1.09,1.09):
                peak = (s*1.62,2.4*h,z)
                b.beam((s*2,.19,z),peak,.16,.17,1)
                for k in (0,2,3):
                    x,y = deck(k)
                    b.rod(peak,(-s*x,y,z),.021,4 if k==2 else 3,5)
            b.beam((s*1.62,2.4*h,-1.09),(s*1.62,2.4*h,1.09),.17,.15,2)
        elif rope:
            for z in (-.96,.96):
                b.rod((s*2.8,.04,z),(s*2.8,y0+.98*h,z),.097,1,6)
    if not stayed and not rope:
        for z in (-.84,1.04):
            rows = []
            for i in range(22):
                x,y = deck(i/3)
                rows.append([(x,y-.32,z),(x,y-.1,z)])
            shell(b,rows,(0,0,-.20),lambda i,j: 3 if i%3==1 else 1)


def _stairs(b, h):
    rise = .22*h
    style = b.style
    flared = style in ("medieval_fantasy","dark_fantasy","desert_nomad","mythic_eastern")
    open_riser = style in ("realistic_industrial","mecha_scifi","cyberpunk_neon","retro_psx_horror")
    widths = [1.17+.46*(1-i/8)**2 if flared else 1.22 for i in range(9)]
    for i,w in enumerate(widths):
        y = (i+1)*rise
        z = 1.68-i*.42
        bottom = max(0, y-.108) if open_riser else 0
        b.box((0,(y+bottom)/2,z),(2*w,y-bottom,.42),1)
        b.beam((-w,y,z+.19),(w,y,z+.19),.045,.07,3)
        if flared:
            b.beam((-.64,y+.005,z),(.64,y+.005,z),.014,.36,2)
            for x in (-.56,.56):
                b.beam((x,y+.014,z-.18),(x,y+.014,z+.18),.022,.014,3)
        elif open_riser:
            for x in (-.88,.88):
                b.beam((x-.13,y,z+.01),(x+.13,y,z+.01),.019,.21,4)
    for s in (-1,1):
        for k,w in enumerate(widths):
            x,y,z = s*(w-.06),(k+1)*rise,1.68-k*.42
            if k in (0,4,8):
                _post(b,x,y,z,.85*h,.12)
            elif flared:
                b.lathe((x,y,z),[(.082,0),(.106,.11*h),(.052,.37*h),
                                  (.095,.57*h),(.069,.84*h)],2,6)
            if k < 8:
                nx = s*(widths[k+1]-.06)
                for off in ((.10,.84) if flared else (.38,.84)):
                    b.beam((x,y+off*h,z),(nx,y+rise+off*h,z-.42),.11,.11,2)
        if open_riser:
            b.beam((s*1,.088,1.79),(s*1,9*rise-.139,-1.68),.16,.16,0)
            b.box((s*1,.069,1.74),(.38,.138,.42),3)


def _facade(b, h, window):
    top = h*2.96
    b.box((0,.19,0), (4,.38,.87),0)
    for x in (-1.74, 1.74):
        _post(b,x,.38,0,top-.38,.21)
    if not window:
        b.box((0,(top+.38)/2,-.12), (3.46,top-.38,.36),1)
    b.box((0,.53,0), (3.48,.31,.55),1)
    b.box((0,.72,0), (3.34,.1,.78),3)
    b.box((0,top+.1,0), (4,.22,.8),1)
    tech = b.style in ("mecha_scifi","realistic_industrial","cyberpunk_neon","retro_psx_horror")
    pointed = b.style in ("medieval_fantasy","dark_fantasy")
    for s in (-1,1):
        _post(b, .58*s,.74,0,top-.74,.084)
    for i in (-1,0,1):
        x = i*1.16
        rise = (.94 if pointed else .43 if tech else .63)*h
        if i == 0:
            rise *= 1.24
        shoulder = top-rise+.02
        arch(b,x,shoulder,.239,.58,rise,.47,.119)
        if window:
            if pointed:
                for j in (-1,1):
                    arch(b,x+j*.215,shoulder-.10,.09,.22,.45,.18,.054)
                b.ring((x,shoulder+.45,.05),.125,.026,3,"z",12)
                b.beam((x,.74,0),(x,shoulder+.34,0),.066,.14,1)
            elif tech:
                for j in range(3):
                    y = shoulder-.085*j
                    b.beam((x-.54,y,.07),(x+.54,y,.07),.041,.17,2)
                b.beam((x-.53,.87,.07),(x+.53,.87,.07),.052,.16,4)
            else:
                for j in (-1,1):
                    b.beam((x+j*.21,.76,.03),(x+j*.21,top-.2,.03),.04,.047,1)
                b.beam((x-.54,shoulder,.03),(x+.54,shoulder,.03),.06,.08,3)
        else:
            # Recessed door/panel between projecting jambs. Keep the trim
            # proud and the fastenings on the face of the planks.
            for j in range(5):
                dx = (j-2)*.166
                height = shoulder-.77+(rise-.15)*(1-abs(dx)*1.96)
                b.beam((x+dx,.76,.087),(x+dx,.76+height,.087),.153,.082,2)
            for y in (.95, shoulder-.12):
                b.beam((x-.43,y,.145),(x+.43,y,.145), .088,.056,0)
                if not b.retro:
                    for s in (-1,1):
                        b.rod((x+s*.31,y,.16),(x+s*.31,y,.19),.033,3,6)
            if tech:
                b.beam((x-.39,.95,.16),(x+.39,shoulder-.12,.16),.097,.05,3)
            else:
                b.ring((x,1.34,.16),.087,.035,3,"z",10)
    if pointed or b.style == "voxel_craft":
        for x in (-1.5,-.5,.5,1.5):
            b.box((x,top+.4,0), (.59,.4,.65),1)
            b.box((x,top+.63,0), (.71,.09,.76),2)
    elif b.style in ("mythic_eastern", "anime_action", "desert_nomad"):
        _roof(b,top+.21,2.27,1.21)
    else:
        b.box((0,top+.24,0), (4,.1,.56),3)


def _lookout(b, h):
    deck = 2.72*h
    for x in (-1.13,1.13):
        for z in (-1,1):
            b.box((x*1.27,.085,z*1.27), (.46,.17,.46),0)
            b.beam((x*1.27,.12,z*1.27), (x,deck,z), .28,.28,1)
            b.beam((x*1.27,.14,z*1.27), (-x,deck,z), .13,.13,2)
        _post(b,x,deck+.12,0,2.3*h)
        b.beam((x,deck,1.1), (x,deck+.8,1.1), .12,.12,2)
        b.beam((x,deck+.8,-1.1), (x,deck+.8,1.1), .12,.12,3)
        b.beam((x,deck,-1.1), (x,deck+.8,-1.1), .12,.12,2)
    b.box((0,deck,0), (2.95,.26,2.72),0)
    for x in (-.38,.38):
        b.beam((x,.01,1.62), (x,deck+.38,1.35), .09,.09,3)
    for i in range(1,9):
        z = 1.62-.27*i/9
        b.rod((-.38,(deck+.38)*i/9,z), (.38,(deck+.38)*i/9,z), .048,2,6)
    _roof(b,deck+.12+2.3*h,1.64,3.1)


def _well(b, h):
    sides = _STYLES[b.style][2]*2
    b.lathe((0,0,0), [(1.28,0),(1.28,.18),(1.12,.23),(1.12,.85),(1.26,.9),
                      (1.26,1.08),(.88,1.08),(.88,.62)],1,sides=sides)
    b.lathe((0,.62,0), [(.88,0),(.88,.025)],4,sides=sides)
    top = 1.08+1.93*h
    for x in (-1.08,1.08):
        _post(b,x,1.08,0,top-1.08,.14)
    _roof(b,top,1.72,2.35)
    axle = top-.65
    b.rod((-1.46,axle,0), (1.46,axle,0), .095,0)
    b.rod((1.46,axle,0), (1.46,axle-.48,0), .064,3)
    b.rod((1.46,axle-.48,0), (1.81,axle-.48,0), .067,2)
    for i in range(-3,4):
        b.ring((i*.068,axle,0), .12,.035,3,axis="x",segments=10)
    b.rod((0,axle,.12), (0,.64,.12), .029,3)


def _beacon(b, h):
    deck = 3.4*h
    b.box((0,.14,0), (2.24,.28,2.24),0)
    for s in (-1,1):
        for t in (-1,1):
            b.beam((s*.89,.25,t*.89), (s*.42,deck,t*.42), .16,.16,2)
            b.beam((s*.89,.25,t*.89), (-s*.42,deck,t*.42), .09,.09,3)
        _post(b,s*.59,deck,0,1.4,.10)
    b.box((0,deck,0), (1.7,.2,1.7),1)
    with b.part("core", pivot=(0.0, deck+.68, 0.0)):
        b.lathe((0,deck,0), [(.48,.06),(.31,.3),(.40,.41),(.40,1.08),(.30,1.27)],4)
    _roof(b, deck+1.4,1.08,1.8)
    b.rod((0,deck+1.4,0), (0,deck+3.16,0), .07,3,6,.035)
    b.gem((0,deck+3.16,0), (.22,.30,.22),4)


def _altar(b, h):
    for i in range(3):
        b.box((0,.1+i*.2,0), (4.2-.47*i,.2,2.8-.42*i),1 if i!=1 else 2)
    top = 1.25+2.4*h
    for x in (-1.31,1.31):
        _post(b,x,.6,-.55,top-.6,.15)
        b.beam((x,top-.06,-.55), (x*.58,top-.65,-.55), .12,.12,3)
    b.box((0,top,-.55), (3.36,.17,.41),2)
    for x in (-.42,.42):
        b.rod((x,top,-.55),(x,top-.59,-.55),.036,3,6)
    yc = top-1.13
    # A pierced wheel sits in a cast rim; rotates cleanly around its center axis.
    rays = _STYLES[b.style][2]
    with b.part("halo", pivot=(0.0, yc, -.55)):
        b.ring((0,yc,-.55), .78,.072,3,axis='z',segments=24)
        b.rod((0,yc,-.70),(0,yc,-.40),.26,1,b.sides)
        for i in range(rays):
            a = tau*i/rays
            bend = .47 if b.style in ("mythic_eastern","desert_nomad","anime_action") else .0
            outer = .79 if i%2==0 or bend else .66
            def petal(r,offset):
                angle = a+bend*r
                return (r*cos(angle)-offset*sin(angle),yc+r*sin(angle)+offset*cos(angle))
            blade = [petal(.16,0),petal(.48,-.094),petal(outer,0),petal(.48,.094)]
            b.fin(blade,-.55,.105,2)
            b.beam((*petal(.19,0),-.49),(*petal(outer,0),-.49),.031,.043,3)
    with b.part("core", pivot=(0.0, yc, -.39)):
        b.gem((0,yc,-.39),(.39,.52,.21),4)
    if not b.retro:
        arch(b,0,top-.73,-.34,1.31,.82,.31,.141)
    b.box((0,.93,.52), (1.58,.69,.70),0)
    b.box((0,1.29,.52), (1.98,.16,.88),3)
    b.box((0,1.37,.52), (1.72,.05,.65),2)


def _mill_lancet(b, angle, y):
    """Recessed pane, splayed jambs and timber drip sill on a radial bay."""
    c,s = cos(angle),sin(angle)

    def point(u,v,r):
        return (r*c-u*s, y+v, r*s+u*c)

    # Each column of the shell runs from sill to arch.
    for r, half, height, finish, depth in ((1.001,.19,.31,0,.19),(1.016,.13,.25,4,.036)):
        rows = [[point(t*half, -height*.82, r), point(t*half, height*(1-.35*t*t), r)]
                for t in (1,.5,0,-.5,-1)]
        shell(b, rows, (-depth*c,0,-depth*s), lambda i,j: finish)
    b.beam(point(-.21,-.24,.99),point(.21,-.24,.99),.08,.143,3)
    b.beam(point(0,-.22,1.02),point(0,.25,1.02),.032,.038,1)
    b.beam(point(-.144,.058,1.02),point(.144,.058,1.02),.032,.038,1)


def _windmill(b, h):
    style = b.style
    industrial = style in ("realistic_industrial", "mecha_scifi", "cyberpunk_neon")
    east = style in ("mythic_eastern","anime_action")
    stepped = style in ("voxel_craft","pixel_3d_hd2d")
    medieval = style == "medieval_fantasy"
    top = 3.92*h
    sides = 8 if b.retro else 12 if industrial else 4 if stepped else 16
    # The shoulder, waist and foundation carry the weight of the gallery.
    if industrial:
        profile = [(1.43,0),(1.42,.23),(.78,.39),(.48,top*.58),(.58,top*.73),
                   (.95,top*.79),(.95,top-.17),(.77,top)]
    elif east:
        profile = [(1.49,0),(1.47,.22),(1.20,.4),(.99,top*.42),(1.16,top*.49),
                   (.84,top*.54),(.78,top-.29),(1.04,top)]
    elif stepped:
        profile = [(1.72,0),(1.72,.4),(1.48,.4),(1.48,top*.48),(1.12,top*.48),
                   (1.12,top-.14),(1.34,top)]
    else:
        profile = [(1.49,0),(1.49,.22),(1.33,.36),(1.24,top*.29),(1,top*.51),
                   (.91,top*.68),(.85,top-.28),(1.01,top)]
    b.lathe((0,0,0),profile,1,sides)
    if medieval:
        roof(b,top,1.34,2.13,0,_STYLES[style][1],mill=True)
        # Dressed stone foot and a sloping cap shedding water to the outside.
        mill_course(b,0,[(1.54,0),(1.54,.27),(1.48,.32),(1.38,.36),(1.28,.32),(1.28,0)],
                    [2,3,2,1,1,0],16)
    else:
        _roof(b,top,1.34,2.13)
    cy = top*.83
    if industrial:
        for i in range(6):
            a = tau*i/6
            b.beam((1.26*cos(a),.2,1.26*sin(a)),(.52*cos(a),top*.66,.52*sin(a)),.13,.14,2)
            b.beam((.53*cos(a),top*.66,.53*sin(a)),(.95*cos(a),top*.85,.95*sin(a)),.088,.088,4)
        for i in range(11):
            b.beam((-.22,.38+i*.21,.91),(.22,.38+i*.21,.91),.04,.06,3)
        for x in (-.21,.21):
            b.beam((x,.17,.91),(x,top*.79,.91),.055,.064,0)
    else:
        # Line the doorway with a recessed arched casing and a segmented fanlight.
        b.box((0,.66,1.30),(.85,1.32,.46),0)
        arch(b,0,1.09,1.60,.54,.53,.52,.10)
        for j in range(-2,3):
            b.beam((j*.156,.1,1.541),(j*.156,1.42-.094*abs(j),1.541),.14,.05,2)
        for y in (.25,1.01):
            b.beam((-.4,y,1.58),(.4,y,1.58),.071,.055,3)
        b.beam((-.44,.08,1.56),(-.44,1.12,1.56),.13,.09,3)
        b.beam((.44,.08,1.56),(.44,1.12,1.56),.13,.09,3)
        if not b.retro:
            gallery = top*.51
            if medieval:
                mill_course(b,gallery,[(1.29,-.15),(1.51,-.05),(1.51,.05),(1.48,.08),(.92,.08),(.92,-.15)],
                            [1,2,3,1,0,1],24)
            else:
                b.lathe((0,gallery,0),[(1.21,-.14),(1.51,-.044),(1.51,.069)],2,16)
            for k in range(12):
                a = tau*k/12
                c,s = cos(a),sin(a)
                b.beam((1.09*c,gallery-.46,1.09*s),(1.46*c,gallery,1.46*s),.083,.096,1)
                b.beam((1.44*c,gallery,1.44*s),(1.44*c,gallery+.52,1.44*s),.063,.063,3)
            if medieval:
                mill_course(b,gallery+.52,[(1.485,-.039),(1.485,.016),(1.46,.048),
                                          (1.42,.048),(1.395,.016),(1.395,-.039)],
                            [1,3,3,3,1,0],24)
                for k in range(12):
                    a, angle = k*tau/12, (k+1)*tau/12
                    b.beam((1.44*cos(a),gallery+.1,1.44*sin(a)),
                           (1.44*cos(angle),gallery+.45,1.44*sin(angle)),.038,.048,1)
            else:
                b.ring((0,gallery+.52,0),1.44,.039,3,segments=24)
            bays = 4 if stepped else 8
            for k in range(bays):
                a = (k+.5)*tau/bays
                c,s = cos(a),sin(a)
                u,v = cos(a-pi/bays),sin(a-pi/bays)
                b.beam((1.02*u,gallery,1.02*v),(.86*u,top-.21,.86*v),.13,.12,2)
                if medieval:
                    _mill_lancet(b,a,top*.715)
                    continue
                r = .81 if stepped else .84 if east else .93
                b.box((r*c,top*.715,r*s),(.16,.52,.32),0,a)
                b.box(((r+.08)*c,top*.715,(r+.08)*s),(.029,.39,.21),4,a)
    # A twisted sail broadens towards the tip; hub + sails spin 360° while tower stays planted!
    sails = 3 if industrial else 6 if east or style == "desert_nomad" else 4
    hub = 1.97
    b.rod((0,cy,.38),(0,cy,hub-.05),.21,0)
    with b.part("blades", pivot=(0.0, cy, hub)):
        b.rod((0,cy,hub-.11),(0,cy,hub+.09),.34,3,10)
        b.rod((0,cy,hub+.09),(0,cy,hub+.21),.245,4,10,.121)
        spans = 4 if b.retro else 9 if industrial else 6
        for i in range(sails):
            angle = tau*i/sails+.39
            c, s = cos(angle), sin(angle)
            def point(t,v):
                span = .39+1.96*t
                sweep = .5*t*t if industrial else -.22*t*t if east else 0
                chord = (.19+.37*sin(t*2.87)) if industrial else (.17+.33*t)
                offset = sweep+chord*v
                return (span*c-offset*s,cy+span*s+offset*c,hub-.19*v*(1-.64*t)+.045*sin(v*pi))
            if medieval:
                # Each spar seats in the hub and runs unbroken to the sail tip.
                b.beam((.23*c,cy+.23*s,hub),point(1,0),.094,.106,1)
                b.rod((.248*c,cy+.248*s,hub+.058),(.248*c,cy+.248*s,hub+.115),.038,0,6)
            else:
                b.beam((0,cy,hub),point(0,0),.11,.11,3)
            rows = [[point(j/spans,v) for v in (0,.5,1)] for j in range(spans+1)]
            shell(b,rows,(0,0,-.044),lambda j,k: 5 if medieval else 3 if industrial and j==spans-1 else 2)
            for j in range(spans):
                if not medieval:
                    b.beam(rows[j][0],rows[j+1][0],.077,.086,3)
                if not industrial and not b.retro:
                    b.beam(rows[j][0],rows[j][1],.035,.051,1 if medieval else 5)
                    b.beam(rows[j][1],rows[j][2],.035,.051,1 if medieval else 5)


def _pier(b, h):
    for x in (-1.1,1.1):
        for z in (-2.25,0,2.25):
            b.rod((x,0,z),(x,1.12,z), .15,1,b.sides)
            b.rod((x,1.12,z),(x,1.21,z),.19,3,b.sides)
        b.beam((x,.55,-2.6),(x,.55,2.6),.23,.21,0)
        _post(b,x,.78,-1.24,h*2.2)
        b.rod((x,.98,0),(x,.98,2.25), .048,3)
    for k in range(-6,7):
        b.beam((-1.39,.71,k*.39), (1.39,.71,k*.39), .145,.36,2 if k%3 else 1)
    for x in (-.42,.42):
        b.beam((x,.08,2.57), (x,1.1,2.47), .1,.1,3)
    for i in range(3):
        b.rod((-.42,.18+.2*i,2.56-.02*i), (.42,.18+.2*i,2.56-.02*i), .042,0)
    _roof(b,.78+h*2.2,1.56,2.5,-1.24)


_BUILDERS = {
    "waystation": lambda b, h: _shelter(b, h, False),
    "market_stall": lambda b, h: _shelter(b, h, True),
    "garden_bridge": _bridge,
    "stair_flight": _stairs,
    "wall_bay": lambda b, h: _facade(b, h, False),
    "arcade_window": lambda b, h: _facade(b, h, True),
    "lookout_platform": _lookout,
    "courtyard_well": _well,
    "signal_mast": _beacon,
    "shrine_altar": _altar,
    "windmill": _windmill,
    "ferry_pier": _pier,
}


def build(b, family):
    _BUILDERS[family](b, _STYLES[b.style][0])
