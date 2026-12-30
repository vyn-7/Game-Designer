"""Low-poly solid construction for the style catalog. Y is up and +Z faces the viewer."""
from __future__ import annotations

from math import cos, hypot, sin, tau
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .mesh_generator import MeshData

# Radial cuts, then sRGB swatches for recesses, body, panels, edging, focal point and highlights.
FINISHES = {
    "realistic_industrial": (12, "202830 475358 858b83 de853a ffd455 e1dcc7"),
    "anime_action": (12, "231a45 583e83 cd395c ffa864 52edf3 fff1e0"),
    "dark_fantasy": (12, "161424 343249 604467 a08160 e35736 dfc79e"),
    "cyberpunk_neon": (12, "0d1429 273457 6552a6 f74799 35f6f3 d2f5ff"),
    "stylized_adventure": (12, "302038 995036 448878 e6a650 8ee396 ffedbc"),
    "lowpoly_vibrant": (6, "252347 2858a4 19acb0 f8bd36 ff5e49 fff4cb"),
    "retro_psx_horror": (5, "171d1a 404138 736450 9a4936 c6df7e dacca5"),
    "voxel_craft": (4, "292335 834630 b47f48 59b18a ffd04a ffe4bd"),
    "mecha_scifi": (12, "182330 465671 becbd5 ef6042 59defb f1f7ff"),
    "cel_cartoon": (12, "301c47 8551bc f3595c f8ae2b 6aefce fff0df"),
    "pixel_3d_hd2d": (8, "282342 73454a a96444 f8bc54 63dec0 ffe2ad"),
    "medieval_fantasy": (12, "232638 48303a 45648b c99b56 cb333f e3dcc4"),
    "mythic_eastern": (12, "172632 963835 24776c e8b958 83f3c0 fff1dc"),
    "desert_nomad": (10, "352236 914731 d78c49 f6c673 2bcecb ffe8bc"),
}

FACETED_STYLES = frozenset({"lowpoly_vibrant", "retro_psx_horror", "voxel_craft", "pixel_3d_hd2d"})


# Style-calibrated glTF PBR finish (metallicFactor, roughnessFactor).
SURFACE_FINISHES = {
    "realistic_industrial": (0.22, 0.50),
    "anime_action": (0.04, 0.68),
    "dark_fantasy": (0.16, 0.56),
    "cyberpunk_neon": (0.26, 0.36),
    "stylized_adventure": (0.04, 0.72),
    "lowpoly_vibrant": (0.00, 0.78),
    "retro_psx_horror": (0.05, 0.84),
    "voxel_craft": (0.00, 0.80),
    "mecha_scifi": (0.34, 0.38),
    "cel_cartoon": (0.00, 0.78),
    "pixel_3d_hd2d": (0.02, 0.76),
    "medieval_fantasy": (0.18, 0.54),
    "mythic_eastern": (0.12, 0.48),
    "desert_nomad": (0.14, 0.62),
}


def _unit(v):
    length = hypot(*v)
    if length < 1e-12:
        raise ValueError("Collapsed mesh axis or face")
    return tuple(x / length for x in v)


def _cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def _sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


class _PartScope:
    def __init__(self, workshop: Workshop, name: str, pivot: tuple[float, float, float], parent: str):
        self._w = workshop
        self._name = name
        self._pivot = (float(pivot[0]), float(pivot[1]), float(pivot[2]))
        self._parent = parent
        self._prev = "root"

    def __enter__(self):
        self._prev = self._w._active_part
        self._w._register_part(self._name, self._pivot, self._parent)
        self._w._active_part = self._name
        return self

    def __exit__(self, exc_type, exc, tb):
        self._w._active_part = self._prev
        return False


class Workshop:
    """Solid geometry builder with auto-smooth crease shading and articulated part tagging."""

    def __init__(self, mesh: MeshData, style: str):
        self.mesh = mesh
        self.style = style
        self.retro = style == "retro_psx_horror"
        self.faceted = style in FACETED_STYLES
        self.sides, swatches = FINISHES[style]
        self.palette = [tuple(bytes.fromhex(s)) for s in swatches.split()]
        self._active_part = "root"
        self._part_map: dict[str, dict] = {}
        # The packed ORM map carries local metalness and roughness.
        mesh.metallic = mesh.roughness = 1.0

    def _register_part(self, name: str, pivot: tuple[float, float, float], parent: str) -> dict:
        entry = self._part_map.get(name)
        if entry is None:
            entry = {"name": name, "parent": parent, "pivot": pivot, "tris": []}
            self._part_map[name] = entry
            self.mesh.parts.append(entry)
        return entry

    def part(self, name: str, pivot: tuple[float, float, float] = (0.0, 0.0, 0.0), parent: str | None = None):
        """Tag all geometry built inside this block as an articulated child node around `pivot`."""
        parent_name = self._active_part if parent is None else parent
        return _PartScope(self, name, pivot, parent_name)

    def _record_tris(self, tri_start: int, tri_end: int) -> None:
        if self._active_part != "root" and tri_end > tri_start:
            self._part_map[self._active_part]["tris"].extend(range(tri_start, tri_end))

    def _face(self, points, color, uv=None):
        a, b, c = points[:3]
        n = _unit(_cross(_sub(b, a), _sub(c, a)))
        if uv is None:
            uv = ((0, 0), (1, 0), (1, 1), (0, 1))
        m = self.mesh
        start = len(m.positions)
        t_start = len(m.indices) // 3
        for p, t in zip(points, uv):
            m.add_vertex(p, n, t)
            m.colors.append(self.palette[color])
        m.add_tri(start, start+1, start+2)
        if len(points) == 4:
            m.add_tri(start, start+2, start+3)
        self._record_tris(t_start, len(m.indices) // 3)

    def box(self, center, size, color, yaw=0.0):
        from .mesh_generator import _add_beveled_box

        m = self.mesh
        start = len(m.positions)
        t_start = len(m.indices) // 3
        if self.retro or self.style in ("lowpoly_vibrant", "voxel_craft"):
            self.beam((0, -size[1]/2, 0), (0, size[1]/2, 0), size[0], size[2], color)
            t_start = len(m.indices) // 3  # already recorded by beam()
        else:
            _add_beveled_box(m, 0, 0, 0, *size, bevel=min(0.055, min(size)*0.14))
            m.colors.extend([self.palette[color]] * (len(m.positions)-start))
            self._record_tris(t_start, len(m.indices) // 3)
        cx, cy, cz = center
        c, s = cos(yaw), sin(yaw)
        for i in range(start, len(m.positions)):
            x, y, z = m.positions[i]
            m.positions[i] = cx+c*x-s*z, cy+y, cz+s*x+c*z
            x, y, z = m.normals[i]
            m.normals[i] = c*x-s*z, y, s*x+c*z

    def _loft(self, rings, color):
        """Close both ends of a stack of convex, concentric cross sections."""
        count = len(rings[0])
        for index, (bottom, top) in enumerate(zip(rings, rings[1:])):
            lo, hi = index/(len(rings)-1), (index+1)/(len(rings)-1)
            for i in range(count):
                j = (i+1) % count
                u, v = i/count, (i+1)/count
                self._face((bottom[i], top[i], top[j], bottom[j]), color,
                           ((u, lo), (u, hi), (v, hi), (v, lo)))
        for ring in (rings[0], rings[-1][::-1]):
            uv = [(.5+.5*cos(tau*i/count), .5+.5*sin(tau*i/count)) for i in range(count)]
            for i in range(2, count):
                self._face((ring[0], ring[i-1], ring[i]), color, (uv[0], uv[i-1], uv[i]))

    def lathe(self, center, profile, color, sides=None):
        x, y, z = center
        sides = sides or self.sides
        angles = [tau*i/sides for i in range(sides)]
        self._loft([[(x+r*cos(a), y+h, z+r*sin(a)) for a in angles] for r, h in profile], color)

    def _extrude(self, start, end, lower, upper, color):
        axis = _unit(_sub(end, start))
        guide = (0, 0, 1) if abs(axis[2]) < .99 else (0, 1, 0)
        side = _unit(_cross(axis, guide))
        depth = _cross(side, axis)
        rings = []
        for center, section in ((start, lower), (end, upper)):
            rings.append([tuple(c+x*s+z*d for c, s, d in zip(center, side, depth)) for x, z in section])
        self._loft(rings, color)

    def beam(self, start, end, width, depth, color):
        w, d = width/2, depth/2
        section = [(-w,-d), (w,-d), (w,d), (-w,d)]
        self._extrude(start, end, section, section, color)

    def rod(self, start, end, radius, color, sides=8, top=None):
        if self.retro:
            sides = min(sides, 4)
        elif not self.faceted and sides >= 8:
            sides = max(sides, 10)
        def section(r):
            return [(r*cos(tau*i/sides), r*sin(tau*i/sides)) for i in range(sides)]
        self._extrude(start, end, section(radius), section(radius if top is None else top), color)

    def gem(self, center, size, color, sides=6):
        x, y, z = center
        if self.retro:
            sides = 4
        w, h, d = size
        ring = [(x+w/2*cos(tau*i/sides), y, z+d/2*sin(tau*i/sides)) for i in range(sides)]
        for i in range(sides):
            self._face((ring[i-1], (x,y+h/2,z), ring[i]), color)
            self._face((ring[i], (x,y-h/2,z), ring[i-1]), color)

    def ring(self, center, radius, tube, color, axis='y', segments=16):
        x, y, z = center
        cuts = 4 if self.retro else 6
        if self.retro:
            segments = min(segments, 6)
        def point(i, j):
            a, b = tau*i/segments, tau*j/cuts
            r = radius+tube*cos(b)
            u, v, w = r*cos(a), tube*sin(b), r*sin(a)
            if axis == 'x':
                return x+v, y+w, z+u
            if axis == 'z':
                return x+w, y+u, z+v
            return x+u, y+v, z+w

        for i in range(segments):
            for j in range(cuts):
                self._face((point(i,j), point(i,j+1), point(i+1,j+1), point(i+1,j)), color,
                           ((i/segments,j/cuts), (i/segments,(j+1)/cuts), ((i+1)/segments,(j+1)/cuts), ((i+1)/segments,j/cuts)))

    def fin(self, points_xy, z, depth, color):
        """Extrude a convex plate with planar UVs on the broad faces."""
        points = list(points_xy)
        if sum(points[i-1][0]*y - points[i-1][1]*x for i,(x,y) in enumerate(points)) < 0:
            points.reverse()
        xs, ys = zip(*points)
        uv = [((x-min(xs))/(max(xs)-min(xs)), (y-min(ys))/(max(ys)-min(ys))) for x,y in points]
        back, front = [[(x,y,z+t) for x,y in points] for t in (-depth/2, depth/2)]
        for i in range(len(points)):
            self._face((back[i-1], back[i], front[i], front[i-1]), color)
        for i in range(2, len(points)):
            self._face((front[0], front[i-1], front[i]), color, (uv[0], uv[i-1], uv[i]))
            self._face((back[0], back[i], back[i-1]), color, (uv[0], uv[i], uv[i-1]))
