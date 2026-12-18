"""Generate bespoke 3D-motion SVGs for Harsh Marodia's GitHub profile README."""

from __future__ import annotations

import math
from pathlib import Path
from typing import List, Tuple

from svg_math3d import (
    FONT_DISPLAY,
    FONT_MONO,
    PALETTE,
    Vec3,
    card_close,
    card_shell,
    cross3,
    dot3,
    esc,
    iso_prism_faces,
    iso_project,
    make_cube,
    make_icosahedron,
    make_octahedron,
    norm3,
    project,
    rot_euler,
    smil_loop,
    sub3,
)

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def build_hero_3d() -> str:
    w, h = 1200, 440
    uid = "hero3d"
    cx, cy = 930.0, 215.0
    cam_dist = 440.0
    n_frames = 60
    dur = "12s"
    light_dir = norm3((-0.45, -0.55, 0.70))

    # --- 1. 3D Perspective Floor Grid (vanishing point at x=930, y=215) ---
    vx, vy = 930.0, 215.0
    grid_lines: List[str] = []
    # Radial perspective rays fanning across lower third
    for i in range(-10, 11):
        bx = vx + i * 115.0
        by = float(h)
        t_clip = (290.0 - vy) / (by - vy)
        sx = vx + (bx - vx) * t_clip
        sy = 290.0
        grid_lines.append(
            f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
            f'stroke="{PALETTE["gold"]}" stroke-opacity="0.11" stroke-width="1"/>'
        )
    # 6 horizontal lines scrolling infinitely toward the viewer (y = 292 -> 440)
    n_horiz = 6
    grid_dur = 3.2
    for idx in range(n_horiz):
        begin_s = -(idx / n_horiz) * grid_dur
        # Exponential depth acceleration from horizon (292) to bottom (440)
        y_vals = []
        op_vals = []
        for s_step in range(13):
            u = s_step / 12.0
            y_pos = 292.0 + (u ** 2.2) * (h - 292.0)
            op = 0.04 + 0.22 * math.sin(u * math.pi)
            y_vals.append(f"{y_pos:.1f}")
            op_vals.append(f"{op:.2f}")
        grid_lines.append(
            f'<line x1="0" y1="292" x2="{w}" y2="292" stroke="{PALETTE["gold"]}" stroke-width="1">'
            f'<animate attributeName="y1" values="{";".join(y_vals)}" dur="{grid_dur}s" begin="{begin_s:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{";".join(y_vals)}" dur="{grid_dur}s" begin="{begin_s:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-opacity" values="{";".join(op_vals)}" dur="{grid_dur}s" begin="{begin_s:.2f}s" repeatCount="indefinite"/>'
            f"</line>"
        )

    # --- 2. Outer 3D Rotating Icosahedron + Inner Counter-Rotating Octahedron ---
    ico_v, ico_e, ico_f = make_icosahedron(108.0)
    oct_v, oct_e, _ = make_octahedron(52.0)

    ico_proj_frames: List[List[Tuple[float, float, float, float]]] = []
    ico_rot_frames: List[List[Vec3]] = []
    oct_proj_frames: List[List[Tuple[float, float, float, float]]] = []

    for f_idx in range(n_frames):
        t = (2.0 * math.pi * f_idx) / n_frames
        ax_ico = 0.42 + 0.28 * math.sin(t)
        ay_ico = t
        az_ico = 0.16 * math.cos(t)
        r_ico = [rot_euler(v, ax_ico, ay_ico, az_ico) for v in ico_v]
        ico_rot_frames.append(r_ico)
        ico_proj_frames.append([project(v, cx, cy, cam_dist) for v in r_ico])

        ax_oct = -0.35 + 0.35 * math.cos(t)
        ay_oct = -2.0 * t
        az_oct = 0.25 * math.sin(t)
        r_oct = [rot_euler(v, ax_oct, ay_oct, az_oct) for v in oct_v]
        oct_proj_frames.append([project(v, cx, cy, cam_dist) for v in r_oct])

    # Facets (translucent crystalline shading on front-facing faces only -> zero z-popping)
    face_elems: List[str] = []
    for a, b, c in ico_f:
        pts_vals: List[str] = []
        op_vals = []
        for f_idx in range(n_frames):
            va, vb, vc = ico_rot_frames[f_idx][a], ico_rot_frames[f_idx][b], ico_rot_frames[f_idx][c]
            pa, pb, pc = ico_proj_frames[f_idx][a], ico_proj_frames[f_idx][b], ico_proj_frames[f_idx][c]
            n = norm3(cross3(sub3(vb, va), sub3(vc, va)))
            # Facing camera (+z)
            if n[2] > 0.05:
                lit = max(0.0, dot3(n, light_dir))
                op = 0.03 + 0.15 * lit * n[2]
            else:
                op = 0.0
            pts_vals.append(f"{pa[0]:.1f},{pa[1]:.1f} {pb[0]:.1f},{pb[1]:.1f} {pc[0]:.1f},{pc[1]:.1f}")
            op_vals.append(f"{op:.3f}")
        face_elems.append(
            f'<polygon points="{pts_vals[0]}" fill="{PALETTE["gold"]}" fill-opacity="{op_vals[0]}">'
            f'<animate attributeName="points" {smil_loop(pts_vals, dur)}/>'
            f'<animate attributeName="fill-opacity" {smil_loop(op_vals, dur)}/>'
            f"</polygon>"
        )

    # Outer wireframe edges
    ico_edge_elems: List[str] = []
    for u, v in ico_e:
        x1s, y1s, x2s, y2s, ops, sws = [], [], [], [], [], []
        for f_idx in range(n_frames):
            pu = ico_proj_frames[f_idx][u]
            pv = ico_proj_frames[f_idx][v]
            z_mid = (pu[3] + pv[3]) * 0.5
            depth_t = max(0.0, min(1.0, (z_mid + 108.0) / 216.0))
            op = 0.14 + 0.78 * (depth_t ** 1.35)
            sw = 0.8 + 1.15 * depth_t
            x1s.append(f"{pu[0]:.1f}")
            y1s.append(f"{pu[1]:.1f}")
            x2s.append(f"{pv[0]:.1f}")
            y2s.append(f"{pv[1]:.1f}")
            ops.append(f"{op:.2f}")
            sws.append(f"{sw:.2f}")
        ico_edge_elems.append(
            f'<line x1="{x1s[0]}" y1="{y1s[0]}" x2="{x2s[0]}" y2="{y2s[0]}" '
            f'stroke="{PALETTE["gold"]}" stroke-opacity="{ops[0]}" stroke-width="{sws[0]}" stroke-linecap="round">'
            f'<animate attributeName="x1" {smil_loop(x1s, dur)}/>'
            f'<animate attributeName="y1" {smil_loop(y1s, dur)}/>'
            f'<animate attributeName="x2" {smil_loop(x2s, dur)}/>'
            f'<animate attributeName="y2" {smil_loop(y2s, dur)}/>'
            f'<animate attributeName="stroke-opacity" {smil_loop(ops, dur)}/>'
            f'<animate attributeName="stroke-width" {smil_loop(sws, dur)}/>'
            f"</line>"
        )

    # Inner crimson octahedron edges
    oct_edge_elems: List[str] = []
    for u, v in oct_e:
        x1s, y1s, x2s, y2s, ops = [], [], [], [], []
        for f_idx in range(n_frames):
            pu = oct_proj_frames[f_idx][u]
            pv = oct_proj_frames[f_idx][v]
            z_mid = (pu[3] + pv[3]) * 0.5
            depth_t = max(0.0, min(1.0, (z_mid + 52.0) / 104.0))
            op = 0.25 + 0.70 * depth_t
            x1s.append(f"{pu[0]:.1f}")
            y1s.append(f"{pu[1]:.1f}")
            x2s.append(f"{pv[0]:.1f}")
            y2s.append(f"{pv[1]:.1f}")
            ops.append(f"{op:.2f}")
        oct_edge_elems.append(
            f'<line x1="{x1s[0]}" y1="{y1s[0]}" x2="{x2s[0]}" y2="{y2s[0]}" '
            f'stroke="{PALETTE["crimson_bright"]}" stroke-opacity="{ops[0]}" stroke-width="1.5" stroke-linecap="round">'
            f'<animate attributeName="x1" {smil_loop(x1s, dur)}/>'
            f'<animate attributeName="y1" {smil_loop(y1s, dur)}/>'
            f'<animate attributeName="x2" {smil_loop(x2s, dur)}/>'
            f'<animate attributeName="y2" {smil_loop(y2s, dur)}/>'
            f'<animate attributeName="stroke-opacity" {smil_loop(ops, dur)}/>'
            f"</line>"
        )

    # Icosahedron vertex nodes
    vertex_elems: List[str] = []
    for v_idx in range(len(ico_v)):
        cxs, cys, rs, ops = [], [], [], []
        for f_idx in range(n_frames):
            px, py, sc, z = ico_proj_frames[f_idx][v_idx]
            depth_t = max(0.0, min(1.0, (z + 108.0) / 216.0))
            cxs.append(f"{px:.1f}")
            cys.append(f"{py:.1f}")
            rs.append(f"{1.6 + 2.4 * depth_t:.2f}")
            ops.append(f"{0.22 + 0.78 * depth_t:.2f}")
        vertex_elems.append(
            f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="{rs[0]}" fill="{PALETTE["gold_bright"]}" opacity="{ops[0]}">'
            f'<animate attributeName="cx" {smil_loop(cxs, dur)}/>'
            f'<animate attributeName="cy" {smil_loop(cys, dur)}/>'
            f'<animate attributeName="r" {smil_loop(rs, dur)}/>'
            f'<animate attributeName="opacity" {smil_loop(ops, dur)}/>'
            f"</circle>"
        )

    # --- 3. Two Tilted 3D Elliptical Orbital Rings + 5 Orbiting Tech Satellites ---
    ring_specs = [
        # (radius, tilt_x, tilt_z, color, dash)
        (150.0, 1.08, -0.32, PALETTE["gold"], "4 4"),
        (168.0, 1.15, 0.38, PALETTE["crimson_bright"], "2 6"),
    ]
    ring_back_paths: List[str] = []
    ring_front_paths: List[str] = []
    for r_orb, tx, tz, col, dash in ring_specs:
        back_pts, front_pts = [], []
        steps = 64
        for i in range(steps + 1):
            ang = (2.0 * math.pi * i) / steps
            p3 = rot_euler((r_orb * math.cos(ang), 0.0, r_orb * math.sin(ang)), tx, 0.0, tz)
            sx, sy, _, z = project(p3, cx, cy, cam_dist)
            if z < 0:
                back_pts.append((sx, sy))
            else:
                front_pts.append((sx, sy))
        if len(back_pts) > 2:
            d_b = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in back_pts)
            ring_back_paths.append(
                f'<path d="{d_b}" fill="none" stroke="{col}" stroke-opacity="0.20" stroke-width="1.2" stroke-dasharray="{dash}"/>'
            )
        if len(front_pts) > 2:
            d_f = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in front_pts)
            ring_front_paths.append(
                f'<path d="{d_f}" fill="none" stroke="{col}" stroke-opacity="0.62" stroke-width="1.5"/>'
            )

    satellites = [
        ("AI", 150.0, 1.08, -0.32, 0.0, PALETTE["gold"], 1.0),
        ("FL", 150.0, 1.08, -0.32, 2.094, PALETTE["live"], 1.0),
        ("JS", 150.0, 1.08, -0.32, 4.188, PALETTE["gold_bright"], 1.0),
        ("C++", 168.0, 1.15, 0.38, 0.8, PALETTE["crimson_bright"], -1.0),
        ("DB", 168.0, 1.15, 0.38, 3.94, PALETTE["light"], -1.0),
    ]
    sat_back: List[str] = []
    sat_front: List[str] = []
    for label, r_orb, tx, tz, phase, col, dir_sign in satellites:
        trs: List[str] = []
        ops: List[str] = []
        for f_idx in range(n_frames):
            ang = phase + dir_sign * (2.0 * math.pi * f_idx) / n_frames
            p3 = rot_euler((r_orb * math.cos(ang), 0.0, r_orb * math.sin(ang)), tx, 0.0, tz)
            sx, sy, sc, z = project(p3, cx, cy, cam_dist)
            depth_t = max(0.0, min(1.0, (z + r_orb) / (2.0 * r_orb)))
            scale_pill = 0.68 + 0.44 * depth_t
            op = 0.24 + 0.76 * depth_t
            trs.append(f"translate({sx:.1f},{sy:.1f}) scale({scale_pill:.3f})")
            ops.append(f"{op:.2f}")
        node = (
            f'<g transform="{trs[0]}" opacity="{ops[0]}">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'{smil_loop([t.split(" scale")[0].replace("translate(", "").rstrip(")") for t in trs], dur)} additive="replace"/>'
            f'<circle cx="0" cy="0" r="15" fill="#100D0B" stroke="{col}" stroke-width="1.6"/>'
            f'<text x="0" y="3.8" text-anchor="middle" fill="{col}" font-family="{FONT_MONO}" '
            f'font-size="10.5" font-weight="700">{esc(label)}</text>'
            f'<animate attributeName="opacity" {smil_loop(ops, dur)}/>'
            f"</g>"
        )
        # Note: scale transform inside nested <g> avoids additive clobbering
        scale_only = [t.split("scale(")[1].rstrip(")") for t in trs]
        trans_only = [t.split(" scale")[0].replace("translate(", "").rstrip(")") for t in trs]
        node = (
            f'<g transform="translate({trans_only[0]})" opacity="{ops[0]}">'
            f'<animateTransform attributeName="transform" type="translate" {smil_loop(trans_only, dur)}/>'
            f'<animate attributeName="opacity" {smil_loop(ops, dur)}/>'
            f'<g transform="scale({scale_only[0]})">'
            f'<animateTransform attributeName="transform" type="scale" {smil_loop(scale_only, dur)}/>'
            f'<circle cx="0" cy="0" r="15.5" fill="#110E0C" stroke="{col}" stroke-width="1.6"/>'
            f'<text x="0" y="3.8" text-anchor="middle" fill="{col}" font-family="{FONT_MONO}" '
            f'font-size="10.5" font-weight="700">{esc(label)}</text>'
            f"</g></g>"
        )
        sat_front.append(node)

    # --- 4. Kinetic Left-Side Role & Tagline Tickers ---
    taglines = [
        "SYSTEMS OVER NOISE.",
        "AI + FULL-STACK AT ZIU.",
        "CODE THAT SHIPS CLEAN.",
        "AHMEDABAD TO PRODUCTION.",
    ]
    tagline_nodes: List[str] = []
    for idx, line in enumerate(taglines):
        # 4 slots over 12s: each visible 25% of cycle with smooth crossfade
        kt = ["0", "0.22", "0.25", "0.97", "1"]
        # Better: explicit 16-step values per slot
        vals = []
        for s in range(16):
            slot = s // 4
            sub_s = s % 4
            if slot == idx:
                vals.append("0" if sub_s in (0, 3) else "1")
            else:
                vals.append("0")
        tagline_nodes.append(
            f'<text x="58" y="102" fill="{PALETTE["gold"]}" font-family="{FONT_MONO}" font-size="12" '
            f'letter-spacing="2.2" opacity="{1 if idx == 0 else 0}">{esc(line)}'
            f'<animate attributeName="opacity" {smil_loop(vals, "12s")}/>'
            f"</text>"
        )

    roles = [
        "[01] AI DEVELOPER INTERN @ ZIU · APPLIED AI & PROMPT PIPELINES",
        "[02] FULL-STACK ENGINEER · FLUTTER WEB · NODE.JS · EXPRESS · PHP",
        "[03] SYSTEMS & DATA · MONGODB · MYSQL · C++ · DATA STRUCTURES",
        "[04] GROWTH & WEB · TECHNICAL SEO (+15%) · SHOPIFY · WORDPRESS",
    ]
    role_nodes: List[str] = []
    for idx, r_txt in enumerate(roles):
        vals = []
        for s in range(16):
            slot = s // 4
            sub_s = s % 4
            if slot == idx:
                vals.append("0" if sub_s in (0, 3) else "1")
            else:
                vals.append("0")
        role_nodes.append(
            f'<text x="76" y="294" fill="{PALETTE["light"]}" font-family="{FONT_MONO}" font-size="13.5" '
            f'font-weight="600" opacity="{1 if idx == 0 else 0}">{esc(r_txt)}'
            f'<animate attributeName="opacity" {smil_loop(vals, "12s")}/>'
            f"</text>"
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Harsh Marodia 3D Interactive GitHub Profile Hero">
  {card_shell(w, h, uid, PALETTE["gold"])}
    <defs>
      <linearGradient id="{uid}-namegrad" x1="-60%" y1="0%" x2="160%" y2="0%">
        <stop offset="0%" stop-color="{PALETTE['light']}"/>
        <stop offset="38%" stop-color="{PALETTE['light']}"/>
        <stop offset="50%" stop-color="{PALETTE['gold_bright']}"/>
        <stop offset="62%" stop-color="{PALETTE['light']}"/>
        <stop offset="100%" stop-color="{PALETTE['gold']}"/>
        <animate attributeName="x1" values="-100%;100%" dur="5.5s" repeatCount="indefinite"/>
        <animate attributeName="x2" values="20%;220%" dur="5.5s" repeatCount="indefinite"/>
      </linearGradient>
      <radialGradient id="{uid}-coreglow" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="{PALETTE['crimson']}" stop-opacity="0.35"/>
        <stop offset="50%" stop-color="{PALETTE['gold']}" stop-opacity="0.14"/>
        <stop offset="100%" stop-color="#080707" stop-opacity="0"/>
      </radialGradient>
    </defs>

    <!-- 3D Perspective Floor Horizon -->
    <line x1="0" y1="290" x2="{w}" y2="290" stroke="{PALETTE['gold']}" stroke-opacity="0.16" stroke-width="1"/>
    {''.join(grid_lines)}

    <!-- Core Ambient Aura -->
    <circle cx="{cx}" cy="{cy}" r="185" fill="url(#{uid}-coreglow)"/>

    <!-- Top Status Bar -->
    <rect x="56" y="34" width="320" height="30" rx="15" fill="#14110F" stroke="{PALETTE['live_dim']}" stroke-width="1.2"/>
    <circle cx="76" cy="49" r="4.5" fill="{PALETTE['live']}">
      <animate attributeName="r" values="4;5.8;4" dur="1.8s" repeatCount="indefinite"/>
    </circle>
    <circle cx="76" cy="49" r="8" fill="none" stroke="{PALETTE['live']}" stroke-width="1.2" opacity="0.6">
      <animate attributeName="r" values="5;12;5" dur="1.8s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.7;0;0.7" dur="1.8s" repeatCount="indefinite"/>
    </circle>
    <text x="91" y="53" fill="{PALETTE['light']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="0.8">LIVE // AI INTERN @ ZIU</text>

    <rect x="390" y="34" width="248" height="30" rx="15" fill="#14110F" stroke="{PALETTE['border']}" stroke-width="1.1"/>
    <text x="514" y="53" text-anchor="middle" fill="{PALETTE['muted']}" font-family="{FONT_MONO}" font-size="11" letter-spacing="0.9">AHMEDABAD, IN · BCA GLS'26</text>

    <!-- Cycling Cinema Tagline -->
    {''.join(tagline_nodes)}

    <!-- Hero Display Name -->
    <text x="56" y="168" fill="url(#{uid}-namegrad)" font-family="{FONT_DISPLAY}" font-size="56" font-weight="800" letter-spacing="-1">HARSH MARODIA</text>
    <text x="58" y="206" fill="{PALETTE['muted']}" font-family="{FONT_DISPLAY}" font-size="17" font-weight="500">
      Full-Stack Software Developer &amp; AI Builder shipping scalable web, mobile, and
    </text>
    <text x="58" y="230" fill="{PALETTE['muted']}" font-family="{FONT_DISPLAY}" font-size="17" font-weight="500">
      applied AI workflows — bridging <tspan fill="{PALETTE['gold']}" font-weight="700">Flutter</tspan>, <tspan fill="{PALETTE['gold']}" font-weight="700">Node.js</tspan>, <tspan fill="{PALETTE['gold']}" font-weight="700">PHP</tspan> &amp; <tspan fill="{PALETTE['gold']}" font-weight="700">C++/DSA</tspan>.
    </text>

    <!-- Cycling Kinetic Role Ticker -->
    <rect x="56" y="268" width="582" height="40" rx="10" fill="#13100E" stroke="{PALETTE['border_gold']}" stroke-width="1.1"/>
    <rect x="64" y="278" width="4" height="20" rx="2" fill="{PALETTE['crimson_bright']}">
      <animate attributeName="fill" values="{PALETTE['crimson_bright']};{PALETTE['gold']};{PALETTE['live']};{PALETTE['crimson_bright']}" dur="6s" repeatCount="indefinite"/>
    </rect>
    {''.join(role_nodes)}

    <!-- Bottom Identity Metric Chips -->
    <g transform="translate(56, 336)">
      <rect x="0" y="0" width="182" height="58" rx="10" fill="#120F0D" stroke="{PALETTE['border']}" stroke-width="1.1"/>
      <text x="16" y="22" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10" letter-spacing="1.2">CURRENT ROLE</text>
      <text x="16" y="43" fill="{PALETTE['gold']}" font-family="{FONT_MONO}" font-size="14" font-weight="700">AI Intern @ ZIU</text>

      <rect x="198" y="0" width="182" height="58" rx="10" fill="#120F0D" stroke="{PALETTE['border']}" stroke-width="1.1"/>
      <text x="214" y="22" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10" letter-spacing="1.2">CORE DISCIPLINE</text>
      <text x="214" y="43" fill="{PALETTE['light']}" font-family="{FONT_MONO}" font-size="14" font-weight="700">Full-Stack + AI</text>

      <rect x="396" y="0" width="186" height="58" rx="10" fill="#120F0D" stroke="{PALETTE['border']}" stroke-width="1.1"/>
      <text x="412" y="22" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10" letter-spacing="1.2">3D PORTFOLIO OS</text>
      <text x="412" y="43" fill="{PALETTE['live']}" font-family="{FONT_MONO}" font-size="13.5" font-weight="700">harshmarodia.github.io</text>
    </g>

    <!-- RIGHT STAGE: Back Orbital Arcs -> 3D Polyhedra -> Front Orbital Arcs -> Orbiting Nodes -->
    {''.join(ring_back_paths)}
    {''.join(face_elems)}
    {''.join(oct_edge_elems)}
    {''.join(ico_edge_elems)}
    {''.join(vertex_elems)}
    {''.join(ring_front_paths)}
    {''.join(sat_back)}
    {''.join(sat_front)}

    <!-- HUD Corner Coordinates around 3D Core -->
    <text x="1164" y="36" text-anchor="end" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10.5" letter-spacing="1">3D.ENGINE // 60FPS VECTOR</text>
    <text x="1164" y="414" text-anchor="end" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10.5" letter-spacing="1">23.0225° N · 72.5714° E</text>
  {card_close(w, h, uid)}
</svg>"""
    return svg


def build_terminal_3d() -> str:
    w, h = 1200, 245
    uid = "term3d"

    # 3D subtle tilted floating mini-cube on the right side of the terminal
    cube_v, cube_e, _ = make_cube(30.0)
    n_f = 48
    dur = "9s"
    cx, cy = 1045.0, 128.0
    proj_f = [
        [project(rot_euler(v, 0.55 + 0.3 * math.sin(2 * math.pi * i / n_f), 2 * math.pi * i / n_f, 0.15), cx, cy, 260.0) for v in cube_v]
        for i in range(n_f)
    ]
    cube_lines: List[str] = []
    for u, v in cube_e:
        x1s = [f"{proj_f[i][u][0]:.1f}" for i in range(n_f)]
        y1s = [f"{proj_f[i][u][1]:.1f}" for i in range(n_f)]
        x2s = [f"{proj_f[i][v][0]:.1f}" for i in range(n_f)]
        y2s = [f"{proj_f[i][v][1]:.1f}" for i in range(n_f)]
        ops = [f"{0.25 + 0.65 * max(0.0, min(1.0, ((proj_f[i][u][3] + proj_f[i][v][3]) * 0.5 + 30.0) / 60.0)):.2f}" for i in range(n_f)]
        cube_lines.append(
            f'<line x1="{x1s[0]}" y1="{y1s[0]}" x2="{x2s[0]}" y2="{y2s[0]}" '
            f'stroke="{PALETTE["gold"]}" stroke-width="1.6" stroke-opacity="{ops[0]}" stroke-linecap="round">'
            f'<animate attributeName="x1" {smil_loop(x1s, dur)}/>'
            f'<animate attributeName="y1" {smil_loop(y1s, dur)}/>'
            f'<animate attributeName="x2" {smil_loop(x2s, dur)}/>'
            f'<animate attributeName="y2" {smil_loop(y2s, dur)}/>'
            f'<animate attributeName="stroke-opacity" {smil_loop(ops, dur)}/>'
            f"</line>"
        )

    # Alternating two terminal screens cleanly (12s total: 6s screen A, 6s screen B)
    op_a = ["1", "1", "1", "1", "0", "0", "0", "0"]
    op_b = ["0", "0", "0", "0", "1", "1", "1", "1"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Harsh Marodia Live Developer Terminal">
  {card_shell(w, h, uid, PALETTE["crimson"])}
    <!-- Terminal Top Chrome Bar -->
    <rect x="1" y="1" width="{w - 2}" height="38" fill="#161210"/>
    <line x1="1" y1="39" x2="{w - 1}" y2="39" stroke="{PALETTE['border']}" stroke-width="1"/>
    <circle cx="28" cy="20" r="6" fill="{PALETTE['crimson']}"/>
    <circle cx="48" cy="20" r="6" fill="{PALETTE['gold']}"/>
    <circle cx="68" cy="20" r="6" fill="{PALETTE['live']}"/>
    <text x="92" y="24" fill="{PALETTE['muted']}" font-family="{FONT_MONO}" font-size="11.5" letter-spacing="1">HARSH@ZIU — INTERACTIVE PROFILE SHELL</text>
    <text x="1164" y="24" text-anchor="end" fill="{PALETTE['gold']}" font-family="{FONT_MONO}" font-size="11">BASH // LIVE TELEMETRY</text>

    <!-- Screen A: Identity & Stack -->
    <g opacity="1">
      <animate attributeName="opacity" {smil_loop(op_a, "12s")}/>
      <text x="34" y="76" font-family="{FONT_MONO}" font-size="14">
        <tspan fill="{PALETTE['live']}" font-weight="700">harsh@ziu:~$</tspan>
        <tspan fill="{PALETTE['light']}"> whoami --profile</tspan>
      </text>
      <text x="34" y="103" font-family="{FONT_MONO}" font-size="13.5" fill="{PALETTE['gold']}">
        &gt; Harsh Marodia · AI Developer Intern @ ZIU · BCA GLS'26 (Ahmedabad, IN)
      </text>
      <text x="34" y="138" font-family="{FONT_MONO}" font-size="14">
        <tspan fill="{PALETTE['live']}" font-weight="700">harsh@ziu:~$</tspan>
        <tspan fill="{PALETTE['light']}"> cat stack.json</tspan>
      </text>
      <text x="34" y="164" font-family="{FONT_MONO}" font-size="12.5" fill="{PALETTE['muted']}">
        {{ <tspan fill="{PALETTE['gold']}">"ai"</tspan>: ["Applied AI", "Prompts"], <tspan fill="{PALETTE['gold']}">"mobile"</tspan>: ["Flutter", "Dart"],
      </text>
      <text x="48" y="185" font-family="{FONT_MONO}" font-size="12.5" fill="{PALETTE['muted']}">
        <tspan fill="{PALETTE['gold']}">"web"</tspan>: ["Node", "Express", "PHP 8", "MySQL", "MongoDB"], <tspan fill="{PALETTE['gold']}">"core"</tspan>: ["C++", "DSA", "SEO"] }}
      </text>
    </g>

    <!-- Screen B: Featured Builds & Live Portfolio -->
    <g opacity="0">
      <animate attributeName="opacity" {smil_loop(op_b, "12s")}/>
      <text x="34" y="76" font-family="{FONT_MONO}" font-size="14">
        <tspan fill="{PALETTE['live']}" font-weight="700">harsh@ziu:~$</tspan>
        <tspan fill="{PALETTE['light']}"> ls -la ~/shipped-systems/</tspan>
      </text>
      <text x="34" y="106" font-family="{FONT_MONO}" font-size="13">
        <tspan fill="{PALETTE['live']}">[LIVE]</tspan>
        <tspan fill="{PALETTE['light']}" font-weight="700"> MotoBuddy Breakdown AI</tspan>
        <tspan fill="{PALETTE['muted']}">  // Flutter Web · Node.js · MongoDB · 4-Role OTP</tspan>
      </text>
      <text x="34" y="134" font-family="{FONT_MONO}" font-size="13">
        <tspan fill="{PALETTE['gold']}">[SHIP]</tspan>
        <tspan fill="{PALETTE['light']}" font-weight="700"> Library Management OS</tspan>
        <tspan fill="{PALETTE['muted']}">   // PHP 8 · Normalized MySQL · Admin Vault</tspan>
      </text>
      <text x="34" y="162" font-family="{FONT_MONO}" font-size="13">
        <tspan fill="{PALETTE['crimson_bright']}">[PROD]</tspan>
        <tspan fill="{PALETTE['light']}" font-weight="700"> RealLOOK Shopify UX</tspan>
        <tspan fill="{PALETTE['muted']}">     // Custom Storefront · Slot Booking Flow</tspan>
      </text>
      <text x="34" y="190" font-family="{FONT_MONO}" font-size="13">
        <tspan fill="{PALETTE['gold_bright']}">[3D  ]</tspan>
        <tspan fill="{PALETTE['light']}" font-weight="700"> harshmarodia.github.io</tspan>
        <tspan fill="{PALETTE['muted']}">  // Interactive 3D Movie-Reel Portfolio OS</tspan>
      </text>
    </g>

    <!-- Active Prompt Line + Blinking Cursor -->
    <text x="34" y="222" font-family="{FONT_MONO}" font-size="13.5">
      <tspan fill="{PALETTE['live']}" font-weight="700">harsh@ziu:~$</tspan>
      <tspan fill="{PALETTE['muted']}"> sudo hire harsh --ready-to-ship</tspan>
    </text>
    <rect x="412" y="209" width="9" height="16" fill="{PALETTE['gold']}">
      <animate attributeName="opacity" values="1;1;0;0;1" dur="1.1s" repeatCount="indefinite"/>
    </rect>

    <!-- Right 3D Cube Telemetry Pod -->
    <rect x="920" y="54" width="250" height="172" rx="14" fill="#110E0C" stroke="{PALETTE['border']}" stroke-width="1.1"/>
    <text x="1045" y="76" text-anchor="middle" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10" letter-spacing="1.4">3D KERNEL // ONLINE</text>
    {''.join(cube_lines)}
    <text x="1045" y="196" text-anchor="middle" fill="{PALETTE['gold']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">SYSTEMS OVER NOISE</text>
    <text x="1045" y="214" text-anchor="middle" fill="{PALETTE['muted']}" font-family="{FONT_MONO}" font-size="10">IST +05:30 · OPEN TO ROLES</text>
  {card_close(w, h, uid)}
</svg>"""


def build_stack_3d() -> str:
    w, h = 1200, 385
    uid = "stack3d"

    pillars = [
        {
            "x": 165.0,
            "kicker": "01 // APPLIED AI",
            "title": "AI & Automation",
            "top": PALETTE["gold"],
            "left": "#966B20",
            "right": "#5D4212",
            "items": ["ZIU AI Workflows", "Gemini · OpenAI", "Prompt Engineering", "AI API Pipelines"],
            "delay": "0s",
        },
        {
            "x": 455.0,
            "kicker": "02 // INTERFACE",
            "title": "App & Frontend",
            "top": PALETTE["crimson_bright"],
            "left": "#9A2346",
            "right": "#5D142A",
            "items": ["Flutter Web & Dart", "JavaScript (ES6+)", "HTML5 · CSS3 Motion", "Stitch UI Design"],
            "delay": "0.9s",
        },
        {
            "x": 745.0,
            "kicker": "03 // SERVER & DATA",
            "title": "Backend & DB",
            "top": PALETTE["live"],
            "left": "#1E8454",
            "right": "#124E32",
            "items": ["Node.js · Express", "PHP 8 · XAMPP", "MongoDB · MySQL", "REST & OTP Auth"],
            "delay": "1.8s",
        },
        {
            "x": 1035.0,
            "kicker": "04 // FOUNDATIONS",
            "title": "Core & Growth",
            "top": PALETTE["light"],
            "left": "#9A9288",
            "right": "#5C5650",
            "items": ["C++ · Java · DSA", "Git & GitHub Actions", "Technical SEO (+15%)", "Shopify · WordPress"],
            "delay": "2.7s",
        },
    ]

    monoliths: List[str] = []
    for idx, p in enumerate(pillars):
        cx = p["x"]
        cy = 142.0
        # 3D isometric hexagonal/cubic pedestal centered at (cx, cy)
        top_f, left_f, right_f = iso_prism_faces(-28, -28, 0, 56, 56, 26, cx, cy + 14, scale=0.96)
        # Small floating diamond cube above pedestal
        mini_t, mini_l, mini_r = iso_prism_faces(-13, -13, 34, 26, 26, 20, cx, cy + 14, scale=0.96)

        # Floor shadow at (cx, cy + 44)
        shadow = (
            f'<ellipse cx="{cx}" cy="{cy + 46}" rx="42" ry="15" fill="{p["top"]}" opacity="0.14">'
            f'<animate attributeName="rx" values="42;34;42" dur="3.6s" begin="{p["delay"]}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.16;0.08;0.16" dur="3.6s" begin="{p["delay"]}" repeatCount="indefinite"/>'
            f"</ellipse>"
        )

        # Card body below floating 3D monolith
        card_x = cx - 128
        pills_svg = []
        for i_idx, item in enumerate(p["items"]):
            py = 248 + i_idx * 26
            pills_svg.append(
                f'<rect x="{card_x + 16}" y="{py}" width="224" height="21" rx="5" fill="#151210" stroke="#29221C" stroke-width="0.9"/>'
                f'<circle cx="{card_x + 28}" cy="{py + 10.5}" r="2.5" fill="{p["top"]}"/>'
                f'<text x="{card_x + 39}" y="{py + 14.5}" fill="{PALETTE["light"]}" font-family="{FONT_MONO}" font-size="11.5">{esc(item)}</text>'
            )

        monoliths.append(f"""
        <g>
          <!-- Backdrop card panel -->
          <rect x="{card_x}" y="182" width="256" height="176" rx="14" fill="#100D0B" stroke="{PALETTE['border']}" stroke-width="1.1"/>
          <text x="{cx}" y="205" text-anchor="middle" fill="{p['top']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.4">{esc(p['kicker'])}</text>
          <text x="{cx}" y="230" text-anchor="middle" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="19" font-weight="700">{esc(p['title'])}</text>
          {''.join(pills_svg)}

          <!-- Isometric Floor Shadow -->
          {shadow}

          <!-- Levitating 3D Isometric Prism + Floating Core -->
          <g>
            <animateTransform attributeName="transform" type="translate" values="0,0; 0,-11; 0,0" dur="3.6s" begin="{p['delay']}" repeatCount="indefinite"/>
            <polygon points="{left_f}" fill="{p['left']}" fill-opacity="0.88" stroke="{PALETTE['bg']}" stroke-width="0.8"/>
            <polygon points="{right_f}" fill="{p['right']}" fill-opacity="0.92" stroke="{PALETTE['bg']}" stroke-width="0.8"/>
            <polygon points="{top_f}" fill="{p['top']}" fill-opacity="0.94" stroke="{PALETTE['light']}" stroke-opacity="0.35" stroke-width="1"/>
            <!-- Inner floating miniature 3D cube -->
            <g>
              <animateTransform attributeName="transform" type="translate" values="0,0; 0,-6; 0,0" dur="2.4s" begin="{p['delay']}" repeatCount="indefinite"/>
              <polygon points="{mini_l}" fill="{p['left']}" stroke="{PALETTE['bg']}" stroke-width="0.7"/>
              <polygon points="{mini_r}" fill="{p['right']}" stroke="{PALETTE['bg']}" stroke-width="0.7"/>
              <polygon points="{mini_t}" fill="{PALETTE['light']}" fill-opacity="0.92"/>
            </g>
          </g>
        </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="3D Isometric Engineering Stack Monoliths">
  {card_shell(w, h, uid, PALETTE["gold"])}
    <text x="36" y="42" fill="{PALETTE['gold']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.8">02 // ENGINEERING ARSENAL — 3D ISOMETRIC ARCHITECTURE</text>
    <text x="1164" y="42" text-anchor="end" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="11">4 CORE PILLARS · PRODUCTION TESTED</text>
    <line x1="36" y1="54" x2="1164" y2="54" stroke="{PALETTE['border']}" stroke-width="1"/>
    {''.join(monoliths)}
  {card_close(w, h, uid)}
</svg>"""


def build_portfolio_3d_banner() -> str:
    w, h = 1200, 220
    uid = "port3d"

    # 3D perspective movie-reel cards sweeping across right side
    cards_data = [
        ("MOTOBUDDY", "FLUTTER · AI", PALETTE["gold"], 0.0),
        ("LIBRARY OS", "PHP · MYSQL", PALETTE["live"], 1.4),
        ("REALLOOK", "SHOPIFY UX", PALETTE["crimson_bright"], 2.8),
        ("TIC TAC TOE", "JS ENGINE", PALETTE["light"], 4.2),
    ]
    reel_frames: List[str] = []
    # Draw angled 3D perspective frames positioned along an orbital curve on the right
    n_f = 48
    dur = "8s"
    for idx, (label, sub, col, phase) in enumerate(cards_data):
        # Animate along curved 3D ribbon between x=630..1110
        xs, ys, scs, ops = [], [], [], []
        for f in range(n_f):
            u = ((f / n_f) + idx / 4.0) % 1.0
            # Sweep smoothly left-to-right across curved arc inside clip track
            ang = -1.05 + u * 2.10
            px = 882.0 + math.sin(ang) * 185.0
            py = 110.0 - math.cos(ang) * 14.0
            sc = 0.62 + 0.42 * math.cos(ang)
            op = max(0.0, min(1.0, math.cos(ang) * 1.2))
            xs.append(f"{px:.1f}")
            ys.append(f"{py:.1f}")
            scs.append(f"{sc:.3f}")
            ops.append(f"{op:.2f}")
        reel_frames.append(
            f'<g transform="translate({xs[0]},{ys[0]})" opacity="{ops[0]}">'
            f'<animateTransform attributeName="transform" type="translate" {smil_loop([f"{x},{y}" for x, y in zip(xs, ys)], dur)}/>'
            f'<animate attributeName="opacity" {smil_loop(ops, dur)}/>'
            f'<g transform="scale({scs[0]})">'
            f'<animateTransform attributeName="transform" type="scale" {smil_loop(scs, dur)}/>'
            f'<rect x="-66" y="-56" width="132" height="112" rx="10" fill="#13100E" stroke="{col}" stroke-width="1.6"/>'
            f'<rect x="-56" y="-44" width="112" height="58" rx="6" fill="#090808" stroke="#2D241D" stroke-width="1"/>'
            f'<line x1="-44" y1="-26" x2="40" y2="-26" stroke="{col}" stroke-width="2" stroke-opacity="0.8"/>'
            f'<line x1="-44" y1="-12" x2="22" y2="-12" stroke="{PALETTE["muted"]}" stroke-width="1.5" stroke-opacity="0.5"/>'
            f'<line x1="-44" y1="2" x2="34" y2="2" stroke="{PALETTE["muted"]}" stroke-width="1.5" stroke-opacity="0.35"/>'
            f'<text x="0" y="31" text-anchor="middle" fill="{PALETTE["light"]}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">{esc(label)}</text>'
            f'<text x="0" y="46" text-anchor="middle" fill="{col}" font-family="{FONT_MONO}" font-size="9">{esc(sub)}</text>'
            f"</g></g>"
        )

    # Sprocket holes bar top & bottom on right half
    sprockets = []
    for sx in range(620, 1140, 26):
        sprockets.append(f'<rect x="{sx}" y="22" width="12" height="7" rx="2" fill="#2A231D"/>')
        sprockets.append(f'<rect x="{sx}" y="191" width="12" height="7" rx="2" fill="#2A231D"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Interactive 3D Movie-Reel Portfolio Banner">
  {card_shell(w, h, uid, PALETTE["crimson"])}
    <defs>
      <clipPath id="{uid}-reelclip">
        <rect x="610" y="34" width="545" height="152" rx="8"/>
      </clipPath>
    </defs>
    <!-- Film Strip Track on Right -->
    <rect x="605" y="16" width="555" height="188" rx="12" fill="#0B0908" stroke="#251F1A" stroke-width="1"/>
    {''.join(sprockets)}
    <g clip-path="url(#{uid}-reelclip)">
      {''.join(reel_frames)}
    </g>

    <!-- Left CTA Copy -->
    <text x="48" y="54" fill="{PALETTE['crimson_bright']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.6">INTERACTIVE SHOWCASE // 3D MOVIE REEL</text>
    <text x="48" y="96" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="30" font-weight="800">Explore My 3D Cinema Portfolio OS</text>
    <text x="48" y="128" fill="{PALETTE['muted']}" font-family="{FONT_DISPLAY}" font-size="15">
      Drag the 3D Movie Reel, query the live bash terminal, and inspect full case studies.
    </text>

    <!-- Animated CTA Pill -->
    <rect x="48" y="150" width="318" height="40" rx="10" fill="{PALETTE['gold']}"/>
    <text x="207" y="175" text-anchor="middle" fill="{PALETTE['bg']}" font-family="{FONT_MONO}" font-size="13" font-weight="800" letter-spacing="0.8">OPEN HARSHMARODIA.GITHUB.IO ↗</text>
  {card_close(w, h, uid)}
</svg>"""


def build_project_card(
    filename: str,
    idx_label: str,
    title: str,
    subtitle: str,
    desc_1: str,
    desc_2: str,
    pills: List[str],
    accent: str,
    shape_type: str,
    cta_text: str,
) -> str:
    w, h = 585, 276
    uid = filename.replace(".svg", "").replace("-", "")
    cx, cy = 485.0, 134.0
    n_f = 48
    dur = "10s"

    # Build distinct 3D animated wireframe/isometric model per project card
    geo_svg: List[str] = []
    if shape_type == "octa":
        verts, edges, faces = make_octahedron(56.0)
        proj = [
            [project(rot_euler(v, 0.4 + 0.3 * math.sin(2 * math.pi * i / n_f), 2 * math.pi * i / n_f, 0.2), cx, cy, 280.0) for v in verts]
            for i in range(n_f)
        ]
        for u, v in edges:
            x1s = [f"{proj[i][u][0]:.1f}" for i in range(n_f)]
            y1s = [f"{proj[i][u][1]:.1f}" for i in range(n_f)]
            x2s = [f"{proj[i][v][0]:.1f}" for i in range(n_f)]
            y2s = [f"{proj[i][v][1]:.1f}" for i in range(n_f)]
            ops = [f"{0.25 + 0.7 * max(0.0, min(1.0, ((proj[i][u][3] + proj[i][v][3]) * 0.5 + 56.0) / 112.0)):.2f}" for i in range(n_f)]
            geo_svg.append(
                f'<line x1="{x1s[0]}" y1="{y1s[0]}" x2="{x2s[0]}" y2="{y2s[0]}" stroke="{accent}" stroke-width="1.8" stroke-opacity="{ops[0]}" stroke-linecap="round">'
                f'<animate attributeName="x1" {smil_loop(x1s, dur)}/><animate attributeName="y1" {smil_loop(y1s, dur)}/>'
                f'<animate attributeName="x2" {smil_loop(x2s, dur)}/><animate attributeName="y2" {smil_loop(y2s, dur)}/>'
                f'<animate attributeName="stroke-opacity" {smil_loop(ops, dur)}/></line>'
            )
        # Orbiting radar ring
        geo_svg.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="68" ry="22" fill="none" stroke="{PALETTE["live"]}" stroke-width="1.3" stroke-dasharray="5 4" transform="rotate(-22 {cx} {cy})">'
            f'<animateTransform attributeName="transform" type="rotate" values="-22 {cx} {cy};338 {cx} {cy}" dur="12s" repeatCount="indefinite"/>'
            f"</ellipse>"
        )
    elif shape_type == "layers":
        # 3D isometric stacked DB / Library layers bobbing independently
        layers = [
            (0.0, "#5A421B", "#3A2B12", PALETTE["gold"], "0s"),
            (28.0, "#1E8454", "#124E32", PALETTE["live"], "0.5s"),
            (56.0, "#A07323", "#644816", PALETTE["gold_bright"], "1.0s"),
        ]
        for z_off, lf, rf, tf, delay in layers:
            t_p, l_p, r_p = iso_prism_faces(-28, -28, z_off - 26, 56, 56, 12, cx, cy + 28, scale=0.92)
            geo_svg.append(
                f'<g><animateTransform attributeName="transform" type="translate" values="0,0; 0,-7; 0,0" dur="3.2s" begin="{delay}" repeatCount="indefinite"/>'
                f'<polygon points="{l_p}" fill="{lf}" stroke="{PALETTE["bg"]}" stroke-width="0.8"/>'
                f'<polygon points="{r_p}" fill="{rf}" stroke="{PALETTE["bg"]}" stroke-width="0.8"/>'
                f'<polygon points="{t_p}" fill="{tf}" fill-opacity="0.92" stroke="{PALETTE["light"]}" stroke-opacity="0.3" stroke-width="0.9"/></g>'
            )
    elif shape_type == "prism":
        # 3D rotating rectangular prism + inner booking bar (Shopify storefront / booking card)
        raw_v = [(-30, -42, -16), (30, -42, -16), (30, 42, -16), (-30, 42, -16), (-30, -42, 16), (30, -42, 16), (30, 42, 16), (-30, 42, 16)]
        edges = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7), (0, 2), (4, 6)]
        proj = [
            [project(rot_euler(v, 0.38, 2 * math.pi * i / n_f, 0.25), cx, cy, 270.0) for v in raw_v]
            for i in range(n_f)
        ]
        for idx_e, (u, v) in enumerate(edges):
            x1s = [f"{proj[i][u][0]:.1f}" for i in range(n_f)]
            y1s = [f"{proj[i][u][1]:.1f}" for i in range(n_f)]
            x2s = [f"{proj[i][v][0]:.1f}" for i in range(n_f)]
            y2s = [f"{proj[i][v][1]:.1f}" for i in range(n_f)]
            col_e = PALETTE["gold"] if idx_e >= 12 else accent
            ops = [f"{0.22 + 0.72 * max(0.0, min(1.0, ((proj[i][u][3] + proj[i][v][3]) * 0.5 + 48.0) / 96.0)):.2f}" for i in range(n_f)]
            geo_svg.append(
                f'<line x1="{x1s[0]}" y1="{y1s[0]}" x2="{x2s[0]}" y2="{y2s[0]}" stroke="{col_e}" stroke-width="1.7" stroke-opacity="{ops[0]}" stroke-linecap="round">'
                f'<animate attributeName="x1" {smil_loop(x1s, dur)}/><animate attributeName="y1" {smil_loop(y1s, dur)}/>'
                f'<animate attributeName="x2" {smil_loop(x2s, dur)}/><animate attributeName="y2" {smil_loop(y2s, dur)}/>'
                f'<animate attributeName="stroke-opacity" {smil_loop(ops, dur)}/></line>'
            )
    else:
        # Rotating 3D Cube with center crosslines (Game Engine)
        verts, edges, _ = make_cube(38.0)
        proj = [
            [project(rot_euler(v, 0.6 + 0.25 * math.sin(2 * math.pi * i / n_f), 2 * math.pi * i / n_f, 0.2), cx, cy, 275.0) for v in verts]
            for i in range(n_f)
        ]
        for u, v in edges:
            x1s = [f"{proj[i][u][0]:.1f}" for i in range(n_f)]
            y1s = [f"{proj[i][u][1]:.1f}" for i in range(n_f)]
            x2s = [f"{proj[i][v][0]:.1f}" for i in range(n_f)]
            y2s = [f"{proj[i][v][1]:.1f}" for i in range(n_f)]
            ops = [f"{0.24 + 0.7 * max(0.0, min(1.0, ((proj[i][u][3] + proj[i][v][3]) * 0.5 + 38.0) / 76.0)):.2f}" for i in range(n_f)]
            geo_svg.append(
                f'<line x1="{x1s[0]}" y1="{y1s[0]}" x2="{x2s[0]}" y2="{y2s[0]}" stroke="{accent}" stroke-width="1.8" stroke-opacity="{ops[0]}" stroke-linecap="round">'
                f'<animate attributeName="x1" {smil_loop(x1s, dur)}/><animate attributeName="y1" {smil_loop(y1s, dur)}/>'
                f'<animate attributeName="x2" {smil_loop(x2s, dur)}/><animate attributeName="y2" {smil_loop(y2s, dur)}/>'
                f'<animate attributeName="stroke-opacity" {smil_loop(ops, dur)}/></line>'
            )

    # Render stack pills cleanly within x=28..398
    pill_nodes: List[str] = []
    px = 28
    for p_txt in pills:
        pw = max(56, len(p_txt) * 7.2 + 16)
        if px + pw > 398:
            break
        pill_nodes.append(
            f'<rect x="{px}" y="182" width="{pw:.0f}" height="25" rx="6" fill="#151210" stroke="#2D251F" stroke-width="1"/>'
            f'<text x="{px + pw / 2:.1f}" y="198.5" text-anchor="middle" fill="{PALETTE["light"]}" font-family="{FONT_MONO}" font-size="11">{esc(p_txt)}</text>'
        )
        px += int(pw) + 6

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{esc(title)} 3D Project Card">
  {card_shell(w, h, uid, accent)}
    <!-- Right 3D Viewport Frame -->
    <rect x="408" y="24" width="154" height="228" rx="14" fill="#0B0908" stroke="#26201A" stroke-width="1"/>
    <circle cx="{cx}" cy="{cy}" r="60" fill="{accent}" fill-opacity="0.06"/>
    {''.join(geo_svg)}
    <text x="{cx}" y="232" text-anchor="middle" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10" letter-spacing="1">3D PREVIEW</text>

    <!-- Left Content -->
    <text x="28" y="42" fill="{accent}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.4">{esc(idx_label)}</text>
    <text x="28" y="78" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="25" font-weight="800">{esc(title)}</text>
    <text x="28" y="102" fill="{PALETTE['gold']}" font-family="{FONT_MONO}" font-size="12" font-weight="600">{esc(subtitle)}</text>

    <text x="28" y="135" fill="{PALETTE['muted']}" font-family="{FONT_DISPLAY}" font-size="14.5">{esc(desc_1)}</text>
    <text x="28" y="157" fill="{PALETTE['muted']}" font-family="{FONT_DISPLAY}" font-size="14.5">{esc(desc_2)}</text>

    {''.join(pill_nodes)}

    <text x="28" y="242" fill="{accent}" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" letter-spacing="0.8">{esc(cta_text)} ↗</text>
  {card_close(w, h, uid)}
</svg>"""


def build_footer_3d() -> str:
    w, h = 1200, 150
    uid = "foot3d"

    # Animated cinema wave path across bottom
    def wave_path(amp: float, freq: float, phase: float, base_y: float) -> str:
        pts = []
        for x in range(0, w + 25, 25):
            y = base_y + amp * math.sin((x / w) * 2.0 * math.pi * freq + phase)
            pts.append(f"{x},{y:.1f}")
        return f"M 0,{h} L " + " L ".join(pts) + f" L {w},{h} Z"

    w1_vals = [wave_path(16, 2.0, 2.0 * math.pi * i / 36, 118) for i in range(36)]
    w2_vals = [wave_path(12, 3.0, -2.0 * math.pi * i / 36 + 1.2, 126) for i in range(36)]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Harsh Marodia Kinetic Wave Footer">
  {card_shell(w, h, uid, PALETTE["gold"])}
    <path d="{w1_vals[0]}" fill="{PALETTE['crimson']}" fill-opacity="0.22">
      <animate attributeName="d" {smil_loop(w1_vals, "7s")}/>
    </path>
    <path d="{w2_vals[0]}" fill="{PALETTE['gold']}" fill-opacity="0.24">
      <animate attributeName="d" {smil_loop(w2_vals, "5.5s")}/>
    </path>

    <text x="600" y="54" text-anchor="middle" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="24" font-weight="800" letter-spacing="0.5">
      SYSTEMS OVER NOISE — LET'S BUILD SOMETHING REMARKABLE
    </text>
    <text x="600" y="84" text-anchor="middle" fill="{PALETTE['muted']}" font-family="{FONT_MONO}" font-size="12.5" letter-spacing="0.8">
      OPEN TO JUNIOR FULL-STACK ROLES · AI ENGINEERING INTERNSHIPS · FREELANCE SOFTWARE BUILDS
    </text>
  {card_close(w, h, uid)}
</svg>"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "hero-3d.svg": build_hero_3d(),
        "terminal-3d.svg": build_terminal_3d(),
        "stack-3d.svg": build_stack_3d(),
        "portfolio-3d-banner.svg": build_portfolio_3d_banner(),
        "card-motobuddy.svg": build_project_card(
            "card-motobuddy.svg",
            "01 // 2025–2026 · FLAGSHIP TEAM LEAD",
            "MotoBuddy Breakdown AI",
            "FLUTTER WEB · NODE.JS · MONGODB · AI",
            "On-demand vehicle servicing & AI breakdown platform",
            "with 4 OTP-verified roles and mechanic dispatch APIs.",
            ["Flutter", "Node.js", "Express", "MongoDB"],
            PALETTE["gold"],
            "octa",
            "EXPLORE VEHICLE-SERVICE-APP",
        ),
        "card-library.svg": build_project_card(
            "card-library.svg",
            "02 // 2025 · FULL-STACK SYSTEM",
            "Library Management OS",
            "PHP 8 · MYSQL · XAMPP · ADMIN VAULT",
            "Digitized book catalog, issuance & return tracker",
            "backed by normalized relational MySQL workflows.",
            ["PHP 8", "MySQL", "XAMPP", "HTML5/CSS3"],
            PALETTE["live"],
            "layers",
            "EXPLORE LIBRARY-MANAGEMENT-SYSTEM",
        ),
        "card-reallook.svg": build_project_card(
            "card-reallook.svg",
            "03 // 2024–2025 · E-COMMERCE UX",
            "RealLOOK Shopify Storefront",
            "SHOPIFY · APPOINTMENT BOOKING UX",
            "Custom salon storefront featuring slot-scheduling",
            "modals, collection hierarchy & mobile cart flows.",
            ["Shopify", "Booking UX", "Storefront", "UI/UX"],
            PALETTE["crimson_bright"],
            "prism",
            "VIEW CASE STUDY ON PORTFOLIO",
        ),
        "card-tictactoe.svg": build_project_card(
            "card-tictactoe.svg",
            "04 // 2025 · INTERACTIVE ENGINE",
            "Tic Tac Toe & Game UIs",
            "VANILLA JS STATE MACHINE · STITCH UI",
            "Multi-mode 3x3 engine (Easy, unbeatable Hard AI,",
            "Pass & Play) plus mobile endless-runner UI screens.",
            ["JavaScript", "HTML5", "CSS3", "Stitch UI"],
            PALETTE["gold_bright"],
            "cube",
            "EXPLORE TIC-TAC-TOE REPO",
        ),
        "footer-3d.svg": build_footer_3d(),
    }
    for name, content in outputs.items():
        path = ASSETS_DIR / name
        path.write_text(content, encoding="utf-8")
        print(f"Generated {name} ({len(content):,} bytes)")


if __name__ == "__main__":
    main()
