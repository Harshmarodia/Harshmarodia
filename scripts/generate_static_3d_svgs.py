"""Generate unique 3D-motion + Kubo companion SVGs for Harsh Marodia's GitHub profile."""

from __future__ import annotations

import math
from pathlib import Path
from typing import List, Tuple

from kubo_mascot import kubo_defs, render_kubo
from svg_math3d import (
    FONT_DISPLAY,
    FONT_MONO,
    PALETTE,
    card_close,
    card_shell,
    esc,
    iso_prism_faces,
    make_cube,
    make_icosahedron,
    make_octahedron,
    project,
    rot_euler,
    smil_loop,
)

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def fine_grid_backdrop(w: int, h: int, uid: str) -> str:
    """Subtle fine coordinate grid + dual bokeh ambiance matching Solar Amber Obsidian."""
    return f"""<defs>
      <pattern id="{uid}-finegrid" width="32" height="32" patternUnits="userSpaceOnUse">
        <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{PALETTE['gold']}" stroke-opacity="0.055" stroke-width="1"/>
      </pattern>
      <radialGradient id="{uid}-orb1" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="{PALETTE['crimson']}" stop-opacity="0.22"/>
        <stop offset="100%" stop-color="#080707" stop-opacity="0"/>
      </radialGradient>
      <radialGradient id="{uid}-orb2" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="{PALETTE['gold']}" stop-opacity="0.18"/>
        <stop offset="100%" stop-color="#080707" stop-opacity="0"/>
      </radialGradient>
    </defs>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}-finegrid)"/>
    <circle cx="{w * 0.85:.0f}" cy="{h * 0.25:.0f}" r="220" fill="url(#{uid}-orb1)"/>
    <circle cx="{w * 0.22:.0f}" cy="{h * 0.85:.0f}" r="190" fill="url(#{uid}-orb2)"/>"""


def build_hero_3d() -> str:
    w, h = 1200, 355
    uid = "hero3d"

    # Subtle 3D rotating perspective polyhedron behind Kubo (cx=985, cy=200)
    cx3d, cy3d = 985.0, 200.0
    ico_v, ico_e, _ = make_icosahedron(116.0)
    n_f = 48
    dur = "14s"
    proj = [
        [project(rot_euler(v, 0.35 + 0.2 * math.sin(2 * math.pi * i / n_f), 2 * math.pi * i / n_f, 0.12), cx3d, cy3d, 440.0) for v in ico_v]
        for i in range(n_f)
    ]
    wire_lines: List[str] = []
    for u, v in ico_e:
        x1s = [f"{proj[i][u][0]:.1f}" for i in range(n_f)]
        y1s = [f"{proj[i][u][1]:.1f}" for i in range(n_f)]
        x2s = [f"{proj[i][v][0]:.1f}" for i in range(n_f)]
        y2s = [f"{proj[i][v][1]:.1f}" for i in range(n_f)]
        ops = [f"{0.06 + 0.18 * max(0.0, min(1.0, ((proj[i][u][3] + proj[i][v][3]) * 0.5 + 116.0) / 232.0)):.2f}" for i in range(n_f)]
        wire_lines.append(
            f'<line x1="{x1s[0]}" y1="{y1s[0]}" x2="{x2s[0]}" y2="{y2s[0]}" '
            f'stroke="{PALETTE["gold"]}" stroke-opacity="{ops[0]}" stroke-width="1.1" stroke-linecap="round">'
            f'<animate attributeName="x1" {smil_loop(x1s, dur)}/>'
            f'<animate attributeName="y1" {smil_loop(y1s, dur)}/>'
            f'<animate attributeName="x2" {smil_loop(x2s, dur)}/>'
            f'<animate attributeName="y2" {smil_loop(y2s, dur)}/>'
            f'<animate attributeName="stroke-opacity" {smil_loop(ops, dur)}/>'
            f"</line>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Harsh Marodia 3D Interactive GitHub Hero">
  {card_shell(w, h, uid, PALETTE["gold"])}
    {fine_grid_backdrop(w, h, uid)}
    {kubo_defs(uid)}
    <defs>
      <linearGradient id="{uid}-bargrad" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="{PALETTE['gold_bright']}"/>
        <stop offset="55%" stop-color="{PALETTE['gold']}"/>
        <stop offset="100%" stop-color="{PALETTE['crimson_bright']}"/>
      </linearGradient>
      <linearGradient id="{uid}-namegrad" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#FFF9EF"/>
        <stop offset="52%" stop-color="{PALETTE['gold_bright']}"/>
        <stop offset="100%" stop-color="{PALETTE['crimson_bright']}"/>
      </linearGradient>
    </defs>

    <!-- Left Glowing Vertical Accent Bar -->
    <rect x="54" y="56" width="6" height="176" rx="3" fill="url(#{uid}-bargrad)"/>

    <!-- Hero Display Name & Role -->
    <text x="80" y="114" fill="url(#{uid}-namegrad)" font-family="{FONT_DISPLAY}" font-size="60" font-weight="800" letter-spacing="-1">Harsh Marodia</text>
    <text x="82" y="156" fill="#E4DDD2" font-family="{FONT_DISPLAY}" font-size="22" font-weight="500">
      AI Developer Intern @ ZIU  ·  Full-Stack Engineer
    </text>

    <!-- Monospace Focus Line -->
    <text x="82" y="196" fill="{PALETTE['gold']}" font-family="{FONT_MONO}" font-size="14.5" font-weight="600">
      &gt; applied AI workflows  ·  Flutter &amp; Node.js  ·  PHP &amp; MySQL  ·  C++ / DSA
    </text>

    <!-- Location & Education Glass Pills -->
    <g transform="translate(80, 232)">
      <rect x="0" y="0" width="248" height="36" rx="18" fill="#13100E" stroke="{PALETTE['border']}" stroke-width="1.2"/>
      <!-- Vector Map Pin Icon -->
      <path d="M 24 10 C 19.6 10 16 13.4 16 17.6 C 16 22.8 24 28 24 28 C 24 28 32 22.8 32 17.6 C 32 13.4 28.4 10 24 10 Z" fill="none" stroke="{PALETTE['crimson_bright']}" stroke-width="1.7"/>
      <circle cx="24" cy="17.2" r="2.6" fill="{PALETTE['crimson_bright']}"/>
      <text x="42" y="22.5" fill="{PALETTE['muted']}" font-family="{FONT_DISPLAY}" font-size="13.5" font-weight="500">Ahmedabad, Gujarat, India</text>

      <rect x="264" y="0" width="286" height="36" rx="18" fill="#13100E" stroke="{PALETTE['border']}" stroke-width="1.2"/>
      <!-- Vector Graduation Cap Icon -->
      <polygon points="288,12 299,17 288,22 277,17" fill="none" stroke="{PALETTE['gold']}" stroke-width="1.6" stroke-linejoin="round"/>
      <path d="M 281 19.5 L 281 24.5 Q 288 28 295 24.5 L 295 19.5" fill="none" stroke="{PALETTE['gold']}" stroke-width="1.5"/>
      <text x="310" y="22.5" fill="{PALETTE['muted']}" font-family="{FONT_DISPLAY}" font-size="13.5" font-weight="500">BCA · Gujarat Law Society '26</text>
    </g>

    <!-- Subtle Live Tagline Strip Bottom Left -->
    <circle cx="88" cy="306" r="4" fill="{PALETTE['live']}">
      <animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/>
    </circle>
    <text x="102" y="310" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="11.5" letter-spacing="1.2">
      SYSTEMS OVER NOISE  ·  3D PORTFOLIO OS AT HARSHMARODIA.GITHUB.IO
    </text>

    <!-- Right 3D Stage: Rotating Translucent Polyhedron + 3D Kubo Mascot -->
    {''.join(wire_lines)}
    {render_kubo(uid, 985.0, 212.0, scale=1.24, mood="happy", wave=True, show_halo=True, show_shadow=True, bob_amp=9.0)}

    <!-- Kubo Speech Bubble -->
    <g transform="translate(622, 62)">
      <animateTransform attributeName="transform" type="translate" values="622,62; 622,57; 622,62" dur="3.6s" repeatCount="indefinite"/>
      <rect x="0" y="0" width="322" height="36" rx="14" fill="#15110E" stroke="{PALETTE['border_gold']}" stroke-width="1.2"/>
      <!-- Bubble Pointer -->
      <path d="M 322 20 L 339 30 L 318 30 Z" fill="#15110E" stroke="{PALETTE['border_gold']}" stroke-width="1.1"/>
      <rect x="314" y="17" width="10" height="14" fill="#15110E"/>
      <!-- Gold Spark Vector -->
      <polygon points="20,10 22.5,15.5 28,18 22.5,20.5 20,26 17.5,20.5 12,18 17.5,15.5" fill="{PALETTE['gold_bright']}"/>
      <text x="36" y="22.5" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="13" font-weight="600">
        Hey, I'm Kubo · Harsh builds AI &amp; full-stack.
      </text>
    </g>
  {card_close(w, h, uid)}
</svg>"""


def build_ticker_svg() -> str:
    w, h = 1200, 74
    uid = "ticker3d"

    skills = [
        ("Applied AI", PALETTE["gold"]),
        ("Flutter", "#54C5F8"),
        ("Dart", "#40C4FF"),
        ("Node.js", PALETTE["live"]),
        ("Express", "#D8CFC4"),
        ("PHP 8", "#B8A9C9"),
        ("MySQL", PALETTE["gold_bright"]),
        ("MongoDB", "#3BD16F"),
        ("JavaScript", "#F7DF1E"),
        ("HTML5", "#FF7043"),
        ("CSS3", "#E0486D"),
        ("C++", "#FF5B88"),
        ("Java", "#F5B942"),
        ("Shopify", "#95BF47"),
        ("WordPress", "#D0C6B8"),
        ("Technical SEO", PALETTE["live"]),
        ("Git & CI", "#F05032"),
    ]

    # Build one complete sequence and measure exact width
    pill_nodes: List[str] = []
    cur_x = 0.0
    for label, dot_col in skills:
        pw = max(76.0, len(label) * 8.2 + 38.0)
        pill_nodes.append(
            f'<rect x="{cur_x:.1f}" y="19" width="{pw:.1f}" height="36" rx="18" fill="#14110F" stroke="#2D241D" stroke-width="1.1"/>'
            f'<circle cx="{cur_x + 17:.1f}" cy="37" r="4" fill="{dot_col}"/>'
            f'<text x="{cur_x + 29:.1f}" y="41.5" fill="{PALETTE["light"]}" font-family="{FONT_DISPLAY}" font-size="13" font-weight="600">{esc(label)}</text>'
        )
        cur_x += pw + 12.0

    seq_w = cur_x
    seq_svg = "".join(pill_nodes)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Continuous Tech Stack Ticker">
  {card_shell(w, h, uid, PALETTE["gold"])}
    {kubo_defs(uid)}
    <defs>
      <clipPath id="{uid}-trackclip">
        <rect x="78" y="6" width="1112" height="62" rx="10"/>
      </clipPath>
      <linearGradient id="{uid}-leftfade" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#0B0909" stop-opacity="1"/>
        <stop offset="72%" stop-color="#0B0909" stop-opacity="0.96"/>
        <stop offset="100%" stop-color="#0B0909" stop-opacity="0"/>
      </linearGradient>
      <linearGradient id="{uid}-rightfade" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#090808" stop-opacity="0"/>
        <stop offset="100%" stop-color="#090808" stop-opacity="1"/>
      </linearGradient>
    </defs>

    <!-- Infinite Seamless Scrolling Tech Pills -->
    <g clip-path="url(#{uid}-trackclip)">
      <g>
        <animateTransform attributeName="transform" type="translate"
          values="108,0; {108.0 - seq_w:.1f},0" dur="30s" repeatCount="indefinite"/>
        <g>{seq_svg}</g>
        <g transform="translate({seq_w:.1f}, 0)">{seq_svg}</g>
      </g>
    </g>

    <!-- Left & Right Soft Vignette Fades -->
    <rect x="1" y="1" width="106" height="{h - 2}" rx="18" fill="url(#{uid}-leftfade)"/>
    <rect x="{w - 56}" y="1" width="55" height="{h - 2}" rx="18" fill="url(#{uid}-rightfade)"/>

    <!-- Mini Kubo Peeking on Left Dock -->
    {render_kubo(uid, 46.0, 42.0, scale=0.46, mood="curious", wave=False, show_halo=False, show_shadow=False, bob_amp=3.5)}
  {card_close(w, h, uid)}
</svg>"""


def build_glance_svg() -> str:
    w, h = 1200, 345
    uid = "glance3d"

    columns = [
        {
            "x": 38,
            "kicker": "CURRENTLY @ ZIU",
            "accent": PALETTE["gold"],
            "title": "AI Developer Intern",
            "lines": [
                "Building applied AI workflows,",
                "prompt pipelines & full-stack",
                "Node.js + Flutter integrations",
                "shipping into live production.",
            ],
            "footer": "NOV 2025 – PRESENT · LIVE",
            "is_live": True,
        },
        {
            "x": 421,
            "kicker": "FULL-STACK + CORE",
            "accent": PALETTE["crimson_bright"],
            "title": "Systems Builder",
            "lines": [
                "End-to-end apps in Flutter Web,",
                "Node.js, Express, PHP 8, MySQL",
                "& MongoDB — grounded in strong",
                "C++, Java & DSA fundamentals.",
            ],
            "footer": "MOTOBUDDY · LIBRARY OS · 3D",
            "is_live": False,
        },
        {
            "x": 804,
            "kicker": "GROWTH & CRAFT",
            "accent": PALETTE["live"],
            "title": "SEO & Leadership",
            "lines": [
                "Ex-SEO Intern @ Miskon (+15%",
                "organic traffic), GLS Society",
                "Treasurer, NSS Volunteer — plus",
                "Chess strategy & Live Sound.",
            ],
            "footer": "AHMEDABAD · BCA GLS '26",
            "is_live": False,
        },
    ]

    col_svgs: List[str] = []
    for c in columns:
        cx = c["x"]
        live_dot = ""
        if c["is_live"]:
            live_dot = f"""<circle cx="{cx + 24}" cy="144" r="4" fill="{PALETTE['live']}">
              <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/>
            </circle>"""
            kicker_x = cx + 36
        else:
            kicker_x = cx + 22

        body_lines = []
        for idx, ln in enumerate(c["lines"]):
            body_lines.append(
                f'<text x="{cx + 22}" y="{198 + idx * 23}" fill="{PALETTE["muted"]}" font-family="{FONT_DISPLAY}" font-size="14.5">{esc(ln)}</text>'
            )

        col_svgs.append(f"""
        <g>
          <rect x="{cx}" y="118" width="358" height="202" rx="14" fill="#110E0C" stroke="{PALETTE['border']}" stroke-width="1.2"/>
          <rect x="{cx}" y="118" width="358" height="3" rx="1.5" fill="{c['accent']}" fill-opacity="0.72"/>
          {live_dot}
          <text x="{kicker_x}" y="148" fill="{c['accent']}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.4">{esc(c['kicker'])}</text>
          <text x="{cx + 22}" y="174" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="20" font-weight="800">{esc(c['title'])}</text>
          {''.join(body_lines)}
          <line x1="{cx + 22}" y1="288" x2="{cx + 336}" y2="288" stroke="#26201B" stroke-width="1"/>
          <text x="{cx + 22}" y="308" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10.5" letter-spacing="1">{esc(c['footer'])}</text>
        </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="At a glance summary of Harsh Marodia">
  {card_shell(w, h, uid, PALETTE["crimson"])}
    {fine_grid_backdrop(w, h, uid)}
    {kubo_defs(uid)}

    <!-- Mini Kubo Guide on Top Left -->
    {render_kubo(uid, 72.0, 68.0, scale=0.62, mood="curious", wave=True, show_halo=False, show_shadow=False, bob_amp=5.0)}

    <!-- Speech Bubble -->
    <g transform="translate(128, 22)">
      <rect x="0" y="0" width="290" height="32" rx="12" fill="#15110E" stroke="{PALETTE['border_gold']}" stroke-width="1.1"/>
      <path d="M 0 18 L -11 23 L 4 26 Z" fill="#15110E" stroke="{PALETTE['border_gold']}" stroke-width="1"/>
      <rect x="-2" y="15" width="8" height="12" fill="#15110E"/>
      <text x="16" y="20.5" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="13" font-weight="500">
        Three pillars. Thirty seconds. Let's roll!
      </text>
    </g>

    <!-- Vector Lightning Bolt + Section Heading -->
    <polygon points="140,66 131,81 138,81 135,94 148,77 140,77" fill="{PALETTE['gold_bright']}"/>
    <text x="158" y="88" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="27" font-weight="800">At a glance</text>
    <text x="1162" y="86" text-anchor="end" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.2">PROFILE SNAPSHOT // 2026</text>

    {''.join(col_svgs)}
  {card_close(w, h, uid)}
</svg>"""


def build_portfolio_3d_banner() -> str:
    w, h = 1200, 215
    uid = "port3d"

    cards_data = [
        ("MOTOBUDDY", "FLUTTER · AI", PALETTE["gold"]),
        ("LIBRARY OS", "PHP · MYSQL", PALETTE["live"]),
        ("REALLOOK", "SHOPIFY UX", PALETTE["crimson_bright"]),
        ("TIC TAC TOE", "JS ENGINE", PALETTE["light"]),
    ]
    reel_frames: List[str] = []
    n_f = 48
    dur = "8s"
    for idx, (label, sub, col) in enumerate(cards_data):
        xs, ys, scs, ops = [], [], [], []
        for f in range(n_f):
            u = ((f / n_f) + idx / 4.0) % 1.0
            ang = -1.05 + u * 2.10
            px = 882.0 + math.sin(ang) * 185.0
            py = 108.0 - math.cos(ang) * 14.0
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
            f'<rect x="-66" y="-54" width="132" height="108" rx="10" fill="#13100E" stroke="{col}" stroke-width="1.6"/>'
            f'<rect x="-56" y="-42" width="112" height="54" rx="6" fill="#090808" stroke="#2D241D" stroke-width="1"/>'
            f'<line x1="-44" y1="-25" x2="40" y2="-25" stroke="{col}" stroke-width="2" stroke-opacity="0.8"/>'
            f'<line x1="-44" y1="-12" x2="22" y2="-12" stroke="{PALETTE["muted"]}" stroke-width="1.5" stroke-opacity="0.5"/>'
            f'<line x1="-44" y1="1" x2="34" y2="1" stroke="{PALETTE["muted"]}" stroke-width="1.5" stroke-opacity="0.35"/>'
            f'<text x="0" y="30" text-anchor="middle" fill="{PALETTE["light"]}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">{esc(label)}</text>'
            f'<text x="0" y="45" text-anchor="middle" fill="{col}" font-family="{FONT_MONO}" font-size="9">{esc(sub)}</text>'
            f"</g></g>"
        )

    sprockets = []
    for sx in range(620, 1140, 26):
        sprockets.append(f'<rect x="{sx}" y="22" width="12" height="7" rx="2" fill="#2A231D"/>')
        sprockets.append(f'<rect x="{sx}" y="186" width="12" height="7" rx="2" fill="#2A231D"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Interactive 3D Movie-Reel Portfolio Banner">
  {card_shell(w, h, uid, PALETTE["crimson"])}
    {fine_grid_backdrop(w, h, uid)}
    <defs>
      <clipPath id="{uid}-reelclip">
        <rect x="610" y="34" width="545" height="148" rx="8"/>
      </clipPath>
    </defs>
    <rect x="605" y="16" width="555" height="183" rx="12" fill="#0B0908" stroke="#251F1A" stroke-width="1"/>
    {''.join(sprockets)}
    <g clip-path="url(#{uid}-reelclip)">
      {''.join(reel_frames)}
    </g>

    <text x="48" y="52" fill="{PALETTE['crimson_bright']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.6">INTERACTIVE SHOWCASE // 3D MOVIE REEL</text>
    <text x="48" y="94" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="30" font-weight="800">Explore My 3D Cinema Portfolio OS</text>
    <text x="48" y="126" fill="{PALETTE['muted']}" font-family="{FONT_DISPLAY}" font-size="15">
      Drag the 3D Movie Reel, query the live bash terminal, and inspect full case studies.
    </text>

    <rect x="48" y="148" width="318" height="40" rx="10" fill="{PALETTE['gold']}"/>
    <text x="207" y="173" text-anchor="middle" fill="{PALETTE['bg']}" font-family="{FONT_MONO}" font-size="13" font-weight="800" letter-spacing="0.8">OPEN HARSHMARODIA.GITHUB.IO ↗</text>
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

    geo_svg: List[str] = []
    if shape_type == "octa":
        verts, edges, _ = make_octahedron(56.0)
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
        geo_svg.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="68" ry="22" fill="none" stroke="{PALETTE["live"]}" stroke-width="1.3" stroke-dasharray="5 4" transform="rotate(-22 {cx} {cy})">'
            f'<animateTransform attributeName="transform" type="rotate" values="-22 {cx} {cy};338 {cx} {cy}" dur="12s" repeatCount="indefinite"/>'
            f"</ellipse>"
        )
    elif shape_type == "layers":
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
    <rect x="408" y="24" width="154" height="228" rx="14" fill="#0B0908" stroke="#26201A" stroke-width="1"/>
    <circle cx="{cx}" cy="{cy}" r="60" fill="{accent}" fill-opacity="0.06"/>
    {''.join(geo_svg)}
    <text x="{cx}" y="232" text-anchor="middle" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10" letter-spacing="1">3D PREVIEW</text>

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
    w, h = 1200, 165
    uid = "foot3d"

    def wave_path(amp: float, freq: float, phase: float, base_y: float) -> str:
        pts = []
        for x in range(0, w + 25, 25):
            y = base_y + amp * math.sin((x / w) * 2.0 * math.pi * freq + phase)
            pts.append(f"{x},{y:.1f}")
        return f"M 0,{h} L " + " L ".join(pts) + f" L {w},{h} Z"

    w1_vals = [wave_path(14, 2.0, 2.0 * math.pi * i / 36, 130) for i in range(36)]
    w2_vals = [wave_path(10, 3.0, -2.0 * math.pi * i / 36 + 1.2, 138) for i in range(36)]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Harsh Marodia Kinetic Wave Footer with Kubo">
  {card_shell(w, h, uid, PALETTE["gold"])}
    {fine_grid_backdrop(w, h, uid)}
    {kubo_defs(uid)}
    <path d="{w1_vals[0]}" fill="{PALETTE['crimson']}" fill-opacity="0.22">
      <animate attributeName="d" {smil_loop(w1_vals, "7s")}/>
    </path>
    <path d="{w2_vals[0]}" fill="{PALETTE['gold']}" fill-opacity="0.24">
      <animate attributeName="d" {smil_loop(w2_vals, "5.5s")}/>
    </path>

    {render_kubo(uid, 108.0, 88.0, scale=0.72, mood="happy", wave=True, show_halo=False, show_shadow=False, bob_amp=6.0)}

    <text x="640" y="66" text-anchor="middle" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="25" font-weight="800" letter-spacing="0.4">
      SYSTEMS OVER NOISE — LET'S BUILD SOMETHING REMARKABLE
    </text>
    <text x="640" y="98" text-anchor="middle" fill="{PALETTE['muted']}" font-family="{FONT_MONO}" font-size="12.5" letter-spacing="0.8">
      OPEN TO JUNIOR FULL-STACK ROLES · AI ENGINEERING INTERNSHIPS · FREELANCE SOFTWARE BUILDS
    </text>
  {card_close(w, h, uid)}
</svg>"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "hero-3d.svg": build_hero_3d(),
        "ticker.svg": build_ticker_svg(),
        "glance.svg": build_glance_svg(),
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

    # Remove superseded assets from earlier iteration if present
    for old_name in ("terminal-3d.svg", "stack-3d.svg"):
        old_path = ASSETS_DIR / old_name
        if old_path.exists():
            old_path.unlink()
            print(f"Removed superseded {old_name}")


if __name__ == "__main__":
    main()
