"""Shared 3D projection math, Cinema LUT palette, and SVG formatting helpers."""

from __future__ import annotations

import html
import math
from typing import Iterable, List, Sequence, Tuple

Vec3 = Tuple[float, float, float]
Vec2 = Tuple[float, float]

# Calibrated Cinema LUT Palette (matching harshmarodia.github.io)
PALETTE = {
    "bg": "#080707",
    "bg_deep": "#050505",
    "bg_card": "#0D0B0A",
    "bg_elev": "#151210",
    "border": "#2A231D",
    "border_gold": "#5A421B",
    "gold": "#E5A93B",
    "gold_bright": "#FFD27D",
    "gold_dim": "#8C621B",
    "crimson": "#C92E5A",
    "crimson_bright": "#FF5B88",
    "crimson_dim": "#6E1831",
    "live": "#2DBE7B",
    "live_dim": "#145939",
    "light": "#F4EFE6",
    "muted": "#A89F93",
    "dim": "#6B6359",
}

FONT_DISPLAY = "'Segoe UI', 'Inter', 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'Cascadia Code', 'Fira Code', 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace"


def esc(text: str) -> str:
    """Escape text safely for SVG XML nodes."""
    return html.escape(str(text), quote=True)


def rot_x(v: Vec3, a: float) -> Vec3:
    x, y, z = v
    ca, sa = math.cos(a), math.sin(a)
    return (x, y * ca - z * sa, y * sa + z * ca)


def rot_y(v: Vec3, a: float) -> Vec3:
    x, y, z = v
    ca, sa = math.cos(a), math.sin(a)
    return (x * ca + z * sa, y, -x * sa + z * ca)


def rot_z(v: Vec3, a: float) -> Vec3:
    x, y, z = v
    ca, sa = math.cos(a), math.sin(a)
    return (x * ca - y * sa, x * sa + y * ca, z)


def rot_euler(v: Vec3, ax: float, ay: float, az: float = 0.0) -> Vec3:
    return rot_z(rot_x(rot_y(v, ay), ax), az)


def project(v: Vec3, cx: float, cy: float, cam_dist: float = 420.0) -> Tuple[float, float, float, float]:
    """Perspective-project 3D point -> (sx, sy, scale, z)."""
    x, y, z = v
    denom = max(40.0, cam_dist - z)
    s = cam_dist / denom
    return (cx + x * s, cy + y * s, s, z)


def sub3(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross3(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norm3(v: Vec3) -> Vec3:
    mag = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) or 1.0
    return (v[0] / mag, v[1] / mag, v[2] / mag)


def dot3(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def smil_loop(values: Sequence[str], dur: str, key_times: Sequence[str] | None = None) -> str:
    """Ensure cyclic continuity by closing loop back to initial value."""
    closed = list(values) + [values[0]]
    kt = f' keyTimes="{";".join(key_times)}"' if key_times else ""
    return f'values="{";".join(closed)}" dur="{dur}" repeatCount="indefinite"{kt}'


def make_icosahedron(radius: float) -> Tuple[List[Vec3], List[Tuple[int, int]], List[Tuple[int, int, int]]]:
    """Return vertices, unique edges, and outward-oriented triangle faces of an icosahedron."""
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    raw = [
        (-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
        (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
        (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1),
    ]
    verts = []
    for x, y, z in raw:
        m = math.sqrt(x * x + y * y + z * z)
        verts.append((x / m * radius, y / m * radius, z / m * radius))

    faces_raw = [
        (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
        (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
        (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
    ]
    # Ensure consistent outward CCW winding
    faces: List[Tuple[int, int, int]] = []
    edges_set = set()
    for a, b, c in faces_raw:
        va, vb, vc = verts[a], verts[b], verts[c]
        n = cross3(sub3(vb, va), sub3(vc, va))
        centroid = ((va[0] + vb[0] + vc[0]) / 3, (va[1] + vb[1] + vc[1]) / 3, (va[2] + vb[2] + vc[2]) / 3)
        if dot3(n, centroid) < 0:
            faces.append((a, c, b))
        else:
            faces.append((a, b, c))
        for u, v in ((a, b), (b, c), (c, a)):
            edges_set.add((min(u, v), max(u, v)))
    return verts, sorted(edges_set), faces


def make_octahedron(radius: float) -> Tuple[List[Vec3], List[Tuple[int, int]], List[Tuple[int, int, int]]]:
    verts: List[Vec3] = [
        (radius, 0, 0), (-radius, 0, 0),
        (0, radius, 0), (0, -radius, 0),
        (0, 0, radius), (0, 0, -radius),
    ]
    edges = [
        (0, 2), (0, 3), (0, 4), (0, 5),
        (1, 2), (1, 3), (1, 4), (1, 5),
        (2, 4), (4, 3), (3, 5), (5, 2),
    ]
    faces = [
        (0, 2, 4), (0, 4, 3), (0, 3, 5), (0, 5, 2),
        (1, 4, 2), (1, 3, 4), (1, 5, 3), (1, 2, 5),
    ]
    return verts, edges, faces


def make_cube(half: float) -> Tuple[List[Vec3], List[Tuple[int, int]], List[Tuple[int, int, int, int]]]:
    verts: List[Vec3] = [
        (-half, -half, -half), (half, -half, -half), (half, half, -half), (-half, half, -half),
        (-half, -half, half), (half, -half, half), (half, half, half), (-half, half, half),
    ]
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]
    quads = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (2, 3, 7, 6),
        (0, 4, 7, 3), (1, 2, 6, 5),
    ]
    return verts, edges, quads


def iso_project(x: float, y: float, z: float, ox: float, oy: float, scale: float = 1.0) -> Vec2:
    """Standard 30-degree isometric projection: x -> right-down, y -> left-down, z -> up."""
    cos30 = 0.8660254
    sin30 = 0.5
    sx = ox + (x - y) * cos30 * scale
    sy = oy + (x + y) * sin30 * scale - z * scale
    return (sx, sy)


def iso_prism_faces(
    x: float, y: float, z: float, w: float, d: float, h: float, ox: float, oy: float, scale: float = 1.0
) -> Tuple[str, str, str]:
    """Return SVG polygon point strings (top, left_face, right_face) for an axis-aligned 3D isometric box."""
    # Bottom corners: (x,y,z) .. (x+w, y+d, z)
    # Top corners at z+h
    t0 = iso_project(x, y, z + h, ox, oy, scale)
    t1 = iso_project(x + w, y, z + h, ox, oy, scale)
    t2 = iso_project(x + w, y + d, z + h, ox, oy, scale)
    t3 = iso_project(x, y + d, z + h, ox, oy, scale)

    b1 = iso_project(x + w, y, z, ox, oy, scale)
    b2 = iso_project(x + w, y + d, z, ox, oy, scale)
    b3 = iso_project(x, y + d, z, ox, oy, scale)

    def pts(ps: Iterable[Vec2]) -> str:
        return " ".join(f"{px:.1f},{py:.1f}" for px, py in ps)

    top_pts = pts((t0, t1, t2, t3))
    left_pts = pts((t3, t2, b2, b3))   # front-left (+y face)
    right_pts = pts((t1, t2, b2, b1))  # front-right (+x face)
    return top_pts, left_pts, right_pts


def card_shell(width: int, height: int, uid: str, accent: str = PALETTE["gold"]) -> str:
    """Common Cinema-LUT glassmorphic obsidian card defs + backdrop."""
    return f"""<defs>
    <linearGradient id="{uid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0A0909"/>
      <stop offset="52%" stop-color="#120E0C"/>
      <stop offset="100%" stop-color="#080707"/>
    </linearGradient>
    <radialGradient id="{uid}-glow" cx="78%" cy="48%" r="54%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.16"/>
      <stop offset="48%" stop-color="{PALETTE['crimson']}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#080707" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="#352B23" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{PALETTE['crimson']}" stop-opacity="0.38"/>
    </linearGradient>
    <pattern id="{uid}-dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.8" fill="#F4EFE6" fill-opacity="0.055"/>
    </pattern>
    <clipPath id="{uid}-clip">
      <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18" fill="url(#{uid}-bg)"/>
  <g clip-path="url(#{uid}-clip)">
    <rect x="0" y="0" width="{width}" height="{height}" fill="url(#{uid}-dots)"/>
    <rect x="0" y="0" width="{width}" height="{height}" fill="url(#{uid}-glow)"/>"""


def card_close(width: int, height: int, uid: str) -> str:
    return f"""  </g>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18" fill="none" stroke="url(#{uid}-border)" stroke-width="1.4"/>"""
