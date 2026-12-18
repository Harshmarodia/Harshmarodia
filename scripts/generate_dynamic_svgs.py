"""Fetch live GitHub metrics & contributions and render animated 3D telemetry SVGs."""

from __future__ import annotations

import json
import math
import os
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

from svg_math3d import (
    FONT_DISPLAY,
    FONT_MONO,
    PALETTE,
    card_close,
    card_shell,
    esc,
    iso_prism_faces,
    smil_loop,
)

USERNAME = os.environ.get("GITHUB_USERNAME", "Harshmarodia")
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

LEVEL_COLORS = {
    0: ("#1C1714", "#13100E", "#0D0B0A"),
    1: ("#6A4B16", "#45310E", "#2C1F09"),
    2: ("#A87723", "#704F16", "#49330E"),
    3: ("#E5A93B", "#9A6F22", "#624614"),
    4: ("#FF5B88", "#A8244A", "#68162D"),
}


def http_get_text(url: str, token: str | None = None) -> str:
    headers = {"User-Agent": "Harshmarodia-Profile-3D-Engine"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", "ignore")


def http_get_json(url: str, token: str | None = None) -> Any:
    return json.loads(http_get_text(url, token))


def fetch_contributions_graphql(username: str, token: str) -> Dict[str, Any]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "User-Agent": "Harshmarodia-Profile-3D-Engine",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks: List[List[Tuple[str, int, int]]] = []
    for wk in cal["weeks"]:
        days = []
        for d in wk["contributionDays"]:
            lvl = level_map.get(d["contributionLevel"], 0)
            days.append((d["date"], int(d["contributionCount"]), lvl))
        weeks.append(days)
    return {"total": int(cal["totalContributions"]), "weeks": weeks}


def fetch_contributions_public(username: str) -> Dict[str, Any]:
    html_text = http_get_text(f"https://github.com/users/{username}/contributions")
    m = re.search(r"([\d,]+)\s+contributions\s+in\s+the\s+last\s+year", html_text)
    total = int(m.group(1).replace(",", "")) if m else 0
    # Parse table cells sorted by date
    raw_days = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html_text)
    raw_days.sort(key=lambda item: item[0])
    # Group into 7-day weeks aligned by weekday (Sunday=0 .. Saturday=6 in GitHub calendar)
    weeks: List[List[Tuple[str, int, int]]] = []
    cur_week: List[Tuple[str, int, int]] = []
    for date_str, lvl_str in raw_days:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        wd = (dt.weekday() + 1) % 7  # Sun=0 .. Sat=6
        if wd == 0 and cur_week:
            weeks.append(cur_week)
            cur_week = []
        lvl = int(lvl_str)
        # Approximate visual count multiplier when scraping public HTML without counts
        est_count = lvl * 2 if lvl > 0 else 0
        cur_week.append((date_str, est_count, lvl))
    if cur_week:
        weeks.append(cur_week)
    return {"total": total, "weeks": weeks}


def fetch_repo_telemetry(username: str, token: str | None = None) -> Dict[str, Any]:
    user = http_get_json(f"https://api.github.com/users/{username}", token)
    repos = http_get_json(f"https://api.github.com/users/{username}/repos?per_page=100&sort=pushed", token)

    lang_bytes: Dict[str, int] = {}
    stars = 0
    forks = 0
    latest_push = ""
    latest_repo = ""
    for r in repos:
        if r.get("fork"):
            continue
        stars += int(r.get("stargazers_count", 0))
        forks += int(r.get("forks_count", 0))
        pushed = r.get("pushed_at", "") or ""
        if pushed > latest_push:
            latest_push = pushed
            latest_repo = r.get("name", "")
        l_map = http_get_json(r["languages_url"], token)
        for k, v in l_map.items():
            lang_bytes[k] = lang_bytes.get(k, 0) + int(v)

    return {
        "public_repos": int(user.get("public_repos", len(repos))),
        "followers": int(user.get("followers", 0)),
        "created_at": (user.get("created_at", "") or "")[:10],
        "stars": stars,
        "forks": forks,
        "latest_push": latest_push[:10] if latest_push else "N/A",
        "latest_repo": latest_repo,
        "lang_bytes": lang_bytes,
    }


def compute_streaks(weeks: List[List[Tuple[str, int, int]]]) -> Tuple[int, int, int]:
    """Return (active_days, longest_streak, active_weeks)."""
    flat = [d for wk in weeks for d in wk]
    active_days = sum(1 for _, cnt, lvl in flat if lvl > 0 or cnt > 0)
    active_weeks = sum(1 for wk in weeks if any(lvl > 0 or cnt > 0 for _, cnt, lvl in wk))
    longest = 0
    cur = 0
    for _, cnt, lvl in flat:
        if lvl > 0 or cnt > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    return active_days, longest, active_weeks


def build_contrib_3d(cal: Dict[str, Any]) -> str:
    w, h = 1200, 360
    uid = "contrib3d"
    weeks = cal["weeks"][-52:]  # latest 52 weeks
    total = cal["total"]
    active_days, longest_streak, active_weeks = compute_streaks(weeks)

    # Isometric grid placement on right half (ox=760, oy=92)
    # Using col along +x (52 cols) and day along +y (7 rows)
    ox, oy = 720.0, 96.0
    scale = 1.0
    step_x = 8.4
    step_y = 8.4
    col_w = 6.2
    row_d = 6.2

    # Base isometric platform slab under the 52x7 grid
    base_t, base_l, base_r = iso_prism_faces(-6.0, -6.0, -7.0, 52 * step_x + 12.0, 7 * step_y + 12.0, 6.0, ox, oy, scale)

    bars: List[str] = []
    # Paint back-to-front: col 0..N-1, row 0..6
    for c_idx, wk in enumerate(weeks):
        # Center columns horizontally around col 26 -> shift x by -26*step_x
        gx = (c_idx - len(weeks) / 2.0) * step_x
        for r_idx, (date_str, cnt, lvl) in enumerate(wk):
            gy = r_idx * step_y
            # Scale prism height cleanly
            if lvl == 0 and cnt == 0:
                bh = 3.0
            else:
                bh = 12.0 + lvl * 13.0 + min(18.0, cnt * 1.4)
            top_c, left_c, right_c = LEVEL_COLORS.get(lvl, LEVEL_COLORS[1])
            t_pts, l_pts, r_pts = iso_prism_faces(gx, gy, 0.0, col_w, row_d, bh, ox, oy, scale)

            if lvl > 0:
                delay = f"{(c_idx * 0.08 + r_idx * 0.14) % 3.2:.2f}s"
                bars.append(
                    f'<g>'
                    f'<polygon points="{l_pts}" fill="{left_c}" stroke="#090808" stroke-width="0.4"/>'
                    f'<polygon points="{r_pts}" fill="{right_c}" stroke="#090808" stroke-width="0.4"/>'
                    f'<polygon points="{t_pts}" fill="{top_c}" stroke="{PALETTE["light"]}" stroke-opacity="0.22" stroke-width="0.45">'
                    f'<animate attributeName="fill-opacity" values="0.72;1;0.72" dur="2.8s" begin="{delay}" repeatCount="indefinite"/>'
                    f'</polygon></g>'
                )
            else:
                bars.append(
                    f'<polygon points="{t_pts}" fill="{top_c}" fill-opacity="0.82" stroke="#0C0A09" stroke-width="0.35"/>'
                )

    # Recompute base slab centered with gx offset
    base_t, base_l, base_r = iso_prism_faces(
        -(len(weeks) / 2.0) * step_x - 8.0,
        -8.0,
        -8.0,
        len(weeks) * step_x + 16.0,
        7 * step_y + 16.0,
        7.0,
        ox,
        oy,
        scale,
    )
    # Wait: bars used gx = (c_idx - len(weeks)/2) * step_x, so center of grid is gx=0, gy=3.5*step_y
    # Let's check screen span of that grid:
    # Top-left corner (gx=-26*8.4=-218.4, gy=0): sx = 720 + (-218.4)*0.866 = 531, sy = 96 - 109 = -13!
    # WHOA! Good catch! Subtracting 26*step_x moved left tip above sy=0!
    # Let's place ox, oy cleanly by computing exact centroid of grid:
    # At gx in [0..52*8.4], gy in [0..7*8.4], centroid in iso coords is x_mid = 26*8.4 = 218.4, y_mid = 3.5*8.4 = 29.4
    # iso(218.4, 29.4) offset = ((218.4-29.4)*0.866, (218.4+29.4)*0.5) = (+163.7, +123.9)
    # Wait: let's center grid around target screen center (775, 208) -> ox = 775 - 163.7 = 611, oy = 208 - 123.9 = 84!
    # Let's check all 4 corners with gx in [0 .. 52*8.4]:
    # Corner (0, 0): sx = 611, sy = 84 (top of tallest bar at corner 0,0 reaches 84 - 75 = 9 — wait, let's give oy = 115 -> max bar top = 40!)
    # Corner (52*8.4, 0) = (436.8, 0): sx = 611 + 378 = 989, sy = 115 + 218 = 333!
    # Corner (0, 7*8.4) = (0, 58.8): sx = 611 - 51 = 560, sy = 115 + 29 = 144!
    # Corner (436.8, 58.8): sx = 611 + 327 = 938, sy = 115 + 248 = 363! (Wait: 363 > 360 height! Let's use step_x=7.2, step_y=7.2!)
    # Let's compute exact bounds with step_x=7.2, step_y=7.2, ox=655, oy=105:
    # (0,0): sx=655, sy=105 (top of 65px bar = 40)
    # (52*7.2=374.4, 0): sx = 655 + 324 = 979, sy = 105 + 187 = 292
    # (0, 7*7.2=50.4): sx = 655 - 43.6 = 611, sy = 105 + 25 = 130
    # (374.4, 50.4): sx = 655 + 280.6 = 936, sy = 105 + 212 = 317
    # Wait: left-most point is x=611? That leaves x=390..611 empty and right is 979..1160 empty!
    # Even better: use step_x=8.4, step_y=9.6, ox=660, oy=98 -> wait:
    # (52*8.4=436.8, 0): sx = 660 + 378 = 1038, sy = 98 + 218 = 316
    # (0, 7*9.6=67.2): sx = 660 - 58 = 602, sy = 98 + 33.6 = 131.6
    # (436.8, 67.2): sx = 660 + 320 = 980, sy = 98 + 252 = 350 -> let's shift oy=90, step_x=8.0, step_y=9.0 -> max sy = 90 + (416+63)*0.5 = 329.5!
    # And shift ox=680 -> sx spans from 680 - 54 = 626 up to 680 + 360 = 1040, Wait: centered in right panel x=420..1160 (center=790)!
    # So shift ox = 680 + 35 = 715 -> sx spans [661 .. 1075] (Wait: 661 to 1075 has center 868; let's use ox = 640 -> [586 .. 1000] or ox = 670 -> [616 .. 1030])!
    # Let's recompute bars with exact clean coordinates: ox = 645.0, oy = 96.0, step_x = 8.0, step_y = 9.0!
    # Let's verify:
    # (0,0) -> (645, 96)
    # (416, 0) -> (645 + 360.3 = 1005.3, 96 + 208 = 304)
    # (0, 63) -> (645 - 54.6 = 590.4, 96 + 31.5 = 127.5)
    # (416, 63) -> (645 + 305.7 = 950.7, 96 + 239.5 = 335.5)
    # Look how clean that bounding box is: x=[580..1015], y=[40..340] inside 1200x360! Wait: what about x=440..580? Let's scale slightly bigger: step_x=9.2, step_y=10.5 -> wait: (478, 73) -> sy = 92 + 275 = 367 (>360). If we set h=380 and ox=640, oy=98, step_x=9.0, step_y=10.5:
    # (0,0) -> (640, 98)
    # (468,0) -> (640 + 405 = 1045, 98 + 234 = 332)
    # (0,73.5) -> (640 - 63.6 = 576, 98 + 36.7 = 135)
    # (468,73.5) -> (640 + 341.6 = 982, 98 + 270.7 = 368.7) -> fits INSIDE h=385! And x spans [576..1045] while left panel is x=[36..495]! Gorgeous!

    h = 385
    ox, oy = 635.0, 102.0
    step_x, step_y = 9.0, 10.5
    col_w, row_d = 6.6, 7.6

    bars = []
    for c_idx, wk in enumerate(weeks):
        gx = c_idx * step_x
        for r_idx, (date_str, cnt, lvl) in enumerate(wk):
            gy = r_idx * step_y
            if lvl == 0 and cnt == 0:
                bh = 3.5
            else:
                bh = 18.0 + lvl * 16.0 + min(22.0, cnt * 1.6)
            top_c, left_c, right_c = LEVEL_COLORS.get(lvl, LEVEL_COLORS[1])
            t_pts, l_pts, r_pts = iso_prism_faces(gx, gy, 0.0, col_w, row_d, bh, ox, oy, 1.0)
            if lvl > 0:
                delay = f"{(c_idx * 0.08 + r_idx * 0.14) % 3.2:.2f}s"
                bars.append(
                    f'<g>'
                    f'<polygon points="{l_pts}" fill="{left_c}" stroke="#090808" stroke-width="0.4"/>'
                    f'<polygon points="{r_pts}" fill="{right_c}" stroke="#090808" stroke-width="0.4"/>'
                    f'<polygon points="{t_pts}" fill="{top_c}" stroke="{PALETTE["light"]}" stroke-opacity="0.25" stroke-width="0.45">'
                    f'<animate attributeName="fill-opacity" values="0.72;1;0.72" dur="2.8s" begin="{delay}" repeatCount="indefinite"/>'
                    f'</polygon></g>'
                )
            else:
                bars.append(
                    f'<polygon points="{t_pts}" fill="{top_c}" fill-opacity="0.82" stroke="#0C0A09" stroke-width="0.35"/>'
                )

    base_t, base_l, base_r = iso_prism_faces(
        -8.0, -8.0, -8.0, len(weeks) * step_x + 14.0, 7 * step_y + 14.0, 7.0, ox, oy, 1.0
    )

    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="3D Isometric GitHub Contribution Skyline">
  {card_shell(w, h, uid, PALETTE["gold"])}
    <!-- Header -->
    <text x="36" y="42" fill="{PALETTE['gold']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.8">04 // 3D CONTRIBUTION SKYLINE — LIVE GITHUB CALENDAR</text>
    <circle cx="1008" cy="38" r="4" fill="{PALETTE['live']}">
      <animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/>
    </circle>
    <text x="1020" y="42" fill="{PALETTE['muted']}" font-family="{FONT_MONO}" font-size="10.5">SYNCED · {now_utc}</text>
    <line x1="36" y1="56" x2="1164" y2="56" stroke="{PALETTE['border']}" stroke-width="1"/>

    <!-- Left Telemetry Panel -->
    <g transform="translate(36, 82)">
      <rect x="0" y="0" width="445" height="270" rx="14" fill="#100D0B" stroke="{PALETTE['border']}" stroke-width="1.1"/>
      <text x="26" y="34" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10.5" letter-spacing="1.4">ROLLING 52-WEEK CONTRIBUTIONS</text>
      <text x="26" y="88" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="52" font-weight="800">{total:,}</text>
      <text x="130" y="82" fill="{PALETTE['gold']}" font-family="{FONT_MONO}" font-size="13" font-weight="700">COMMITS &amp; ACTIVITY</text>

      <line x1="26" y1="112" x2="418" y2="112" stroke="{PALETTE['border']}" stroke-width="1"/>

      <text x="26" y="144" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10">ACTIVE DAYS</text>
      <text x="26" y="168" fill="{PALETTE['live']}" font-family="{FONT_MONO}" font-size="22" font-weight="700">{active_days}</text>

      <text x="165" y="144" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10">ACTIVE WEEKS</text>
      <text x="165" y="168" fill="{PALETTE['gold']}" font-family="{FONT_MONO}" font-size="22" font-weight="700">{active_weeks}</text>

      <text x="305" y="144" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10">BEST STREAK</text>
      <text x="305" y="168" fill="{PALETTE['crimson_bright']}" font-family="{FONT_MONO}" font-size="22" font-weight="700">{longest_streak}d</text>

      <line x1="26" y1="194" x2="418" y2="194" stroke="{PALETTE['border']}" stroke-width="1"/>
      <text x="26" y="220" fill="{PALETTE['muted']}" font-family="{FONT_MONO}" font-size="10.5">INTENSITY SCALE (3D ELEVATION)</text>
      <rect x="26" y="232" width="22" height="12" rx="3" fill="{LEVEL_COLORS[0][0]}" stroke="#2E2620"/>
      <rect x="56" y="232" width="22" height="12" rx="3" fill="{LEVEL_COLORS[1][0]}"/>
      <rect x="86" y="232" width="22" height="12" rx="3" fill="{LEVEL_COLORS[2][0]}"/>
      <rect x="116" y="232" width="22" height="12" rx="3" fill="{LEVEL_COLORS[3][0]}"/>
      <rect x="146" y="232" width="22" height="12" rx="3" fill="{LEVEL_COLORS[4][0]}"/>
      <text x="182" y="242" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10">LESS → PEAK</text>
    </g>

    <!-- 3D Isometric Base Plate + Skyline -->
    <polygon points="{base_l}" fill="#14100D" stroke="#28211B" stroke-width="0.9"/>
    <polygon points="{base_r}" fill="#0D0B09" stroke="#28211B" stroke-width="0.9"/>
    <polygon points="{base_t}" fill="#181310" stroke="{PALETTE['border_gold']}" stroke-width="0.9"/>
    {''.join(bars)}
  {card_close(w, h, uid)}
</svg>"""


def build_stats_3d(tele: Dict[str, Any], total_contribs: int) -> str:
    w, h = 1200, 270
    uid = "stats3d"

    raw_langs: Dict[str, int] = tele["lang_bytes"]
    primary_order = ["Dart", "HTML", "JavaScript", "C++", "CSS", "PHP"]
    primary_colors = {
        "Dart": PALETTE["gold"],
        "HTML": PALETTE["crimson_bright"],
        "JavaScript": PALETTE["gold_bright"],
        "C++": PALETTE["live"],
        "CSS": "#D98245",
        "PHP": "#B8A9C9",
        "Build / Native": PALETTE["dim"],
    }
    grouped: Dict[str, int] = {}
    other_bytes = 0
    for k, v in raw_langs.items():
        if k in primary_order:
            grouped[k] = grouped.get(k, 0) + v
        else:
            other_bytes += v
    if other_bytes > 0:
        grouped["Build / Native"] = other_bytes

    total_bytes = max(1, sum(grouped.values()))
    sorted_langs = sorted(grouped.items(), key=lambda kv: kv[1], reverse=True)[:6]

    # Left: 3D Rotating Orbital Language Ring Gauge (centered at 165, 162)
    ring_cx, ring_cy = 165.0, 162.0
    r_ring = 68.0
    circ = 2.0 * math.pi * r_ring
    arcs: List[str] = []
    offset_acc = 0.0
    for name, b in sorted_langs:
        frac = b / total_bytes
        seg_len = max(4.0, frac * circ - 3.0)
        col = primary_colors.get(name, PALETTE["gold"])
        arcs.append(
            f'<circle cx="{ring_cx}" cy="{ring_cy}" r="{r_ring}" fill="none" stroke="{col}" '
            f'stroke-width="14" stroke-dasharray="{seg_len:.2f} {circ:.2f}" '
            f'stroke-dashoffset="{-offset_acc:.2f}" stroke-linecap="butt"/>'
        )
        offset_acc += frac * circ

    # Center: Animated Language Breakdown Bars (x=310..735)
    bar_rows: List[str] = []
    max_bar_w = 245.0
    for idx, (name, b) in enumerate(sorted_langs):
        pct = (b / total_bytes) * 100.0
        bw = max(8.0, (pct / 100.0) * max_bar_w)
        ry = 86 + idx * 28
        col = primary_colors.get(name, PALETTE["gold"])
        bar_rows.append(
            f'<text x="310" y="{ry + 12}" fill="{PALETTE["light"]}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">{esc(name)}</text>'
            f'<rect x="434" y="{ry + 1}" width="{max_bar_w}" height="12" rx="6" fill="#171310" stroke="#28211B" stroke-width="0.8"/>'
            f'<rect x="434" y="{ry + 1}" width="{bw:.1f}" height="12" rx="6" fill="{col}">'
            f'<animate attributeName="width" values="0;{bw:.1f}" dur="1.4s" fill="freeze"/>'
            f"</rect>"
            f'<text x="692" y="{ry + 12}" fill="{PALETTE["muted"]}" font-family="{FONT_MONO}" font-size="11">{pct:.1f}%</text>'
        )

    # Right: Account Vitals Panel (x=778..1164, width=386)
    latest_repo_short = (tele["latest_repo"] or "N/A")
    if len(latest_repo_short) > 22:
        latest_repo_short = latest_repo_short[:20] + ".."
    vitals = [
        ("PUBLIC REPOS", str(tele["public_repos"]), PALETTE["gold"]),
        ("1Y CONTRIBUTIONS", str(total_contribs), PALETTE["live"]),
        ("ACTIVE SINCE", tele["created_at"] or "2025-04-01", PALETTE["light"]),
        ("LAST PUSH", f"{latest_repo_short} ({tele['latest_push']})", PALETTE["crimson_bright"]),
    ]
    vital_nodes: List[str] = []
    for idx, (lbl, val, col) in enumerate(vitals):
        vy = 84 + idx * 42
        vital_nodes.append(
            f'<rect x="778" y="{vy}" width="386" height="34" rx="8" fill="#120F0D" stroke="{PALETTE["border"]}" stroke-width="1"/>'
            f'<text x="794" y="{vy + 21}" fill="{PALETTE["dim"]}" font-family="{FONT_MONO}" font-size="10" letter-spacing="1">{esc(lbl)}</text>'
            f'<text x="1148" y="{vy + 21}" text-anchor="end" fill="{col}" font-family="{FONT_MONO}" font-size="11" font-weight="700">{esc(val)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Live GitHub Language Orbit and Account Vitals">
  {card_shell(w, h, uid, PALETTE["crimson"])}
    <text x="36" y="42" fill="{PALETTE['crimson_bright']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.8">05 // REPOSITORY TELEMETRY — LIVE GITHUB API BREAKDOWN</text>
    <text x="1164" y="42" text-anchor="end" fill="{PALETTE['dim']}" font-family="{FONT_MONO}" font-size="10.5">ZERO THIRD-PARTY PROXY · SELF-HOSTED SVG</text>
    <line x1="36" y1="56" x2="1164" y2="56" stroke="{PALETTE['border']}" stroke-width="1"/>

    <!-- Left 3D Tilted Orbital Language Gauge -->
    <g transform="translate({ring_cx}, {ring_cy}) scale(1, 0.78) translate({-ring_cx}, {-ring_cy})">
      <circle cx="{ring_cx}" cy="{ring_cy}" r="{r_ring + 16}" fill="none" stroke="{PALETTE['border_gold']}" stroke-width="1" stroke-dasharray="4 5">
        <animateTransform attributeName="transform" type="rotate" values="0 {ring_cx} {ring_cy};360 {ring_cx} {ring_cy}" dur="18s" repeatCount="indefinite"/>
      </circle>
      <g>
        <animateTransform attributeName="transform" type="rotate" values="0 {ring_cx} {ring_cy};360 {ring_cx} {ring_cy}" dur="24s" repeatCount="indefinite"/>
        {''.join(arcs)}
      </g>
    </g>
    <text x="{ring_cx}" y="{ring_cy - 2}" text-anchor="middle" fill="{PALETTE['light']}" font-family="{FONT_DISPLAY}" font-size="26" font-weight="800">{tele['public_repos']}</text>
    <text x="{ring_cx}" y="{ring_cy + 16}" text-anchor="middle" fill="{PALETTE['gold']}" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="1.2">PUBLIC REPOS</text>

    <!-- Center Language Breakdown -->
    {''.join(bar_rows)}

    <!-- Right Account Vitals -->
    {''.join(vital_nodes)}
  {card_close(w, h, uid)}
</svg>"""


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    if token:
        try:
            cal = fetch_contributions_graphql(USERNAME, token)
        except Exception as exc:
            print(f"GraphQL fallback to public contributions due to: {exc}")
            cal = fetch_contributions_public(USERNAME)
    else:
        cal = fetch_contributions_public(USERNAME)

    tele = fetch_repo_telemetry(USERNAME, token)

    contrib_svg = build_contrib_3d(cal)
    stats_svg = build_stats_3d(tele, cal["total"])

    (ASSETS_DIR / "contrib-3d.svg").write_text(contrib_svg, encoding="utf-8")
    (ASSETS_DIR / "stats-3d.svg").write_text(stats_svg, encoding="utf-8")
    print(f"Generated contrib-3d.svg ({len(contrib_svg):,} bytes) | total={cal['total']}")
    print(f"Generated stats-3d.svg ({len(stats_svg):,} bytes) | repos={tele['public_repos']}")


if __name__ == "__main__":
    main()
