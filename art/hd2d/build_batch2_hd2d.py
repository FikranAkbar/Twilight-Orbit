#!/usr/bin/env python3
"""
build_batch2_hd2d.py — Generates smooth cel-shaded HD 2D Environment, Landmark,
and HUD Indicator assets for Dungeon Orbit (2x retina, displayed at scale 0.5).
Outputs jobs JSON consumed by art/hd2d/render_sheets.gd (Godot ThorVG).

Matches art/reference/hd2d_batch2_environment_sheet.jpg & art/reference/expanded_midrun_mockup.jpg.
"""

import json
import math
import os

ROOT = "/Users/fikranakbar/Projects/games/dungeon-orbit"
OUT_SPRITES = os.path.join(ROOT, "art/hd2d/sprites")
OUT_TILES = os.path.join(ROOT, "art/hd2d/tiles")
JOBS_PATH = os.path.join(ROOT, "art/hd2d/jobs_batch2.json")

INK = "#0D1118"


def svg_wrap(w, h, defs, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">\n<defs>\n{defs}\n</defs>\n{body}\n</svg>'
    )


def moss_patch(cx, cy, s=1.0, rot=0.0):
    """Flat, organic creeping moss tuft (no 3D sphere/grape shading)."""
    return f"""
    <g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f}) scale({s:.2f})" opacity="0.92">
      <path d="M -12 -2 C -14 -8, -7 -12, -2 -9 C 3 -14, 12 -11, 13 -4
               C 16 1, 12 8, 6 9 C 2 13, -6 12, -10 7 C -15 5, -14 1, -12 -2 Z"
            fill="#2E4D24"/>
      <path d="M -9 -1 C -10 -6, -5 -9, -1 -7 C 3 -10, 9 -8, 10 -3
               C 12 1, 9 6, 4 6 C 1 9, -4 8, -7 5 C -11 3, -10 1, -9 -1 Z"
            fill="#497335"/>
      <path d="M -5 -2 C -4 -6, 1 -7, 4 -4 C 6 -2, 4 2, 0 2 C -4 3, -6 1, -5 -2 Z"
            fill="#6C9E4A" opacity="0.8"/>
      <circle cx="5" cy="3" r="1.8" fill="#7DB356" opacity="0.7"/>
      <circle cx="-6" cy="4" r="1.5" fill="#6C9E4A" opacity="0.7"/>
    </g>
    """


# =============================================================================
# 1. TILE_FLOOR (256x256, 1 frame — mathematically 4-way seamless flagstones!)
# =============================================================================
def draw_tile_floor():
    defs = """
    <linearGradient id="stA" x1="15%" y1="10%" x2="85%" y2="95%">
      <stop offset="0%" stop-color="#485566"/>
      <stop offset="55%" stop-color="#384352"/>
      <stop offset="100%" stop-color="#29313D"/>
    </linearGradient>
    <linearGradient id="stB" x1="10%" y1="5%" x2="90%" y2="95%">
      <stop offset="0%" stop-color="#414E5E"/>
      <stop offset="55%" stop-color="#333D4B"/>
      <stop offset="100%" stop-color="#252D38"/>
    </linearGradient>
    <linearGradient id="stC" x1="20%" y1="5%" x2="80%" y2="95%">
      <stop offset="0%" stop-color="#4F5D70"/>
      <stop offset="60%" stop-color="#3C4757"/>
      <stop offset="100%" stop-color="#2B3440"/>
    </linearGradient>
    """

    # Hand-tuned 4x4 organic flagstone blocks (each 64x64 cell, subtly staggered & beveled)
    # Wrapping across 256x256 guarantees zero visible seams on all 4 edges!
    stones = [
        # (x, y, w, h, grad, crack_type)
        (3,   3,  58, 57, "stA", 1),
        (67,  4,  57, 56, "stB", 0),
        (130, 3,  60, 58, "stC", 2),
        (195, 4,  57, 56, "stB", 0),

        (5,   66, 56, 58, "stB", 0),
        (66,  66, 59, 57, "stC", 1),
        (131, 67, 58, 56, "stA", 0),
        (194, 66, 58, 58, "stA", 2),

        (4,   130, 59, 57, "stC", 2),
        (68,  129, 57, 58, "stA", 0),
        (130, 130, 59, 57, "stB", 1),
        (195, 130, 57, 57, "stC", 0),

        (3,   194, 58, 58, "stA", 0),
        (67,  193, 58, 59, "stB", 2),
        (131, 194, 58, 58, "stC", 0),
        (194, 193, 59, 59, "stB", 1),
    ]

    parts = ['<rect x="0" y="0" width="256" height="256" fill="#181D24"/>']

    for (x, y, w, h, gr, cr) in stones:
        parts.append(f"""
        <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="url(#{gr})" stroke="#14181F" stroke-width="2.4"/>
        <!-- Top-left beveled highlight -->
        <path d="M {x+9} {y+3} L {x+w-10} {y+3} M {x+3} {y+9} L {x+3} {y+h-12}"
              stroke="#68788C" stroke-width="2.2" stroke-linecap="round" opacity="0.45"/>
        <!-- Bottom-right recessed bevel -->
        <path d="M {x+10} {y+h-3} L {x+w-8} {y+h-3} M {x+w-3} {y+10} L {x+w-3} {y+h-8}"
              stroke="#1B212A" stroke-width="2.4" stroke-linecap="round" opacity="0.65"/>
        """)
        if cr == 1:
            parts.append(
                f'<polyline points="{x+14},{y+2} {x+24},{y+16} {x+18},{y+28} {x+29},{y+38}" '
                f'fill="none" stroke="#1C222B" stroke-width="2.0" stroke-linecap="round" opacity="0.75"/>'
            )
        elif cr == 2:
            parts.append(
                f'<polyline points="{x+w-12},{y+h-2} {x+w-22},{y+h-15} {x+w-16},{y+h-26}" '
                f'fill="none" stroke="#1C222B" stroke-width="2.0" stroke-linecap="round" opacity="0.75"/>'
            )

    # Mossy crevice tufts wrapped seamlessly modulo 256!
    moss_clusters = [
        (63, 63, 0.95, 15), (191, 127, 1.05, 85), (127, 191, 1.1, 210), (2, 127, 0.85, 45),
        (127, 2, 0.8, 130), (63, 191, 0.78, 300), (192, 62, 0.72, 170), (254, 254, 0.95, 25),
    ]
    for (mx, my, ms, mrot) in moss_clusters:
        for ox in (-256, 0, 256):
            for oy in (-256, 0, 256):
                cx, cy = mx + ox, my + oy
                if -24 <= cx <= 280 and -24 <= cy <= 280:
                    parts.append(moss_patch(cx, cy, ms, mrot))

    # Subtle weathered stone speckles
    specks = [(24, 24), (88, 42), (160, 28), (222, 92), (42, 158), (154, 166), (92, 224), (218, 214)]
    for (sx, sy) in specks:
        parts.append(f'<circle cx="{sx}" cy="{sy}" r="2.2" fill="#5D6D80" opacity="0.35"/>')

    return svg_wrap(256, 256, defs, "\n".join(parts))


# =============================================================================
# 2. TILE_WALL (256x96, 1 frame — horizontally seamless carved courtyard wall!)
# =============================================================================
def draw_tile_wall():
    defs = """
    <linearGradient id="wallCap" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#6B7B8F"/>
      <stop offset="45%" stop-color="#4B5869"/>
      <stop offset="100%" stop-color="#313B47"/>
    </linearGradient>
    <linearGradient id="wallBrick" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#424F5E"/>
      <stop offset="60%" stop-color="#2E3743"/>
      <stop offset="100%" stop-color="#1E252E"/>
    </linearGradient>
    <radialGradient id="wMoss" cx="40%" cy="35%" r="65%">
      <stop offset="0%" stop-color="#76A84C"/>
      <stop offset="65%" stop-color="#436B30"/>
      <stop offset="100%" stop-color="#243D1E"/>
    </radialGradient>
    """
    parts = [
        '<rect x="0" y="0" width="256" height="96" fill="#14181F"/>',
    ]
    # Top parapet capstone slabs (y=0..30), wrapped horizontally
    caps = [(2, 60), (66, 60), (130, 60), (194, 60)]
    for (cx, cw) in caps:
        parts.append(f"""
        <rect x="{cx}" y="2" width="{cw}" height="28" rx="5" fill="url(#wallCap)" stroke="{INK}" stroke-width="2.6"/>
        <line x1="{cx+6}" y1="6" x2="{cx+cw-6}" y2="6" stroke="#8597AD" stroke-width="2.4" stroke-linecap="round" opacity="0.6"/>
        <line x1="{cx+6}" y1="26" x2="{cx+cw-6}" y2="26" stroke="#1E242C" stroke-width="2.4" stroke-linecap="round" opacity="0.7"/>
        """)
    # Mid masonry row 1 (y=32..60)
    row1 = [(0, 44), (48, 58), (110, 52), (166, 56), (226, 30)]
    for (bx, bw) in row1:
        parts.append(f"""
        <rect x="{bx}" y="33" width="{bw}" height="26" rx="4" fill="url(#wallBrick)" stroke="{INK}" stroke-width="2.4"/>
        <line x1="{bx+4}" y1="36" x2="{bx+bw-4}" y2="36" stroke="#5B6B7D" stroke-width="1.8" opacity="0.45"/>
        """)
    # Lower masonry row 2 (y=61..92)
    row2 = [(0, 26), (30, 56), (90, 60), (154, 54), (212, 44)]
    for (bx, bw) in row2:
        parts.append(f"""
        <rect x="{bx}" y="62" width="{bw}" height="29" rx="4" fill="url(#wallBrick)" stroke="{INK}" stroke-width="2.4"/>
        <line x1="{bx+4}" y1="65" x2="{bx+bw-4}" y2="65" stroke="#526273" stroke-width="1.8" opacity="0.4"/>
        """)
    # Bottom dark shadow border
    parts.append('<rect x="0" y="90" width="256" height="6" fill="#0B0E14" opacity="0.85"/>')
    # Creeping flat moss tufts along mortar crevices
    for (mx, my, ms, mrot) in [(64, 30, 0.82, 10), (152, 61, 0.88, 190), (212, 86, 0.72, 35), (18, 86, 0.72, 140)]:
        parts.append(moss_patch(mx, my, ms, mrot))
    return svg_wrap(256, 96, defs, "\n".join(parts))


# =============================================================================
# 3. LANDMARK_PILLAR (128x224, 1 frame — weathered rune obelisk + mossy base)
# =============================================================================
def draw_landmark_pillar():
    defs = """
    <radialGradient id="pilSh" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#07090C" stop-opacity="0.62"/>
      <stop offset="70%" stop-color="#07090C" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="#07090C" stop-opacity="0.0"/>
    </radialGradient>
    <linearGradient id="pilLeft" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#768599"/>
      <stop offset="55%" stop-color="#4F5D6E"/>
      <stop offset="100%" stop-color="#323C4A"/>
    </linearGradient>
    <linearGradient id="pilRight" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#4A5768"/>
      <stop offset="100%" stop-color="#222933"/>
    </linearGradient>
    <radialGradient id="runeGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#A8F5FF" stop-opacity="0.85"/>
      <stop offset="55%" stop-color="#4DD8FF" stop-opacity="0.3"/>
      <stop offset="100%" stop-color="#4DD8FF" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="pilMoss" cx="40%" cy="35%" r="65%">
      <stop offset="0%" stop-color="#7FB550"/>
      <stop offset="65%" stop-color="#466F33"/>
      <stop offset="100%" stop-color="#26401E"/>
    </radialGradient>
    """
    body = f"""
    <!-- Ground shadow -->
    <ellipse cx="64" cy="204" rx="54" ry="15" fill="url(#pilSh)"/>

    <!-- Stepped stone plinth -->
    <polygon points="16,192 64,212 112,192 106,174 64,190 22,174" fill="url(#pilRight)" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>
    <polygon points="16,192 64,212 64,190 22,174" fill="url(#pilLeft)" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
    <polygon points="24,174 64,190 104,174 96,158 64,170 32,158" fill="url(#pilRight)" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
    <polygon points="24,174 64,190 64,170 32,158" fill="url(#pilLeft)" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>

    <!-- Tall carved gothic obelisk shaft -->
    <!-- Left sunlit face -->
    <polygon points="64,12 36,42 30,164 64,178" fill="url(#pilLeft)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>
    <!-- Right shaded face -->
    <polygon points="64,12 92,42 98,164 64,178" fill="url(#pilRight)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>
    <!-- Center ridge highlight -->
    <line x1="64" y1="16" x2="64" y2="174" stroke="#8C9DB3" stroke-width="2.4" opacity="0.65"/>

    <!-- Weathered stone cracks -->
    <polyline points="35,78 48,84 44,96" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>
    <polyline points="94,112 80,118 85,129" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>

    <!-- Glowing cyan carved vertical runes -->
    <ellipse cx="52" cy="108" rx="22" ry="44" fill="url(#runeGlow)"/>
    <g fill="none" stroke="#8DF0FF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">
      <!-- Rune 1 -->
      <path d="M 48 64 L 56 64 L 50 76 L 57 76"/>
      <!-- Rune 2 -->
      <path d="M 52 86 L 52 104 M 46 92 L 52 86 L 58 92 M 48 100 L 56 96"/>
      <!-- Rune 3 -->
      <path d="M 47 114 L 57 114 L 52 126 L 47 114 M 52 126 L 52 134"/>
      <!-- Rune 4 -->
      <path d="M 48 142 L 56 150 M 56 142 L 48 150"/>
    </g>
    <g fill="none" stroke="#FFFFFF" stroke-width="1.3" stroke-linecap="round" opacity="0.85">
      <path d="M 48 64 L 56 64 L 50 76 L 57 76"/>
      <path d="M 52 86 L 52 104 M 46 92 L 52 86 L 58 92"/>
      <path d="M 47 114 L 57 114 L 52 126 Z"/>
    </g>

    <!-- Flat organic moss patches & gnarled creeping roots at base -->
    {moss_patch(74, 38, 0.78, 35)}
    {moss_patch(40, 160, 0.92, 18)}
    {moss_patch(86, 166, 0.85, 200)}
    <g fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path d="M 38 162 C 30 168, 32 178, 22 186 C 16 191, 14 198, 10 203" stroke="{INK}" stroke-width="6.5"/>
      <path d="M 38 162 C 30 168, 32 178, 22 186 C 16 191, 14 198, 10 203" stroke="#5E4229" stroke-width="3.2"/>
      <path d="M 46 168 C 44 178, 36 184, 38 194 C 38 199, 34 204, 29 208" stroke="{INK}" stroke-width="5.8"/>
      <path d="M 46 168 C 44 178, 36 184, 38 194 C 38 199, 34 204, 29 208" stroke="#6E4E31" stroke-width="2.6"/>
      <path d="M 88 164 C 95 172, 94 182, 104 190 C 109 194, 112 199, 116 202" stroke="{INK}" stroke-width="6.2"/>
      <path d="M 88 164 C 95 172, 94 182, 104 190 C 109 194, 112 199, 116 202" stroke="#5E4229" stroke-width="3.0"/>
    </g>
    """
    return svg_wrap(128, 224, defs, body)


# =============================================================================
# 4. LANDMARK_CHEST (384x192 = 2 frames of 192x192: closed & opened!)
# =============================================================================
def chest_defs():
    return """
    <radialGradient id="chSh" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#07090C" stop-opacity="0.6"/>
      <stop offset="72%" stop-color="#07090C" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#07090C" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="chAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFE680" stop-opacity="0.72"/>
      <stop offset="52%" stop-color="#F5B83D" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#F5B83D" stop-opacity="0.0"/>
    </radialGradient>
    <linearGradient id="woodTop" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#B06D3B"/>
      <stop offset="55%" stop-color="#7D4822"/>
      <stop offset="100%" stop-color="#522C13"/>
    </linearGradient>
    <linearGradient id="woodFront" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#8C5227"/>
      <stop offset="100%" stop-color="#4A2710"/>
    </linearGradient>
    <linearGradient id="chGold" x1="15%" y1="0%" x2="85%" y2="100%">
      <stop offset="0%" stop-color="#FFF4B5"/>
      <stop offset="40%" stop-color="#F5C047"/>
      <stop offset="82%" stop-color="#B87A1D"/>
      <stop offset="100%" stop-color="#784A0D"/>
    </linearGradient>
    <linearGradient id="coinGlow" x1="50%" y1="100%" x2="50%" y2="0%">
      <stop offset="0%" stop-color="#FFE87C" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#FFE87C" stop-opacity="0.0"/>
    </linearGradient>
    """


def draw_chest_frame(opened):
    if not opened:
        body = f"""
        <ellipse cx="96" cy="158" rx="70" ry="18" fill="url(#chSh)"/>
        <circle cx="96" cy="100" r="82" fill="url(#chAura)"/>

        <!-- Chest lower wooden box -->
        <path d="M 32 98 L 160 98 L 156 154 C 156 160, 150 164, 144 164 L 48 164 C 42 164, 36 160, 36 154 Z"
              fill="url(#woodFront)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
        <!-- Horizontal wood plank lines -->
        <line x1="36" y1="122" x2="156" y2="122" stroke="#361A09" stroke-width="3"/>
        <line x1="38" y1="144" x2="154" y2="144" stroke="#361A09" stroke-width="3"/>

        <!-- Curved domed lid -->
        <path d="M 28 98 C 28 56, 52 44, 96 44 C 140 44, 164 56, 164 98 Z"
              fill="url(#woodTop)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
        <!-- Lid curved plank ribs -->
        <path d="M 32 76 Q 96 68 160 76" fill="none" stroke="#47230D" stroke-width="3"/>
        <path d="M 36 60 Q 96 54 156 60" fill="none" stroke="#C7864E" stroke-width="2.4" opacity="0.6"/>

        <!-- Gold trim bands & corner brackets -->
        <rect x="26" y="94" width="140" height="12" rx="4" fill="url(#chGold)" stroke="{INK}" stroke-width="4"/>
        <!-- Left & right vertical gold straps -->
        <path d="M 48 49 C 46 66, 46 82, 46 163 L 62 163 C 62 82, 62 66, 62 46 Z"
              fill="url(#chGold)" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
        <path d="M 130 46 C 130 66, 130 82, 130 163 L 146 163 C 146 82, 146 66, 144 49 Z"
              fill="url(#chGold)" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
        <!-- Bottom gold trim -->
        <rect x="36" y="152" width="120" height="12" rx="4" fill="url(#chGold)" stroke="{INK}" stroke-width="3.8"/>

        <!-- Ornate central gold lockplate & keyhole -->
        <path d="M 80 90 L 112 90 L 114 118 C 114 128, 106 134, 96 136 C 86 134, 78 128, 78 118 Z"
              fill="url(#chGold)" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
        <circle cx="96" cy="108" r="5" fill="{INK}"/>
        <polygon points="93,110 99,110 101,123 91,123" fill="{INK}"/>

        <!-- Twinkling golden star sparkles -->
        <path d="M 34 38 L 37 46 L 45 49 L 37 52 L 34 60 L 31 52 L 23 49 L 31 46 Z" fill="#FFF4B5"/>
        <path d="M 156 28 L 158 34 L 164 36 L 158 38 L 156 44 L 154 38 L 148 36 L 154 34 Z" fill="#FFE27A"/>
        <circle cx="166" cy="70" r="3.2" fill="#FFF4B5"/>
        <circle cx="24" cy="86" r="2.8" fill="#FFE27A"/>
        """
    else:
        coins = []
        coin_pts = [
            (54, 96), (66, 92), (78, 95), (92, 90), (106, 92), (120, 94), (134, 97),
            (60, 102), (74, 100), (88, 98), (102, 99), (116, 101), (128, 103),
            (80, 91), (98, 88), (112, 90),
        ]
        for (cx, cy) in coin_pts:
            coins.append(f'<ellipse cx="{cx}" cy="{cy}" rx="9" ry="6" fill="url(#chGold)" stroke="#6B420B" stroke-width="2"/>')
            coins.append(f'<ellipse cx="{cx-2}" cy="{cy-1.5}" rx="3.5" ry="1.8" fill="#FFFFFF" opacity="0.65"/>')

        body = f"""
        <ellipse cx="96" cy="162" rx="70" ry="18" fill="url(#chSh)"/>

        <!-- Opened curved lid swung back -->
        <path d="M 34 86 L 26 42 C 28 24, 54 18, 96 18 C 138 18, 164 24, 166 42 L 158 86 Z"
              fill="url(#woodTop)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>
        <!-- Dark inside cavity of lid -->
        <path d="M 40 84 L 36 48 C 44 36, 148 36, 156 48 L 152 84 Z"
              fill="#2B160B" stroke="{INK}" stroke-width="3.6"/>
        <!-- Gold rim on opened lid -->
        <path d="M 28 42 C 42 28, 150 28, 164 42" fill="none" stroke="url(#chGold)" stroke-width="8" stroke-linecap="round"/>
        <path d="M 28 42 C 42 28, 150 28, 164 42" fill="none" stroke="{INK}" stroke-width="2.4" opacity="0.5"/>

        <!-- Warm radiant gold beam rising from open chest -->
        <polygon points="44,98 148,98 164,34 28,34" fill="url(#coinGlow)"/>

        <!-- Gleaming pile of gold coins inside -->
        <rect x="40" y="86" width="112" height="22" rx="6" fill="#2A1408" stroke="{INK}" stroke-width="3.6"/>
        {''.join(coins)}

        <!-- Chest lower wooden box -->
        <path d="M 32 104 L 160 104 L 156 156 C 156 162, 150 166, 144 166 L 48 166 C 42 166, 36 162, 36 156 Z"
              fill="url(#woodFront)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
        <line x1="36" y1="128" x2="156" y2="128" stroke="#361A09" stroke-width="3"/>
        <line x1="38" y1="146" x2="154" y2="146" stroke="#361A09" stroke-width="3"/>

        <!-- Gold trim straps -->
        <rect x="28" y="100" width="136" height="11" rx="4" fill="url(#chGold)" stroke="{INK}" stroke-width="3.8"/>
        <rect x="46" y="102" width="15" height="62" rx="3" fill="url(#chGold)" stroke="{INK}" stroke-width="3.6"/>
        <rect x="131" y="102" width="15" height="62" rx="3" fill="url(#chGold)" stroke="{INK}" stroke-width="3.6"/>
        <rect x="36" y="154" width="120" height="12" rx="4" fill="url(#chGold)" stroke="{INK}" stroke-width="3.8"/>
        <!-- Lower lock plate -->
        <rect x="83" y="108" width="26" height="24" rx="5" fill="url(#chGold)" stroke="{INK}" stroke-width="3.6"/>
        <circle cx="96" cy="117" r="3.8" fill="{INK}"/>
        <polygon points="94,118 98,118 99,127 93,127" fill="{INK}"/>
        """
    return svg_wrap(192, 192, chest_defs(), body)


# =============================================================================
# 5. LANDMARK_SHRINE (448x224 = 2 frames of 224x224: active glowing & spent!)
# =============================================================================
def shrine_defs():
    return """
    <radialGradient id="shShadow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#07090C" stop-opacity="0.6"/>
      <stop offset="72%" stop-color="#07090C" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#07090C" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="shAura" cx="50%" cy="46%" r="50%">
      <stop offset="0%" stop-color="#C4FAFF" stop-opacity="0.88"/>
      <stop offset="42%" stop-color="#4FD8FF" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="#4FD8FF" stop-opacity="0.0"/>
    </radialGradient>
    <linearGradient id="shStoneOn" x1="15%" y1="0%" x2="85%" y2="100%">
      <stop offset="0%" stop-color="#87A6B8"/>
      <stop offset="50%" stop-color="#526B7A"/>
      <stop offset="100%" stop-color="#293842"/>
    </linearGradient>
    <linearGradient id="shStoneOff" x1="15%" y1="0%" x2="85%" y2="100%">
      <stop offset="0%" stop-color="#5B636E"/>
      <stop offset="55%" stop-color="#3C424A"/>
      <stop offset="100%" stop-color="#20242B"/>
    </linearGradient>
    <linearGradient id="shCryOn" x1="20%" y1="0%" x2="80%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="35%" stop-color="#A8F5FF"/>
      <stop offset="75%" stop-color="#36C7F5"/>
      <stop offset="100%" stop-color="#1778A8"/>
    </linearGradient>
    <linearGradient id="shCryOff" x1="20%" y1="0%" x2="80%" y2="100%">
      <stop offset="0%" stop-color="#6B7582"/>
      <stop offset="60%" stop-color="#3E4550"/>
      <stop offset="100%" stop-color="#1E232B"/>
    </linearGradient>
    <radialGradient id="poolOn" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="45%" stop-color="#70E6FF"/>
      <stop offset="100%" stop-color="#1F7FA3"/>
    </radialGradient>
    """


def draw_shrine_frame(active):
    st = "shStoneOn" if active else "shStoneOff"
    cry = "shCryOn" if active else "shCryOff"
    aura_svg = '<circle cx="112" cy="84" r="96" fill="url(#shAura)"/>' if active else ""
    pool_fill = "url(#poolOn)" if active else "#1B2027"
    ring_svg = """
    <ellipse cx="112" cy="108" rx="48" ry="15" fill="none" stroke="#B7F4FF" stroke-width="3.2" opacity="0.8"/>
    <path d="M 66 86 C 58 64, 78 44, 112 44 C 146 44, 166 64, 158 86"
          fill="none" stroke="#85ECFF" stroke-width="3" stroke-linecap="round" opacity="0.65"/>
    <circle cx="62" cy="58" r="3.5" fill="#FFFFFF"/>
    <circle cx="160" cy="64" r="3" fill="#B7F4FF"/>
    <circle cx="80" cy="30" r="2.6" fill="#B7F4FF"/>
    """ if active else ""
    rune_col = "#7CEBFF" if active else "#2C323B"

    body = f"""
    <ellipse cx="112" cy="198" rx="68" ry="18" fill="url(#shShadow)"/>
    {aura_svg}

    <!-- Stepped stone pedestal base -->
    <polygon points="54,186 112,208 170,186 160,168 112,184 64,168" fill="url(#{st})" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>
    <!-- Pedestal column -->
    <path d="M 74 128 L 150 128 L 156 174 L 112 190 L 68 174 Z"
          fill="url(#{st})" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>
    <!-- Carved diamond motif on pedestal -->
    <polygon points="112,144 126,160 112,176 98,160" fill="none" stroke="{rune_col}" stroke-width="3.2" stroke-linejoin="round"/>

    <!-- Ornate stone mana basin -->
    <path d="M 52 108 L 172 108 L 160 134 C 146 144, 78 144, 64 134 Z"
          fill="url(#{st})" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>
    <ellipse cx="112" cy="108" rx="60" ry="20" fill="url(#{st})" stroke="{INK}" stroke-width="4.6"/>
    <!-- Basin water / mana surface -->
    <ellipse cx="112" cy="108" rx="46" ry="13.5" fill="{pool_fill}" stroke="{INK}" stroke-width="3.2"/>
    {ring_svg}

    <!-- Floating central mana crystal -->
    <g transform="translate(112,62)">
      <polygon points="0,-42 22,-10 18,22 0,40 -18,22 -22,-10"
               fill="url(#{cry})" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>
      <!-- Inner facet lines -->
      <polyline points="0,-40 8,-8 0,38" fill="none" stroke="#FFFFFF" stroke-width="2.2" opacity="{0.75 if active else 0.25}"/>
      <polyline points="0,-40 -8,-8 0,38" fill="none" stroke="{INK}" stroke-width="2.0" opacity="0.35"/>
      <polygon points="0,-38 7,-10 0,14 -7,-10" fill="#FFFFFF" opacity="{0.55 if active else 0.12}"/>
    </g>
    """
    return svg_wrap(224, 224, shrine_defs(), body)


# =============================================================================
# 6. LANDMARK_PLAZA (576x576, 1 frame — circular carved stone rune summoning plaza)
# =============================================================================
def draw_landmark_plaza():
    defs = """
    <radialGradient id="plazaGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#6FE3FF" stop-opacity="0.34"/>
      <stop offset="68%" stop-color="#3BBEE8" stop-opacity="0.18"/>
      <stop offset="92%" stop-color="#3BBEE8" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#3BBEE8" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="plazaStone" cx="42%" cy="38%" r="60%">
      <stop offset="0%" stop-color="#556478"/>
      <stop offset="55%" stop-color="#3F4B5C"/>
      <stop offset="100%" stop-color="#29323E"/>
    </radialGradient>
    <radialGradient id="plazaCenter" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#9BF2FF" stop-opacity="0.65"/>
      <stop offset="55%" stop-color="#3FC4ED" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#3FC4ED" stop-opacity="0.0"/>
    </radialGradient>
    """
    cx, cy = 288.0, 288.0
    parts = [
        f'<circle cx="{cx}" cy="{cy}" r="284" fill="url(#plazaGlow)"/>',
        # Outer stone ring rim
        f'<circle cx="{cx}" cy="{cy}" r="264" fill="url(#plazaStone)" stroke="{INK}" stroke-width="6"/>',
        f'<circle cx="{cx}" cy="{cy}" r="256" fill="none" stroke="#6E8096" stroke-width="2.5" opacity="0.45"/>',
    ]

    # Radial flagstone block seams on outer stone collar (r=214..264)
    for k in range(24):
        a = k * math.tau / 24.0
        x1, y1 = cx + math.cos(a) * 214, cy + math.sin(a) * 214
        x2, y2 = cx + math.cos(a) * 264, cy + math.sin(a) * 264
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{INK}" stroke-width="3.2" opacity="0.8"/>')

    # Recessed rune channels (concentric rings)
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="214" fill="#35404F" stroke="{INK}" stroke-width="5"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="162" fill="url(#plazaStone)" stroke="{INK}" stroke-width="5"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="102" fill="#323C4A" stroke="{INK}" stroke-width="4.5"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="54" fill="url(#plazaCenter)" stroke="{INK}" stroke-width="4"/>')

    # Glowing cyan inlaid channel rings
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="214" fill="none" stroke="#6FE3FF" stroke-width="3.2" opacity="0.72"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="162" fill="none" stroke="#6FE3FF" stroke-width="3.0" opacity="0.75"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="102" fill="none" stroke="#6FE3FF" stroke-width="2.6" opacity="0.7"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="54" fill="none" stroke="#B7F4FF" stroke-width="3.6" opacity="0.88"/>')

    # 8-point geometric arcane summoning star between r=54 and r=162
    for offset_deg in (0, 45):
        pts = []
        for i in range(4):
            a = math.radians(offset_deg + i * 90)
            pts.append(f"{cx + math.cos(a)*158:.1f},{cy + math.sin(a)*158:.1f}")
        parts.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>')
        parts.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="#6FE3FF" stroke-width="2.8" stroke-linejoin="round" opacity="0.78"/>')

    # 16 stylized glowing arcane glyphs in outer rune band (r=188)
    glyph_paths = [
        "M -7 -10 L 7 -10 L 0 0 L 7 10 M -7 10 L 0 0",
        "M 0 -11 L 0 11 M -8 -4 L 0 -11 L 8 -4 M -6 5 L 6 5",
        "M -7 -9 L 7 0 L -7 9 M 0 -10 L 0 10",
        "M -6 -10 L 6 -10 L 6 10 L -6 10 M -6 0 L 6 0",
    ]
    for k in range(16):
        a = k * math.tau / 16.0
        gx = cx + math.cos(a) * 188
        gy = cy + math.sin(a) * 188
        deg = math.degrees(a) + 90
        gp = glyph_paths[k % len(glyph_paths)]
        parts.append(
            f'<g transform="translate({gx:.1f},{gy:.1f}) rotate({deg:.1f})">'
            f'<path d="{gp}" fill="none" stroke="#0C1720" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{gp}" fill="none" stroke="#7AE8FF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>'
            f'</g>'
        )

    # Subtle flat creeping moss tufts tucked on outer ring seams
    for deg in (22, 118, 215, 312):
        a = math.radians(deg)
        mx, my = cx + math.cos(a) * 238, cy + math.sin(a) * 238
        parts.append(moss_patch(mx, my, 0.95, deg))

    return svg_wrap(576, 576, defs, "\n".join(parts))


# =============================================================================
# 7 & 8. INDICATORS — indicator_chest (64x64) & indicator_shrine (64x64)
#        (both drawn pointing RIGHT, matching HANDOFF_SPEC §3)
# =============================================================================
def draw_indicator(kind):
    if kind == "chest":
        defs = """
        <linearGradient id="indBody" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#FFF2A8"/>
          <stop offset="45%" stop-color="#F5BD42"/>
          <stop offset="100%" stop-color="#9C6414"/>
        </linearGradient>
        <linearGradient id="indGem" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#FFFFFF"/>
          <stop offset="45%" stop-color="#FFE066"/>
          <stop offset="100%" stop-color="#E67E17"/>
        </linearGradient>
        """
    else:
        defs = """
        <linearGradient id="indBody" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#EBF7FF"/>
          <stop offset="45%" stop-color="#8FAEC7"/>
          <stop offset="100%" stop-color="#3E586E"/>
        </linearGradient>
        <linearGradient id="indGem" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#FFFFFF"/>
          <stop offset="45%" stop-color="#8CF0FF"/>
          <stop offset="100%" stop-color="#1E96CC"/>
        </linearGradient>
        """

    body = f"""
    <!-- Ornate right-pointing directional arrow badge -->
    <path d="M 6 22 L 32 22 L 28 10 L 58 32 L 28 54 L 32 42 L 6 42 L 12 32 Z"
          fill="url(#indBody)" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
    <!-- Inner bevel highlight -->
    <path d="M 14 27 L 36 27 L 34 18 L 51 32" fill="none" stroke="#FFFFFF" stroke-width="2" opacity="0.6" stroke-linecap="round"/>
    <!-- Glowing inlaid diamond gem in arrowhead -->
    <polygon points="34,32 42,25 50,32 42,39" fill="url(#indGem)" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>
    <circle cx="40" cy="30" r="2.0" fill="#FFFFFF"/>
    """
    return svg_wrap(64, 64, defs, body)


def main():
    os.makedirs(OUT_SPRITES, exist_ok=True)
    os.makedirs(OUT_TILES, exist_ok=True)
    jobs = [
        {"out": os.path.join(OUT_TILES, "tile_floor.png"), "frame_w": 256, "frame_h": 256, "svgs": [draw_tile_floor()]},
        {"out": os.path.join(OUT_TILES, "tile_wall.png"), "frame_w": 256, "frame_h": 96, "svgs": [draw_tile_wall()]},
        {"out": os.path.join(OUT_SPRITES, "landmark_pillar.png"), "frame_w": 128, "frame_h": 224, "svgs": [draw_landmark_pillar()]},
        {"out": os.path.join(OUT_SPRITES, "landmark_chest.png"), "frame_w": 192, "frame_h": 192, "svgs": [draw_chest_frame(False), draw_chest_frame(True)]},
        {"out": os.path.join(OUT_SPRITES, "landmark_shrine.png"), "frame_w": 224, "frame_h": 224, "svgs": [draw_shrine_frame(True), draw_shrine_frame(False)]},
        {"out": os.path.join(OUT_SPRITES, "landmark_plaza.png"), "frame_w": 576, "frame_h": 576, "svgs": [draw_landmark_plaza()]},
        {"out": os.path.join(OUT_SPRITES, "indicator_chest.png"), "frame_w": 64, "frame_h": 64, "svgs": [draw_indicator("chest")]},
        {"out": os.path.join(OUT_SPRITES, "indicator_shrine.png"), "frame_w": 64, "frame_h": 64, "svgs": [draw_indicator("shrine")]},
    ]
    with open(JOBS_PATH, "w", encoding="utf-8") as f:
        json.dump(jobs, f)
    print(f"wrote {JOBS_PATH} ({len(jobs)} jobs)")


if __name__ == "__main__":
    main()
