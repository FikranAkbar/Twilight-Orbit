# Session closing — 2026-12-19 (v0.8 Rombak Total v2 shipped)

Build lane: Hermes `godot` (DeepSeek). Art lane: Antigravity. Project: `~/Projects/games/dungeon-orbit/` (Godot 4.7.2).
Single source of truth for rules: `docs/HANDOFF_SPEC.md` (v0.9). Numbers: `docs/GDD.md` (v0.6). History: `docs/CHANGELOG.md` (v0.8).

## 1. State in one line
Portrait 720x1280, world 2880x2880, Camera2D zoom 1.25 (visible 576x1024), hand-drawn Twilight Storybook v2 pack (30 PNG + manifest),
Y-sorted world with decorative props, additive VFX, storybook HUD. `verify.sh` ALL OK, `--selftest` green, `--autoplay` wins at 180.0 s
(409 kills, level 21, 0 errors), no-input dies at 30.5 s, 4 screenshots at 720x1280 read via vision.

## 2. What shipped in v0.8 (all of it verified)
1. Asset slice: 6 raw Nano Banana sheets in `art/twilight_v2/raw/` -> `art/twilight_v2/extract_v2.py` -> 30 PNGs staged in
   `art/twilight_v2/{sprites,tiles,ui,vfx}/` + `manifest.json` + `preview_cutouts.png`; copied into `assets/{sprites,tiles,ui,vfx}/`
   (22 sprites, 2 tiles, 3 ui, 4 vfx; 3.11 MB total; `cmp` identical; `assets/sprites/projectile_bolt.png` moved to `assets/vfx/`).
2. Camera/scale: `CAM_ZOOM` 0.8 -> 1.25; `SPAWN_MIN_DIST` 420 -> 340; `REPOSITION_DIST` 1700 -> 1250; `ORBIT_RADIUS` 210 -> 155;
   `BOLT_RANGE` 800 -> 620; `PLAZA_SCALE` 0.5 -> 0.65.
3. Y-sort: `Main/YSortWorld` (`y_sort_enabled = true`) holds pillars, player, enemies, landmarks and tall props (feet-anchored via
   `Sprite2D.offset`); floor/walls/decals stay in `Arena` at z -10..-4; `Projectiles`/`Gems` stay above `YSortWorld`.
4. Arena dressing in `arena.gd` (zero extra colliders): painted floor 512 world px tile (1024 native, z -10); 4 cliff bands 128x72 world px
   (z -8, 24 px grass overhang, side bands rotated +-90 deg so the grass lip is always on the outer edge); plaza + `glow_cyan` at 0.26 alpha;
   flagstones under 8 pillars + chest + shrine + 4 plaza rim clusters; 25 seeded mushrooms; 30 perimeter pines/bushes; 5 braziers with
   `glow_gold`; 5 broken columns; 4 placed boulders; 12 scattered boulders + 14 bushes; cyan glow on each obelisk; seed 20261219.
5. Animation contract changed from 6-8 drawn frames to 1-2 drawn frames + 60 fps procedural motion: player idle 1f breathing / run 2f@8fps
   + hop bob + lean + flip_h; slime 2f@5 + elastic squash/hop; imp 2f@7 + hop arc/tilt; skeleton 2f@5.5 + sway; hit punch 0.10 s;
   bolt additive 0.45 + scale pulse; orbit blade 11 rad/s; orbit ring additive 310 px counter-rotating -1.2 rad/s;
   gems 0.45 emerald/cyan swap at xp >= 4 (1.15x) + hover/glint; shadow_soft wired on player, enemies, pillars.
   (Update v0.9: `player_run` is now a 4-frame Flow strip, 880x260, 10 fps — see `docs/CHANGELOG.md` v0.9. `player_idle` is still 1 frame.)
6. Additive VFX: bolt, orbit ring, glow_gold/glow_cyan halos (chest, shrine, plaza, braziers, obelisks), HUD vignette shader alpha 0.22.
7. Storybook HUD: rounded StyleBoxFlat XP bar (#251D2B 4 px outline, #222938 track, #68E6FF fill, radius 12) + "XP" label;
   `ui_icon_gem` 42 px + "LV N"; timer outline 7; `ui_icon_skull` 42 px + kills; `ui_btn_pause` TextureButton 96x96; chest-opened overlay title
   "TREASURE!" / "Free upgrade - tap one card".
8. Docs: GDD v0.6, DECISIONS entry, HANDOFF_SPEC v0.9, RUN.md, BACKLOG (S6c/S7b/S7c done), CONCEPT, CHANGELOG v0.8, progress.html v0.8.

## 3. Verification outputs (real, 2026-12-19)
- `bash ~/.hermes/profiles/godot/skills/game-dev/godot-2d-android/scripts/verify.sh ~/Projects/games/dungeon-orbit 300` -> 17 `.gd` `ok`, headless exit 0, `ALL OK`.
- `--headless --quit-after 900 -- --selftest` -> `pause_held=true state=1 tree_paused=true`, `resumed_ok=true state=0 run_time=1.3`, `selftest win_overlay state=4 tree_paused=true`.
- `--headless --quit-after 40000 -- --autoplay` -> `win time=180.0 kills=409 level=21`; 21 upgrade screens (20 LEVEL UP + 1 `title=TREASURE!`); `landmark used shrine`, `landmark used chest`; `upgrade orbit_blade` x3; 0 ERROR/SCRIPT/Parse lines.
- No-input (`--quit-after 30000`) -> `game over time=30.5 kills=20 level=1` (target: before 0:45).
- Windowed 720x1280: `docs/mockups/twilight_v2_gameplay.png` (t=18 s), `twilight_v2_late.png` (t=75 s, orbit ring + 3 enemy types),
  `twilight_v2_corner.png` (t=0.05 s from 260,260: top+left cliff bands, obelisks, props), `twilight_v2_levelup.png` (TREASURE overlay).

## 4. Deviations from `docs/proposals/rombak_total_v2_twilight_storybook.md` (all recorded in GDD/CHANGELOG/DECISIONS)
- `tile_floor` is 1024x1024 (512 world px), not 512/768: the painted pink patches repeated visibly at 256/384 world px.
- Plaza glow alpha 0.42 -> 0.26 after the first screenshot read washed out.
- `tile_wall` side bands are rotated +-90 deg (grass lip outer edge) instead of using the tile unrotated.
- `ui_icons` 4-frame strip dropped: replaced by `ui_icon_gem`, `ui_icon_skull`, `ui_btn_pause`.
- `assets/sprites/projectile_bolt.png` -> `assets/vfx/projectile_bolt.png` (per proposal table).
- 3-card overlay is still default Godot Button styling (`ui_card_bg` todo).

## 5. Open / next for Antigravity
1. G3 fun verdict: the user has not played the greybox yet.
2. Android export not set up on this Mac: export templates 4.7.2, JDK 17, Android SDK missing (S3).
3. UI textures: `ui_joystick_base`, `ui_joystick_knob`, `ui_card_bg`, `ui_hp_bar` (cards default Buttons, joystick code-drawn).
4. Audio: 8 `sfx_*.wav` (44.1 kHz/16-bit/mono) + `music_run.ogg`.
5. Art polish candidates: death particle bursts, muzzle flash, 3-card overlay restyle, floor patch repetition every 512 world px (subtle).
6. Layout still has 1 chest (overview map shows 2).

## 6. Inventory (what exists now)
- `scripts/` (15 `.gd`): arena, balance, enemy, hud, indicator_layer, joystick, landmark, main, orbit_blade, pillar, player, projectile, upgrades, world_layout, xp_gem.
- `scenes/` (9 `.tscn`): main, ui/hud, gameplay/{player,enemy,projectile,orbit_blade,xp_gem,pillar,landmark}.
- `assets/` (31 PNG): sprites 22 (incl. shadow_soft), tiles 2, ui 3, vfx 4.
- `art/twilight_v2/`: raw 6 JPG, extract_v2.py, manifest.json, preview_cutouts.png, sprites 21, tiles 2, ui 3, vfx 4.
- `docs/`: GDD.md (v0.6), CONCEPT.md, DECISIONS.md, CHANGELOG.md (v0.8), BACKLOG.md, RUN.md, HANDOFF_SPEC.md (v0.9), progress.html, mockups/ (4 new v2 shots + older), proposals/ (Antigravity lane, 4 files).

## 7. Rules reminder for Antigravity
- Write only: new `docs/proposals/*.md` + new asset packs in `art/<pack>/` + `manifest.json`; reference sheets in `art/reference/`.
- Do not touch: `project.godot`, `scenes/**`, `scripts/**`, `assets/**`, `docs/{GDD,CONCEPT,BACKLOG,CHANGELOG,DECISIONS,RUN,HANDOFF_SPEC}.md`, `.godot/`, `build/`, `*.keystore`.
- Asset contract: 2x retina PNG, RGBA transparent (no solid box), horizontal strip (`hframes`), `frame_w * frames = sheet_w`,
  Linear filter, no colour cap; tiles declare `seamless`; same layout as `art/twilight_v2/manifest.json`.
- Commands: `docs/RUN.md` (re-slice, copy, verify, screenshots). Re-slice: `venv python art/twilight_v2/extract_v2.py`.
