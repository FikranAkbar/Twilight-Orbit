#!/usr/bin/env python3
"""
build_batch2.py — Dungeon Orbit: Twilight Storybook Ruins (Batch 2 Environment, Landmarks & Indicators)
Hand-drawn 2D Storybook / Ligne Claire cel-shaded art style:
  - Organic painterly twilight-teal meadow floor (ZERO boxy square grid, 4-way seamless)
  - Stepped dusk-ochre cliff wall with scalloped mossy grass lip (horizontally seamless)
  - Warm deep umber-indigo ink outlines (#251D2B) + flat 2-3 tone storybook cel-shading
  - Matches art/reference/storybook_twilight_mockup.jpg & docs/HANDOFF_SPEC.md v0.7 §3.2
"""

import json
import math
import os

ROOT = "/Users/fikranakbar/Projects/games/dungeon-orbit"
OUT_SPRITES = os.path.join(ROOT, "art/twilight_storybook/sprites")
OUT_TILES = os.path.join(ROOT, "art/twilight_storybook/tiles")
JOBS_PATH = os.path.join(ROOT, "art/twilight_storybook/jobs_batch2.json")

INK = "#251D2B"


def svg_wrap(w, h, defs, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">\n<defs>\n{defs}\n</defs>\n{body}\n</svg>'
    )


def storybook_moss(cx, cy, s=1.0, rot=0.0):
    """Flat cel-shaded storybook moss clump (matte, warm ink hint, no 3D sphere look)."""
    return f"""
    <g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f}) scale({s:.2f})">
      <path d="M -12 -1 C -13 -7, -6 -11, -1 -8 C 4 -12, 11 -9, 12 -3
               C 15 2, 10 8, 5 8 C 1 11, -6 10, -9 6 C -14 4, -14 1, -12 -1 Z"
            fill="#345249" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>
      <path d="M -8 -1 C -9 -5, -4 -8, 0 -6 C 4 -9, 9 -6, 9 -2
               C 10 1, 7 5, 3 5 C 0 7, -5 6, -7 3 Z"
            fill="#567C65"/>
      <path d="M -4 -3 C -2 -6, 3 -6, 5 -3 C 3 -1, -2 -1, -4 -3 Z" fill="#779E7B"/>
    </g>
    """


def storybook_mushroom(cx, cy, s=1.0):
    """Cute tiny red-capped white-spotted storybook mushroom (from twilight mockup!)."""
    return f"""
    <g transform="translate({cx:.1f},{cy:.1f}) scale({s:.2f})">
      <ellipse cx="0" cy="7" rx="7" ry="2.5" fill="#1B2330" opacity="0.38"/>
      <path d="M -3.2 0 L -4 6.5 Q 0 8 4 6.5 L 3.2 0 Z" fill="#E8DEC8" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>
      <path d="M -9 1 C -9 -6, -4 -10, 0 -10 C 4 -10, 9 -6, 9 1 Q 0 3.5 -9 1 Z"
            fill="#B84440" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>
      <path d="M -7 0 C -5 -5, 1 -7, 6 -5 C 2 -8, -5 -7, -7 0 Z" fill="#D45F57"/>
      <circle cx="-3.5" cy="-4.5" r="1.6" fill="#FAF4E6"/>
      <circle cx="3.2" cy="-3.2" r="1.4" fill="#FAF4E6"/>
      <circle cx="0" cy="-7" r="1.1" fill="#FAF4E6"/>
    </g>
    """


def grass_tuft(cx, cy, s=1.0, col="#2E4744"):
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s:.2f})" fill="none" '
        f'stroke="{col}" stroke-width="2.2" stroke-linecap="round">'
        f'<path d="M 0 0 Q -2 -7 -6 -10 M 0 0 Q 1 -8 1 -12 M 0 0 Q 4 -6 7 -9"/>'
        f'</g>'
    )


def wildflower(cx, cy, s=1.0):
    return f"""
    <g transform="translate({cx:.1f},{cy:.1f}) scale({s:.2f})">
      <circle cx="0" cy="-3.2" r="2.2" fill="#F2EBD9"/>
      <circle cx="3.1" cy="-1.0" r="2.2" fill="#F2EBD9"/>
      <circle cx="1.9" cy="2.6" r="2.2" fill="#E3DAC3"/>
      <circle cx="-1.9" cy="2.6" r="2.2" fill="#E3DAC3"/>
      <circle cx="-3.1" cy="-1.0" r="2.2" fill="#F2EBD9"/>
      <circle cx="0" cy="0" r="1.7" fill="#E6B84C"/>
    </g>
    """


# =============================================================================
# 1. TILE_FLOOR (256x256, 1 frame — 4-way seamless velvety twilight meadow!)
#    Soft painterly tone washes + delicate organic grass strokes with zero hard
#    shapes or high-contrast landmarks that create wallpaper repetition!
# =============================================================================
def draw_tile_floor():
    defs = """
    <radialGradient id="gDark" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#37514E" stop-opacity="0.46"/>
      <stop offset="65%" stop-color="#37514E" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#37514E" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="gWarm" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#5E7D67" stop-opacity="0.38"/>
      <stop offset="65%" stop-color="#5E7D67" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#5E7D67" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="gSoil" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#6B5E4E" stop-opacity="0.28"/>
      <stop offset="70%" stop-color="#6B5E4E" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#6B5E4E" stop-opacity="0.0"/>
    </radialGradient>
    """
    parts = [
        '<rect x="0" y="0" width="256" height="256" fill="#46655D"/>',
    ]

    def wrap_elem(x, y, fn):
        for ox in (-256, 0, 256):
            for oy in (-256, 0, 256):
                nx, ny = x + ox, y + oy
                if -120 <= nx <= 376 and -120 <= ny <= 376:
                    parts.append(fn(nx, ny))

    # 1. Feathered watercolor meadow tone washes (wrapped modulo 256 -> completely invisible tiling!)
    washes = [
        (36, 48, 86, 68, -15, "gDark"),
        (184, 124, 92, 74, 20, "gDark"),
        (92, 212, 88, 66, -12, "gDark"),
        (140, 52, 84, 64, 18, "gWarm"),
        (48, 166, 86, 68, -22, "gWarm"),
        (214, 204, 78, 62, 12, "gWarm"),
        (124, 134, 62, 46, -14, "gSoil"),
        (228, 36, 54, 42, 24, "gSoil"),
    ]
    for (px, py, rx, ry, rot, gid) in washes:
        wrap_elem(px, py, lambda x, y, rx=rx, ry=ry, rot=rot, gid=gid:
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({rot} {x} {y})" fill="url(#{gid})"/>'
        )

    # 2. Delicate, evenly distributed hand-drawn grass blade tufts (low contrast -> lush meadow texture!)
    tufts = [
        (22, 34, 0.78, "#314B47"), (76, 20, 0.72, "#597A68"),
        (142, 32, 0.80, "#314B47"), (218, 46, 0.74, "#35524D"),
        (48, 88, 0.76, "#597A68"), (114, 78, 0.72, "#314B47"),
        (186, 94, 0.82, "#35524D"), (242, 118, 0.74, "#597A68"),
        (28, 152, 0.80, "#314B47"), (94, 146, 0.74, "#35524D"),
        (164, 168, 0.78, "#597A68"), (224, 182, 0.72, "#314B47"),
        (60, 218, 0.80, "#35524D"), (132, 232, 0.74, "#314B47"),
        (198, 240, 0.76, "#597A68"),
    ]
    for (tx, ty, ts, tc) in tufts:
        wrap_elem(tx, ty, lambda x, y, ts=ts, tc=tc: grass_tuft(x, y, ts, tc))

    # 3. Very subtle tiny muted clover/moss flecks (soft, never loud white dots!)
    flecks = [
        (64, 58, "#6D8F73"), (174, 138, "#6D8F73"), (108, 198, "#6D8F73"),
        (210, 82, "#344E4A"), (34, 186, "#344E4A"), (152, 214, "#7B8C78"),
    ]
    for (fx, fy, fc) in flecks:
        wrap_elem(fx, fy, lambda x, y, fc=fc:
            f'<circle cx="{x}" cy="{y}" r="2.2" fill="{fc}" opacity="0.55"/>'
            f'<circle cx="{x+5}" cy="{y+3}" r="1.6" fill="{fc}" opacity="0.45"/>'
        )

    return svg_wrap(256, 256, defs, "\n".join(parts))


# =============================================================================
# 2. TILE_WALL (256x96, 1 frame — horizontally seamless stepped dusk-ochre cliff
#    with scalloped overhanging twilight-moss grass lip! Matches twilight mockup!)
# =============================================================================
def draw_tile_wall():
    parts = [
        # Dusk-ochre / warm sandstone cliff wall base
        '<rect x="0" y="0" width="256" height="96" fill="#7D6250"/>',
    ]

    # Lit vertical cliff facets & darker recessed cliff blocks (flat cel-shading, seamless x!)
    cliff_blocks = [
        (0, 44, "#96785E"), (44, 58, "#846853"), (102, 48, "#9A7C62"),
        (150, 62, "#7C604D"), (212, 44, "#92745B"),
    ]
    for (bx, bw, col) in cliff_blocks:
        parts.append(f'<rect x="{bx}" y="22" width="{bw}" height="68" fill="{col}"/>')
        # Hand-inked vertical rock cleavage lines
        parts.append(f'<path d="M {bx} 24 L {bx+2} 54 L {bx-1} 88" fill="none" stroke="{INK}" stroke-width="2.0" opacity="0.55"/>')

    # Horizontal earth strata shadow near bottom of cliff
    parts.append('<rect x="0" y="72" width="256" height="18" fill="#5E473B" opacity="0.75"/>')
    parts.append('<rect x="0" y="88" width="256" height="8" fill="#251D2B" opacity="0.82"/>')

    # Soft shadow cast under the overhanging grass lip onto the cliff face
    parts.append(
        '<path d="M -4 34 Q 18 44 40 36 Q 64 46 88 37 Q 112 45 138 35 Q 164 46 190 37 Q 218 45 244 35 L 260 36 L 260 20 L -4 20 Z" '
        'fill="#4C3930" opacity="0.72"/>'
    )

    # Scalloped overhanging twilight-moss grass lip (wrapped seamlessly at x=0 and x=256!)
    parts.append(f"""
    <path d="M -8 -2 L 264 -2 L 264 26
             Q 248 33 232 25 Q 214 35 196 27 Q 176 36 156 26
             Q 136 34 118 25 Q 98 36 78 27 Q 58 34 40 25
             Q 22 35 6 26 L -8 26 Z"
          fill="#4A6B61" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>
    <!-- Top sunlit grass highlight rim -->
    <path d="M 0 3 Q 32 9 64 4 Q 96 10 128 4 Q 160 9 192 4 Q 224 10 256 3 L 256 0 L 0 0 Z"
          fill="#628574"/>
    <!-- Flat lower lip shadow along grass overhang -->
    <path d="M 0 21 Q 22 29 40 21 Q 58 29 78 22 Q 98 30 118 21 Q 136 29 156 22 Q 176 30 196 22 Q 214 29 232 21 Q 248 28 256 22
             L 256 25 Q 248 32 232 24 Q 214 34 196 26 Q 176 35 156 25 Q 136 33 118 24 Q 98 35 78 26 Q 58 33 40 24 Q 22 34 6 25 L 0 25 Z"
          fill="#35504B"/>
    """)

    # Small hand-inked pebbles & grass blades along cliff foot (wrapped x)
    pebbles = [(26, 86, 8, 5), (42, 88, 6, 4), (118, 86, 9, 5.5), (198, 87, 7, 4.5)]
    for (px, py, rx, ry) in pebbles:
        parts.append(f'<ellipse cx="{px}" cy="{py}" rx="{rx}" ry="{ry}" fill="#7C8587" stroke="{INK}" stroke-width="2.2"/>')
        parts.append(f'<ellipse cx="{px-1.5}" cy="{py-1.2}" rx="{rx*0.45:.1f}" ry="{ry*0.35:.1f}" fill="#9BA6A6"/>')

    # Delicate grass blades on top ledge
    for gx in (22, 86, 154, 224):
        parts.append(grass_tuft(gx, 16, 0.72, "#2F4845"))

    return svg_wrap(256, 96, "", "\n".join(parts))


# =============================================================================
# 3. LANDMARK_PILLAR (128x224, 1 frame — Mossy Twilight Rune Obelisk + Mushrooms!)
# =============================================================================
def draw_landmark_pillar():
    defs = """
    <radialGradient id="sbPilSh" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1B2330" stop-opacity="0.54"/>
      <stop offset="72%" stop-color="#1B2330" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#1B2330" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="sbRuneAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#9BF5FF" stop-opacity="0.8"/>
      <stop offset="55%" stop-color="#4FD2F0" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#4FD2F0" stop-opacity="0.0"/>
    </radialGradient>
    """
    ST_HI = "#9AA3A1"
    ST_MID = "#7A8487"
    ST_SH = "#566069"
    ST_DEEP = "#3D4650"

    body = f"""
    <!-- Cool-twilight cast shadow -->
    <ellipse cx="66" cy="204" rx="54" ry="15" fill="url(#sbPilSh)"/>

    <!-- Stepped hand-inked stone plinth -->
    <polygon points="16,192 64,211 112,192 105,175 64,190 23,175" fill="{ST_SH}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
    <polygon points="16,192 64,211 64,190 23,175" fill="{ST_MID}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>
    <polygon points="24,175 64,190 104,175 96,159 64,171 32,159" fill="{ST_SH}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
    <polygon points="24,175 64,190 64,171 32,159" fill="{ST_MID}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>

    <!-- Weathered gothic stone obelisk (flat 2-tone storybook cel-shading!) -->
    <polygon points="64,14 37,43 31,164 64,178" fill="{ST_MID}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>
    <polygon points="64,14 91,43 97,164 64,178" fill="{ST_SH}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>
    <!-- Flat sunlit bevel strip along left ridge -->
    <polygon points="64,17 42,44 37,161 48,166 52,46 64,28" fill="{ST_HI}"/>
    <!-- Deep shadow strip on right bottom -->
    <polygon points="82,52 91,46 95,162 84,168" fill="{ST_DEEP}"/>

    <!-- Hand-inked stone cracks & chips -->
    <polyline points="35,76 47,82 43,94" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>
    <polyline points="93,110 80,117 85,127" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>
    <line x1="64" y1="18" x2="64" y2="174" stroke="{INK}" stroke-width="2.4" opacity="0.65"/>

    <!-- Softly glowing carved turquoise vertical runes -->
    <ellipse cx="52" cy="108" rx="22" ry="44" fill="url(#sbRuneAura)"/>
    <g fill="none" stroke="#85EEFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">
      <path d="M 47 64 L 56 64 L 50 76 L 57 76"/>
      <path d="M 52 86 L 52 104 M 46 92 L 52 86 L 58 92 M 48 100 L 56 96"/>
      <path d="M 47 114 L 57 114 L 52 126 L 47 114 M 52 126 L 52 134"/>
      <path d="M 48 142 L 56 150 M 56 142 L 48 150"/>
    </g>
    <g fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-linecap="round" opacity="0.8">
      <path d="M 47 64 L 56 64 L 50 76 L 57 76"/>
      <path d="M 52 86 L 52 104 M 46 92 L 52 86 L 58 92"/>
    </g>

    <!-- Flat storybook moss & tiny red mushrooms at base (matches twilight mockup!) -->
    {storybook_moss(74, 38, 0.78, 30)}
    {storybook_moss(38, 162, 0.88, 15)}
    {storybook_moss(88, 166, 0.82, 195)}
    {storybook_mushroom(24, 192, 0.92)}
    {storybook_mushroom(102, 194, 0.78)}
    {grass_tuft(14, 196, 0.75, "#2F4845")}
    {grass_tuft(112, 196, 0.72, "#2F4845")}
    """
    return svg_wrap(128, 224, defs, body)


# =============================================================================
# 4. LANDMARK_CHEST (384x192 = 2 frames of 192x192 — Storybook Oak & Gold Chest!)
# =============================================================================
def chest_defs():
    return """
    <radialGradient id="sbChSh" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1B2330" stop-opacity="0.54"/>
      <stop offset="72%" stop-color="#1B2330" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#1B2330" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="sbChAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFE680" stop-opacity="0.65"/>
      <stop offset="55%" stop-color="#F2B84B" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#F2B84B" stop-opacity="0.0"/>
    </radialGradient>
    <linearGradient id="sbCoinLight" x1="50%" y1="100%" x2="50%" y2="0%">
      <stop offset="0%" stop-color="#FFE885" stop-opacity="0.82"/>
      <stop offset="100%" stop-color="#FFE885" stop-opacity="0.0"/>
    </linearGradient>
    """


def draw_chest_frame(opened):
    W_HI = "#B57B48"
    W_MID = "#915D33"
    W_SH = "#694021"
    G_HI = "#FCE286"
    G_MID = "#E3B248"
    G_SH = "#B07C22"

    if not opened:
        body = f"""
        <ellipse cx="96" cy="160" rx="68" ry="17" fill="url(#sbChSh)"/>
        <circle cx="96" cy="100" r="80" fill="url(#sbChAura)"/>

        <!-- Lower wooden box (flat cel-shaded oak!) -->
        <path d="M 32 98 L 160 98 L 156 154 C 156 160, 150 164, 144 164 L 48 164 C 42 164, 36 160, 36 154 Z"
              fill="{W_MID}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>
        <!-- Flat shadow on lower/right box -->
        <path d="M 36 142 L 156 142 L 155 156 C 155 160, 150 163, 144 163 L 48 163 C 42 163, 37 160, 37 156 Z" fill="{W_SH}"/>
        <line x1="36" y1="122" x2="156" y2="122" stroke="{INK}" stroke-width="2.2" opacity="0.65"/>
        <line x1="38" y1="143" x2="154" y2="143" stroke="{INK}" stroke-width="2.2" opacity="0.65"/>

        <!-- Curved storybook lid -->
        <path d="M 28 98 C 28 56, 52 44, 96 44 C 140 44, 164 56, 164 98 Z"
              fill="{W_MID}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>
        <!-- Flat lid top highlight strip -->
        <path d="M 38 66 C 48 52, 72 47, 96 47 C 120 47, 144 52, 154 66 C 136 58, 56 58, 38 66 Z" fill="{W_HI}"/>
        <path d="M 32 76 Q 96 68 160 76" fill="none" stroke="{INK}" stroke-width="2.2" opacity="0.6"/>

        <!-- Matte storybook gold straps -->
        <rect x="26" y="94" width="140" height="12" rx="4" fill="{G_MID}" stroke="{INK}" stroke-width="3.6"/>
        <line x1="31" y1="97.5" x2="161" y2="97.5" stroke="{G_HI}" stroke-width="2.2" stroke-linecap="round"/>

        <path d="M 48 49 C 46 66, 46 82, 46 163 L 62 163 C 62 82, 62 66, 62 46 Z"
              fill="{G_MID}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>
        <path d="M 50 52 L 54 52 L 54 160 L 50 160 Z" fill="{G_HI}" opacity="0.65"/>

        <path d="M 130 46 C 130 66, 130 82, 130 163 L 146 163 C 146 82, 146 66, 144 49 Z"
              fill="{G_MID}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>
        <path d="M 140 50 L 144 52 L 144 160 L 140 160 Z" fill="{G_SH}" opacity="0.65"/>

        <rect x="36" y="152" width="120" height="12" rx="4" fill="{G_SH}" stroke="{INK}" stroke-width="3.4"/>
        <rect x="39" y="153" width="114" height="5" rx="2" fill="{G_MID}"/>

        <!-- Ornate lockplate -->
        <path d="M 80 90 L 112 90 L 114 117 C 114 127, 106 133, 96 135 C 86 133, 78 127, 78 117 Z"
              fill="{G_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
        <path d="M 83 93 L 109 93 L 109 101 L 83 101 Z" fill="{G_HI}" opacity="0.65"/>
        <circle cx="96" cy="108" r="4.8" fill="{INK}"/>
        <polygon points="93.5,110 98.5,110 100.5,122 91.5,122" fill="{INK}"/>

        <!-- Warm storybook sparkles -->
        <path d="M 34 38 L 37 46 L 45 49 L 37 52 L 34 60 L 31 52 L 23 49 L 31 46 Z" fill="#FFF3B8"/>
        <path d="M 156 30 L 158 35 L 163 37 L 158 39 L 156 44 L 154 39 L 149 37 L 154 35 Z" fill="#FFE280"/>
        <circle cx="166" cy="70" r="3.0" fill="#FFF3B8"/>
        """
    else:
        coins = []
        coin_pts = [
            (54, 96), (66, 92), (78, 95), (92, 90), (106, 92), (120, 94), (134, 97),
            (60, 102), (74, 100), (88, 98), (102, 99), (116, 101), (128, 103),
            (80, 91), (98, 88), (112, 90),
        ]
        for (cx, cy) in coin_pts:
            coins.append(f'<ellipse cx="{cx}" cy="{cy}" rx="8.5" ry="5.5" fill="{G_MID}" stroke="{INK}" stroke-width="2.0"/>')
            coins.append(f'<ellipse cx="{cx-1.8}" cy="{cy-1.4}" rx="3.5" ry="1.8" fill="{G_HI}"/>')

        body = f"""
        <ellipse cx="96" cy="162" rx="68" ry="17" fill="url(#sbChSh)"/>

        <!-- Opened lid -->
        <path d="M 34 86 L 26 42 C 28 24, 54 18, 96 18 C 138 18, 164 24, 166 42 L 158 86 Z"
              fill="{W_MID}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>
        <path d="M 40 84 L 36 48 C 44 36, 148 36, 156 48 L 152 84 Z"
              fill="#382012" stroke="{INK}" stroke-width="3.2"/>
        <path d="M 28 42 C 42 28, 150 28, 164 42" fill="none" stroke="{G_MID}" stroke-width="7.5" stroke-linecap="round"/>
        <path d="M 32 40 C 46 28, 146 28, 160 40" fill="none" stroke="{G_HI}" stroke-width="2.4" stroke-linecap="round"/>

        <polygon points="44,98 148,98 164,34 28,34" fill="url(#sbCoinLight)"/>
        <rect x="40" y="86" width="112" height="22" rx="6" fill="#331B0E" stroke="{INK}" stroke-width="3.2"/>
        {''.join(coins)}

        <path d="M 32 104 L 160 104 L 156 156 C 156 162, 150 166, 144 166 L 48 166 C 42 166, 36 162, 36 156 Z"
              fill="{W_MID}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>
        <path d="M 36 144 L 156 144 L 155 158 C 155 162, 150 165, 144 165 L 48 165 C 42 165, 37 162, 37 158 Z" fill="{W_SH}"/>
        <line x1="36" y1="128" x2="156" y2="128" stroke="{INK}" stroke-width="2.2" opacity="0.65"/>

        <rect x="28" y="100" width="136" height="11" rx="4" fill="{G_MID}" stroke="{INK}" stroke-width="3.4"/>
        <rect x="46" y="102" width="15" height="62" rx="3" fill="{G_MID}" stroke="{INK}" stroke-width="3.2"/>
        <rect x="131" y="102" width="15" height="62" rx="3" fill="{G_MID}" stroke="{INK}" stroke-width="3.2"/>
        <rect x="36" y="154" width="120" height="12" rx="4" fill="{G_SH}" stroke="{INK}" stroke-width="3.4"/>
        <rect x="83" y="108" width="26" height="24" rx="5" fill="{G_MID}" stroke="{INK}" stroke-width="3.2"/>
        <circle cx="96" cy="117" r="3.6" fill="{INK}"/>
        <polygon points="94,118 98,118 99,126 93,126" fill="{INK}"/>
        """
    return svg_wrap(192, 192, chest_defs(), body)


# =============================================================================
# 5. LANDMARK_SHRINE (448x224 = 2 frames of 224x224 — Storybook Mana Shrine!)
# =============================================================================
def shrine_defs():
    return """
    <radialGradient id="sbShShadow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1B2330" stop-opacity="0.52"/>
      <stop offset="72%" stop-color="#1B2330" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#1B2330" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="sbShAura" cx="50%" cy="46%" r="50%">
      <stop offset="0%" stop-color="#C4FAFF" stop-opacity="0.82"/>
      <stop offset="45%" stop-color="#52D9FA" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#52D9FA" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="sbPoolOn" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#E6FDFF"/>
      <stop offset="50%" stop-color="#6FE3FF"/>
      <stop offset="100%" stop-color="#298CB0"/>
    </radialGradient>
    """


def draw_shrine_frame(active):
    ST_HI = "#96ACB3" if active else "#757D82"
    ST_MID = "#70858F" if active else "#575F66"
    ST_SH = "#4D5F69" if active else "#3C424A"
    C_HI = "#CCF9FF" if active else "#7E8791"
    C_MID = "#62DCFA" if active else "#58606B"
    C_SH = "#2C9AC2" if active else "#3B414A"

    aura_svg = '<circle cx="112" cy="84" r="94" fill="url(#sbShAura)"/>' if active else ""
    pool_fill = "url(#sbPoolOn)" if active else "#2A3038"
    rune_col = "#8AF0FF" if active else "#3B414A"
    ring_svg = """
    <ellipse cx="112" cy="108" rx="47" ry="14" fill="none" stroke="#BDF6FF" stroke-width="2.8" opacity="0.8"/>
    <path d="M 68 85 C 60 64, 79 46, 112 46 C 145 46, 164 64, 156 85"
          fill="none" stroke="#85ECFF" stroke-width="2.8" stroke-linecap="round" opacity="0.65"/>
    <circle cx="64" cy="58" r="3.2" fill="#FFFFFF"/>
    <circle cx="158" cy="64" r="2.8" fill="#B7F4FF"/>
    """ if active else ""

    body = f"""
    <ellipse cx="112" cy="198" rx="66" ry="17" fill="url(#sbShShadow)"/>
    {aura_svg}

    <!-- Stepped stone pedestal base (flat cel-shading) -->
    <polygon points="54,186 112,208 170,186 160,168 112,184 64,168" fill="{ST_SH}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>
    <polygon points="54,186 112,208 112,184 64,168" fill="{ST_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>

    <path d="M 74 128 L 150 128 L 156 174 L 112 190 L 68 174 Z"
          fill="{ST_MID}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>
    <path d="M 112 128 L 150 128 L 156 174 L 112 190 Z" fill="{ST_SH}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>
    <polygon points="112,144 126,160 112,176 98,160" fill="none" stroke="{rune_col}" stroke-width="3.2" stroke-linejoin="round"/>

    <!-- Ornate stone mana basin -->
    <path d="M 52 108 L 172 108 L 160 134 C 146 144, 78 144, 64 134 Z"
          fill="{ST_SH}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>
    <ellipse cx="112" cy="108" rx="60" ry="20" fill="{ST_HI}" stroke="{INK}" stroke-width="4.2"/>
    <ellipse cx="112" cy="108" rx="46" ry="13.5" fill="{pool_fill}" stroke="{INK}" stroke-width="3.0"/>
    {ring_svg}

    <!-- Flat moss accents on stone rim -->
    {storybook_moss(64, 134, 0.72, 20)}
    {storybook_moss(158, 178, 0.68, 175)}

    <!-- Levitating hand-inked faceted crystal -->
    <g transform="translate(112,62)">
      <polygon points="0,-42 22,-10 18,22 0,40 -18,22 -22,-10"
               fill="{C_MID}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>
      <polygon points="0,-40 -2,-10 -20,-10" fill="{C_HI}"/>
      <polygon points="-20,-10 -2,-10 0,38 -17,21" fill="{C_MID}"/>
      <polygon points="0,-40 20,-10 17,21 0,38" fill="{C_SH}"/>
      <polygon points="0,-36 7,-10 0,16 -7,-10" fill="#FFFFFF" opacity="{0.62 if active else 0.14}"/>
      <polygon points="0,-42 22,-10 18,22 0,40 -18,22 -22,-10" fill="none" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>
    </g>
    """
    return svg_wrap(224, 224, shrine_defs(), body)


# =============================================================================
# 6. LANDMARK_PLAZA (576x576, 1 frame — Organic Storybook Glowing Rune Plaza!)
# =============================================================================
def draw_landmark_plaza():
    defs = """
    <radialGradient id="sbPlGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#80EEFF" stop-opacity="0.34"/>
      <stop offset="68%" stop-color="#48C9EB" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#48C9EB" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="sbPlCore" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#B8FAFF" stop-opacity="0.58"/>
      <stop offset="65%" stop-color="#4FD2F0" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#4FD2F0" stop-opacity="0.0"/>
    </radialGradient>
    """
    cx, cy = 288.0, 288.0
    ST_HI = "#869092"
    ST_MID = "#6E787C"
    ST_SH = "#535D64"

    parts = [
        f'<circle cx="{cx}" cy="{cy}" r="282" fill="url(#sbPlGlow)"/>',
        # Soft cast shadow beneath stone slab
        f'<circle cx="{cx+4}" cy="{cy+6}" r="256" fill="#1B2330" opacity="0.32"/>',
        # Main carved circular stone floor medallion (flat storybook tones!)
        f'<circle cx="{cx}" cy="{cy}" r="254" fill="{ST_MID}" stroke="{INK}" stroke-width="5.2"/>',
        f'<circle cx="{cx}" cy="{cy}" r="246" fill="none" stroke="{ST_HI}" stroke-width="3.0" opacity="0.55"/>',
    ]

    # Radial weathered stone collar blocks
    for k in range(22):
        a = k * math.tau / 22.0
        x1, y1 = cx + math.cos(a) * 206, cy + math.sin(a) * 206
        x2, y2 = cx + math.cos(a) * 254, cy + math.sin(a) * 254
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{INK}" stroke-width="2.8" opacity="0.72"/>')

    # Recessed stone rings
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="206" fill="{ST_SH}" stroke="{INK}" stroke-width="4.4"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="158" fill="{ST_MID}" stroke="{INK}" stroke-width="4.4"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="98" fill="{ST_SH}" stroke="{INK}" stroke-width="4.0"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="52" fill="url(#sbPlCore)" stroke="{INK}" stroke-width="3.6"/>')

    # Glowing turquoise inlaid arcane channels (matches storybook_twilight_mockup.jpg!)
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="206" fill="none" stroke="#85EEFF" stroke-width="3.6" opacity="0.82"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="158" fill="none" stroke="#85EEFF" stroke-width="3.4" opacity="0.85"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="98" fill="none" stroke="#85EEFF" stroke-width="3.0" opacity="0.80"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="#CCF9FF" stroke-width="4.0" opacity="0.92"/>')

    # 8-point summoning star inlay
    for offset_deg in (0, 45):
        pts = []
        for i in range(4):
            a = math.radians(offset_deg + i * 90)
            pts.append(f"{cx + math.cos(a)*154:.1f},{cy + math.sin(a)*154:.1f}")
        parts.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"/>')
        parts.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="#85EEFF" stroke-width="3.0" stroke-linejoin="round" opacity="0.85"/>')

    # 16 glowing storybook runes around the band
    glyphs = [
        "M -7 -10 L 7 -10 L 0 0 L 7 10 M -7 10 L 0 0",
        "M 0 -11 L 0 11 M -8 -4 L 0 -11 L 8 -4 M -6 5 L 6 5",
        "M -7 -9 L 7 0 L -7 9 M 0 -10 L 0 10",
        "M -6 -10 L 6 -10 L 6 10 L -6 10 M -6 0 L 6 0",
    ]
    for k in range(16):
        a = k * math.tau / 16.0
        gx = cx + math.cos(a) * 182
        gy = cy + math.sin(a) * 182
        deg = math.degrees(a) + 90
        gp = glyphs[k % len(glyphs)]
        parts.append(
            f'<g transform="translate({gx:.1f},{gy:.1f}) rotate({deg:.1f})">'
            f'<path d="{gp}" fill="none" stroke="#1E3642" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{gp}" fill="none" stroke="#96F4FF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'</g>'
        )

    # Cozy mossy tufts & grass blades along outer stone edge so it blends into meadow!
    for deg in (25, 112, 208, 308):
        a = math.radians(deg)
        mx, my = cx + math.cos(a) * 246, cy + math.sin(a) * 246
        parts.append(storybook_moss(mx, my, 1.05, deg))
        parts.append(grass_tuft(mx + math.cos(a) * 16, my + math.sin(a) * 16, 0.9, "#2E4744"))

    return svg_wrap(576, 576, defs, "\n".join(parts))


# =============================================================================
# 7 & 8. INDICATORS — indicator_chest (64x64) & indicator_shrine (64x64)
# =============================================================================
def draw_indicator(kind):
    if kind == "chest":
        b_mid, b_hi, b_sh = "#E6B44C", "#FFF0A8", "#AD781E"
        g_mid, g_hi = "#FFD859", "#FFFFFF"
    else:
        b_mid, b_hi, b_sh = "#9EB5C4", "#E6F4FA", "#627A8C"
        g_mid, g_hi = "#7AEBFF", "#FFFFFF"

    body = f"""
    <path d="M 6 22 L 32 22 L 28 10 L 58 32 L 28 54 L 32 42 L 6 42 L 12 32 Z"
          fill="{b_mid}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
    <!-- Flat bottom shadow half -->
    <path d="M 12 32 L 54 32 L 30 50 L 33 40 L 8 40 Z" fill="{b_sh}"/>
    <!-- Crisp top bevel highlight -->
    <path d="M 13 26 L 35 26 L 33 17 L 50 31" fill="none" stroke="{b_hi}" stroke-width="2.2" stroke-linecap="round"/>
    <!-- Inlaid diamond gem -->
    <polygon points="34,32 42,25 50,32 42,39" fill="{g_mid}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>
    <circle cx="40.5" cy="30.2" r="2.0" fill="{g_hi}"/>
    """
    return svg_wrap(64, 64, "", body)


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
