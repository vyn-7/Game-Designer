"""Single-theme transportation set pieces. The long axis runs along X."""
from math import cos, sin, tau

# Theme, description and axle layout. Wheeled vehicles rest on Y=0.
VEHICLES = {
    "yard_tug": ("realistic_industrial", "Tow tractor with a cab cage and hazard beacon"),
    "sky_skiff": ("anime_action", "Swept-wing aero skiff with twin pulse turbines and glass canopy"),
    "moon_carriage": ("dark_fantasy", "Gabled funeral carriage with spoked wheels and lanterns"),
    "ramjet_bike": ("cyberpunk_neon", "Low forked hoverbike with paired turbines"),
    "balloon_ferry": ("stylized_adventure", "Banded gas envelope over a suspended gondola"),
    "rally_buggy": ("lowpoly_vibrant", "Faceted off-road rally buggy with roll cage, knobby wheels and rear wing"),
    "ward_ambulance": ("retro_psx_horror", "Battered low-poly utility ambulance van with roof lightbar and rear doors"),
    "mine_cart": ("voxel_craft", "Reinforced ore hopper carrying faceted minerals"),
    "survey_rover": ("mecha_scifi", "Six-wheel rover with rocker bogies and a stereo mast"),
    "festival_float": ("cel_cartoon", "Parade cart topped with a striped rocket"),
    "steam_loco": ("pixel_3d_hd2d", "Stepped pixel-3D brass-and-iron miniature steam tram with cowcatcher and funnel"),
    "merchant_wagon": ("medieval_fantasy", "Slatted supply wagon with canvas bows and a drawbar"),
    "cloud_junk": ("mythic_eastern", "High-prowed sky junk with battened sails"),
    "sand_sled": ("desert_nomad", "Twin-runner wind sledge with a lateen rig"),
}


# Stations run from stern to bow. At each station the half-section starts
# at the keel and ends on the crown, then mirrors across the centre plane.
_HULL = ((0,0),(.59,.22),(.87,.51),(1,.87),(.98,1),(0,1))
_FAIRING = ((0,0),(.66,.12),(1,.37),(.84,.72),(.53,.93),(0,1))
_CAB = ((0,0),(.84,0),(1,.14),(.95,.81),(.78,.96),(0,1))


def _body(b, stations, section, finishes):
    """Loft full cross-sections with continuous UVs and separate strake colors."""
    stations = list(stations)
    contour = list(section) + [(-w,h) for w,h in section[-2:0:-1]]
    n = len(contour)
    rings = [[(x,bottom+h*(top-bottom),w*width) for w,h in contour]
             for x,bottom,top,width in stations]
    for i,(aft,fore) in enumerate(zip(rings,rings[1:])):
        a,c = i/(len(rings)-1), (i+1)/(len(rings)-1)
        for j in range(n):
            k = (j+1)%n
            u,v = j/n,(j+1)/n
            color = finishes[min(j,n-1-j)]
            b._face((aft[j],fore[j],fore[k]),color,((a,u),(c,u),(c,v)))
            b._face((aft[j],fore[k],aft[k]),color,((a,u),(c,v),(a,v)))
    uv = [(.5+.5*w,h) for w,h in contour]
    for ring in (rings[0],rings[-1][::-1]):
        end_uv = uv if ring is rings[0] else uv[::-1]
        center = tuple(sum(dim)/n for dim in zip(*ring))
        for j in range(n):
            b._face((center,ring[j-1],ring[j]),finishes[0],((.5,.5),end_uv[j-1],end_uv[j]))


def _balloon(b):
    with b.part("gondola", pivot=(0.0, 1.48, 0.0)):
        b.lathe((0,0,0),[(.58,0),(.75,.6),(.8,.63),(.8,.73),(.67,.73),(.59,.24)],1,12)
        b.ring((0,.66,0),.78,.045,3,segments=18)
        b.gem((0,1.19,0),(.48,.68,.48),4)
        for i in range(12):
            a = tau*i/12
            if i%2:
                b.rod((.72*cos(a),.65,.72*sin(a)),(.76*cos(a),.30,.76*sin(a)),.082,2,6,.13)
    profile = [(.34,1.5),(.43,1.63),(.76,1.91),(1.09,2.28),(1.26,2.70),
               (1.28,3.08),(1.18,3.47),(.94,3.85),(.56,4.10),(.19,4.20)]
    # Overinflated gores narrow under the suspension tapes. All panels
    # meet edge-to-edge around the envelope with a continuous meridian UV.
    count = 48
    rings = []
    for r,y in profile:
        ring = []
        for i in range(count):
            a = i*tau/count
            d = r*(1+.047*sin(i*tau/8)**2)
            ring.append((d*cos(a),y,d*sin(a)))
        rings.append(ring)
    for k,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for i in range(count):
            j = (i+1)%count
            color = 3 if k in (0,7) else (2,2,5)[i//4%3]
            u,v = i/count,(i+1)/count
            b._face((lo[i],hi[i],hi[j],lo[j]),color,
                    ((u,k/9),(u,(k+1)/9),(v,(k+1)/9),(v,k/9)))
    b.lathe((0,4.18,0),[(.23,0),(.22,.06),(.08,.105)],3,12)
    b.lathe((0,1.42,0),[(.41,0),(.4,.09),(.24,.10)],0,12)
    for i in range(12):
        a = tau*i/12
        strap = [(r*cos(a),y,r*sin(a)) for r,y in [(.69,.64),*profile]]
        for p,q in zip(strap,strap[1:]):
            b.beam(p,q,.038,.048,3)


def _sail(b, x, height, width, color, lateen=False):
    """Cambered canvas under wind, with battens following the belly of the sail."""
    from .roof_surfaces import shell

    def point(i,j):
        u,v = i/6, j/6
        head = 1-.94*v if lateen else 1-.41*v-.52*v**4
        offset = .18*v if lateen else -.13*v*v
        px = x+width*((u-.46)*head+offset)
        py = 1.11+(height-1.23)*v+.21*u*(1-v)
        return px,py,.054+.29*sin(u*tau/2)*head+.046*sin(v*tau)
    rows = [[point(i,j) for j in range(7)] for i in range(7)]
    shell(b,rows,(0,0,-.042),lambda i,j: 3 if i==0 else color)
    for j in (0,2,4,6):
        for i in range(6):
            b.beam(rows[i][j],rows[i+1][j],.037,.067,3)
        bearing = rows[3][j]
        b.rod((x,bearing[1],0),bearing,.033,3,5)


def _mudguard(b,x,z):

    rows = []
    for i in range(11):
        a = .24 + 2.66*i/10
        rows.append([(x+.55*cos(a),.45+.55*sin(a),z+d) for d in (-.17,.17)])
    # The inner edge runs concentrically inside the outer skin.
    inner = [[(x+.89*(u-x),.45+.89*(v-.45),w) for u,v,w in row] for row in rows]
    for i in range(10):
        p,q = rows[i],rows[i+1]
        a,c = inner[i],inner[i+1]
        b._face((p[0],q[0],q[1],p[1]),1)
        b._face((a[1],c[1],c[0],a[0]),0)
        b._face((p[1],q[1],c[1],a[1]),3)
        b._face((p[0],a[0],c[0],q[0]),3)
    b._face((rows[0][0],rows[0][1],inner[0][1],inner[0][0]),1)
    b._face((rows[-1][1],rows[-1][0],inner[-1][0],inner[-1][1]),1)


def _axle(b, x, radius, track, spokes=False):
    b.rod((x,radius,-track),(x,radius,track),.086,0)
    ax_tag = f"{int(round((x + 5.0) * 100))}"
    for side in (-1,1):
        z = side*track
        wname = f"wheel_{ax_tag}_{'r' if side > 0 else 'l'}"
        with b.part(wname, pivot=(x, radius, z)):
            b.ring((x,radius,z),radius*.86,radius*.14,0,'z',16)
            if spokes:
                for i in range(8):
                    a = i*tau/8
                    b.rod((x,radius,z),(x+radius*.84*cos(a),radius+radius*.84*sin(a),z),.026,3,4)
            else:
                b.rod((x,radius,z-.06),(x,radius,z+.06),radius*.77,2,12)
            b.rod((x,radius,z-.12),(x,radius,z+.12),radius*.31,3,8)
            b.rod((x,radius,z),(x,radius,z+.146*side),radius*.18,4,8)


def _light_axle(b, x, radius, track, segs=10, rim_segs=8, with_hub=True):
    """Compact grounded wheel axle with independently spinning wheels."""
    b.rod((x, radius, -track), (x, radius, track), .074, 0, 6)
    ax_tag = f"{int(round((x + 5.0) * 100))}"
    for side in (-1, 1):
        z = side * track
        wname = f"wheel_{ax_tag}_{'r' if side > 0 else 'l'}"
        with b.part(wname, pivot=(x, radius, z)):
            b.rod((x, radius, z - .15), (x, radius, z + .15), radius, 0, segs)
            if with_hub:
                b.rod((x, radius, z - .17), (x, radius, z + .17), radius * .54, 3, rim_segs)
                b.rod((x, radius, z), (x, radius, z + .20 * side), radius * .24, 4, 6)


def _sky_skiff(b):
    """Swept-wing anime aero skiff with glass bubble canopy, twin pulse nacelles and skids."""
    from .roof_surfaces import shell

    # Sleek tapered needle-nose aero fuselage floating cleanly above 3 grounded landing skids.
    _body(b, [
        (-1.92, .72, .88, .12), (-1.42, .48, 1.06, .42), (-.78, .38, 1.12, .54),
        (-.08, .36, 1.10, .56), (.68, .38, 1.04, .50), (1.36, .48, .92, .34),
        (1.88, .58, .78, .16), (2.22, .64, .70, .05),
    ], _FAIRING, (0, 1, 2, 3, 2))
    # Sculpted panoramic bubble canopy + dorsal spine ridge.
    _body(b, [
        (-.62, .98, 1.14, .18), (-.26, 1.00, 1.48, .36), (.34, .98, 1.44, .34),
        (.88, .90, 1.18, .24), (1.18, .82, .96, .12),
    ], _FAIRING, (3, 4, 4, 4, 3))
    b.fin([(-1.72, .92), (-.58, 1.04), (-1.52, 1.46)], 0, .09, 3)

    # Three grounded aero landing skids (nose skid + twin rear skids resting flush at Y=0).
    b.beam((.96, .05, 0), (1.58, .05, 0), .10, .18, 0)
    b.beam((1.16, .08, 0), (.88, .44, 0), .09, .10, 3)
    for s in (-1, 1):
        b.beam((-1.08, .05, s * .56), (-.34, .05, s * .56), .10, .18, 0)
        b.beam((-.72, .08, s * .56), (-.54, .44, s * .34), .09, .10, 3)

    # Swept forward-canted gull wings (continuous top+bottom airfoil shell with +Y outward normal).
    for s in (-1, 1):
        # Build rows along +X (trailing to leading edge), columns along -Z (outer to inner) so (+X)x(-Z)=+Y.
        wing_stations = [
            (0.0, -.74, .66, .66, .46),
            (0.42, -.92, .38, .76, 1.06),
            (0.82, -1.16, .06, .92, 1.62),
            (1.0, -1.28, -.12, 1.02, 1.88),
        ]
        if s == 1:
            cols_order = list(reversed(wing_stations))  # +Z outer -> inner (-Z direction)
        else:
            cols_order = wing_stations                  # inner -> -Z outer (-Z direction)
        rows = []
        for u_i in range(4):
            u = u_i / 3.0  # trailing (-X) -> leading (+X)
            row = []
            for frac, x0, x1, y_base, z_abs in cols_order:
                x = x0 + (x1 - x0) * u
                camber = .07 * sin(u * tau / 2.0) * (1.0 - .4 * frac)
                row.append((x, y_base + camber, s * z_abs))
            rows.append(row)
        shell(b, rows, (0, -.08, 0), lambda i, j: 3 if i == 2 else (2 if j % 2 else 1), 3)
        # Glowing leading-edge wing energy strips + wingtip stabilizer winglets.
        b.beam((.52, .70, s * .54), (-.08, 1.04, s * 1.86), .05, .07, 4)
        b.fin([(-1.26, .96), (-.16, 1.02), (-.88, 1.44)], s * 1.86, .06, 2)

        # Twin under-wing podded pulse-jet turbines + spinning intake/exhaust rings.
        tz = s * .66
        b.rod((-1.62, .56, tz), (.12, .58, tz), .24, 0, 10, .18)
        with b.part(f"turbine_{'r' if s > 0 else 'l'}", pivot=(-1.64, .56, tz)):
            b.ring((-1.64, .56, tz), .24, .048, 4, "x", 12)
            b.rod((-1.78, .56, tz), (-1.58, .56, tz), .15, 4, 8, .20)
        b.ring((.12, .58, tz), .18, .036, 3, "x", 10)
        b.beam((-.72, .62, s * .42), (-.72, .58, tz), .10, .12, 3)
        # Canted twin tail stabilizers.
        b.beam((-1.72, .78, s * .22), (-1.94, 1.42, s * .64), .24, .06, 2)
        b.beam((-1.90, 1.38, s * .62), (-1.62, 1.24, s * .48), .05, .06, 4)


def _rally_buggy(b):
    """Faceted off-road rally buggy with tubular roll cage, flared fenders, spare tire and rear wing."""
    radius = .42
    for x in (-.94, .96):
        _light_axle(b, x, radius, .82, segs=12, rim_segs=8, with_hub=True)

    # Sculpted rally raid nose & open-cockpit wedge chassis.
    _body(b, [
        (-1.46, .58, .92, .44), (-1.12, .50, 1.12, .62), (-.38, .44, .94, .64),
        (.48, .44, 1.02, .60), (1.16, .50, .92, .48), (1.50, .54, .74, .36),
    ], _FAIRING, (0, 1, 2, 3, 2))
    # Front aluminum skid plate, tubular bull-bar bumper & dashboard console.
    b.beam((1.24, .42, 0), (1.60, .62, 0), .12, .66, 3)
    b.beam((1.58, .66, -.44), (1.58, .66, .44), .08, .08, 3)
    b.box((.42, 1.02, 0), (.24, .18, .72), 0)
    b.ring((.26, 1.10, .20), .14, .024, 3, "x", 8)
    # Dual wishbone suspension struts, side rock-sliders & faceted fender flares.
    for x in (-.94, .96):
        for s in (-1, 1):
            b.beam((x, .58, s * .42), (x, radius, s * .72), .07, .07, 3)
            b.beam((x, .46, s * .44), (x, radius + .08, s * .70), .055, .055, 0)
            b.fin([(x - .42, .82), (x - .18, 1.04), (x + .18, 1.04), (x + .42, .82)], s * .78, .24, 1)
    # Open tubular roll cage, side rock-sliders & twin bucket seatbacks.
    for s in (-1, 1):
        z = s * .44
        b.beam((-.52, .48, s * .66), (.56, .48, s * .66), .08, .10, 3)
        b.beam((.56, .98, z), (.12, 1.56, z * .86), .068, .068, 3)
        b.beam((.12, 1.56, z * .86), (-.74, 1.54, z * .86), .068, .068, 3)
        b.beam((-.74, 1.54, z * .86), (-1.18, 1.04, z), .068, .068, 3)
        b.beam((-.52, .94, z), (-.68, 1.54, z * .86), .058, .058, 3)
        b.beam((-.34, .82, s * .24), (-.50, 1.32, s * .24), .26, .10, 0)
        b.box((1.44, .76, s * .28), (.10, .14, .16), 4)
        b.box((-1.42, .84, s * .28), (.10, .10, .18), 4)
        b.rod((-1.26, .74, s * .24), (-1.62, .98, s * .26), .068, 0, 8)
    # Rear deck mounted spare tire + hood air scoop.
    b.rod((-1.08, 1.12, 0), (-.84, 1.24, 0), .32, 0, 10)
    b.ring((-.96, 1.18, 0), .24, .05, 3, "y", 10)
    b.box((.88, 1.00, 0), (.36, .10, .30), 3)
    # Roof cross-bars + twin glowing rally roof fog lights.
    b.beam((.12, 1.56, -.38), (.12, 1.56, .38), .07, .07, 3)
    b.beam((-.74, 1.54, -.38), (-.74, 1.54, .38), .07, .07, 3)
    for s in (-1, 1):
        b.rod((.14, 1.66, s * .18), (.26, 1.66, s * .18), .085, 4, 8)
    # High-mounted twin-strut rear rally spoiler wing.
    for s in (-1, 1):
        b.beam((-1.24, 1.02, s * .34), (-1.44, 1.52, s * .38), .10, .06, 3)
    b.beam((-1.46, 1.54, -.64), (-1.46, 1.54, .64), .28, .07, 2)


def _ward_ambulance(b):
    """Authentic PS1 horror low-poly utility ambulance van (<= 580 tris, grounded on Y=0)."""
    radius = .36
    # Compact 8-seg grounded tires resting flush at Y=0 (independently spinning wheels!).
    for x in (-.88, .88):
        b.beam((x, radius, -.72), (x, radius, .72), .10, .10, 0)
        ax_tag = f"{int(round((x + 5.0) * 100))}"
        for s in (-1, 1):
            z = s * .72
            with b.part(f"wheel_{ax_tag}_{'r' if s > 0 else 'l'}", pivot=(x, radius, z)):
                b.rod((x, radius, z - .12), (x, radius, z + .12), radius, 0, 8)
                b.box((x, radius, z + s * .12), (.24, .24, .05), 3)

    # Sculpted ambulance van silhouette: chamfered box cabin + sloped windshield + stub hood.
    _van = ((0, 0), (.88, 0), (1.0, .18), (.94, .88), (0, 1.0))
    _body(b, [
        (-1.46, .42, 1.88, .68), (.28, .42, 1.90, .70),
        (.48, .42, 1.84, .68), (.82, .42, 1.24, .66),
        (1.42, .44, 1.12, .62),
    ], _van, (0, 1, 2, 1))
    # Front & rear steel bumpers + rear entry step + radiator grille + roof vent.
    b.box((1.48, .48, 0), (.14, .18, 1.32), 0)
    b.box((-1.54, .46, 0), (.20, .16, 1.36), 0)
    b.box((1.43, .82, 0), (.06, .34, .74), 0)
    b.box((-.68, 1.94, 0), (.42, .10, .46), 0)
    # Recessed dark windshield strip + rear double door seam + rear red windows.
    b.beam((.56, 1.46, -.54), (.56, 1.46, .54), .34, .10, 0)
    b.box((-1.47, 1.18, 0), (.06, 1.20, .06), 0)
    # Iconic ambulance roof lightbar with glowing twin beacons, headlights, mirrors & side crosses.
    b.box((.22, 1.96, 0), (.26, .12, .92), 3)
    for s in (-1, 1):
        b.box((.22, 2.02, s * .30), (.22, .14, .26), 4)
        b.box((1.43, .84, s * .46), (.08, .16, .18), 4)
        b.box((-1.47, 1.46, s * .32), (.05, .30, .42), 0)
        b.beam((.76, 1.26, s * .66), (.76, 1.28, s * .84), .05, .05, 0)
        b.box((.76, 1.34, s * .84), (.07, .18, .12), 3)
        b.box((-.54, 1.24, s * .69), (1.36, .14, .05), 3)
        b.box((-.54, 1.24, s * .70), (.16, .54, .05), 4)


def _steam_loco(b):
    """HD-2D brass-and-iron miniature steam tram with cowcatcher, riveted boiler and domed cab."""
    radius = .36
    # Three coupled flanged wheel axles (12-seg so wheels rest flush at Y=0) + brass side-rods.
    for x in (-.94, .0, .94):
        _light_axle(b, x, radius, .70, segs=12, rim_segs=8, with_hub=True)
    for s in (-1, 1):
        b.beam((-.96, radius, s * .84), (.96, radius, s * .84), .09, .06, 3)

    # Stepped iron chassis frame resting over axles.
    _body(b, [
        (-1.46, .42, .74, .66), (1.40, .42, .74, .66),
    ], _CAB, (0, 0, 1, 3, 1))
    # Angled iron cowcatcher grate at front nose (X from +1.36 to +1.88).
    b.beam((1.36, .44, -.64), (1.84, .18, 0), .10, .10, 3)
    b.beam((1.36, .44, .64), (1.84, .18, 0), .10, .10, 3)
    b.beam((1.36, .20, -.64), (1.84, .18, 0), .09, .09, 0)
    b.beam((1.36, .20, .64), (1.84, .18, 0), .09, .09, 0)
    for s in (-1, 1):
        for f in (.28, .58):
            b.beam((1.38, .48, s * .56 * f), (1.76, .20, s * .24 * f), .06, .06, 3)

    # Horizontal cylindrical boiler + 3 brass boiler bands + front smokebox & glowing brass headlamp.
    b.rod((-.36, 1.18, 0), (1.36, 1.18, 0), .48, 1, 12)
    b.rod((1.34, 1.18, 0), (1.46, 1.18, 0), .38, 0, 10)
    for bx in (-.06, .52, 1.12):
        b.ring((bx, 1.18, 0), .49, .042, 3, "x", 12)
    # Glowing brass front headlamp mounted above smokebox.
    b.box((1.38, 1.72, 0), (.24, .24, .24), 3)
    b.rod((1.48, 1.72, 0), (1.58, 1.72, 0), .13, 4, 8)
    # Flared diamond smokestack funnel & brass steam dome.
    b.lathe((1.06, 1.56, 0), [
        (.18, 0), (.15, .36), (.26, .66), (.30, .74), (.24, .82), (.14, .82),
    ], 0, 10)
    b.ring((1.06, 2.30, 0), .29, .04, 3, "y", 10)
    b.lathe((.32, 1.60, 0), [(.24, 0), (.24, .24), (.19, .38), (.07, .44)], 3, 10)

    # Rear stepped engineer's cab with arched overhanging roof, brass corner posts and glowing firebox.
    b.box((-.88, 1.06, 0), (1.06, .66, 1.24), 2)
    b.box((-.40, 1.16, 0), (.16, .48, .66), 4)  # Warm firebox glow inside cab
    for sx in (-1.36, -.42):
        for sz in (-1, 1):
            b.beam((sx, 1.38, sz * .58), (sx, 2.08, sz * .58), .10, .10, 3)
    # Stepped arched overhang cab roof.
    _body(b, [
        (-1.54, 2.04, 2.28, .76), (-.88, 2.06, 2.38, .78), (-.26, 2.04, 2.28, .76),
    ], _FAIRING, (3, 1, 2, 3, 2))
    # Rear coal bunker lip + brass safety handrail along boiler flanks.
    b.box((-1.42, .94, 0), (.28, .44, 1.10), 0)
    for s in (-1, 1):
        b.beam((-.38, 1.28, s * .56), (1.28, 1.28, s * .56), .05, .05, 3)


def build(b, family):
    if family == "sky_skiff":
        _sky_skiff(b)
        return
    if family == "rally_buggy":
        _rally_buggy(b)
        return
    if family == "ward_ambulance":
        _ward_ambulance(b)
        return
    if family == "steam_loco":
        _steam_loco(b)
        return
    if family in ("ramjet_bike","cloud_junk","sand_sled"):
        _skimmer(b, family)
        return
    if family == "balloon_ferry":
        _balloon(b)
        return

    radius = .32 if family in ("survey_rover","mine_cart") else .45
    base = radius+.23
    for x in (-.91,.91):
        _axle(b,x,radius,.76,family in ("moon_carriage","merchant_wagon"))
    _body(b,[(-1.45,base-.04,base+.09,.48),(-1.26,base-.16,base+.18,.64),
             (-.88,base-.20,base+.18,.66),(.90,base-.20,base+.18,.66),
             (1.27,base-.14,base+.17,.6),(1.46,base-.03,base+.12,.49)],
          _CAB,(0,0,1,3,2))
    if family == "survey_rover":
        _body(b,[(-1.39,.61,.83,.37),(-1.08,.58,1.17,.52),(-.51,.61,1.22,.55),
                 (.20,.65,1.07,.54),(.81,.67,1.04,.58),(1.39,.62,.84,.40)],
              _FAIRING,(0,1,2,2,1))
        _axle(b,0,radius,.76)
        for side in (-1,1):
            for x in (-.91,.91):
                b.beam((x,radius,.9*side),(0,.67,.9*side),.10,.07,1)
            b.beam((0,.67,.9*side),(0,radius,.9*side),.11,.07,3)
            b.box((-.49,.88,.88*side),(1.49,.08,.76),0)
            for x in (-.98,.08):
                b.beam((x,.69,.38*side),(x,.87,1.16*side),.063,.057,3)
            for i in range(8):
                b.beam((-1.12+i*.18,.937,.88*side-.355),(-1.12+i*.18,.937,.88*side+.355),.155,.04,2)
        b.rod((.86,base,0),(.86,1.76,0),.091,3)
        _body(b,[(.54,1.68,1.85,.31),(.74,1.56,1.99,.54),(.96,1.56,2,.56),
                 (1.10,1.61,1.96,.51)],_CAB,(1,0,2,2,1))
        for x in (-1.12,-.88,-.64,-.4):
            b.beam((x,1.138,-.41),(x,1.138,.41),.10,.12,0)
        for side in (-1,1):
            b.rod((1,1.8,side*.28),(1.16,1.8,side*.28),.13,0)
            b.rod((1.16,1.8,side*.28),(1.18,1.8,side*.28),.09,4)
            b.ring((1.14,1.8,side*.28),.134,.024,3,'x',10)
            b.rod((.66,1.85,side*.26),(.56,2.17,side*.35),.022,3,5)
    elif family in ("yard_tug","moon_carriage"):
        for x in (-.91,.91):
            for z in (-.76,.76):
                _mudguard(b,x,z)
        if family == "yard_tug":
            _body(b,[(-1.21,.82,1.39,.51),(-1.11,.82,2.09,.61),(-.91,.81,2.16,.63),
                     (-.21,.81,2.14,.62),(.13,.82,1.41,.57),(.19,.81,1.18,.46)],
                  _CAB,(0,1,0,0,1))
            _body(b,[(.10,.84,1.37,.49),(.37,.83,1.38,.61),(1.17,.83,1.26,.58),
                     (1.39,.8,1.19,.5),(1.44,.83,1.14,.45)],_CAB,(1,1,3,3,3))
            for s in (-1,1):
                z = s*.58
                b.beam((-1.1,.87,z),(-1.06,2.07,z),.076,.085,3)
                b.beam((-.18,2.04,z),(.13,1.36,z),.078,.089,3)
                b.beam((-1.08,1.41,z),(.14,1.36,z),.076,.082,3)
                b.beam((-.44,1.38,z),(-.44,2.11,z),.063,.08,3)
                b.fin([(-1.05,.86),(.12,.86),(.12,1.35),(-1.05,1.4)],z,.07,2)
                b.beam((-.73,1.28,z*1.07),(-.55,1.28,z*1.07),.054,.071,0)
                b.rod((1.35,1.03,s*.37),(1.49,1.03,s*.37),.094,5,8)
            for i in range(5):
                z = (i-2)*.116
                b.beam((1.45,.87,z),(1.45,1.12,z),.034,.060,0)
            b.lathe((-.58,2.11,0),[(.16,0),(.16,.07),(.11,.19)],4)
        else:
            _body(b,[(-1.36,.90,1.82,.44),(-1.19,.81,2.06,.60),(-.85,.78,2.18,.64),
                     (0,.81,2.25,.65),(.85,.78,2.18,.64),(1.19,.81,2.06,.60),
                     (1.36,.9,1.82,.44)],_CAB,(1,2,0,1,1))
            _body(b,[(-1.38,1.93,2.09,.53),(-1.04,2,2.36,.74),
                     (-.28,2.12,2.44,.68),(0,2.12,2.72,.69),
                     (.28,2.12,2.44,.68),(1.04,2,2.36,.74),
                     (1.38,1.93,2.09,.53)],_FAIRING,(0,3,2,2,1))
            for s in (-1,1):
                z = s*.61
                b.beam((-1.27,1.18,z),(1.27,1.18,z),.068,.09,3)
                for x in (-.86,0,.86):
                    b.beam((x-.37,1.18,z),(x-.29,1.72,z),.064,.076,3)
                    b.beam((x-.29,1.72,z),(x,1.93,z),.064,.076,3)
                    b.beam((x,1.93,z),(x+.29,1.72,z),.064,.076,3)
                    b.beam((x+.29,1.72,z),(x+.37,1.18,z),.064,.076,3)
                for x in (-1.36,1.36):
                    b.rod((x*.91,1.84,s*.44),(x,1.65,s*.45),.044,3,5)
                    b.gem((x,1.45,s*.45),(.27,.52,.27),4)
    elif family == "festival_float":
        b.lathe((0,base+.15,0),[(.48,0),(.53,.065),(.36,.25),(.33,.34),(.45,.43),
                (.54,.70),(.595,.92),(.60,1.15),(.566,1.39),(.47,1.67),
                (.32,1.96),(.14,2.24),(.032,2.35)],2,16)
        b.lathe((0,base+1.84,0),[(.478,0),(.348,.26),(.173,.552),(.034,.684)],3,16)
        for y in (1.62,2.13):
            b.ring((0,y,0),.55,.063,5)
        for s in (-1,1):
            b.fin([(s*.29,.86),(s*.98,.86),(s*.46,1.72)],0,.3,3)
        b.rod((0,1.88,.45),(0,1.88,.62),.19,0,12)
        b.ring((0,1.88,.62),.19,.035,4,'z')
    else:
        for i in range(4):
            y = base+.25+i*.17
            for s in (-1,1):
                if family == "merchant_wagon":
                    b.beam((-1.34,y,s*.56),(1.34,y,s*.56),.15,.12,2)
                b.beam((s*1.3,y,-.555),(s*1.3,y,.555),.12,.15,1)
        for x in (-1.16,1.16):
            for s in (-1,1):
                b.box((x,base+.51,s*.62),(.12,.8,.10),3)
        if family == "merchant_wagon":
            b.beam((1.26,base,0),(2.66,base+.1,0),.17,.17,1)
            # The cover sags between three raised hoops. Connect its inner
            # and outer surfaces at the open ends so the cabin remains hollow.
            def loop(x,r):
                return [(x,1.54+r*sin(i*tau/24),r*cos(i*tau/24)) for i in range(13)]
            bows = [(-1.3,.70),(-1.24,.72),(-.65,.635),(0,.72),(.65,.635),(1.24,.72),(1.3,.70)]
            for color, offset in ((5,0),(1,-.049)):
                rows = [loop(x,r+offset) for x,r in bows]
                if offset:
                    rows.reverse()
                for a,c in zip(rows,rows[1:]):
                    for i in range(12):
                        b._face((a[i],c[i],c[i+1],a[i+1]),color)
            for s in (-1,1):
                rows = [loop(1.30*s,r) for r in (.651,.70)]
                a,c = rows[::s]
                for i in range(12):
                    b._face((a[i],c[i],c[i+1],a[i+1]),3)
            for x in (-1.24,0,1.24):
                b.ring((x,1.54,0),.7,.047,3,'x',20)
        else:
            # Flared folded hopper with a double-thickness rim.
            for s in (-1,1):
                b.fin([(-1.23,.77),(1.23,.77),(1.5,1.43),(-1.5,1.43)],s*.565,.123,1)
                b.beam((-1.53,1.43,s*.565),(1.53,1.43,s*.565),.086,.19,3)
                for k in (-1,1):
                    b.beam((k*1.13,.74,s*.645),(k*1.42,1.42,s*.645),.094,.086,0)
                    for y in (.84,1.34):
                        x = k*(1.13+(y-.74)*.42)
                        b.rod((x,y,s*.66),(x,y,s*.71),.047,3,4)
            for i in range(7):
                b.gem(((i-3)*.31,1.32,.21*(-1)**i),(.65,.69+.22*(i%3),.62),4 if i%3 else 3,4)


def _skimmer(b, family):
    if family == "ramjet_bike":
        # Sculpted hover-chassis, cockpit cowling, swept handlebars and twin ramjet turbines.
        _body(b,[(-1.95,.69,.79,.13),(-1.5,.40,1.03,.54),(-1.16,.23,1.09,.58),
                 (-.7,.17,.88,.39),(-.04,.18,.88,.34),(.46,.22,1.17,.46),
                 (.97,.28,1.15,.48),(1.52,.49,.98,.39),(1.93,.72,.86,.16),
                 (2.15,.83,.87,.065)],_FAIRING,(0,1,2,1,2))
        _body(b,[(.11,.87,1.15,.14),(.39,1.06,1.42,.30),(.72,1.05,1.34,.34),
                 (1.04,1.02,1.17,.19),(1.23,.92,1.06,.13)],_FAIRING,(1,0,0,0,0))
        _body(b,[(-1.27,.84,1.20,.25),(-.95,.85,1.14,.32),(-.63,.82,1.01,.27),
                 (-.12,.79,.97,.23),(.18,.89,1.04,.15)],_FAIRING,(0,3,0,0,0))
        b.beam((.54,1.18,-.28),(.54,1.18,.28),.10,.10,3)
        b.box((.66,1.20,0),(.24,.10,.34),4)
        for x in (-.88,.92):
            b.lathe((x,.18,0),[(.28,0),(.32,.07),(.20,.14)],0,8)
            b.ring((x,.19,0),.26,.04,4,'y',10)
        for s in (-1,1):
            z = s*.56
            b.rod((-1.84,.48,z),(-.12,.54,z),.33,0,10,.19)
            with b.part(f"turbine_{'r' if s > 0 else 'l'}", pivot=(-1.85, .48, z)):
                b.ring((-1.85,.48,z),.31,.052,4,'x',12)
                b.rod((-1.98,.48,z),(-1.82,.48,z),.18,4,8,.24)
                for i in range(8):
                    a = i*tau/8
                    b.beam((-1.90,.48,z),(-1.88,.48+.27*cos(a),z+.27*sin(a)),.064,.032,3)
            b.ring((-.14,.54,z),.20,.038,3,'x',10)
            fork = [(-.42,.56,z),(.56,.66,z), (1.44,.76,s*.46),(2.06,.83,s*.10)]
            for u,v in zip(fork,fork[1:]):
                b.beam(u,v,.13,.16,3)
                b.beam((u[0],u[1]+.076,u[2]),(v[0],v[1]+.076,v[2]),.037,.060,4)
            b.beam((.52,1.18,s*.24),(.76,1.34,s*.58),.075,.075,3)
            b.rod((.76,1.34,s*.58),(.72,1.34,s*.82),.055,4,6)
            b.fin([(-1.72,.68),(-1.12,.68),(-1.58,1.16)],z,.065,2)
        return

    stations = [(-2.09,.87,1.18,.33),(-1.72,.46,1.12,.54),(-1.21,.26,1.10,.61),
                (-.98,.19,.76,.58),(-.3,.11,.70,.63),(.42,.13,.72,.63),
                (1.08,.24,.76,.56),(1.53,.42,.91,.52),(1.95,.73,1.14,.34),(2.43,1.26,1.38,.053)]
    if family == "sand_sled":
        stations = [(-1.92,.62,.80,.27),(-1.42,.28,.73,.56),(-.96,.22,.71,.59),
                    (0,.20,.7,.64),(.89,.24,.71,.56),(1.52,.43,.75,.51),
                    (1.87,.73,.89,.32),(2.12,.94,1.02,.062)]
    _body(b,stations,_HULL,(0,1,2,3,1))
    if family == "sand_sled":
        # Planked deck, runner skis, bowsprit, lashed expedition cargo and lateen rig.
        for k in range(-4,5):
            b.box((k*.36,.68,0),(.32,.08,.96),2 if k%2 else 1)
        b.beam((1.62,.82,0),(2.72,1.26,0),.12,.14,3)
        b.ring((2.72,1.26,0),.16,.035,3,'z',10)
        b.gem((2.72,1.26,0),(.20,.26,.16),4,6)
        b.box((-1.18,.94,-.18),(.58,.46,.46),2)
        b.box((-1.18,.94,-.18),(.62,.10,.50),3)
        b.lathe((-1.08,.72,.28),[(.14,0),(.20,.18),(.18,.34),(.09,.44),(.12,.52)],4,8)
        b.beam((-1.78,.78,0),(-2.22,.56,0),.09,.09,3)
        b.fin([(-2.24,.56),(-1.86,.74),(-2.16,.18)],0,.07,2)
        for s in (-1,1):
            z = s*.62
            b.beam((-1.68,.08,z),(1.48,.08,z),.14,.16,3)
            b.beam((1.48,.08,z),(2.02,.56,z),.14,.16,3)
            b.beam((-1.76,.76,s*.48),(1.94,.90,s*.48),.09,.10,3)
            for x in (-.94,.04,.94):
                b.rod((x,.10,z),(x,.48,s*.40),.078,0,6)
                b.rod((x,.70,s*.48),(x,.96,s*.48),.045,3,6)
            b.beam((-1.72,.96,s*.48),(1.88,1.06,s*.48),.055,.06,2)
        for x in (-.94,.94):
            b.beam((x,.10,-.62),(x,.10,.62),.09,.09,0)
        mx, mh, mw = -.26, 3.24, 1.98
        b.rod((mx,.68,0),(mx,mh,0),.082,0,8,.044)
        b.ring((mx,1.02,0),.12,.03,3,'y',10)
        with b.part("sails", pivot=(mx, 1.10, 0.0)):
            _sail(b,mx,mh,mw,5,lateen=True)
            b.fin([(mx,mh),(mx-.58,mh-.14),(mx,mh-.28)],0,.045,4)
        for s in (-1,1):
            b.rod((mx,mh-.34,0),(mx-.84,.96,s*.46),.022,3,5)
        b.rod((mx,mh-.24,0),(2.54,1.20,0),.022,3,5)
        return

    # Mythic eastern sky junk with raised stern pavilion, curved eave roof, side fins and ribbed sails.
    for k in range(-4,5):
        b.box((k*.38,.66,0),(.34,.08,.98),2 if k%2 else 1)
    # Stern pavilion cabin with swept roof eaves
    b.box((-1.54,1.36,0),(.82,.56,.88),1)
    b.box((-1.12,1.36,0),(.08,.36,.52),4)
    b.fin([(-2.08,1.64),(-1.54,1.98),(-1.00,1.64)],0,1.16,2)
    for s in (-1,1):
        b.box((-1.54,1.36,s*.45),(.54,.30,.06),4)
        b.beam((-2.08,1.64,s*.58),(-1.54,1.98,s*.58),.07,.07,3)
        b.beam((-1.54,1.98,s*.58),(-1.00,1.64,s*.58),.07,.07,3)
        b.beam((-1.86,.72,s*.50),(2.06,.92,s*.50),.12,.12,3)
        b.beam((-1.82,.96,s*.50),(1.88,1.08,s*.50),.06,.06,3)
        for x in (-1.02,-.24,.54,1.32):
            b.rod((x,.70,s*.50),(x,.98,s*.50),.042,3,6)
        b.fin([(-.56,.52),(.58,.58),(.24,.18),(-.44,.22)],s*.66,.065,2)
        b.beam((-.56,.52,s*.68),(.58,.58,s*.68),.06,.06,3)
        b.rod((-2.02,1.12,s*.44),(-2.02,.84,s*.44),.03,3,5)
        b.gem((-2.02,.76,s*.44),(.22,.34,.22),4,6)
        b.rod((2.24,1.26,s*.36),(2.24,.96,s*.36),.03,3,5)
        b.gem((2.24,.88,s*.36),(.20,.32,.20),4,6)
    b.rod((-1.54,1.98,-.62),(-1.54,1.98,.62),.08,3,8)
    b.gem((-1.54,2.08,0),(.26,.34,.26),4,6)
    for x, h, w in [(-.66,2.72,1.26),(.64,3.34,1.56)]:
        b.rod((x,.66,0),(x,h,0),.078,0,8,.044)
        b.ring((x,h-.48,0),.18,.042,3,'y',10)
        with b.part("sails", pivot=(0.0, 1.15, 0.0)):
            _sail(b,x,h,w,5 if x<0 else 2)
            b.fin([(x,h),(x-.57,h-.14),(x,h-.28)],0,.045,4)
