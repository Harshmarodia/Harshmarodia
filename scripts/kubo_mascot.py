"""3D-shaded animated companion mascot 'Kubo' for Harsh Marodia's GitHub profile."""

from __future__ import annotations

from svg_math3d import PALETTE


def kubo_defs(uid: str) -> str:
    """Reusable 3D studio gradients & glow defs for Kubo."""
    return f"""<defs>
      <radialGradient id="{uid}-kbody" cx="32%" cy="24%" r="76%">
        <stop offset="0%" stop-color="#4A3828"/>
        <stop offset="48%" stop-color="#221912"/>
        <stop offset="100%" stop-color="#0E0A08"/>
      </radialGradient>
      <linearGradient id="{uid}-krim" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#FFD27D" stop-opacity="0.95"/>
        <stop offset="55%" stop-color="#E5A93B" stop-opacity="0.72"/>
        <stop offset="100%" stop-color="#FF5B88" stop-opacity="0.65"/>
      </linearGradient>
      <radialGradient id="{uid}-kaura" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="{PALETTE['gold']}" stop-opacity="0.34"/>
        <stop offset="55%" stop-color="{PALETTE['crimson']}" stop-opacity="0.14"/>
        <stop offset="100%" stop-color="#080707" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="{uid}-kvisor" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#14110F"/>
        <stop offset="100%" stop-color="#050404"/>
      </linearGradient>
      <radialGradient id="{uid}-kcore" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="#FFF5D6"/>
        <stop offset="45%" stop-color="{PALETTE['gold']}"/>
        <stop offset="100%" stop-color="{PALETTE['crimson']}"/>
      </radialGradient>
    </defs>"""


def render_kubo(
    uid: str,
    cx: float,
    cy: float,
    scale: float = 1.0,
    mood: str = "happy",
    wave: bool = True,
    show_halo: bool = True,
    show_shadow: bool = True,
    bob_amp: float = 8.0,
) -> str:
    """Render an animated 3D-shaded Kubo holo-companion centered around (cx, cy)."""
    # Eyes expression
    if mood == "happy":
        eyes_svg = f"""
        <g transform="translate(0, -14)">
          <animateTransform attributeName="transform" type="scale"
            values="1 1;1 1;1 0.12;1 1;1 1" keyTimes="0;0.46;0.5;0.54;1" dur="4.2s" repeatCount="indefinite" additive="sum"/>
          <!-- Glowing happy eyes -->
          <path d="M -21 -2 Q -14 -12 -7 -2" fill="none" stroke="{PALETTE['gold_bright']}" stroke-width="4.2" stroke-linecap="round"/>
          <path d="M 7 -2 Q 14 -12 21 -2" fill="none" stroke="{PALETTE['gold_bright']}" stroke-width="4.2" stroke-linecap="round"/>
        </g>"""
    else:
        eyes_svg = f"""
        <g>
          <g transform="translate(-14, -17)">
            <animateTransform attributeName="transform" type="scale"
              values="1 1;1 1;1 0.12;1 1;1 1" keyTimes="0;0.46;0.5;0.54;1" dur="3.8s" repeatCount="indefinite" additive="sum"/>
            <rect x="-4.5" y="-7" width="9" height="14" rx="4.5" fill="{PALETTE['gold_bright']}"/>
          </g>
          <g transform="translate(14, -17)">
            <animateTransform attributeName="transform" type="scale"
              values="1 1;1 1;1 0.12;1 1;1 1" keyTimes="0;0.46;0.5;0.54;1" dur="3.8s" repeatCount="indefinite" additive="sum"/>
            <rect x="-4.5" y="-7" width="9" height="14" rx="4.5" fill="{PALETTE['gold_bright']}"/>
          </g>
        </g>"""

    # Right waving arm (or static resting arm)
    if wave:
        right_arm = f"""
        <g transform="translate(39, 18)">
          <animateTransform attributeName="transform" type="rotate"
            values="-18 0 12; 22 0 12; -14 0 12; 20 0 12; -18 0 12" dur="2.2s" repeatCount="indefinite" additive="sum"/>
          <rect x="-6" y="-12" width="14" height="24" rx="7" fill="url(#{uid}-kbody)" stroke="url(#{uid}-krim)" stroke-width="1.6"/>
          <circle cx="1" cy="-6" r="3" fill="{PALETTE['gold_bright']}" opacity="0.85"/>
        </g>"""
    else:
        right_arm = f"""
        <rect x="33" y="14" width="13" height="22" rx="6.5" fill="url(#{uid}-kbody)" stroke="url(#{uid}-krim)" stroke-width="1.5" transform="rotate(-14 39 25)"/>"""

    halo_svg = ""
    if show_halo:
        halo_svg = f"""
        <!-- 3D Tilted Orbiting Halo Ring -->
        <g transform="translate(0, -14) rotate(-14)">
          <ellipse cx="0" cy="0" rx="66" ry="18" fill="none" stroke="{PALETTE['gold']}" stroke-width="1.4" stroke-opacity="0.45" stroke-dasharray="10 6">
            <animateTransform attributeName="transform" type="rotate" values="0;360" dur="14s" repeatCount="indefinite" additive="sum"/>
          </ellipse>
          <circle cx="62" cy="0" r="3.6" fill="{PALETTE['live']}">
            <animate attributeName="cx" values="62;0;-62;0;62" dur="4s" repeatCount="indefinite"/>
            <animate attributeName="cy" values="0;18;0;-18;0" dur="4s" repeatCount="indefinite"/>
            <animate attributeName="opacity" values="0.9;1;0.4;0.25;0.9" dur="4s" repeatCount="indefinite"/>
          </circle>
        </g>"""

    shadow_svg = ""
    if show_shadow:
        shadow_svg = f"""
        <ellipse cx="0" cy="64" rx="34" ry="8" fill="{PALETTE['gold']}" opacity="0.24">
          <animate attributeName="rx" values="34;26;34" dur="3.2s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.26;0.12;0.26" dur="3.2s" repeatCount="indefinite"/>
        </ellipse>"""

    return f"""
    <g transform="translate({cx:.1f}, {cy:.1f}) scale({scale:.3f})">
      <circle cx="0" cy="-4" r="76" fill="url(#{uid}-kaura)"/>
      {shadow_svg}
      <g>
        <animateTransform attributeName="transform" type="translate"
          values="0,0; 0,{-bob_amp:.1f}; 0,0" dur="3.2s" repeatCount="indefinite"/>
        {halo_svg}

        <!-- Cute 3D Twin Crown Ears -->
        <g>
          <path d="M -29 -44 L -39 -66 Q -39 -72 -32 -70 L -14 -50 Z" fill="url(#{uid}-kbody)" stroke="url(#{uid}-krim)" stroke-width="1.6"/>
          <circle cx="-34" cy="-64" r="3.6" fill="{PALETTE['gold_bright']}">
            <animate attributeName="opacity" values="1;0.45;1" dur="2.2s" repeatCount="indefinite"/>
          </circle>
          <path d="M 29 -44 L 39 -66 Q 39 -72 32 -70 L 14 -50 Z" fill="url(#{uid}-kbody)" stroke="url(#{uid}-krim)" stroke-width="1.6"/>
          <circle cx="34" cy="-64" r="3.6" fill="{PALETTE['crimson_bright']}">
            <animate attributeName="opacity" values="0.45;1;0.45" dur="2.2s" repeatCount="indefinite"/>
          </circle>
        </g>

        <!-- 3D Torso Capsule -->
        <rect x="-24" y="10" width="48" height="36" rx="18" fill="url(#{uid}-kbody)" stroke="url(#{uid}-krim)" stroke-width="1.6"/>
        <!-- Glowing Chest Core Diamond -->
        <polygon points="0,20 7,28 0,36 -7,28" fill="url(#{uid}-kcore)">
          <animate attributeName="opacity" values="0.8;1;0.8" dur="2s" repeatCount="indefinite"/>
        </polygon>

        <!-- Articulated 3D Hands -->
        <rect x="-46" y="16" width="13" height="22" rx="6.5" fill="url(#{uid}-kbody)" stroke="url(#{uid}-krim)" stroke-width="1.5" transform="rotate(14 -39 27)"/>
        {right_arm}

        <!-- 3D Rounded-Cuboid Head -->
        <rect x="-44" y="-50" width="88" height="72" rx="26" fill="url(#{uid}-kbody)" stroke="url(#{uid}-krim)" stroke-width="2"/>
        <!-- 3D Specular Top-Left Sheen -->
        <ellipse cx="-18" cy="-38" rx="16" ry="6" fill="#FFF6E5" opacity="0.14" transform="rotate(-14 -18 -38)"/>

        <!-- Recessed Glossy Visor -->
        <rect x="-34" y="-36" width="68" height="44" rx="16" fill="url(#{uid}-kvisor)" stroke="#3D2E20" stroke-width="1.4"/>
        <!-- Visor Diagonal Glass Glare -->
        <path d="M -26 -32 L -8 -32 L -22 -4 L -30 -4 Z" fill="#FFFFFF" opacity="0.06"/>

        <!-- Rosy Cheek Glows -->
        <ellipse cx="-22" cy="-5" rx="4.5" ry="2.4" fill="{PALETTE['crimson_bright']}" opacity="0.45"/>
        <ellipse cx="22" cy="-5" rx="4.5" ry="2.4" fill="{PALETTE['crimson_bright']}" opacity="0.45"/>

        {eyes_svg}

        <!-- Tiny Warm Emerald Smile -->
        <path d="M -6 -4 Q 0 2 6 -4" fill="none" stroke="{PALETTE['live']}" stroke-width="2.4" stroke-linecap="round"/>
      </g>
    </g>"""
