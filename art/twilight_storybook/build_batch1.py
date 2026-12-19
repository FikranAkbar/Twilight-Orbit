#!/usr/bin/env python3
"""
build_batch1_hd2d.py — Dungeon Orbit: Twilight Storybook Ruins (Batch 1 Core Sprites)
Hand-drawn 2D Storybook / Ligne Claire cel-shaded art style:
  - Warm deep umber-indigo ink outlines (#251D2B), NO harsh pitch-black or glossy plastic gradients
  - Matte 2-3 tone flat storybook cel-shading + subtle cool-twilight ground shadows
  - Smooth 6-8 frame animations at 2x retina (displayed at scale 0.5 with Linear filter)

Matches art/reference/storybook_twilight_mockup.jpg.
"""

import json
import math
import os

ROOT = "/Users/fikranakbar/Projects/games/dungeon-orbit"
OUT_SPRITES = os.path.join(ROOT, "art/twilight_storybook/sprites")
JOBS_PATH = os.path.join(ROOT, "art/twilight_storybook/jobs_batch1.json")

# Warm deep storybook ink (umber-indigo, matching storybook_twilight_mockup.jpg)
INK = "#251D2B"
INK_SOFT = "#362B3D"
SHADOW_COL = "#1D2430"


def svg_wrap(w, h, defs, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">\n<defs>\n{defs}\n</defs>\n{body}\n</svg>'
    )


# =============================================================================
# 1 & 2. PLAYER MAGE — player_idle (6f, 192x240) & player_run (8f, 192x240)
#        Matte teal-sage hooded cloak, warm brown leather, glowing cyan eyes &
#        gnarled wooden crystal staff (flat storybook cel-shading!)
# =============================================================================
def player_defs():
    return """
    <radialGradient id="sbShadow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1B2330" stop-opacity="0.48"/>
      <stop offset="72%" stop-color="#1B2330" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#1B2330" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="eyeAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#B8FAFF" stop-opacity="0.9"/>
      <stop offset="55%" stop-color="#56D8F5" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#56D8F5" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="staffAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#CCF8FF" stop-opacity="0.88"/>
      <stop offset="48%" stop-color="#60DCFF" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#60DCFF" stop-opacity="0.0"/>
    </radialGradient>
    """


def draw_player_frame(mode, idx, total):
    t = idx / float(total)
    ang = t * math.tau
    is_run = (mode == "run")

    if not is_run:
        bob = math.sin(ang) * 2.8
        cape_sway = math.sin(ang - 0.7) * 5.5
        cape_lift = math.cos(ang) * 2.5
        body_lean = math.sin(ang) * 1.1
        l_leg_x, l_leg_y, l_leg_rot = -12.0, 0.0, 0.0
        r_leg_x, r_leg_y, r_leg_rot = 12.0, 0.0, 0.0
        l_arm_rot = math.sin(ang) * 3.5
        staff_rot = -7.0 + math.sin(ang - 0.5) * 2.2
        staff_tx, staff_ty = 44.0, 132.0 + bob * 0.75
        blink = (idx == 4)
        crystal_pulse = 1.0 + 0.14 * math.sin(ang * 2.0)
    else:
        bob = -abs(math.sin(ang)) * 7.5 + 1.5
        cape_sway = -18.0 + math.sin(ang * 2.0 - 0.8) * 8.0
        cape_lift = -9.0 + math.cos(ang * 2.0) * 4.5
        body_lean = 7.0 + math.sin(ang * 2.0) * 1.6
        stride = math.sin(ang)
        lift_l = max(0.0, math.cos(ang)) * 12.0
        lift_r = max(0.0, -math.cos(ang)) * 12.0
        l_leg_x = -11.0 + stride * 16.0
        l_leg_y = -lift_l
        l_leg_rot = -stride * 20.0
        r_leg_x = 11.0 - stride * 16.0
        r_leg_y = -lift_r
        r_leg_rot = stride * 20.0
        l_arm_rot = -14.0 - stride * 18.0
        staff_rot = 20.0 + math.sin(ang) * 5.5
        staff_tx, staff_ty = 41.0, 134.0 + bob * 0.65
        blink = False
        crystal_pulse = 1.08 + 0.16 * math.sin(ang * 2.0)

    cx = 90.0
    base_y = 215.0

    # Storybook matte teal-sage cloth palette (flat cel-shading!)
    TEAL_HI = "#5FA69C"
    TEAL_MID = "#3F7E7C"
    TEAL_SH = "#29585C"
    TEAL_DEEP = "#1D4047"
    LEATHER_HI = "#966644"
    LEATHER_MID = "#784E32"
    LEATHER_SH = "#523420"
    GOLD_MID = "#E3B252"
    GOLD_SH = "#AD7A26"
    WOOD_MID = "#7A5133"
    WOOD_SH = "#54351E"

    cape_tip_x = cx - 58.0 + cape_sway
    cape_tip_y = 186.0 + cape_lift + bob * 0.5
    cape_mid_x = cx - 40.0 + cape_sway * 0.55
    cape_mid_y = 148.0 + cape_lift * 0.4 + bob * 0.6

    if blink:
        eyes_svg = f"""
        <path d="M {cx-15} 92 Q {cx-10} 95 {cx-5} 92" fill="none" stroke="#85F0FF" stroke-width="3.0" stroke-linecap="round"/>
        <path d="M {cx+5} 92 Q {cx+10} 95 {cx+15} 92" fill="none" stroke="#85F0FF" stroke-width="3.0" stroke-linecap="round"/>
        """
    else:
        eyes_svg = f"""
        <ellipse cx="{cx-10}" cy="92" rx="9.5" ry="7.5" fill="url(#eyeAura)" opacity="0.65"/>
        <ellipse cx="{cx+10}" cy="92" rx="9.5" ry="7.5" fill="url(#eyeAura)" opacity="0.65"/>
        <ellipse cx="{cx-10}" cy="92" rx="5.2" ry="3.8" transform="rotate(-8 {cx-10} 92)" fill="#9CF4FF"/>
        <ellipse cx="{cx+10}" cy="92" rx="5.2" ry="3.8" transform="rotate(8 {cx+10} 92)" fill="#9CF4FF"/>
        <circle cx="{cx-11}" cy="91" r="2.0" fill="#FFFFFF"/>
        <circle cx="{cx+9}" cy="91" r="2.0" fill="#FFFFFF"/>
        """

    sp1_y = -76.0 - 5.0 * math.sin(ang)
    sp2_y = -62.0 + 4.5 * math.cos(ang)

    body = f"""
    <!-- Soft cool-twilight ground cast shadow -->
    <ellipse cx="{cx + 5}" cy="{base_y + 6}" rx="{40 if not is_run else 44}" ry="11" fill="url(#sbShadow)"/>

    <!-- Flowing matte storybook back cape -->
    <g transform="translate(0,{bob:.2f})">
      <path d="M {cx-22} 118
               C {cx-40} 126, {cape_mid_x:.1f} {cape_mid_y:.1f}, {cape_tip_x:.1f} {cape_tip_y:.1f}
               C {cape_tip_x+12:.1f} {cape_tip_y+12:.1f}, {cx-24} 196, {cx+24} 188
               L {cx+24} 120 Z"
            fill="{TEAL_SH}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
      <!-- Flat cel shadow fold inside cape -->
      <path d="M {cape_tip_x+8:.1f} {cape_tip_y+6:.1f}
               C {cx-32} 174, {cx-16} 186, {cx+16} 186
               L {cx+18} 172 C {cx-12} 174, {cx-28} 166, {cape_tip_x+8:.1f} {cape_tip_y+6:.1f} Z"
            fill="{TEAL_DEEP}"/>
      <!-- Subtle cloth crease ink line -->
      <path d="M {cx-28} 142 Q {cape_mid_x+10:.1f} {cape_mid_y+16:.1f} {cape_tip_x+18:.1f} {cape_tip_y+2:.1f}"
            fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round" opacity="0.55"/>
    </g>

    <!-- Cozy leather boots -->
    <g transform="translate({cx + l_leg_x:.1f},{base_y - 24 + l_leg_y:.1f}) rotate({l_leg_rot:.1f})">
      <path d="M -8 -6 L -10 15 L -13 24 C -14 28, -3 30, 6 28 L 8 20 L 7 -6 Z"
            fill="{LEATHER_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
      <path d="M -11 22 Q -2 26 7 22 L 6 28 Q -3 30 -13 24 Z" fill="{LEATHER_SH}"/>
      <path d="M -9 6 Q -1 9 7 6" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>
    </g>
    <g transform="translate({cx + r_leg_x:.1f},{base_y - 24 + r_leg_y:.1f}) rotate({r_leg_rot:.1f})">
      <path d="M -7 -6 L -8 15 L -6 25 C -4 29, 9 30, 14 25 L 11 16 L 8 -6 Z"
            fill="{LEATHER_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
      <path d="M -6 22 Q 4 26 13 22 L 14 25 Q 9 30 -6 25 Z" fill="{LEATHER_SH}"/>
      <path d="M -7 6 Q 1 9 9 6" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>
    </g>

    <!-- Main torso, tunic, hood, arms (storybook chibi proportions!) -->
    <g transform="translate({cx},{142 + bob:.2f}) rotate({body_lean:.2f}) translate({-cx},-142)">
      <!-- Left arm -->
      <g transform="translate({cx-25},132) rotate({l_arm_rot:.1f})">
        <path d="M -3 -5 C -14 4, -16 18, -9 28 L 4 26 C 7 17, 7 4, 5 -5 Z"
              fill="{TEAL_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
        <path d="M -10 17 L 3 16 L 3 26 L -9 27 Z" fill="{LEATHER_MID}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>
        <circle cx="-3" cy="31" r="6.2" fill="#D9A889" stroke="{INK}" stroke-width="3.2"/>
      </g>

      <!-- Tunic & front coat tails (flat 2-tone cel-shading) -->
      <path d="M {cx-24} 120
               L {cx+24} 120
               L {cx+29} 178
               C {cx+18} 186, {cx+7} 182, {cx+3} 174
               L {cx-3} 174
               C {cx-7} 182, {cx-18} 186, {cx-29} 178 Z"
            fill="{TEAL_MID}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
      <!-- Flat right/bottom cel shadow on tunic -->
      <path d="M {cx+6} 124 L {cx+24} 124 L {cx+27} 176 C {cx+18} 183, {cx+9} 180, {cx+4} 172 Z"
            fill="{TEAL_SH}"/>
      <!-- Subtle warm-gold/cyan stitched trim on coat hem -->
      <path d="M {cx-25} 173 Q {cx-14} 179 {cx-5} 171 M {cx+5} 171 Q {cx+14} 179 {cx+25} 173"
            fill="none" stroke="#85D9D0" stroke-width="2.4" stroke-linecap="round"/>

      <!-- Warm leather belt + gold buckle + small satchel -->
      <path d="M {cx-25} 148 Q {cx} 154 {cx+25} 148 L {cx+27} 158 Q {cx} 164 {cx-27} 158 Z"
            fill="{LEATHER_MID}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>
      <rect x="{cx-23}" y="152" width="12" height="13" rx="3.5" fill="{LEATHER_HI}" stroke="{INK}" stroke-width="2.8"/>
      <rect x="{cx-7}" y="149" width="14" height="12" rx="2.5" fill="{GOLD_MID}" stroke="{INK}" stroke-width="2.8"/>
      <rect x="{cx-2.5}" y="152.5" width="5" height="5" rx="1" fill="{LEATHER_SH}"/>

      <!-- Cozy draped shoulder mantle -->
      <path d="M {cx-34} 130
               C {cx-32} 114, {cx-18} 106, {cx} 108
               C {cx+18} 106, {cx+32} 114, {cx+34} 130
               C {cx+20} 139, {cx+9} 136, {cx} 142
               C {cx-9} 136, {cx-20} 139, {cx-34} 130 Z"
            fill="{TEAL_MID}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
      <!-- Mantle top highlight + bottom shadow band -->
      <path d="M {cx-28} 120 C {cx-18} 110, {cx+14} 110, {cx+24} 118 C {cx+10} 115, {cx-12} 115, {cx-28} 120 Z"
            fill="{TEAL_HI}"/>
      <path d="M {cx-31} 128 C {cx-18} 136, {cx+18} 136, {cx+31} 128 C {cx+20} 138, {cx+9} 136, {cx} 141 C {cx-9} 136, {cx-20} 138, {cx-31} 128 Z"
            fill="{TEAL_SH}"/>
      <!-- Small brass clasp -->
      <circle cx="{cx}" cy="126" r="5" fill="{GOLD_MID}" stroke="{INK}" stroke-width="2.6"/>

      <!-- Large Cozy Hand-Drawn Hood (matches storybook_twilight_mockup.jpg!) -->
      <path d="M {cx-4} 32
               C {cx-28} 38, {cx-42} 62, {cx-36} 100
               C {cx-34} 114, {cx-18} 120, {cx} 120
               C {cx+18} 120, {cx+34} 114, {cx+36} 100
               C {cx+39} 64, {cx+25} 38, {cx+9} 30
               C {cx+4} 27, {cx+1} 30, {cx-4} 32 Z"
            fill="{TEAL_MID}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>
      <!-- Flat cel-shaded hood top-left highlight band (matte, not glossy!) -->
      <path d="M {cx-3} 35 C {cx-22} 41, {cx-34} 62, {cx-31} 92 C {cx-28} 68, {cx-16} 48, {cx+6} 36 Z"
            fill="{TEAL_HI}"/>
      <!-- Flat cel-shaded hood right/lower shadow crescent -->
      <path d="M {cx+14} 36 C {cx+30} 48, {cx+35} 72, {cx+33} 98 C {cx+31} 112, {cx+14} 118, {cx-4} 118 C {cx+16} 112, {cx+26} 96, {cx+26} 72 C {cx+26} 52, {cx+20} 42, {cx+14} 36 Z"
            fill="{TEAL_SH}"/>
      <!-- Hand-drawn hood fold ink crease -->
      <path d="M {cx-25} 58 Q {cx-29} 68 {cx-23} 74" fill="none" stroke="{INK}" stroke-width="2.0" stroke-linecap="round" opacity="0.6"/>
      <!-- Deep dark cozy shadow face cavity -->
      <path d="M {cx-23} 76
               C {cx-21} 60, {cx+21} 60, {cx+23} 76
               C {cx+25} 99, {cx+15} 114, {cx} 114
               C {cx-15} 114, {cx-25} 99, {cx-23} 76 Z"
            fill="#141822" stroke="{INK}" stroke-width="3.6"/>
      <!-- Glowing cyan storybook eyes -->
      {eyes_svg}

      <!-- Right sleeve reaching out to grip staff -->
      <path d="M {cx+22} 122 C {cx+34} 125, {cx+40} 133, {cx+41} 141 L {cx+28} 144 C {cx+25} 136, {cx+21} 130, {cx+17} 127 Z"
            fill="{TEAL_MID}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
    </g>

    <!-- Hand-Drawn Carved Wooden Arcane Staff + Glowing Cyan Crystal -->
    <g transform="translate({cx + staff_tx:.1f},{staff_ty:.1f}) rotate({staff_rot:.1f})">
      <!-- Slightly organic tapered wooden staff shaft -->
      <path d="M -4 -42 L 4.5 -42 L 3.8 84 L -3.5 84 Z"
            fill="{WOOD_MID}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>
      <line x1="1.5" y1="-38" x2="1.2" y2="80" stroke="{WOOD_SH}" stroke-width="2.2"/>
      <!-- Wood wrap rings -->
      <line x1="-4" y1="-30" x2="4" y2="-30" stroke="{GOLD_MID}" stroke-width="2.6"/>
      <line x1="-4" y1="16" x2="4" y2="16" stroke="{GOLD_SH}" stroke-width="2.2"/>
      <!-- Soft magical glow halo -->
      <circle cx="0" cy="-62" r="{30 * crystal_pulse:.1f}" fill="url(#staffAura)"/>
      <!-- Wooden/brass forked crystal cradle -->
      <path d="M -6 -40 L -13 -54 L -8 -59 L -4 -47 L 4 -47 L 8 -59 L 13 -54 L 6 -40 Z"
            fill="{GOLD_MID}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>
      <!-- Faceted flat-cel cyan crystal -->
      <polygon points="0,-84 11,-63 0,-45 -11,-63" fill="#59D6F5" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>
      <polygon points="0,-82 -1,-63 -10,-63" fill="#B5F6FF"/>
      <polygon points="0,-82 9,-63 0,-63" fill="#82E6FF"/>
      <polygon points="0,-63 9,-63 0,-47" fill="#319FC4"/>
      <polygon points="0,-78 3,-64 0,-54 -3,-64" fill="#FFFFFF" opacity="0.7"/>
      <!-- Sparkles -->
      <circle cx="-16" cy="{sp1_y:.1f}" r="2.5" fill="#B8FAFF"/>
      <circle cx="15" cy="{sp2_y:.1f}" r="2.0" fill="#FFFFFF"/>
      <!-- Hand gripping staff -->
      <circle cx="0" cy="0" r="7.2" fill="#D9A889" stroke="{INK}" stroke-width="3.2"/>
      <path d="M -3.5 -2 L 3.5 -2 M -3.5 2 L 3.5 2" stroke="#8A5E45" stroke-width="1.6" stroke-linecap="round"/>
    </g>
    """
    return svg_wrap(192, 240, player_defs(), body)


# =============================================================================
# 3. ENEMY_SLIME (8 frames, 160x160 — Cozy Flat-Cel Purple Slime!)
# =============================================================================
def slime_defs():
    return """
    <radialGradient id="slSh" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1B2330" stop-opacity="0.46"/>
      <stop offset="75%" stop-color="#1B2330" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#1B2330" stop-opacity="0.0"/>
    </radialGradient>
    """


def draw_slime_frame(idx, total):
    t = idx / float(total)
    ang = t * math.tau
    sq = math.sin(ang)
    sx = 1.0 + 0.14 * sq
    sy = 1.0 - 0.15 * sq
    hop_y = max(0.0, -math.sin(ang)) * 15.0
    sh_s = 1.0 - (hop_y / 15.0) * 0.22
    drop_y = 34.0 - hop_y * 0.55 - 6.0 * math.sin(ang + 0.8)
    eye_sq = 1.0 - 0.14 * max(0.0, sq)

    # Flat storybook purple cel-shading (NO glossy 3D chrome!)
    P_MID = "#9B5ED6"
    P_SH = "#733DA8"
    P_DEEP = "#562A85"
    P_HI = "#C594F5"

    body = f"""
    <ellipse cx="80" cy="134" rx="{52 * sh_s:.1f}" ry="{12 * sh_s:.1f}" fill="url(#slSh)"/>

    <!-- Tiny storybook floating droplets -->
    <g transform="translate(0,{drop_y - 34:.1f})">
      <circle cx="32" cy="36" r="5.5" fill="{P_MID}" stroke="{INK}" stroke-width="2.8"/>
      <circle cx="30.5" cy="34.5" r="1.8" fill="#F2E4FF"/>
    </g>
    <g transform="translate(0,{-drop_y + 34:.1f})">
      <circle cx="128" cy="44" r="4.2" fill="{P_MID}" stroke="{INK}" stroke-width="2.5"/>
    </g>

    <g transform="translate(80,{132 - hop_y:.1f}) scale({sx:.3f},{sy:.3f}) translate(-80,-132)">
      <!-- Plump organic storybook slime blob -->
      <path d="M 24 114
               C 23 68, 44 38, 80 38
               C 116 38, 137 68, 136 114
               C 138 124, 129 131, 117 130
               C 105 134, 92 131, 80 132
               C 68 131, 55 134, 43 130
               C 31 131, 22 124, 24 114 Z"
            fill="{P_MID}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>

      <!-- Flat lower cel shadow band -->
      <path d="M 26 108
               C 44 118, 96 118, 126 102
               C 132 96, 135 84, 134 72
               C 137 86, 137 104, 135 115
               C 134 126, 122 130, 80 131
               C 38 130, 26 126, 25 115 Z"
            fill="{P_SH}"/>
      <!-- Soft deep rim right at base -->
      <path d="M 32 122 Q 80 130 128 122 C 122 130, 96 132, 80 131 C 64 132, 38 130, 32 122 Z"
            fill="{P_DEEP}"/>

      <!-- Clean flat storybook highlight shape top-left -->
      <path d="M 42 74 C 46 54, 62 45, 79 45 C 68 51, 55 60, 48 77 Z" fill="{P_HI}"/>
      <ellipse cx="55" cy="56" rx="7.5" ry="4.5" transform="rotate(-28 55 56)" fill="#EFE0FF"/>
      <circle cx="68" cy="48" r="2.8" fill="#EFE0FF"/>

      <!-- Warm golden storybook eyes (matches storybook_twilight_mockup.jpg!) -->
      <g transform="translate(62,96) scale(1,{eye_sq:.2f})">
        <ellipse cx="0" cy="0" rx="7.2" ry="9.5" fill="#FFD966" stroke="{INK}" stroke-width="2.6"/>
        <ellipse cx="-1.5" cy="-2.5" rx="2.6" ry="3.2" fill="#FFF9D6"/>
      </g>
      <g transform="translate(98,96) scale(1,{eye_sq:.2f})">
        <ellipse cx="0" cy="0" rx="7.2" ry="9.5" fill="#FFD966" stroke="{INK}" stroke-width="2.6"/>
        <ellipse cx="-1.5" cy="-2.5" rx="2.6" ry="3.2" fill="#FFF9D6"/>
      </g>
    </g>
    """
    return svg_wrap(160, 160, slime_defs(), body)


# =============================================================================
# 4. ENEMY_IMP (8 frames, 160x160 — Charming Storybook Horned Crimson Imp!)
# =============================================================================
def imp_defs():
    return """
    <radialGradient id="impSh" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1B2330" stop-opacity="0.48"/>
      <stop offset="75%" stop-color="#1B2330" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#1B2330" stop-opacity="0.0"/>
    </radialGradient>
    """


def draw_imp_frame(idx, total):
    t = idx / float(total)
    ang = t * math.tau
    stride = math.sin(ang)
    hop = abs(math.sin(ang)) * 10.5
    body_y = -hop
    lean = math.sin(ang) * 4.5
    tail_wag = math.sin(ang * 2.0) * 16.0
    l_lift = max(0.0, math.sin(ang)) * 11.0
    r_lift = max(0.0, -math.sin(ang)) * 11.0
    l_leg_rot = 5.0 + stride * 11.0
    r_leg_rot = -5.0 + stride * 11.0
    l_arm_rot = -10.0 - stride * 18.0
    r_arm_rot = 10.0 - stride * 18.0
    sh_s = 1.0 - (hop / 12.0) * 0.22

    # Flat storybook burgundy-crimson palette (warm, cozy-fierce!)
    R_HI = "#C94B5C"
    R_MID = "#A33346"
    R_SH = "#732234"
    HORN_MID = "#EBE1CC"
    HORN_SH = "#BEB098"

    body = f"""
    <ellipse cx="80" cy="144" rx="{33 * sh_s:.1f}" ry="{9 * sh_s:.1f}" fill="url(#impSh)"/>

    <g transform="translate(80,{92 + body_y:.1f}) rotate({lean:.1f}) translate(-80,-92)">
      <!-- Devil tail -->
      <g transform="translate(99,115) rotate({tail_wag:.1f})">
        <path d="M 0 0 C 16 4, 27 -4, 33 -17" fill="none" stroke="{INK}" stroke-width="8.2" stroke-linecap="round"/>
        <path d="M 0 0 C 16 4, 27 -4, 33 -17" fill="none" stroke="{R_SH}" stroke-width="3.6" stroke-linecap="round"/>
        <polygon points="33,-25 41,-13 30,-13 25,-20" fill="{R_MID}" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>
      </g>

      <!-- Alternating sprinting legs -->
      <g transform="translate(66,{114 - l_lift:.1f}) rotate({l_leg_rot:.1f})">
        <path d="M -5 0 C -11 10, -13 19, -14 25 L -3 26 C 0 18, 4 11, 5 0 Z"
              fill="{R_SH}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
        <polygon points="-14,24 -19,29 -10,28" fill="{HORN_MID}" stroke="{INK}" stroke-width="2"/>
        <polygon points="-8,26 -10,31 -3,28" fill="{HORN_MID}" stroke="{INK}" stroke-width="2"/>
      </g>
      <g transform="translate(94,{114 - r_lift:.1f}) rotate({r_leg_rot:.1f})">
        <path d="M -5 0 C -4 11, 0 18, 3 26 L 14 25 C 13 19, 11 10, 5 0 Z"
              fill="{R_SH}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
        <polygon points="14,24 19,29 10,28" fill="{HORN_MID}" stroke="{INK}" stroke-width="2"/>
        <polygon points="8,26 10,31 3,28" fill="{HORN_MID}" stroke="{INK}" stroke-width="2"/>
      </g>

      <!-- Outstretched clawed arms -->
      <g transform="translate(56,93) rotate({l_arm_rot:.1f})">
        <path d="M 4 -4 C -10 -4, -21 4, -27 13 L -19 19 C -13 11, -4 7, 6 6 Z"
              fill="{R_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
        <polygon points="-27,12 -34,14 -25,17" fill="{HORN_MID}" stroke="{INK}" stroke-width="2"/>
        <polygon points="-23,17 -29,23 -19,20" fill="{HORN_MID}" stroke="{INK}" stroke-width="2"/>
      </g>
      <g transform="translate(104,93) rotate({r_arm_rot:.1f})">
        <path d="M -4 -4 C 10 -4, 21 4, 27 13 L 19 19 C 13 11, 4 7, -6 6 Z"
              fill="{R_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
        <polygon points="27,12 34,14 25,17" fill="{HORN_MID}" stroke="{INK}" stroke-width="2"/>
        <polygon points="23,17 29,23 19,20" fill="{HORN_MID}" stroke="{INK}" stroke-width="2"/>
      </g>

      <!-- Torso (flat cel-shading) -->
      <path d="M 57 84 C 53 100, 57 119, 80 121 C 103 119, 107 100, 103 84 Z"
            fill="{R_MID}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
      <path d="M 62 110 Q 80 116 98 106 C 99 115, 92 120, 80 120 C 68 120, 62 116, 62 110 Z" fill="{R_SH}"/>

      <!-- Pointed ears -->
      <path d="M 48 56 L 22 45 L 38 71 Z" fill="{R_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
      <path d="M 44 58 L 29 51 L 39 66 Z" fill="{R_SH}"/>
      <path d="M 112 56 L 138 45 L 122 71 Z" fill="{R_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
      <path d="M 116 58 L 131 51 L 121 66 Z" fill="{R_SH}"/>

      <!-- Curved warm-ivory horns -->
      <path d="M 54 44 C 45 34, 43 21, 50 11 C 52 21, 58 29, 65 36 Z"
            fill="{HORN_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
      <path d="M 53 41 C 56 36, 60 33, 64 36 C 59 41, 56 43, 53 41 Z" fill="{HORN_SH}"/>
      <path d="M 106 44 C 115 34, 117 21, 110 11 C 108 21, 102 29, 95 36 Z"
            fill="{HORN_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
      <path d="M 107 41 C 104 36, 100 33, 96 36 C 101 41, 104 43, 107 41 Z" fill="{HORN_SH}"/>

      <!-- Head (flat 2-tone storybook shading) -->
      <path d="M 43 59
               C 43 37, 60 29, 80 29
               C 100 29, 117 37, 117 59
               C 117 78, 101 91, 80 91
               C 59 91, 43 78, 43 59 Z"
            fill="{R_MID}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>
      <!-- Flat brow highlight -->
      <path d="M 56 38 C 66 32, 86 32, 96 38 C 84 37, 68 37, 56 38 Z" fill="{R_HI}"/>
      <!-- Flat lower cheek shadow -->
      <path d="M 47 72 C 62 84, 98 84, 113 70 C 110 83, 97 90, 80 90 C 63 90, 50 83, 47 72 Z" fill="{R_SH}"/>

      <!-- Glowing golden-orange storybook eyes -->
      <path d="M 53 55 L 74 60 C 71 69, 56 69, 53 55 Z" fill="#FFB83D" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>
      <path d="M 107 55 L 86 60 C 89 69, 104 69, 107 55 Z" fill="#FFB83D" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>
      <circle cx="62" cy="61" r="2.6" fill="#FFF8CC"/>
      <circle cx="96" cy="61" r="2.6" fill="#FFF8CC"/>

      <!-- Mischievous fanged grin -->
      <path d="M 63 76 Q 80 85 97 76 Q 80 79 63 76 Z" fill="#2B111C" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>
      <polygon points="68,77 72,78 70,83" fill="#FFFDF5"/>
      <polygon points="92,77 88,78 90,83" fill="#FFFDF5"/>
    </g>
    """
    return svg_wrap(160, 160, imp_defs(), body)


# =============================================================================
# 5. ENEMY_SKELETON (8 frames, 240x240 — Chunky Storybook Skeleton w/ Shortsword!)
# =============================================================================
def skeleton_defs():
    return """
    <radialGradient id="skSh" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1B2330" stop-opacity="0.48"/>
      <stop offset="75%" stop-color="#1B2330" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#1B2330" stop-opacity="0.0"/>
    </radialGradient>
    """


def draw_skeleton_frame(idx, total):
    t = idx / float(total)
    ang = t * math.tau
    stride = math.sin(ang)
    bob = -abs(math.sin(ang)) * 6.0
    tilt = math.sin(ang) * 3.2
    jaw_drop = max(0.0, math.sin(ang * 2.0)) * 3.0

    l_lift = max(0.0, math.sin(ang)) * 13.0
    r_lift = max(0.0, -math.sin(ang)) * 13.0
    l_leg_rot = 4.0 + math.sin(ang) * 7.5
    r_leg_rot = -4.0 + math.sin(ang) * 7.5
    l_arm_rot = 8.0 - stride * 16.0
    r_arm_rot = -10.0 - stride * 16.0

    # Flat storybook warm-ivory bone palette
    B_HI = "#FAF6EA"
    B_MID = "#E8DFCA"
    B_SH = "#C2B69B"
    STEEL_MID = "#A6B8C4"
    STEEL_SH = "#758999"

    cx = 114.0  # slight left bias so shortsword on right fits generously inside 240px!
    body = f"""
    <ellipse cx="{cx}" cy="222" rx="46" ry="12" fill="url(#skSh)"/>

    <g transform="translate({cx},{126 + bob:.1f}) rotate({tilt:.1f}) translate({-cx},-126)">
      <!-- Marching legs -->
      <g transform="translate({cx-18},{164 - l_lift:.1f}) rotate({l_leg_rot:.1f})">
        <rect x="-6.5" y="0" width="13" height="27" rx="5.5" fill="{B_MID}" stroke="{INK}" stroke-width="3.8"/>
        <circle cx="0" cy="26" r="8.5" fill="{B_HI}" stroke="{INK}" stroke-width="3.6"/>
        <rect x="-6" y="27" width="12" height="24" rx="5" fill="{B_SH}" stroke="{INK}" stroke-width="3.6"/>
        <path d="M -13 53 C -13 47, 7 47, 9 53 C 9 58, -13 58, -13 53 Z"
              fill="{B_MID}" stroke="{INK}" stroke-width="3.6"/>
      </g>
      <g transform="translate({cx+18},{164 - r_lift:.1f}) rotate({r_leg_rot:.1f})">
        <rect x="-6.5" y="0" width="13" height="27" rx="5.5" fill="{B_MID}" stroke="{INK}" stroke-width="3.8"/>
        <circle cx="0" cy="26" r="8.5" fill="{B_HI}" stroke="{INK}" stroke-width="3.6"/>
        <rect x="-6" y="27" width="12" height="24" rx="5" fill="{B_SH}" stroke="{INK}" stroke-width="3.6"/>
        <path d="M -9 53 C -7 47, 13 47, 13 53 C 13 58, -9 58, -9 53 Z"
              fill="{B_MID}" stroke="{INK}" stroke-width="3.6"/>
      </g>

      <!-- Left bony arm -->
      <g transform="translate({cx-36},106) rotate({l_arm_rot:.1f})">
        <circle cx="0" cy="0" r="9.5" fill="{B_MID}" stroke="{INK}" stroke-width="3.6"/>
        <path d="M -5 4 L -15 27 L -5 30 L 5 8 Z" fill="{B_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
        <circle cx="-10" cy="29" r="7" fill="{B_SH}" stroke="{INK}" stroke-width="3.2"/>
        <path d="M -15 33 L -19 50 L -9 52 L -5 35 Z" fill="{B_MID}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>
        <path d="M -21 51 L -24 62 M -14 52 L -16 63 M -9 51 L -9 61" stroke="{INK}" stroke-width="5.6" stroke-linecap="round"/>
        <path d="M -21 51 L -24 62 M -14 52 L -16 63 M -9 51 L -9 61" stroke="{B_MID}" stroke-width="2.4" stroke-linecap="round"/>
      </g>

      <!-- Right bony arm holding cozy weathered dungeon shortsword (matches mockup!) -->
      <g transform="translate({cx+36},106) rotate({r_arm_rot:.1f})">
        <circle cx="0" cy="0" r="9.5" fill="{B_MID}" stroke="{INK}" stroke-width="3.6"/>
        <path d="M 5 4 L 15 27 L 5 30 L -5 8 Z" fill="{B_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
        <circle cx="10" cy="29" r="7" fill="{B_SH}" stroke="{INK}" stroke-width="3.2"/>
        <path d="M 15 33 L 22 48 L 12 52 L 6 36 Z" fill="{B_MID}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>
        <!-- Storybook shortsword held outward cleanly -->
        <g transform="translate(20,50) rotate(28)">
          <!-- Pommel & grip -->
          <rect x="-3.5" y="0" width="7" height="16" rx="2" fill="#7A5133" stroke="{INK}" stroke-width="2.8"/>
          <circle cx="0" cy="17" r="4.5" fill="#D9A84E" stroke="{INK}" stroke-width="2.6"/>
          <!-- Crossguard -->
          <rect x="-12" y="-5" width="24" height="6.5" rx="3" fill="#D9A84E" stroke="{INK}" stroke-width="2.8"/>
          <!-- Blade (flat 2-tone steel!) -->
          <polygon points="-6,-5 6,-5 5,-38 0,-48 -5,-38" fill="{STEEL_MID}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>
          <polygon points="0,-5 6,-5 5,-38 0,-46" fill="{STEEL_SH}"/>
          <line x1="-1.5" y1="-8" x2="-1.5" y2="-38" stroke="#E8F4FA" stroke-width="1.8" stroke-linecap="round"/>
        </g>
        <circle cx="18" cy="50" r="6.2" fill="{B_HI}" stroke="{INK}" stroke-width="3.2"/>
      </g>

      <!-- Spine + Dark Rib Interior -->
      <rect x="{cx-9}" y="86" width="18" height="72" rx="7" fill="{B_SH}" stroke="{INK}" stroke-width="3.8"/>
      <ellipse cx="{cx}" cy="126" rx="26" ry="23" fill="#24222B" stroke="{INK}" stroke-width="3.4"/>

      <!-- Pelvis -->
      <path d="M {cx-27} 154
               C {cx-23} 146, {cx+23} 146, {cx+27} 154
               C {cx+31} 165, {cx+17} 173, {cx+8} 167
               L {cx} 171 L {cx-8} 167
               C {cx-17} 173, {cx-31} 165, {cx-27} 154 Z"
            fill="{B_MID}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
      <path d="M {cx-24} 162 Q {cx} 170 {cx+24} 162 C {cx+22} 170, {cx-22} 170, {cx-24} 162 Z" fill="{B_SH}"/>

      <!-- Clavicle & 3 Curved Rib Pairs -->
      <path d="M {cx-36} 102 Q {cx} 93 {cx+36} 102 Q {cx+32} 111 {cx} 107 Q {cx-32} 111 {cx-36} 102 Z"
            fill="{B_MID}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
      <path d="M {cx-30} 116 Q {cx} 123 {cx+30} 116" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>
      <path d="M {cx-30} 116 Q {cx} 123 {cx+30} 116" fill="none" stroke="{B_MID}" stroke-width="5.2" stroke-linecap="round"/>
      <path d="M {cx-26} 129 Q {cx} 136 {cx+26} 129" fill="none" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>
      <path d="M {cx-26} 129 Q {cx} 136 {cx+26} 129" fill="none" stroke="{B_MID}" stroke-width="4.8" stroke-linecap="round"/>
      <path d="M {cx-20} 141 Q {cx} 147 {cx+20} 141" fill="none" stroke="{INK}" stroke-width="9.5" stroke-linecap="round"/>
      <path d="M {cx-20} 141 Q {cx} 147 {cx+20} 141" fill="none" stroke="{B_SH}" stroke-width="4.5" stroke-linecap="round"/>
      <rect x="{cx-5.5}" y="106" width="11" height="35" rx="4.5" fill="{B_HI}" stroke="{INK}" stroke-width="3.2"/>

      <!-- Lower Jaw -->
      <g transform="translate(0,{jaw_drop:.1f})">
        <path d="M {cx-21} 76 L {cx-17} 91 C {cx-9} 96, {cx+9} 96, {cx+17} 91 L {cx+21} 76 Z"
              fill="{B_SH}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>
        <line x1="{cx-9}" y1="81" x2="{cx-9}" y2="91" stroke="{INK}" stroke-width="2.2"/>
        <line x1="{cx}" y1="81" x2="{cx}" y2="92" stroke="{INK}" stroke-width="2.2"/>
        <line x1="{cx+9}" y1="81" x2="{cx+9}" y2="91" stroke="{INK}" stroke-width="2.2"/>
      </g>

      <!-- Large Charming Storybook Skull (flat cel-shading) -->
      <path d="M {cx-35} 50
               C {cx-35} 21, {cx-19} 13, {cx} 13
               C {cx+19} 13, {cx+35} 21, {cx+35} 50
               C {cx+35} 66, {cx+27} 72, {cx+23} 78
               L {cx+19} 83 L {cx-19} 83 L {cx-23} 78
               C {cx-27} 72, {cx-35} 66, {cx-35} 50 Z"
            fill="{B_MID}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>
      <!-- Flat crown highlight -->
      <path d="M {cx-26} 36 C {cx-22} 20, {cx-4} 16, {cx+10} 18 C {cx-4} 22, {cx-16} 28, {cx-26} 36 Z" fill="{B_HI}"/>
      <!-- Flat right cheek shadow -->
      <path d="M {cx+18} 24 C {cx+32} 32, {cx+34} 52, {cx+29} 68 C {cx+24} 74, {cx+18} 81, {cx+10} 81 C {cx+22} 72, {cx+26} 54, {cx+18} 24 Z" fill="{B_SH}"/>
      <!-- Hollow eye sockets -->
      <path d="M {cx-25} 49 C {cx-24} 39, {cx-8} 41, {cx-7} 52 C {cx-7} 61, {cx-24} 61, {cx-25} 49 Z" fill="{INK}"/>
      <path d="M {cx+25} 49 C {cx+24} 39, {cx+8} 41, {cx+7} 52 C {cx+7} 61, {cx+24} 61, {cx+25} 49 Z" fill="{INK}"/>
      <!-- Nasal cavity -->
      <polygon points="{cx},56 {cx-4.5},67 {cx+4.5},67" fill="{INK}"/>
      <!-- Upper teeth grooves -->
      <line x1="{cx-11}" y1="74" x2="{cx-11}" y2="82" stroke="{INK}" stroke-width="2.4"/>
      <line x1="{cx-3.5}" y1="75" x2="{cx-3.5}" y2="83" stroke="{INK}" stroke-width="2.4"/>
      <line x1="{cx+3.5}" y1="75" x2="{cx+3.5}" y2="83" stroke="{INK}" stroke-width="2.4"/>
      <line x1="{cx+11}" y1="74" x2="{cx+11}" y2="82" stroke="{INK}" stroke-width="2.4"/>
    </g>
    """
    return svg_wrap(240, 240, skeleton_defs(), body)


# =============================================================================
# 6. PROJECTILE_BOLT (4 frames, 96x96, pointing UP — Storybook Magic Streak!)
# =============================================================================
def bolt_defs():
    return """
    <radialGradient id="sbBoltGlow" cx="50%" cy="34%" r="50%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.95"/>
      <stop offset="38%" stop-color="#7AE8FF" stop-opacity="0.58"/>
      <stop offset="75%" stop-color="#3BB8E0" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#3BB8E0" stop-opacity="0.0"/>
    </radialGradient>
    <linearGradient id="sbBoltTail" x1="50%" y1="0%" x2="50%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="32%" stop-color="#9BF2FF"/>
      <stop offset="70%" stop-color="#48C9F0"/>
      <stop offset="100%" stop-color="#2D9AC4" stop-opacity="0.0"/>
    </linearGradient>
    """


def draw_bolt_frame(idx, total):
    t = idx / float(total)
    ang = t * math.tau
    w1 = math.sin(ang) * 5.0
    w2 = math.cos(ang) * 4.5
    pulse = 1.0 + 0.1 * math.sin(ang)

    body = f"""
    <ellipse cx="48" cy="34" rx="{28 * pulse:.1f}" ry="{32 * pulse:.1f}" fill="url(#sbBoltGlow)"/>

    <!-- Flowing organic hand-drawn magic energy comet tail -->
    <path d="M 48 16
             C {58 + w1*0.4:.1f} 32, {56 + w1:.1f} 56, {48 + w2*0.6:.1f} 90
             C {40 + w1:.1f} 56, {38 + w1*0.4:.1f} 32, 48 16 Z"
          fill="url(#sbBoltTail)"/>

    <!-- Hand-drawn 4-point starburst arcane tip -->
    <path d="M 48 6
             L 54 24 L 68 28 L 54 34 L 48 50 L 42 34 L 28 28 L 42 24 Z"
          fill="#9BF4FF" stroke="#226885" stroke-width="2.4" stroke-linejoin="round"/>
    <path d="M 48 11 L 52 25 L 62 28 L 52 32 L 48 44 L 44 32 L 34 28 L 44 25 Z"
          fill="#FFFFFF"/>

    <!-- Warm golden magic lightning sparks (matches twilight mockup!) -->
    <polyline points="{34 + w2:.1f},38 {29 + w1:.1f},50 {37 + w2:.1f},62"
              fill="none" stroke="#FFE07A" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    <polyline points="{62 - w2:.1f},42 {66 - w1:.1f},54 {58 - w2:.1f},66"
              fill="none" stroke="#FFE07A" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="{35 - w1*0.5:.1f}" cy="74" r="2.8" fill="#B7F4FF"/>
    <circle cx="{60 + w2*0.5:.1f}" cy="70" r="2.4" fill="#FFF0A8"/>
    """
    return svg_wrap(96, 96, bolt_defs(), body)


# =============================================================================
# 7. ORBIT_BLADE (1 frame, 112x112 — Hand-Inked Storybook 4-Blade Chakram!)
# =============================================================================
def draw_orbit_blade():
    defs = """
    <radialGradient id="sbBladeGlow" cx="50%" cy="50%" r="50%">
      <stop offset="50%" stop-color="#80EAFF" stop-opacity="0.0"/>
      <stop offset="80%" stop-color="#80EAFF" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#80EAFF" stop-opacity="0.0"/>
    </radialGradient>
    """
    # Flat storybook steel-blue cel-shading matching storybook_twilight_mockup.jpg!
    S_HI = "#E2F2FA"
    S_MID = "#B2C8D6"
    S_SH = "#7692A6"

    blades = []
    for k in range(4):
        deg = k * 90
        blades.append(f"""
        <g transform="rotate({deg} 56 56)">
          <!-- Swept crescent blade -->
          <path d="M 48 40
                   C 50 18, 70 8, 92 14
                   C 76 18, 70 30, 72 44
                   C 64 40, 56 38, 48 40 Z"
                fill="{S_MID}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
          <!-- Flat cel shadow along inner curve -->
          <path d="M 54 39 C 58 27, 68 20, 84 16 C 72 22, 68 32, 70 42 C 63 39, 58 38, 54 39 Z"
                fill="{S_SH}"/>
          <!-- Crisp flat highlight edge along outer blade -->
          <path d="M 52 34 C 55 19, 70 12, 87 15"
                fill="none" stroke="{S_HI}" stroke-width="3.2" stroke-linecap="round"/>
          <circle cx="56" cy="40" r="2.6" fill="{S_SH}" stroke="{INK}" stroke-width="1.6"/>
        </g>
        """)
    body = f"""
    <circle cx="56" cy="56" r="54" fill="url(#sbBladeGlow)"/>
    {''.join(blades)}
    <!-- Central riveted ring + dark hub -->
    <circle cx="56" cy="56" r="19" fill="{S_MID}" stroke="{INK}" stroke-width="3.6"/>
    <path d="M 41 48 A 17 17 0 0 1 68 44" fill="none" stroke="{S_HI}" stroke-width="2.6" stroke-linecap="round"/>
    <circle cx="56" cy="56" r="9.5" fill="#2A3442" stroke="{INK}" stroke-width="3.0"/>
    <circle cx="56" cy="56" r="4.5" fill="#82EBFF" opacity="0.75"/>
    """
    return svg_wrap(112, 112, defs, body)


# =============================================================================
# 8. XP_GEM (6 frames, 64x64 — Hand-Inked Storybook Faceted Emerald Crystal!)
# =============================================================================
def gem_defs():
    return """
    <radialGradient id="sbGemGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#8CFFC7" stop-opacity="0.65"/>
      <stop offset="58%" stop-color="#48D488" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#48D488" stop-opacity="0.0"/>
    </radialGradient>
    """


def draw_gem_frame(idx, total):
    t = idx / float(total)
    ang = t * math.tau
    dy = math.sin(ang) * 2.8
    aura_r = 24.0 + 3.0 * math.sin(ang)
    glint = max(0.0, math.sin(ang * 2.0))
    sp_s = 0.35 + 0.85 * glint

    body = f"""
    <circle cx="32" cy="{32 + dy:.1f}" r="{aura_r:.1f}" fill="url(#sbGemGlow)"/>
    <g transform="translate(0,{dy:.1f})">
      <!-- Flat storybook faceted crystal -->
      <polygon points="32,8 50,32 32,56 14,32" fill="#46C97A" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>
      <polygon points="32,10 32,32 16,32" fill="#A6FFCE"/>
      <polygon points="32,10 48,32 32,32" fill="#5EE094"/>
      <polygon points="16,32 32,32 32,54" fill="#3AB56B"/>
      <polygon points="32,32 48,32 32,54" fill="#23824C"/>
      <!-- Inner cut facet -->
      <polygon points="32,18 40,32 32,45 24,32" fill="#C9FFE6" opacity="0.5"/>
      <polygon points="32,18 32,32 24,32" fill="#FFFFFF" opacity="0.7"/>
      <polygon points="32,8 50,32 32,56 14,32" fill="none" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>
      <!-- Twinkling 4-point storybook star -->
      <g transform="translate(21,17) scale({sp_s:.2f})" opacity="{0.35 + 0.65 * glint:.2f}">
        <path d="M 0 -7 L 1.7 -1.7 L 7 0 L 1.7 1.7 L 0 7 L -1.7 1.7 L -7 0 L -1.7 -1.7 Z" fill="#FFFFFF"/>
      </g>
    </g>
    """
    return svg_wrap(64, 64, gem_defs(), body)


# =============================================================================
# 9. SHADOW_SOFT (1 frame, 128x64 — Soft cool-twilight cast shadow)
# =============================================================================
def draw_shadow_soft():
    defs = """
    <radialGradient id="sh" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1B2330" stop-opacity="0.52"/>
      <stop offset="60%" stop-color="#1B2330" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#1B2330" stop-opacity="0.0"/>
    </radialGradient>
    """
    return svg_wrap(128, 64, defs, '<ellipse cx="64" cy="32" rx="58" ry="26" fill="url(#sh)"/>')


def main():
    os.makedirs(OUT_SPRITES, exist_ok=True)
    jobs = [
        {"out": os.path.join(OUT_SPRITES, "player_idle.png"), "frame_w": 192, "frame_h": 240, "svgs": [draw_player_frame("idle", i, 6) for i in range(6)]},
        {"out": os.path.join(OUT_SPRITES, "player_run.png"), "frame_w": 192, "frame_h": 240, "svgs": [draw_player_frame("run", i, 8) for i in range(8)]},
        {"out": os.path.join(OUT_SPRITES, "enemy_slime.png"), "frame_w": 160, "frame_h": 160, "svgs": [draw_slime_frame(i, 8) for i in range(8)]},
        {"out": os.path.join(OUT_SPRITES, "enemy_imp.png"), "frame_w": 160, "frame_h": 160, "svgs": [draw_imp_frame(i, 8) for i in range(8)]},
        {"out": os.path.join(OUT_SPRITES, "enemy_skeleton.png"), "frame_w": 240, "frame_h": 240, "svgs": [draw_skeleton_frame(i, 8) for i in range(8)]},
        {"out": os.path.join(OUT_SPRITES, "projectile_bolt.png"), "frame_w": 96, "frame_h": 96, "svgs": [draw_bolt_frame(i, 4) for i in range(4)]},
        {"out": os.path.join(OUT_SPRITES, "orbit_blade.png"), "frame_w": 112, "frame_h": 112, "svgs": [draw_orbit_blade()]},
        {"out": os.path.join(OUT_SPRITES, "xp_gem.png"), "frame_w": 64, "frame_h": 64, "svgs": [draw_gem_frame(i, 6) for i in range(6)]},
        {"out": os.path.join(OUT_SPRITES, "shadow_soft.png"), "frame_w": 128, "frame_h": 64, "svgs": [draw_shadow_soft()]},
    ]
    with open(JOBS_PATH, "w", encoding="utf-8") as f:
        json.dump(jobs, f)
    print(f"wrote {JOBS_PATH} ({len(jobs)} jobs)")


if __name__ == "__main__":
    main()
