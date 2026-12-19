# Proposal — Art Direction Overhaul: Smooth HD 2D Illustrated Style & Fluid Animation

Date: 2026-12-19  
Author: Antigravity (Proposal + Art Drop lane)  
Status: **ASSETS READY & STAGED IN `art/hd2d/` — READY FOR HERMES BUILD-LANE INTEGRATION**  
Overrides: `DEFAULT` pixel-art decision in `docs/DECISIONS.md` (override-able while Gate G3 is open)  
Visual References: `art/reference/key_visual.jpg`, `art/reference/expanded_midrun_mockup.jpg`, `art/reference/expanded_open_arena.jpg`, `art/reference/expanded_map_overview.jpg`, `art/reference/hd2d_batch1_design_sheet.jpg`, `art/reference/hd2d_batch2_environment_sheet.jpg`
Asset Manifest: `art/hd2d/manifest.json` (all 17 PNG sheets rendered, visually verified, and ready to copy into `assets/`)

---

## 1. Why This Overhaul

The user explicitly confirmed they do **not** want forced pixel art — they want **clean, attractive, modern HD 2D art with smooth animations**, matching the visual polish of the existing reference mockups (`art/reference/key_visual.jpg` & `expanded_midrun_mockup.jpg`).

The previous `16 px` pixel-art / `<= 32` colour / `Nearest` filter spec was a `DEFAULT` decision taken before user confirmation (`docs/DECISIONS.md` line 11, explicitly marked *"Override-able until G3"*). Moving to HD 2D illustrated art brings the actual game directly in line with the reference mockups while keeping performance light on Android (`gl_compatibility`).

> **Lane Safety Note:** Per `docs/HANDOFF_SPEC.md`, Antigravity did **not** edit `project.godot`, `scenes/**`, `scripts/**`, or `docs/GDD.md`. The current pixel-art build remains 100% green (`verify.sh` ALL OK) until Hermes applies the Build-lane migration steps in Section 6 below.

---

## 2. New Visual Direction (HD 2D Dark-Fantasy Illustrated)

- **Style Pillar:** Clean hand-painted / cel-shaded 2D top-down dark fantasy (matching `key_visual.jpg`, comparable to *Archero* / *Kingdom Rush* / *Hades*-lite readability on portrait mobile).
- **Linework & Shading:** Crisp dark ink outlines (`#0B0E14`, ~3–4 px at 2x retina source) + smooth cel-shaded gradients + vibrant specular rim lights. Full 32-bit RGBA colour with smooth alpha edges (no artificial `<= 32` colour cap).
- **Palette Discipline (Cohesive Value Hierarchy):** Keep the exact readable contrast hierarchy from `key_visual.jpg`:
  - **Environment (low contrast, cool/muted):** weathered slate stone `#252D37`–`#3E4A59`, mossy cracks `#3A5434`–`#587A46`, recessed shadows.
  - **Player (high contrast cool hero):** deep teal hooded cloak, warm leather/bronze gear, luminous cyan eyes & arcane staff glow.
  - **Enemies (distinct colour-coded silhouettes):** glossy royal-purple Slime + golden eyes; dark crimson-plum Imp + fiery orange eyes & pale horns; bright warm-ivory Skeleton bruiser.
  - **Combat & Loot (highest luminance):** electric cyan/white/gold Arcane Bolts & Orbit Blades, jewel-bright emerald/aqua/sapphire XP Gems, warm glowing gold Chest, radiant cyan Mana Shrine.
- **Rendering & Filtering:**
  - Switch `project.godot` texture filter from `Nearest` (`0`) to **`Linear` (`1`)** (or `Linear Mipmap` for smooth camera zoom `0.8` without shimmer).
  - Author sprites at **2x retina density** and display at **`scale = Vector2(0.5, 0.5)`** (or 1:1 native world px at `scale = Vector2(1.0, 1.0)` — 2x supersampled at `0.5` is strongly recommended so curves, outlines, and rotations look razor-sharp on modern 1080p–1440p Android screens!).

---

## 3. Smooth Animation Architecture (Recommended Hybrid Pipeline)

Instead of choppy 4-frame 6 fps pixel loops, combine **two lightweight Godot 4.7.2 techniques** that run effortlessly at 60 fps on Android `gl_compatibility`:

### A. Layered Rig / Cutout + Procedural Juice for the Player (60 fps fluid!)
Split the hooded mage into clean layered sprites under a `Visual` pivot (`Player/Visual`):
1. `Shadow` (soft dark elliptical ground shadow, grounds character on stone floor)
2. `CapeBack` (gentle sine-wave sway / stretch opposite movement velocity)
3. `Legs` (smooth 6-frame run cycle when `velocity.length() > 10`, idle stance when still)
4. `BodyHood` (subtle breathing scale tween `(1.0, 1.0) <-> (1.03, 0.97)` + lean tilt toward movement X + `flip_h` when moving left)
5. `StaffArm` (rotates smoothly toward the nearest auto-aim target and kicks back with a 0.08 s recoil tween + muzzle flash sprite on every Arcane Bolt shot — directly matching the dynamic aiming pose in `key_visual.jpg`!)

### B. Smooth 8-Frame HD Sheets + Procedural Squash/Stretch for Enemies & VFX
- **Enemies (`slime`, `imp`, `skeleton`):**
  - **8 frames @ 12 fps** smooth loop (or 6 frames @ 10–12 fps) + soft ground contact shadow baked cleanly or as a shared child `Sprite2D`.
  - **Procedural movement polish in `enemy.gd`:**
    - Horizontal flip (`sprite.flip_h = velocity.x < 0`) so enemies face the player.
    - Subtle walk tilt (`sin(t * freq) * 0.06 rad`) for Skeleton/Imp, elastic squash-stretch multiplier on Slime.
    - Crisp white additive hit-flash + 0.10 s impact squash tween (`scale` punch `1.18x, 0.85x -> 1.0x`) on `take_damage()`.
    - Quick death pop/dissolve burst (2D `CPUParticles2D` matching enemy colour: purple jelly splashes, crimson sparks, bone chips).
- **Combat & Loot Smooth Motion:**
  - `projectile_bolt`: 4-frame smooth energy flicker @ 16 fps + glowing additive core + lightweight trailing `Line2D` or `CPUParticles2D` sparks (like the cyan-gold streaks in `key_visual.jpg`).
  - `orbit_blade`: Continuous high-speed self-spin (`sprite.rotation += 12.0 * delta`) + translucent circular cyan motion-arc trail ring around `OrbitPivot`!
  - `xp_gem`: Smooth sine-wave vertical hover (`sin(t * 5.0) * 4.0 px`) + periodic star glint pulse + subtle scale pop on magnet pull.

---

## 4. Proposed New Asset Contract (Replaces Pixel-Art GDD §6 & HANDOFF_SPEC §3)

Convention: **2x retina HD PNGs** displayed at **`scale = 0.5`** in world space (so a `256x256` frame displays as `128x128` world px — ultra-crisp at `Camera2D zoom = 0.8` and on high-DPI phones). Full RGBA, smooth anti-aliased edges, transparent background, horizontal strip layout (`hframes`).

| id | file | authored frame px (2x) | display world px (`scale 0.5`) | frames | fps / motion | notes |
|---|---|---|---|---|---|---|
| `player_idle` | `assets/sprites/player_idle.png` | 192x240 | 96x120 | 6 | 10 fps + breathing tween | Hooded teal mage, cape sway, staff glow |
| `player_run` | `assets/sprites/player_run.png` | 192x240 | 96x120 | 8 | 12 fps + lean tilt | Smooth cloak & stride cycle |
| `enemy_slime` | `assets/sprites/enemy_slime.png` | 160x160 | 80x80 | 8 | 12 fps | Glossy purple jelly bounce + droplet |
| `enemy_imp` | `assets/sprites/enemy_imp.png` | 160x160 | 80x80 | 8 | 12 fps | Agile horned crimson runner hop-sprint |
| `enemy_skeleton` | `assets/sprites/enemy_skeleton.png` | 240x240 | 120x120 | 8 | 10 fps | Heavy bone bruiser lumbering walk |
| `projectile_bolt` | `assets/sprites/projectile_bolt.png` | 96x96 | 48x48 | 4 | 16 fps, points UP | Cyan-gold arcane spearhead + energy trail |
| `orbit_blade` | `assets/sprites/orbit_blade.png` | 112x112 | 56x56 | 1 | spins at 12 rad/s | 4-blade steel chakram + cyan arc rim |
| `xp_gem` | `assets/sprites/xp_gem.png` | 64x64 | 32x32 | 6 | 10 fps + sine bob | Faceted glowing crystal, tinted by XP tier |
| `tile_floor` | `assets/tiles/tile_floor.png` | 256x256 | 128x128 | 1 | seamless 4-way repeat | Hand-painted mossy dungeon flagstones (larger tile kills grid repetition!) |
| `tile_wall` | `assets/tiles/tile_wall.png` | 256x96 | 128x48 | 1 | seamless horizontal | Thick stone courtyard wall parapet with moss & bevels |
| `landmark_pillar` | `assets/sprites/landmark_pillar.png` | 128x224 | 64x112 | 1 | static + soft shadow | Ruined stone pillar with glowing cyan runes & mossy base |
| `landmark_chest` | `assets/sprites/landmark_chest.png` | 192x192 | 96x96 | 2 | closed / opened + sparkle | Ornate wooden-and-gold chest with warm glow |
| `landmark_shrine` | `assets/sprites/landmark_shrine.png` | 224x224 | 112x112 | 2 | glowing / spent | Ruined rune fountain/obelisk with cyan mana aura |
| `landmark_plaza` | `assets/sprites/landmark_plaza.png` | 576x576 | 288x288 | 1 | static floor decal | Carved circular stone rune plaza with soft cyan inlay |
| `indicator_chest` | `assets/sprites/indicator_chest.png` | 64x64 | 32x32 | 1 | edge arrow | Crisp gold chest/arrow badge |
| `indicator_shrine` | `assets/sprites/indicator_shrine.png` | 64x64 | 32x32 | 1 | edge arrow | Crisp cyan shrine/arrow badge |

*(Note: Ground shadows can either be a single reusable `assets/sprites/shadow_soft.png` `128x64` sprite placed under Player/Enemies/Landmarks with `modulate.a = 0.45`, which instantly adds huge 2D depth and grounds every sprite cleanly without complicating sprite frames!)*

---

## 5. Production Pipeline (Replacing Aseprite 16px Pixel Script)

Because the art is now smooth HD 2D illustrated (no longer pixel art):
- **Design & Keyframes:** Concept sheets & high-res keyframe art in `art/hd2d/` (authored with AI-assisted illustration + vector/SVG + Python/Cairo/Pillow/Inkscape or Blender/Krita/Spine-lite cleanup, with clean alpha transparency and zero jagged fringes).
- **Vector / Procedural Crispness Option for Exact Frame Consistency:**
  - Author clean multi-layer vector/SVG rigs (or high-res painted body parts) in `art/hd2d/` so every animation frame (`8 frames @ 12 fps`) has **100% consistent line thickness, proportions, and zero AI frame-to-frame flicker**, then rasterize cleanly at 2x retina PNG into `assets/sprites/`!
  - This solves the #1 trap of AI-only sprite sheets (frame jitter) while giving genuine smooth hand-illustrated HD 2D quality!
- **Verification Replacement for `png_info.gd`:**
  - Keep strict dimension checks (`WxH == expected_frame_w * frames x expected_frame_h`), alpha-channel validation (no solid background box), and `verify.sh` + live screenshot inspection — simply remove the pixel-art `colors <= 32` check.

---

## 6. Build-Lane Migration Checklist for Hermes

When the user approves this direction, Hermes (`godot` profile) applies the following clean migration in one sitting:

1. **Docs first (per invariant):**
   - Append override entry to `docs/DECISIONS.md` (G3 open: switching art style from pixel art `16 px x3 Nearest <=32 colors` to **HD 2D Illustrated, 2x retina `scale 0.5`, Linear filter, smooth 6–8 frame + procedural animation**).
   - Update `docs/GDD.md` §4 & §6 with the new HD 2D asset contract table.
   - Update `docs/HANDOFF_SPEC.md` §2 & §3 (remove `16 px` / `x3` / `<= 32 colors` / `Nearest` pixel rules; replace with HD 2D retina `scale 0.5` contract).
2. **Engine & Scene updates:**
   - `project.godot`: set `rendering/textures/canvas_textures/default_texture_filter=1` (`Linear`).
   - Update `Sprite2D` scales from `Vector2(3, 3)` to `Vector2(0.5, 0.5)` across `player.tscn`, `enemy.gd` (`SPRITE_SCALE := 0.5`), `projectile.tscn`, `orbit_blade.tscn`, `xp_gem.tscn`, `pillar.tscn`, `landmark.tscn`, `arena.gd`.
   - Update `hframes` & animation FPS in `player.gd` (idle/run switch + `flip_h` + gentle breathing tween), `enemy.gd` (8 frames @ 12 fps + `flip_h` + hit squash tween), `projectile.gd` (4 frames @ 16 fps), `orbit_blade.gd` (continuous spin `rotation += 12.0 * delta`), `xp_gem.gd` (6 frames @ 10 fps + sine hover).
   - Optional quick polish: add shared `shadow_soft.png` under player & enemies and a subtle additive cyan glow ring under `OrbitPivot`.
3. **Verify:** Run `verify.sh`, `--selftest`, `--autoplay`, and windowed gameplay screenshot to confirm crisp, smooth HD 2D visuals at 60 fps.

---

## 7. Ready-to-Integrate Staged Assets (`art/hd2d/`)

All **17 HD 2D assets** (Batch 1 Core Sprites + Batch 2 Environment, Landmarks & Indicators) are already authored, rendered via Godot 4.7.2 ThorVG (`art/hd2d/render_sheets.gd`), visually inspected frame-by-frame, and staged cleanly in `art/hd2d/` so the current pixel-art build in `assets/` stays green until Hermes executes the Build-lane switch:

- Manifest: `art/hd2d/manifest.json`
- Reproducible generators: `art/hd2d/build_batch1_hd2d.py`, `art/hd2d/build_batch2_hd2d.py`, `art/hd2d/render_sheets.gd`
- Staged sprites (15 PNGs): `art/hd2d/sprites/*.png` (`player_idle`, `player_run`, `enemy_slime`, `enemy_imp`, `enemy_skeleton`, `projectile_bolt`, `orbit_blade`, `xp_gem`, `shadow_soft`, `landmark_pillar`, `landmark_chest`, `landmark_shrine`, `landmark_plaza`, `indicator_chest`, `indicator_shrine`)
- Staged seamless tiles (2 PNGs): `art/hd2d/tiles/tile_floor.png` (256x256, 4-way seamless), `art/hd2d/tiles/tile_wall.png` (256x96, horizontally seamless)

**Hermes integration steps:**
1. Update `docs/DECISIONS.md`, `docs/GDD.md` §4/§6, and `docs/HANDOFF_SPEC.md` §2/§3 to adopt this HD 2D contract.
2. Copy `art/hd2d/sprites/*.png -> assets/sprites/` and `art/hd2d/tiles/*.png -> assets/tiles/`.
3. Apply `default_texture_filter=1` in `project.godot`, update scales (`0.5`), `hframes`, and smooth animation loops (`player_idle`/`player_run` switching, 10–16 fps playback, `flip_h`, `orbit_blade` spin, `tile_floor` / `tile_wall` repeat region scaling for `256x256` & `256x96` at `scale 0.5`).
4. Run `verify.sh`, `--selftest`, `--autoplay`, and gameplay screenshot to verify everything is crisp and 60 fps smooth!
