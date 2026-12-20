# Twilight Orbit — Game Design Document

> Formerly "Dungeon Orbit"; renamed to **Twilight Orbit** on 2026-12-20 (user decision, v1.0 wrapper). The project folder slug stays `dungeon-orbit`.

Status: v0.8 / **v1.0 wrapper + S9 audio + S8b UI** — Twilight Orbit rebrand, live-diorama main menu (`State.MENU`), local save (`user://save.cfg`), storybook UI buttons + 9-slice upgrade cards (`ui_card_bg`), 8 SFX WAV + `music_run.mp3` loop with ducking/streak pitch/mute wired (`scripts/sfx_player.gd`), storybook floating joystick (`ui_joystick_base`/`ui_joystick_knob`) + 9-slice HP bars (`ui_hp_bar`), on top of Rombak Total v2 (hand-drawn Twilight Storybook pack, camera zoom 1.25, Y-sorted world + props, additive VFX, storybook HUD) (updated: 2026-12-20)
Inputs: `docs/GDD_v0.1_original.md`, `docs/GDD_expanded_arena_input.md`, `docs/proposals/rombak_total_v2_twilight_storybook.md` (v2 build-lane spec), reference art in `art/reference/`
(`key_visual.jpg`, `expanded_map_overview.jpg`, `expanded_midrun_mockup.jpg`, `expanded_open_arena.jpg`, `hd2d_batch1_design_sheet.jpg`, `hd2d_batch2_environment_sheet.jpg`, `storybook_twilight_mockup.jpg`). Current assets = **Twilight Storybook v2** hand-drawn pack sliced from `art/twilight_v2/raw/*.jpg` by `art/twilight_v2/extract_v2.py` (manifest `art/twilight_v2/manifest.json`); the previous packs (`art/twilight_storybook/`, `art/hd2d/`, `art/placeholder/`) are kept as reference only.
Decisions marked `DEFAULT` were taken without a user answer and can be overridden (gate G3 still open).

## 1. Overview
- Pitch: A hooded mage roams a large ruined courtyard, auto-casting bolts at the nearest monster while one thumb drags to kite the horde around pillars, open a treasure chest, charge a mana shrine, and collect XP gems for 3 minutes.
- Genre / references: 2D top-down survivor-like roguelite (Vampire Survivors) with a wide bounded arena.
- Platform: Android (Godot 4.7.2, gl_compatibility); desktop window for greybox only
- Orientation / base resolution: Portrait, viewport 720x1280, stretch canvas_items / expand / fractional
- World: **2880 x 2880 world px**, outer wall 48 px thick (playable area 48..2832), Camera2D zoom **1.25** -> visible **576x1024** world px (5 x 2.8 screens of travel)
- Audience / session length: single player, offline, 3:00 run
- Title: **Twilight Orbit** (renamed 2026-12-20; replaces the v0.3 DEFAULT "Dungeon Orbit"); project folder slug stays `dungeon-orbit`; proposed Android package id `com.fikranakbar.twilightorbit`

## 2. Core loop
- Loop sentence: Drag one thumb to kite the horde through the 2880x2880 courtyard -> auto-fired bolts and orbiting blades kill chasers -> kills drop XP gems that magnet in -> level up and pick 1 of 3 upgrades -> detour to the treasure chest / mana shrine when the edge arrows point there -> survive 3:00.
- Mechanics in the loop (one line each):
  - Move: joystick or debug keys, move_and_slide against pillars/walls, 420 px/s, radius 36.
  - Auto-aim + auto-fire "Arcane Bolt": nearest enemy within 620 px, interval 0.55 s, 20 dmg, 900 px/s, blocked by pillars/walls.
  - Orbit blades (upgrade): 1 base, radius 155 px, 2.6 rad/s, 25 dmg, hits an enemy once per pass; a cyan orbit ring VFX frames the blades while >= 1 blade is active.
  - Enemies chase (move_and_slide, pillars block and slide them), contact damage 0.7 s cooldown per enemy.
  - Kills drop XP gems (cap 120 on the floor; oldest merges into the new gem); gems drift in at 160 px magnet radius, collected within 48 px.
  - Level-up pauses the run and offers 3 distinct non-maxed upgrades (9 in the pool).
  - Treasure Chest (once): touching it opens a free 3-card upgrade pick.
  - Mana Shrine (once): stand inside 120 px for 1.2 s -> heal 30 HP, shrine goes dark.
  - Off-screen arrows on the screen edge point to the unopened chest / charged shrine.
- Win / lose / score: Win at 3:00 survived (180 s); lose at HP <= 0. End screen shows time, kills, level. No persistence in v0.3.

## 3. Controls & input
- Touch:
  - Floating joystick: touch-down anywhere with y >= 320 px sets the base; drag up to 90 px sets direction (dead zone 12 px); release stops. Base 240 px diameter, knob 96 px, resting ring bottom-left at (213, vh - 300).
  - No attack button: auto-aim + auto-fire.
  - Pause button top-right, 96x96 px.
  - Upgrade cards: 3 stacked full-width buttons, 200 px tall each. End screens: one 420x120 px button.
  - Camera: Camera2D child of Player, smoothing speed 8, limits 0..2880 on both axes.
- InputMap action names: `move_left`, `move_right`, `move_up`, `move_down`, `pause` (added at runtime in main.gd `_setup_input`).
- Desktop debug keys: WASD / arrows move, Esc pause. Every mechanic is reachable by touch alone.

## 4. Screen & target
- Base resolution / stretch: 720x1280, `canvas_items`, aspect `expand`, scale_mode `fractional`.
- Camera: zoom **1.25** -> 576x1024 world px visible at 720x1280 (player mage 110x130 world px reads ~138x162 screen px = ~13% of screen height); limits clamp to the world rect; smoothing 8 px/frame factor.
- World bounds: walls 48 px thick -> player/enemy clamp 48..2832; enemy spawn positions clamp 96..2784.
- Safe area rule: HUD top offset = max(28 px, (safe_area.y - window position.y) scaled to the viewport); HUD anchored to the top; touch controls in the bottom 60%; tap targets >= 96 px; screen-edge arrow margin 44 px sides / safe_top + 130 px top.
- World layout (`scripts/world_layout.gd`, matches `art/reference/expanded_map_overview.jpg`):
  | Zone | World position | Gameplay |
  |---|---|---|
  | Rune Plaza (spawn) | (1440, 1440), decal 364x273 px | open centre, player spawn |
  | Pillar ruins (top-left) | 6 pillars x 450..900, y 480..900 | kiting cover, radius 24 colliders |
  | Mana Shrine (top-right) | (2180, 640), radius 120 | +30 HP after 1.2 s, once |
  | Treasure Chest (bottom-left) | (520, 2200), radius 80 | free 3-card upgrade, once |
  | Bridge posts (bottom-right) | pillars (2080, 2060), (2320, 2240) | chokepoint |
- Art style — **Twilight Storybook v2** (hand-drawn, overrides the pixel-art DEFAULT and replaces the HD 2D / Twilight Storybook Ruins packs; see DECISIONS 2026-12-19 "Rombak Total v2"): real hand-drawn storybook illustrations — warm deep umber-indigo ink outlines (`#251D2B`), matte 2–3 tone cel-shading, cool-twilight painted meadow floor (`tile_floor`, 512 world px, 4-way seamless), stepped dusk-ochre cliff wall with mossy grass lip (`tile_wall`, 128x72 world px, horizontal seamless, 24 px overhang into the arena), glowing turquoise runes, warm gold accents, additive cyan/gold VFX, cool-twilight ground shadows. Display contract: 2x retina PNGs at `scale = 0.5` in world space (per-row scales 0.45–0.65 for props/items/VFX are listed in section 6), `default_texture_filter=1` (Linear), full 32-bit RGBA with smooth alpha edges, no colour cap, horizontal strip layout (`hframes`). Sources: `art/twilight_v2/raw/*.jpg` (6 hand-drawn sheets + `player_run_4f_flow.jpg` Flow 4-frame run strip) + `art/twilight_v2/extract_v2.py` (slicer/cutout) + `art/twilight_v2/manifest.json`; staged PNGs in `art/twilight_v2/{sprites,tiles,ui,vfx}/`, copied into `assets/`.
- Asset rule: every visual comes from a PNG whose canvas and frame count equal the GDD section 6 row; replace the PNG (same path, same canvas, same frame layout) to upgrade art without code changes. Animation playback (60 fps procedural motion over 1–4 drawn frames): player idle 1f + breathing / run 4f@10fps (Flow 4-frame cycle; idle/run swap + `flip_h` + lean tilt + hop bob), slime 2f@5fps + elastic squash/hop, imp 2f@7fps + hop arc/tilt/`flip_h`, skeleton 2f@5.5fps + sway/`flip_h`, bolt 1f additive + scale pulse, gems 1f + sine hover/glint (emerald < 4 XP, cyan >= 4 XP at 1.15x), orbit blade 1f spin 11 rad/s, orbit ring additive counter-rotate -1.2 rad/s. HUD uses `assets/ui/ui_icon_gem.png`, `ui_icon_skull.png`, `ui_btn_pause.png` + code-drawn `StyleBoxFlat` bars. `shadow_soft.png` is wired on player, enemies and pillars.
- Y-sorting: `Main/YSortWorld` (`y_sort_enabled = true`) holds pillars, player, enemies, landmarks and tall props; floor/walls/decals stay in `Arena` (z -10..-4); `Projectiles` and `Gems` sit above `YSortWorld` so combat stays readable. Every tall sprite is anchored at its feet/plinth base (origin y = ground contact).

## 5. Game states
- States (v1.0): `enum State { MENU, PLAY, PAUSED, LEVELUP, GAMEOVER, WIN }`.
- Transitions:
  - **Boot -> Menu** on scene ready (normal launch, no harness flags): tree NOT paused, live diorama animates, spawner off, run timer frozen, player parked at the Rune Plaza in idle + 3 showcase orbit blades + OrbitRing (`player.set_menu_showcase(true)`), camera offset (0, 35), gameplay HUD hidden, MenuLayer visible.
  - **Menu -> Play** (PLAY tapped): 0.20 s fade of the menu layer, camera offset -> 0, showcase off (showcase blades cleared, normal loadout restored), gameplay HUD shown, `State.PLAY`.
  - Play -> Pause: pause button, Esc, Android back button (`NOTIFICATION_WM_GO_BACK_REQUEST`, `quit_on_go_back=false`), window focus loss, `NOTIFICATION_APPLICATION_PAUSED`; Pause -> Play via RESUME (back button also resumes); Pause -> Menu (MAIN MENU button, reload scene); Pause -> Retry (reload scene with `auto_start_play` -> straight into PLAY).
  - Play -> LevelUp: XP threshold or chest opened; tree paused while 3 cards show; resumes after a pick (XP overflow can re-trigger next frame).
  - Play -> GameOver at HP <= 0; Play -> Win at 180 s; both record the run through `save_data.record_run` (skipped in harness modes) and offer RETRY (straight to PLAY) or MAIN MENU. Back button on GameOver/Win -> Menu.
  - Menu + back button: close the Guide modal if open, else quit the app.
  - Harness modes (`--autoplay`, `--selftest`, `--shot=`, `--shotlevelup=`, `--noinput`, `--dbg`) boot straight into PLAY so the old gates are unchanged; `--shotmenu=` is the only mode that stays in MENU.

## 6. Asset list
Twilight Storybook v2 contract (GDD v0.6): 2x retina PNG, Linear filter, full RGBA, horizontal strip (`hframes`). "world px" = displayed size at the row's scale (default 0.5). status: `ready` = PNG in `assets/` and wired; `staged` = copied but not wired; `todo` = not made. Source pack: `art/twilight_v2/` (raw sheets + `extract_v2.py` + `manifest.json`), staged PNGs in `art/twilight_v2/{sprites,tiles,ui,vfx}/`.

| id | file | type | frame px (2x retina) | world px | frames | fps / motion | status | notes |
|---|---|---|---|---|---|---|---|---|
| player_idle | assets/sprites/player_idle.png | sprite | 220x260 | 110x130 | 1 | still + breathing scale | ready | hooded teal-sage mage, staff crystal, sprite offset y -48 |
| player_run | assets/sprites/player_run.png | sprite sheet (4f strip, 880x260) | 220x260 | 110x130 | 4 | 10 fps swap + hop bob + lean + flip_h | ready | Flow 4-frame run cycle (stride, pass, stride, pass; same staff hand); hood centre x=110, feet row 257, shared scale (widest frame fits) |
| enemy_slime | assets/sprites/enemy_slime.png | sprite sheet | 180x180 | 90x90 | 2 | 5 fps swap + 60 fps squash/hop | ready | purple slime, golden eyes, sprite offset y -24 |
| enemy_imp | assets/sprites/enemy_imp.png | sprite sheet | 180x180 | 90x90 | 2 | 7 fps swap + hop arc + tilt + flip_h | ready | crimson horned imp, sprite offset y -24 |
| enemy_skeleton | assets/sprites/enemy_skeleton.png | sprite sheet | 240x240 | 120x120 | 2 | 5.5 fps swap + sway + flip_h | ready | ivory skeleton with shortsword, sprite offset y -40 |
| orbit_blade | assets/sprites/orbit_blade.png | sprite | 128x128 | 64x64 | 1 | spin 11 rad/s | ready | 4-blade chakram, hub hole transparent |
| xp_gem | assets/sprites/xp_gem.png | sprite | 72x96 | 32x43 (scale 0.45) | 1 | hover + glint | ready | emerald gem, xp < 4 |
| xp_gem_cyan | assets/sprites/xp_gem_cyan.png | sprite | 72x96 | 32x43 (scale 0.45) | 1 | hover + glint, 1.15x | ready | cyan crystal, xp >= 4 |
| landmark_pillar | assets/sprites/landmark_pillar.png | sprite | 240x340 | 132x187 (scale 0.55) | 1 | static, offset y -68 | ready | monumental rune obelisk, collider r 24, base at +24 |
| landmark_plaza | assets/sprites/landmark_plaza.png | sprite | 560x420 | 364x273 (scale 0.65) | 1 | decal z -5 | ready | 3/4 oval carved rune plaza + glow_cyan |
| landmark_chest | assets/sprites/landmark_chest.png | sprite sheet | 220x220 | 110x110 | 2 | frame 0 closed / 1 opened | ready | offset y -30, pulsing glow_gold while closed |
| landmark_shrine | assets/sprites/landmark_shrine.png | sprite sheet | 220x260 | 110x130 | 2 | frame 0 active / 1 spent | ready | offset y -40, pulsing glow_cyan while active |
| indicator_chest | assets/sprites/indicator_chest.png | sprite | 96x96 | 40x40 (HUD) | 1 | edge arrow | ready | ornate gold arrow pointing right |
| indicator_shrine | assets/sprites/indicator_shrine.png | sprite | 96x96 | 40x40 (HUD) | 1 | edge arrow | ready | ornate silver-cyan arrow pointing right |
| prop_pine_tree | assets/sprites/prop_pine_tree.png | sprite | 260x320 | 169x208 (scale 0.65) | 1 | static, y-sorted | ready | evergreen pine framing the perimeter |
| prop_bush | assets/sprites/prop_bush.png | sprite | 200x180 | 100x90 | 1 | static, y-sorted | ready | flowering twilight bush |
| prop_broken_column | assets/sprites/prop_broken_column.png | sprite | 160x220 | 80x110 | 1 | static, y-sorted | ready | broken mossy ruin column |
| prop_boulder | assets/sprites/prop_boulder.png | sprite | 200x160 | 100x80 | 1 | static, y-sorted | ready | mossy boulder cluster |
| prop_brazier | assets/sprites/prop_brazier.png | sprite | 140x200 | 70x100 | 1 | static, y-sorted + glow_gold flicker | ready | stone fire brazier |
| prop_flagstones | assets/sprites/prop_flagstones.png | sprite | 240x160 | 132x88 (scale 0.55) | 1 | decal z -6 | ready | weathered flagstone cluster under landmarks |
| prop_mushrooms | assets/sprites/prop_mushrooms.png | sprite | 140x120 | 63x54 (scale 0.45) | 1 | decal z -4 | ready | red mushrooms + white wildflowers |
| shadow_soft | assets/sprites/shadow_soft.png | sprite | 128x64 | 64x32 | 1 | static | ready | cool-twilight ground shadow on player, enemies, pillars |
| tile_floor | assets/tiles/tile_floor.png | repeating tile | 1024x1024 | 512x512 | 1 | seamless 4-way repeat | ready | hand-painted twilight meadow, native 1024 (no resample), z -10 |
| tile_wall | assets/tiles/tile_wall.png | repeating tile | 256x144 | 128x72 | 1 | seamless horizontal | ready | stepped ochre cliff + mossy grass lip; 24 px overhang into the arena |
| projectile_bolt | assets/vfx/projectile_bolt.png | sprite | 128x220 | 58x99 (scale 0.45) | 1 | BLEND_MODE_ADD, drawn pointing UP | ready | arcane bolt, cyan-gold starburst |
| orbit_ring | assets/vfx/orbit_ring.png | sprite | 480x480 | 310x310 (scale 0.6458) | 1 | BLEND_MODE_ADD, counter-rotate -1.2 rad/s | ready | 360 deg cyan ring, diameter = ORBIT_RADIUS * 2 |
| glow_gold | assets/vfx/glow_gold.png | sprite | 256x256 | varies | 1 | BLEND_MODE_ADD pulse | ready | warm gold halo (chest, braziers) |
| glow_cyan | assets/vfx/glow_cyan.png | sprite | 256x256 | varies | 1 | BLEND_MODE_ADD pulse | ready | turquoise halo (shrine, plaza, obelisk runes) |
| ui_icon_gem | assets/ui/ui_icon_gem.png | sprite | 96x96 | 42x42 (HUD) | 1 | static | ready | level gem icon beside LV N |
| ui_icon_skull | assets/ui/ui_icon_skull.png | sprite | 96x96 | 42x42 (HUD) | 1 | static | ready | kill counter skull icon |
| ui_btn_pause | assets/ui/ui_btn_pause.png | sprite | 96x96 | 96x96 (HUD) | 1 | static | ready | stone pause button, 96 px tap target |
| ui_joystick_base | assets/ui/ui_joystick_base.png | sprite | 256x256 | 240x240 (drawn, x0.9375) | 1 | draw_texture_rect; resting alpha 0.34 / active 0.78 | ready | carved stone + cyan-notched compass ring, hollow centre alpha=0 (S8b) |
| ui_joystick_knob | assets/ui/ui_joystick_knob.png | sprite | 128x128 | 96x96 (drawn, x0.75) | 1 | draw_texture_rect; resting alpha 0.42 / active 0.92 | ready | twilight-slate thumb medallion, glowing cyan rune (S8b) |
| ui_logo_twilight_orbit | assets/ui/ui_logo_twilight_orbit.png | sprite | 640x240 | drawn 560 px wide on the menu | 1 | sine float ±5 px @2.2 Hz | ready | title logo + rune ring, aspect kept, holes cleared (v1.0) |
| ui_btn_primary | assets/ui/ui_btn_primary.png | 9-slice button texture | 440x120 | PLAY 440x120, RETRY 420x112 | 1 | press scale pulse | ready | gold storybook CTA, blank (label in code) |
| ui_card_bg | assets/ui/ui_card_bg.png | 9-slice | 640x200 | upgrade cards vw-80 x 200; guide modal 620x740 | 1 | static | ready | dark slate carved card; 9-slice margins L/R 64, T/B 56 |
| ui_btn_secondary | assets/ui/ui_btn_secondary.png | 9-slice button texture | 340x104 | RETRY / MAIN MENU / GOT IT 340x104 | 1 | static | ready | slate stone button, blank |
| ui_btn_sound_on | assets/ui/ui_btn_sound_on.png | sprite | 96x96 | 96x96 (menu + pause) | 1 | static | ready | sound ON toggle (sfx_muted = false) |
| ui_btn_sound_off | assets/ui/ui_btn_sound_off.png | sprite | 96x96 | 96x96 (menu + pause) | 1 | static | ready | sound OFF toggle (sfx_muted = true) |
| ui_btn_guide | assets/ui/ui_btn_guide.png | sprite | 96x96 | 96x96 (menu) | 1 | static | ready | opens the HOW TO PLAY modal |
| ui_icon_trophy | assets/ui/ui_icon_trophy.png | sprite | 64x64 | 34 px in the Best pill | 1 | static | ready | best-time record icon |
| ui_hp_bar | assets/ui/ui_hp_bar.png | 9-slice strip (2 frames 160x36) | 320x36 | player frame 80x18 + fill 72x12; enemy frame 52x10 + fill 46x6 | 2 | static; fill width = hp ratio, hidden at 0 HP | ready | f0 housing/track + f1 pale fill capsule; player tint `#57D76B`, enemy `#EB4B59`; 9-slice 14/14/6/6 (player), 12/12/0/0 (enemy) (S8b) |
| sfx_shoot | assets/audio/sfx/sfx_shoot.wav | sfx | WAV 44.1k/16-bit/mono, 0.13 s | - | - | pitch jitter 0.94-1.08, -9 dB, cd 0.05 s | ready | Arcane Bolt fired (`player.gd` `_fire_at`) |
| sfx_hit | assets/audio/sfx/sfx_hit.wav | sfx | 44.1k/16-bit/mono, 0.10 s | - | - | pitch jitter 0.92-1.10, -7 dB, cd 0.045 s | ready | bolt hits enemy (`projectile.gd`) |
| sfx_orb_hit | assets/audio/sfx/sfx_orb_hit.wav | sfx | 44.1k/16-bit/mono, 0.15 s | - | - | pitch jitter 0.95-1.08, -8 dB, cd 0.045 s | ready | orbit blade hits enemy (`orbit_blade.gd`) |
| sfx_hurt | assets/audio/sfx/sfx_hurt.wav | sfx | 44.1k/16-bit/mono, 0.24 s | - | - | pitch jitter 0.97-1.03, -3 dB, cd 0.08 s | ready | player takes damage (`player.gd` `take_damage`) |
| sfx_pickup | assets/audio/sfx/sfx_pickup.wav | sfx | 44.1k/16-bit/mono, 0.16 s | - | - | gem streak pitch 1.00-1.38 (+0.035/gem, 0.45 s window), -6 dB, cd 0.045 s | ready | XP gem collected (`main.gd` `_on_gem_collected`) |
| sfx_levelup | assets/audio/sfx/sfx_levelup.wav | sfx | 44.1k/16-bit/mono, 0.78 s | - | - | pitch 1.0 (shrine heal 0.92), -3 dB, cd 0.15 s | ready | level up / chest opened / shrine heal (`main.gd`) |
| sfx_win | assets/audio/sfx/sfx_win.wav | sfx | 44.1k/16-bit/mono, 1.35 s | - | - | pitch 1.0, -2 dB | ready | survive 3:00 (`main.gd` `_win`) |
| sfx_gameover | assets/audio/sfx/sfx_gameover.wav | sfx | 44.1k/16-bit/mono, 1.05 s | - | - | pitch 1.0, -3 dB | ready | player dies (`main.gd` `_on_player_died`) |
| music_run | assets/audio/music/music_run.mp3 | music loop | MP3 48 kHz stereo, 179.64 s, 4.30 MB | - | loop=true (`AudioStreamMP3`) | -10 dB PLAY, -16 dB MENU/PAUSED/LEVELUP, -24 dB WIN/GAMEOVER (10 dB/s) | ready | Suno BGM, GDD §10 |

Fonts: default Godot Label font with `outline_size` 6-7 and `#251D2B` ink outline. The current set is `art/twilight_v2/` (copied into `assets/`); the previous packs `art/twilight_storybook/`, `art/hd2d/` and the old 16 px pixel placeholders in `art/placeholder/` are kept for reference only, not referenced by any scene. `ui_icons` (4-frame strip) is dropped: replaced by the three separate `ui_icon_gem` / `ui_icon_skull` / `ui_btn_pause` rows.

## 7. Difficulty & progression (v0.3 values, tuned for the 2880x2880 arena; still provisional until G3)

XP: `xp_to_next(level) = 5 + 3 * (level - 1)` (L1->2: 5, 2->3: 8, ...). Run: 180 s.

| Enemy | HP | Speed px/s | Contact dmg | XP | Radius px | Appears at |
|---|---|---|---|---|---|---|
| slime | 30 | 115 | 8 | 1 | 24 | 0:00 |
| imp | 45 | 230 | 10 | 2 | 22 | 0:20 |
| skeleton | 120 | 100 | 16 | 4 | 32 | 1:00 |

- Spawner: one enemy per 1.0 s at t=0, interval -0.10 s per 10 s elapsed, floor 0.35 s; max 60 alive; spawn on the edge of the camera view + 60 px margin (clamped inside the playable rect), at least 340 px from the player and clear of pillars/landmarks (8 tries).
- Stragglers: every 0.5 s, any enemy farther than 1250 px from the camera centre is moved to a fresh edge-of-view position.
- Player: HP 100, speed 420 px/s, radius 36, hit i-frames 0.5 s, magnet 160 px, pickup 48 px.
- Landmarks: chest radius 80 (instant), shrine radius 120 (1.2 s inside, decays at 2x when leaving), shrine heal 30 HP. One of each.
- Gems: 120 on the floor max; extra kills merge their XP into the new gem.

| Upgrade | Effect per pick | Max stacks |
|---|---|---|
| damage_up | +8 bolt damage | 5 |
| fire_rate_up | fire interval x0.85 (floor 0.18 s) | 5 |
| multi_shot | +1 bolt per shot, spread +-7 deg | 4 (5 bolts) |
| pierce | +1 enemy pierced | 3 |
| orbit_blade | +1 orbiting blade | 3 (4 total) |
| orbit_damage | +10 blade damage | 4 |
| move_speed | +40 px/s | 4 |
| max_hp | +20 max HP and heal 20 | 5 |
| magnet | +40 px gem magnet radius | 3 |

Balance target: reach level 4-6 by 3:00 with typical play; standing still in the plaza must die before 0:45.

## 8. UI flow & screens
- **Main Menu — live diorama (`State.MENU`, v1.0)**: the real arena at the Rune Plaza stays alive behind the UI (no enemies, timer frozen); mage parked at (1440,1440) idle + 3 showcase orbit blades + additive OrbitRing (`player.set_menu_showcase(true)`); camera offset (0, 35); gameplay HUD hidden, `MenuLayer` visible. Layout (720x1280, safe-area aware, all tap targets >= 96 px):
  - Logo `ui_logo_twilight_orbit.png` drawn 560 px wide, centred at `y = safe_top + 36`, sine float ±5 px (2.2 Hz).
  - Middle (y 340..840): open clear view of the diorama (reserved for v1.1 character select).
  - Best pill (centred, `y = vh - 380`, 420x96, `StyleBoxFlat` `#1B2230` @ 0.85 alpha, `#251D2B` 3 px border, radius 20): `ui_icon_trophy.png` 34 px + `BEST MM:SS` (`--:--` when 0), `ui_icon_skull.png` 34 px + best kills, and `★ N` wins when wins > 0.
  - PLAY CTA (`y = vh - 295`, 440x120, `ui_btn_primary.png`, label 46 px, ink outline 8 px).
  - Secondary row (`y = vh - 150`, 96x96 targets, gap 36): Sound toggle (`ui_btn_sound_on/off.png`, persists `sfx_muted`, mutes AudioServer bus 0) and Guide (`ui_btn_guide.png`).
  - Guide modal: storybook card 620x740 (`ui_card_bg.png` 9-slice) over a 0.65 dim; "HOW TO PLAY" + 4 rows (Move / Auto-Attack / Landmarks / Goal: survive 3:00) + "GOT IT" 340x104 (`ui_btn_secondary.png`).
- **Play HUD (CanvasLayer, built in code)**: rounded XP bar 720x30 at safe_top (`#251D2B` 4 px outline, `#222938` track, `#68E6FF` fill, radius 12) with a bold "XP" label on the left edge, LV gem icon 42x42 + bold outlined "LV N" label, timer 46 px centre with 7 px `#251D2B` outline, kill skull icon 42x42 + bold outlined kill count, stone pause button 96x96 top-right (`ui_btn_pause.png`), subtle twilight vignette (alpha 0.22) behind the HUD, player HP bar 80x18 above the head (NinePatchRect, `ui_hp_bar` frame 0 + emerald `#57D76B` fill 72x12, hidden at 0 HP and in MENU), enemy HP bar 52x10 above the enemy once damaged (`ui_hp_bar` frame 0 + crimson `#EB4B59` fill 46x6), floating joystick drawn with `ui_joystick_base.png` (240x240, hollow ring) + `ui_joystick_knob.png` (96x96) (see section 3), off-screen landmark arrows (40 px icons clamped 44 px from side edges).
- **Level-up / TREASURE! overlay**: dim 0.78, title 56 px + subtitle, 3 stacked cards `(vw-80) x 200` drawn with `ui_card_bg.png` as a 9-slice `StyleBoxTexture` (margins L/R 64, T/B 56); each card = upgrade name 28 px bold + description 22 px + `Lv n/max` 20 px, ink-outlined `#251D2B`.
- **Pause overlay**: "PAUSED" + stats; `RESUME` 440x120 (`ui_btn_primary.png`), `RETRY` and `MAIN MENU` 340x104 (`ui_btn_secondary.png`), Sound toggle 96x96.
- **Game Over / Win overlays**: title + stats, golden `NEW BEST!` badge when `new_best_time` or `new_best_kills`, `RETRY` / `PLAY AGAIN` 420x112 (`ui_btn_primary.png`) + `MAIN MENU` 340x104 (`ui_btn_secondary.png`).
- **Screens**: MainMenu -> Play -> LevelUp (also from chest) -> Pause -> GameOver / Win -> RETRY (straight to Play) or MAIN MENU.
- **Local save (`scripts/save_data.gd` -> `user://save.cfg`)**: `[records] best_time` (<= 180), `best_kills`, `wins`; `[settings] sfx_muted` (applied to AudioServer bus 0 at boot). `record_run(time_s, kills, won)` returns `{new_best_time, new_best_kills}`; harness runs (`--autoplay`, `--selftest`, `--shot*`, `--noinput`) never write the file.

## 9. Juice list
In: hit flash, damage flash on player, gem streak pitch (sfx_pickup +0.035/gem within 0.45 s, clamped 1.00-1.38, S9), chest/shrine glow, music ducking on pause/level-up. Planned: screen shake on hurt, level-up flash, shrine orb pulse.

## 10. Audio list
Wired in S9 (`scripts/sfx_player.gd`, child node `Main/Audio`, `process_mode = ALWAYS` so SFX and ducked BGM keep playing while the tree is paused; 12-player round-robin pool):
- BGM `music_run.mp3` (`AudioStreamMP3`, `loop = true`): starts on boot at -16 dB (MENU), swells to -10 dB in PLAY, ducks to -16 dB in PAUSED/LEVELUP, fades to -24 dB on WIN/GAMEOVER (10 dB/s in `_process`).
- SFX rows `sfx_*` in section 6 (all `ready`): per-SFX cooldown throttle (0.045-0.5 s) + pitch jitter + XP gem streak pitch; `sfx_levelup` also fires for chest open and shrine heal (shrine 0.92 pitch).
- Mute: `AudioServer.set_bus_mute(0, muted)` applied at boot from `SaveData.apply_mute()` and immediately on the menu/pause Sound ON/OFF toggle (`SaveData.set_muted`, persisted as `sfx_muted`).
- Verified headless: 9/9 streams load as `AudioStream` (8 `AudioStreamWAV` + 1 `AudioStreamMP3`), selftest `audio_ok=true`, `bus_mute_ok=true`, ducking PLAY -10 / PAUSED -16 / WIN -24 measured, 0 errors in `--autoplay`.

## 11. Android release notes
- Portrait only, 720x1280 base, canvas_items/expand/fractional; gl_compatibility; Linear filter (`default_texture_filter=1`).
- Back button = pause/resume (`quit_on_go_back=false`), pause on focus loss and `NOTIFICATION_APPLICATION_PAUSED`.
- Safe area: HUD top offset from `DisplayServer.get_display_safe_area()` minus window origin; joystick zone bottom 60%; all tap targets >= 96 px.
- Icons: main 192x192, adaptive fg/bg 432x432 (key shape inside the 264 px centre circle).
- Package id: `com.fikranakbar.twilightorbit` (proposed in the v1.0 proposal; earlier DEFAULT was `com.fikranakbar.dungeonorbit`); keystore not created yet.
- Back button in the menu: closes the Guide modal if open, else quits the app; in GameOver/Win it returns to the main menu.
- Export templates Android, JDK 17, Android SDK not installed on this Mac yet -> Android spike right after G3.
- Perf note for the wide arena: 60 enemies max, 120 gems max (merged), 1 floor draw call (repeating sprite) — replaces TileMapLayer for now; cull/reposition stragglers.

## 12. Out of scope / backlog
Mini-boss / boss, infinte map, water/moat tiles, second chest, ricochet/split, enemy pathfinding (they slide on pillars), second character, pixel font, TileMapLayer migration, meta-progression. (Braziers, pines, bushes, boulders, broken columns, flagstones, mushrooms, additive VFX and the 3 HUD icons moved INTO scope in v0.6.)