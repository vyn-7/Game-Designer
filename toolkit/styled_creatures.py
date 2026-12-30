"""Small companion sculptures with style-specific anatomy and headpieces."""

from . import creature_surfaces as surfaces

FAMILIES = {
    "watch_owl": "Perched owl with a facial disc, layered flight feathers and talons",
    "sand_scarab": "Six-legged beetle with a split carapace and forked mandibles",
    "reef_jelly": "Floating bell with a scalloped skirt and curling tentacles",
    "lantern_fox": "Seated fox with tall ears, cheek tufts and a swept brush",
    "dragonfly": "Four-winged flier with a jointed tail and paired compound eyes",
    "stone_warden": "Walking guardian with articulated fists and a recessed chest jewel",
}

# Appendage reach and headpiece motif.
_TRAITS = {
    "realistic_industrial": (.94, "cage"),
    "anime_action": (1.34, "sail"),
    "dark_fantasy": (1.20, "antler"),
    "cyberpunk_neon": (1.18, "aerial"),
    "stylized_adventure": (.96, "sprout"),
    "lowpoly_vibrant": (1.09, "crystal"),
    "retro_psx_horror": (1.36, "broken"),
    "voxel_craft": (.87, "steps"),
    "mecha_scifi": (1.15, "sensor"),
    "cel_cartoon": (.78, "pom"),
    "pixel_3d_hd2d": (.91, "star"),
    "medieval_fantasy": (1.01, "crown"),
    "mythic_eastern": (1.26, "crest"),
    "desert_nomad": (1.08, "sun"),
}


def _headpiece(b, y, z, size, motif):
    def p(x, h, dz=0):
        return (x*size, y+h*size, z+dz*size)

    for side in (-1, 1):
        foot = p(.22*side, -.12)
        if motif in ("antler", "broken"):
            high = .22 if side == -1 and motif == "broken" else .89
            elbow = p(side*.54, high*.54)
            b.rod(foot, elbow, .11*size, 3, 6, .068*size)
            b.rod(elbow,p(side*.48,high),.075*size,5,6,.009*size)
            b.rod(elbow,p(side*.83,high*.76),.06*size,3,5,.009*size)
        elif motif in ("sail", "crest"):
            for i in range(3):
                tip = p(side*(.98-i*.21), .33+i*.19, -.38)
                b.rod(foot,tip,.15*size, (3,4,2)[i],4,.008*size)
        elif motif in ("aerial", "sensor"):
            end = p(side*.58,.72 if motif == "aerial" else .23)
            b.beam(foot,end,size*.1,size*.12,0)
            b.box(end,(size*.18,size*.25,size*.19),4)
            if motif == "sensor":
                b.rod(end,p(.58*side,.38,-.62),.085*size,2,6)
        elif motif in ("crown", "steps", "cage"):
            b.beam(foot,p(side*.35,.34),.14*size,.17*size,3)
            if motif == "crown":
                b.gem(p(side*.35,.39),(.23*size,.37*size,.23*size),4)
            elif motif == "steps":
                b.box(p(side*.48,.32),(.32*size,.22*size,.2*size),2)
        elif motif in ("sprout", "pom"):
            tip = p(side*.42,.34,-.15)
            b.rod(foot,tip,.045*size,3,5)
            x, h, d = tip
            length = size*(.64 if motif=="sprout" else .36)
            surfaces.sections(b, [(h+v*length,x,d,r*size,r*size)
                                  for v,r in ((-.46,.08),(-.15,.18),(.13,.18),(.46,.065))],4,8)
    if motif in ("crystal","star","sun"):
        b.gem(p(0,.19),(.52*size,.90*size,.38*size),4)
        if motif == "sun":
            b.ring(p(0,.31),.37*size,.045*size,3,'z')
        if motif == "star":
            b.gem(p(0,.22),(.84*size,.24*size,.20*size),3,4)
    elif motif in ("crown", "steps", "cage"):
        b.beam(p(-.39,.23),p(.39,.23),size*.14,size*.18,3)
        b.box(p(0,.32),(.23*size,.32*size,.2*size),4)


def build(b, family):
    reach, motif = _TRAITS[b.style]
    sculpt = {
        "watch_owl": surfaces.owl,
        "lantern_fox": surfaces.fox,
        "stone_warden": surfaces.warden,
        "reef_jelly": surfaces.jelly,
        "sand_scarab": surfaces.scarab,
        "dragonfly": surfaces.dragonfly,
    }
    sculpt[family](b, reach, motif, _headpiece)
