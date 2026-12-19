# Art Drop Proposal — Batch 1: Core Sprites

Date: 2026-12-19  
Author: Antigravity (Art Drop + Proposal lane)  
References: `art/reference/key_visual.jpg`, `art/reference/expanded_midrun_mockup.jpg`, `art/reference/expanded_open_arena.jpg`, `docs/GDD.md` §6, `docs/HANDOFF_SPEC.md` §3

## 1. Summary

Upgraded all 7 Core Sprites from blocky geometric stand-ins to hand-crafted pixel art with crisp 1 px `#07090C` outlines, consistent top-left lighting, and animation loops tailored to the in-game frame rates and scale (`16 px` art grid, `x3` display scale, Nearest filter, zero anti-aliasing).

All sources are authored as `.aseprite` files in `art/sprites/` (generated reproducibly via `art/sprites/build_batch1.lua`) and exported strictly through Aseprite CLI:
```bash
aseprite -b art/sprites/<name>.aseprite --sheet assets/sprites/<name>.png
```
No Build-lane scripts, scenes, `project.godot`, or GDD files were modified. Placeholder sources in `art/placeholder/` remain untouched.

## 2. Master 32-Colour Palette

Extends the 20-colour palette in `docs/HANDOFF_SPEC.md` §3 with 12 shading/highlight ramp colours (32 total, hard cap `<= 32`):

- **Base 20 (unchanged):** `#1B2027`, `#2A323C`, `#3A4552`, `#283A26`, `#3D5A34`, `#6FE3FF`, `#B7F4FF`, `#2B7F9E`, `#8B4BD8`, `#5A2F8F`, `#D93A4A`, `#8F2230`, `#E6E0D0`, `#B3AB98`, `#FFD166`, `#B8862F`, `#6EF0B0`, `#57D76B`, `#F2F7FC`, `#07090C`
- **Added 12 ramps:**
  - Mage cloak & trim: `#143B4D` (deep teal shadow), `#1F5E75` (teal dark), `#4AA8B8` (teal highlight)
  - Leather / wood: `#6E472B` (mid), `#452A1A` (dark)
  - Slime jelly ramp: `#C47BFF` (glossy specular), `#3B1A5E` (deep base)
  - Imp & warm glow: `#592038` (dark plum-maroon), `#FF7B4A` (fiery orange)
  - Skeleton shadow: `#7A7365` (bone deep occlusion)
  - Gem emerald dark: `#268C58` (lower crystal facet)
  - Steel blade bevel: `#9FB6CC` (orbit blade silver)

## 3. Delivered Assets & Contract Verification

Frame sizes follow the actual contract in `docs/GDD.md` §6 and `art/placeholder/build_placeholders.lua` (`enemy_slime` 32x32, `enemy_imp` 32x32, `enemy_skeleton` 48x48).

| id | Source `.aseprite` | Exported PNG | Frame px | Frames | Verified `png_info.gd` | Visual notes |
|---|---|---|---|---|---|---|
| `player_idle` | `art/sprites/player_idle.aseprite` | `assets/sprites/player_idle.png` | 32x48 | 4 | `128x48 colors=12` | Hooded teal mage, glowing cyan eyes (blink on frame 2), flowing cloak hem, leather belt + gold buckle, boots grounded at y 40..45, ornate crystal staff |
| `enemy_slime` | `art/sprites/enemy_slime.aseprite` | `assets/sprites/enemy_slime.png` | 32x32 | 4 | `128x32 colors=8` | Glossy purple jelly dome, lavender specular + white catch-lights, glowing golden-orange eyes, floating jelly droplet, squash-and-stretch loop |
| `enemy_imp` | `art/sprites/enemy_imp.aseprite` | `assets/sprites/enemy_imp.png` | 32x32 | 4 | `128x32 colors=8` | Horned dark crimson-plum imp, curved bone horns, slanted fiery eyes, fang smirk, clawed arms, forked tail, airborne hop-run loop |
| `enemy_skeleton` | `art/sprites/enemy_skeleton.aseprite` | `assets/sprites/enemy_skeleton.png` | 48x48 | 4 | `192x48 colors=5` | Chunky bone bruiser, shaded skull with jaw clack on frame 1, solidly connected neck/clavicle/curved ribcage/pelvis, swinging arms & marching legs |
| `projectile_bolt` | `art/sprites/projectile_bolt.aseprite` | `assets/sprites/projectile_bolt.png` | 16x16 | 2 | `32x16 colors=5` | Drawn pointing UP; blazing cyan-white spearhead with warm gold inner core and twin trailing sparks, 2-frame flicker |
| `orbit_blade` | `art/sprites/orbit_blade.aseprite` | `assets/sprites/orbit_blade.png` | 16x16 | 1 | `16x16 colors=6` | 4-way rotationally symmetric curved steel chakram/shuriken with hollow dark hub and glowing cyan crescent cutting edges |
| `xp_gem` | `art/sprites/xp_gem.aseprite` | `assets/sprites/xp_gem.png` | 16x16 | 4 | `64x16 colors=6` | Faceted emerald diamond with intact dark outline, specular sheen, gentle float + glint loop (preserves clean tinting for xp >= 2 and xp >= 4) |

## 4. Verification Evidence

1. **`png_info.gd` (all 7 sheets):** Exact WxH match to `GDD.md` §6; unique opaque colours range from `5` to `12` (all `<= 32`).
2. **`verify.sh ~/Projects/games/dungeon-orbit 300`:** 15/15 scripts `ok`, headless run exit 0, `ALL OK`, zero `SCRIPT ERROR` / `Parse Error` / `ERROR:` lines.
3. **Windowed gameplay screenshot (`--resolution 720x1280 --autoplay --shottime=26`):** `err=0 size=(720, 1280)`. Visually inspected: hooded mage, purple slimes, crimson imp, arcane bolts in flight, and emerald XP gems all render crisp and seam-free at `x3` scale (Camera2D zoom `0.8`) with zero blur or alignment overlap with HP bars.

## 5. Optional Follow-Ups for Hermes (Build Lane)

Not implemented here (strictly outside Art Drop lane); recommended when Hermes does the next build pass:
1. **Sync `docs/HANDOFF_SPEC.md` §3 table** enemy sizes (`16x16 / 16x16 / 32x32` -> `32x32 / 32x32 / 48x48`) to match `docs/GDD.md` §6 and current exported sheets.
2. **Animate `projectile_bolt` frames** (2 frames already in sheet, e.g., `sprite.frame = int(_t * 14.0) % 2` in `scripts/projectile.gd`) and **self-spin `orbit_blade`** (`sprite.rotation += 10.0 * delta` in `scripts/orbit_blade.gd`) so the chakram shuriken visibly whirls as it orbits.
3. **Flip enemy/player sprite horizontally** (`sprite.flip_h`) based on movement X velocity if desired in a future polish pass (not required for Batch 1).
4. **Next Art Drop (Batch 2 — Environment & Landmarks):** `tile_floor`, `tile_wall`, `landmark_pillar`, `landmark_chest`, `landmark_shrine`, `landmark_plaza`, `indicator_chest`, `indicator_shrine` sharing this same 32-colour master palette.
