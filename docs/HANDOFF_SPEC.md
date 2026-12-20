# Handoff spec — rules for any other agent (Antigravity / Gemini) touching Twilight Orbit (folder `dungeon-orbit`)

Written 2026-12-19 by the Hermes profile `godot` (DeepSeek build); v0.9 revision = **Rombak Total v2** (hand-drawn Twilight Storybook pack sliced from `art/twilight_v2/raw/*.jpg`, camera zoom 1.25, Y-sorted world + props, additive VFX, storybook HUD). v0.8 swapped the pack to Twilight Storybook Ruins (`art/twilight_storybook/`, zero-code drop-in). v0.7 made the asset contract pack-based (style-agnostic) and fixed the working split: Antigravity = ideas + asset generation, Hermes = build-lane integration. v0.6 adopted the HD 2D Illustrated contract (now a reference pack, kept in `art/hd2d/`).
The Godot project at `~/Projects/games/dungeon-orbit/` is the single source of truth. State after Rombak Total v2:
`verify.sh` -> all scripts `ok`, headless exit 0, `ALL OK`; full `--autoplay` -> `win time=180.0`; `--selftest` green; 720x1280 screenshot re-shot on the v2 pack.

## 1. Two lanes — who may write what

| Lane | Owner | Files |
|---|---|---|
| **Build (do NOT edit)** | Hermes `godot` | `project.godot`, `scenes/**`, `scripts/**`, `assets/**/*.png`, `docs/GDD.md`, `docs/CONCEPT.md`, `docs/BACKLOG.md`, `docs/CHANGELOG.md`, `docs/DECISIONS.md`, `docs/RUN.md`, `docs/HANDOFF_SPEC.md` |
| **Proposals (new files OK)** | Antigravity | `docs/proposals/*.md` (design, balancing, art-direction, content ideas), `docs/proposals/*.json` |
| **Assets: generation + visual brainstorm** | Antigravity (only) | every generated asset: sprites, tiles, UI, SFX, music, style explorations and style changes. Drop staged packs into `art/<pack>/` with `manifest.json` (+ generators/sources next to it) and reference sheets into `art/reference/`. Hermes does **not** generate art or audio anymore — it only integrates what lands here. |
| **Never touch** | anyone | `.godot/` (cache), `build/`, `*.keystore`, `export_presets.cfg`, `art/.gdignore`, `docs/.gdignore` |

Working split (agreed 2026-12-19): **Antigravity = ideas + all asset generation** (images, style explorations, sprites, tiles, UI, SFX, music)
using its own image/audio models; **Hermes = build-lane execution only** — placing assets, updating scale/hframes/filter/animations,
writing or editing scripts, docs (GDD/DECISIONS/CHANGELOG/BACKLOG/RUN), verification and screenshots. A new style is just a new pack:
Antigravity stages `art/<pack>/...` + `manifest.json`, Hermes runs the migration SOP in section 3.1.
Code changes to `scripts/**` / `scenes/**` only happen after the mechanic is written into `docs/GDD.md` first, and any code change must pass section 5.

## 2. Hard invariants (changing any of these breaks the build)

- Engine: **Godot 4.7.2 stable**, `gl_compatibility`, **`textures/canvas_textures/default_texture_filter=1` (Linear — 2x retina art at scale 0.5; explicit key under `[rendering]`, do NOT set it to Nearest)**, `emulate_touch_from_mouse=true`, `quit_on_go_back=false`. Do not edit `project.godot` (only Hermes does, on an approved contract change).
- Orientation / viewport: **portrait 720x1280**, stretch `canvas_items` / `expand` / `fractional`. One orientation only.
- Title / identity: **Twilight Orbit** (`application/config/name`, renamed 2026-12-20 from the v0.3 DEFAULT); project folder slug **`dungeon-orbit`** stays; proposed Android package id `com.fikranakbar.twilightorbit`; local save `user://save.cfg` via `scripts/save_data.gd` (`best_time`, `best_kills`, `wins`, `sfx_muted`).
- World: **2880x2880 world px**, outer wall **48 px** thick (playable 48..2832), **Camera2D zoom 1.25** -> visible 576x1024. Layout in `scripts/world_layout.gd` (plaza 1440,1440; 8 pillars; chest 520,2200; shrine 2180,640).
- Art contract (pack-based, current pack = Twilight Storybook v2): **2x retina PNGs** in world space at `scale = 0.5` by default (per-row scales 0.45-0.65 for props/items/VFX are listed in GDD §6 and `art/twilight_v2/manifest.json`), full 32-bit RGBA with smooth alpha edges, **no colour cap**, horizontal strip layout (`hframes`), **Linear filter**.
- Sources/generators live in `art/twilight_v2/`: `raw/*.jpg` (7 hand-drawn sheets), `extract_v2.py` (slicer + white/black cutout + seamless tile pass), `extract_ui.py` (8 UI/logo PNGs from `raw/sheet_main_menu_ui.jpg`), `extract_ui_s8b.py` (3 UI PNGs from `raw/sheet_ui_s8b.jpg`: joystick base/knob + hp bar), `manifest.json` (41 assets), staged PNGs in `art/twilight_v2/{sprites,tiles,ui,vfx}/`; `assets/**/*.png` are build copies. Previous packs `art/twilight_storybook/`, `art/hd2d/`, `art/placeholder/` are kept for reference only and are not referenced by any scene.
- Balance numbers live **only** in `scripts/balance.gd` and must match `docs/GDD.md` section 7 (change the GDD first).
- Upgrades: 9 ids in `scripts/upgrades.gd` — `damage_up, fire_rate_up, multi_shot, pierce, orbit_blade, orbit_damage, move_speed, max_hp, magnet`. A new upgrade = new GDD section 7 row first.
- Folder layout is fixed; no parallel folders, no renamed files, no second `project.godot`.
- Touch only: no keyboard-only mechanic may reach Android; all tap targets >= 96 px at 720 wide.
- Docs are English; chat with the user is Indonesian.

## 3. Asset contract — pack drop-in (style-agnostic; current pack = Twilight Storybook v2 in `art/twilight_v2/`)

A **pack** = a folder `art/<pack>/` holding `manifest.json`, per-file sources/generators, and the rendered PNGs in `art/<pack>/sprites/`
and `art/<pack>/tiles/` (extra dirs: `ui/`, `vfx/`; audio: `art/<pack>/sfx/`, `art/<pack>/music/`). `manifest.json` is the source of truth for the migration:

```json
{
  "style": "hd2d | pixel | other-short-label",
  "screen_filter": "linear | nearest",
  "world_scale": 0.5,
  "assets": [
    {"id": "player_idle", "file": "sprites/player_idle.png", "frame_w": 192, "frame_h": 240,
     "frames": 6, "sheet_w": 1152, "sheet_h": 240, "fps": 10, "motion": "loop | still | spin | decal",
     "seamless": "none | x | 4way", "world_px": "96x120", "notes": "eye blink frame 4"}
  ]
}
```

Rules for every pack: asset **ids and target paths stay the ones in GDD section 6** (a new style replaces the same 17 ids; adding an id is a
GDD change first); one horizontal strip per sheet (`hframes` = `frames`, `sheet_w == frame_w * frames`, `sheet_h == frame_h`); full RGBA with
transparent background; `fps` and `motion` are mandatory so Hermes knows what to animate; tiles declare `seamless`; if a frame size, collider
radius or fps changes versus the current pack, say so in the manifest notes (Hermes updates GDD §6/§7 + code to match).

### 3.1 Migration SOP — what Hermes does when a new pack lands

1. Read `docs/proposals/*.md` + `art/<pack>/manifest.json`; check every id against GDD §6.
2. Docs first: `docs/DECISIONS.md` (override + why), `docs/GDD.md` §4 (style/filter/scale) + §6 (rows: frame px, frames, fps/motion, world px, status), `docs/HANDOFF_SPEC.md` §2/§3.
3. Probe the staged files (no code yet): `sips -g pixelWidth -g pixelHeight -g hasAlpha art/<pack>/sprites/<id>.png` must equal `sheet_w x sheet_h` and `hasAlpha: yes`; for tile/alpha sanity open the sheet with vision (no solid colour box).
4. Copy: `cp art/<pack>/sprites/*.png assets/sprites/` and `cp art/<pack>/tiles/*.png assets/tiles/` (audio: `assets/audio/sfx|music/`).
5. Engine setting: `project.godot` `textures/canvas_textures/default_texture_filter` = `linear -> 1`, `nearest -> 0` (only Hermes edits this file).
6. Scenes: `Sprite2D.scale` = `world_scale` on player/enemy/projectile/orbit_blade/xp_gem/pillar/landmark; `hframes` per row; `arena.gd` tile `region_rect` = `size / world_scale` (floor repeat + 4 wall bands); `world_layout.gd` `PLAZA_SCALE`; `indicator_layer.gd` draw px; pillar sprite y offset so the base sits at the collider bottom (+24).
7. Animation code when `fps`/`motion` changed: player idle/run swap + flip_h + lean + breathing, enemy loop fps + flip_h + tilt + 0.10 s hit squash, projectile flicker frame, orbit blade spin, gem hover — all keyed off `balance.gd` / manifest numbers.
8. Verify: section 5 gate (`verify.sh`, `--selftest`, `--autoplay`, screenshots 720x1280), refresh `docs/progress.html` + `docs/CHANGELOG.md` + `docs/BACKLOG.md`, report outputs.

### 3.2 Current pack: Twilight Storybook v2 (`art/twilight_v2/`, 2x retina, `screen_filter linear`, 41 PNGs)

Sliced from 6 hand-drawn sheets (`art/twilight_v2/raw/*.jpg`) by `art/twilight_v2/extract_v2.py`; `art/twilight_v2/manifest.json` is the
per-file source of truth (frame px, frames, sheet px, fps, motion, seamless, world_px, notes). Full row table = `docs/GDD.md` §6.
**Replace the staged PNG in `art/twilight_v2/<dir>/` (same path, same frame size, same frame count, same strip layout) and Hermes copies it
into `assets/`** — no code change is needed as long as the GDD §6 row is honoured.
Reference art: `art/reference/storybook_twilight_mockup.jpg`; proposal: `docs/proposals/rombak_total_v2_twilight_storybook.md`.

| group | ids | notes |
|---|---|---|
| characters | `player_idle` 220x260 1f, `player_run` 880x260 4f (220x260/frame), `enemy_slime` 180x180 2f, `enemy_imp` 180x180 2f, `enemy_skeleton` 240x240 2f | 1-4 drawn frames + 60 fps procedural motion (breathing, hop bob, elastic squash, sway); feet bottom-aligned on the frame (player_run: feet row 257, hood centre x=110) |
| landmarks | `landmark_pillar` 240x340, `landmark_plaza` 560x420, `landmark_chest` 220x220 2f, `landmark_shrine` 220x260 2f | base/feet at the bottom of the frame; chest frame 0 closed / 1 open, shrine frame 0 active / 1 spent |
| props | `prop_pine_tree` 260x320, `prop_bush` 200x180, `prop_broken_column` 160x220, `prop_boulder` 200x160, `prop_brazier` 140x200, `prop_flagstones` 240x160, `prop_mushrooms` 140x120 | tall props y-sorted, flagstones/mushrooms are decals |
| tiles | `tile_floor` 1024x1024 (512 world px, 4-way seamless), `tile_wall` 256x144 (128x72 world px, horizontal seamless, grass lip on top) | tiles are opaque (wall has transparent above the grass lip) |
| vfx | `projectile_bolt` 128x220 (drawn pointing UP), `orbit_ring` 480x480, `glow_gold` 256x256, `glow_cyan` 256x256 | RGB on black, rendered with `CanvasItemMaterial` `BLEND_MODE_ADD` |
| ui | `ui_icon_gem` 96x96, `ui_icon_skull` 96x96, `ui_btn_pause` 96x96, `ui_logo_twilight_orbit` 640x240, `ui_btn_primary` 440x120, `ui_btn_secondary` 340x104, `ui_card_bg` 640x200, `ui_btn_sound_on` 96x96, `ui_btn_sound_off` 96x96, `ui_btn_guide` 96x96, `ui_icon_trophy` 64x64 | HUD draws the 3 icons at 42 / 42 / 96 px; menu draws the logo 560 px wide, trophy 34 px; buttons drawn at their native px (primary 440x120 / 420x112, secondary 340x104); `ui_card_bg` is a 9-slice `StyleBoxTexture` with margins L/R 64, T/B 56 |
| items | `orbit_blade` 128x128, `xp_gem` 72x96, `xp_gem_cyan` 72x96, `indicator_chest` 96x96, `indicator_shrine` 96x96, `shadow_soft` 128x64 | blade hub hole is transparent; indicators drawn at 40 px on the HUD |

Style pillars for new art (from `docs/proposals/art_pack_twilight_storybook.md` + `docs/proposals/art_direction_hd2d_overhaul.md`): hand-drawn
2D storybook / ligne claire, warm deep umber-indigo ink outline (`#251D2B`), matte 2–3 tone flat cel-shading (no glossy plastic gradients),
cool-twilight teal meadow (`tile_floor`) and dusk-ochre earthen cliff with mossy grass lip (`tile_wall`), glowing turquoise runes, warm gold
accents, cool-twilight contact shadows, colour-coded enemies (purple slime, crimson imp, ivory skeleton), transparent background (sprites),
2x retina density. Tiles are full-bleed opaque.

Making / updating a drop-in:
1. For the v2 hand-drawn pack: replace the raw sheet in `art/twilight_v2/raw/` (same grid layout) or edit `art/twilight_v2/extract_v2.py`; re-run the slicer (command in `docs/RUN.md`), which rewrites `art/twilight_v2/{sprites,tiles,ui,vfx}/*.png` + `manifest.json` + `preview_cutouts.png`.
2. Check the cutouts on `art/twilight_v2/preview_cutouts.png` (dark teal background): no white halo, no leftover white box, interior whites intact.
3. Dimension + alpha check: `sips -g pixelWidth -g pixelHeight -g hasAlpha <png>` must equal `sheet_w x sheet_h` from the manifest and `hasAlpha: yes`; no solid background box (corner pixels transparent).
4. Hermes copies staged -> `assets/`, runs `build/import` (`--import` via `verify.sh`) and the gate in section 5.

Forbidden asset moves: opaque or solid-colour background, jagged/aliased edges, frame sizes that differ inside one sheet, vertical or packed
sheet layouts (must be a single horizontal strip with `hframes`), filenames with uppercase or spaces, baking text into sprites (use `Label`),
changing a row's frame size or frame count without updating GDD section 6 + the scene `hframes`.

All GDD section 6 rows are `ready` as of S8b (2026-12-20): `ui_joystick_base.png` 256x256, `ui_joystick_knob.png` 128x128, `ui_hp_bar.png` 320x36 (2 frames 160x36) sliced from `raw/sheet_ui_s8b.jpg` by `art/twilight_v2/extract_ui_s8b.py` -> `assets/ui/`. Audio pack `art/audio_drop/` (manifest.json + build_sfx.py, 8 `sfx_*.wav` 44.1 kHz/16-bit/mono + `music_run.mp3` 48 kHz stereo 179.64 s) is integrated -> `assets/audio/sfx/` + `assets/audio/music/` (S9 done).
Previous packs (`art/twilight_storybook/` Twilight Storybook Ruins, `art/hd2d/` HD 2D Illustrated, `art/placeholder/` 16 px pixel placeholders) are superseded, kept for reference only, not referenced by scenes.

## 4. Code & scene contract (only for changes Hermes approved after a GDD update)

Node names / paths that scripts depend on — never rename:

| scene | nodes (script touches) |
|---|---|
| `scenes/main.tscn` | `Main` (process_mode 3 = ALWAYS, `scripts/main.gd`) -> `Arena` (mode 1, `scripts/arena.gd`: floor, wall bands, plaza, decals), `YSortWorld` (mode 1, `y_sort_enabled = true`: pillars, player, enemies, landmarks, tall props), `Projectiles`, `Gems` (mode 1), `HUD` (instance of `scenes/ui/hud.tscn`), `Audio` (mode 3 = ALWAYS, `scripts/sfx_player.gd`: BGM `AudioStreamMP3` loop + 12 pooled `AudioStreamPlayer`s built in code) |
| `scenes/gameplay/player.tscn` | `CollisionShape2D` (r 36), `Shadow`, `Sprite` (scale 0.5, 1 frame idle / 4 frames run, y -48, texture + hframes swapped idle<->run), `HpBack`, `HpFill` (NinePatchRect, `AtlasTexture` of `ui_hp_bar.png` f0/f1, margins 14/14/6/6, offsets 80x18 at y -128..-110 and 72x12 at y -125..-113, `modulate #57D76B`; `size.x` is the HP bar, fill hidden at 0 HP), `OrbitPivot` (children: `OrbitRing` + blades, created in code), `Camera` (zoom 1.25, smoothing on, speed 8) |
| `scenes/gameplay/enemy.tscn` | `CollisionShape2D` (radius set from `balance.gd` cfg), `Sprite` (scale 0.5, hframes 2, texture from cfg, y -24 slime/imp or -40 skeleton); `Shadow`, `HpBack`/`HpFill` created in `enemy.gd` at runtime (NinePatchRect 52x10 / 46x6, shared static `AtlasTexture` of `ui_hp_bar.png` f0/f1, margins 12/12/0/0, fill `modulate #EB4B59`; hidden until damaged and at hp <= 0) |
| `scenes/gameplay/projectile.tscn` | `CollisionShape2D` (r 16), `Sprite` (scale 0.45, `assets/vfx/projectile_bolt.png`, `CanvasItemMaterial` BLEND_MODE_ADD) |
| `scenes/gameplay/orbit_blade.tscn` | `CollisionShape2D` (r 24), `Sprite` (scale 0.5; node spins 11 rad/s) |
| `scenes/gameplay/xp_gem.tscn` | `Sprite` (scale 0.45, 1 frame; `xp_gem.gd` swaps to `xp_gem_cyan.png` at 1.15x for xp >= 4) |
| `scenes/gameplay/pillar.tscn` | `StaticBody2D` + `CollisionShape2D` (r 24) + `Shadow` + `Sprite` (scale 0.55, y -68) |
| `scenes/gameplay/landmark.tscn` | `Sprite` (scale 0.5, hframes 2; texture, y offset (-30 chest / -40 shrine) + `Glow` child set by `setup(kind, player)` after `add_child`) |
| `scenes/ui/hud.tscn` | only a `CanvasLayer` + `scripts/hud.gd`; everything else is built in code |

Groups: `enemies` (each enemy), `gems` (each XP gem), `solids` (wall bodies + pillars).
Collision layers: player body layer 1 mask 4; enemies layer 2 mask 4; walls/pillars layer 4 mask 0; projectile Area2D layer 0 mask 6 (enemy 2 | solid 4); orbit blade Area2D layer 0 mask 2.

Signals: `player.died`; `enemy.died(pos, xp)`; `xp_gem.collected(amount)`; `landmark.used(kind)`; `hud.move_changed(vec)`, `hud.pause_pressed`, `hud.resume_pressed`, `hud.retry_pressed`, `hud.menu_pressed`, `hud.play_pressed`, `hud.sound_toggled(muted)`, `hud.upgrade_chosen(id)`; `TouchJoystick.moved(vec)`.
HUD API used by main: `set_time(t)`, `set_kills(n)`, `set_level(l)`, `set_xp(ratio)`, `set_indicators(targets, cam_center, cam_zoom)`, `show_menu(records, muted)` (records = `{best_time, best_kills, wins}`), `hide_menu()`, `show_gameplay_hud(on)` (top bar + joystick + indicator + pause button), `is_guide_open()`, `close_guide() -> bool`, `show_upgrade(options, title = "LEVEL UP" | "TREASURE!")`, `show_pause(t, k, l, muted)`, `show_game_over(t, k, l, new_best)`, `show_win(t, k, l, new_best)`, `hide_overlay()`.
Main states: `enum State { MENU, PLAY, PAUSED, LEVELUP, GAMEOVER, WIN }` (MENU = 0); tree is paused with `get_tree().paused = true` for PAUSED/LEVELUP/GAMEOVER/WIN only — MENU runs unpaused so the diorama animates. Boot: MENU by default, PLAY when any harness flag is present. `player.set_menu_showcase(true|false)` parks the mage at the plaza with 3 showcase blades + OrbitRing and disables input/auto-fire. RETRY reloads with `get_tree().set_meta("auto_start_play", true)`; MAIN MENU reloads without it; `scripts/save_data.gd` (static helper, `user://save.cfg`) holds records/settings and never writes in harness runs.
Pause rule: `main`, `HUD` (and the joystick/overlay inside it) and `Audio` stay `PROCESS_MODE_ALWAYS`; gameplay containers/instances are `PROCESS_MODE_PAUSABLE` (children of an ALWAYS node inherit ALWAYS, so this must be set explicitly).
Audio rule: all SFX go through `Main/Audio` (`scripts/sfx_player.gd`) via `audio.play(id, pitch_override = 0.0)`; `main.gd` calls `audio.set_state("MENU"|"PLAY"|"PAUSED"|"LEVELUP"|"WIN"|"GAMEOVER")` on every state change (BGM ducking -16/-10/-16/-16/-24/-24 dB, 10 dB/s). SFX ids: `shoot`, `hit`, `orb_hit`, `hurt`, `pickup`, `levelup`, `win`, `gameover`; per-SFX cooldown throttle + pitch jitter live in `CFG`, `pickup` uses the gem-streak pitch (1.00..1.38, +0.035 per gem within 0.45 s). New gameplay scripts must call `get_tree().current_scene.get_node_or_null("Audio")` — never create a second audio node or autoload. `_exit_tree` stops players and `OS.delay_msec(250)` so quit/reload prints no "resources still in use at exit".

GDScript conventions in this project: tabs, typed where it does not fight dynamic property access (`var p = Scene.instantiate()` untyped,
`body.call("take_damage", d)`, `player.call("heal", n)`); `@onready` node refs; `preload` constants at the top; `snake_case.gd`
matching the node; InputMap actions (`move_left/move_right/move_up/move_down/pause`) are added at runtime in `main._setup_input()` — do not
add them to `project.godot`.
Harness flags in `main.gd` (args after `--`): `--autoplay`, `--selftest`, `--dbg`, `--shot=<png> --shottime=<s>`, `--shotlevelup=<png>`, **`--shotmenu=<png>`** (boots in MENU, waits 0.8 s, saves the screenshot, quits), `--noinput` (plain PLAY start). Every flag except `--shotmenu=` boots straight into PLAY. They must keep working.

## 5. Verification gate — nothing counts as done without these outputs

Run from anywhere, `G=/Applications/Godot.app/Contents/MacOS/Godot`, `P=~/Projects/games/dungeon-orbit`:

| Check | Command | Pass |
|---|---|---|
| import + parse + 5 s headless run | `bash ~/.hermes/profiles/godot/skills/game-dev/godot-2d-android/scripts/verify.sh ~/Projects/games/dungeon-orbit 300` | every script `ok`, `ALL OK`, no `SCRIPT ERROR` / `Parse Error` / `ERROR:` lines |
| menu->play + pause/resume/win state machine | `$G --headless --path $P --quit-after 900 -- --selftest` | `menu_play_ok=true`, `pause_held=true`, `resumed_ok=true`, `win overlay state=5` (selftest also checks MENU boots unpaused, menu layer visible, `guide_ok=true` for open/close of the HOW TO PLAY modal, `sound_toggle_ok=true bus_mute_ok=true`, `audio_ok=true music_playing=true`, PLAY -> PLAY with showcase cleared; MAIN MENU -> MENU is the plain reload path covered by `--shotmenu`/manual runs) |
| full-run bot (about 3 min, real time; quits itself at win / game over) | `$G --headless --path $P --quit-after 40000 -- --autoplay` | `greybox: win time=180.0 ...` or a `game over` line, 0 ERROR lines |
| no-input run (stands still) | `$G --headless --path $P --quit-after 30000` | `greybox: game over ...` before 0:45 game time |
| gameplay screenshot | `$G --path $P --resolution 720x1280 -- --autoplay --shot=/ABS/file.png --shottime=12` | `err=0 size=(720, 1280)`, file read via vision and looks crisp |
| level-up / cards screenshot | `$G --path $P --resolution 720x1280 -- --autoplay --shotlevelup=/ABS/file.png` | same |
| main menu screenshot | `$G --path $P --resolution 720x1280 -- --shotmenu=/ABS/menu.png` | same; read via vision against `art/reference/twilight_orbit_menu_mockup.jpg` |
| asset pack check | `sips -g pixelWidth -g pixelHeight -g hasAlpha assets/<dir>/<id>.png` | equals `sheet_w x sheet_h` in `art/twilight_v2/manifest.json`, `hasAlpha: yes` |

Godot exits 0 even when a script throws — read the OUTPUT, never the exit code alone.
`--check-only` also exits 0 on parse errors. Headless cannot render screenshots (windowed run only).
macOS has no `timeout` binary. `--quit-after` counts frames and headless is not throttled (about 220 fps): use 40000 for the 180 s run.

## 6. Status snapshot (2026-12-20, v1.0 wrapper applied)

Title **Twilight Orbit** (`project.godot` `config/name`, docs, README; folder slug unchanged). 8 new UI PNGs sliced from
`art/twilight_v2/raw/sheet_main_menu_ui.jpg` by `art/twilight_v2/extract_ui.py` and copied to `assets/ui/`; S8b (2026-12-20) adds `ui_joystick_base` 256x256, `ui_joystick_knob` 128x128, `ui_hp_bar` 320x36 (2x160x36) from `raw/sheet_ui_s8b.jpg` by `art/twilight_v2/extract_ui_s8b.py`, wired into `scripts/joystick.gd` (`draw_texture_rect`), `scenes/gameplay/player.tscn` (NinePatchRect `HpBack`/`HpFill`) and `scripts/enemy.gd` (runtime NinePatchRects) -> 41 assets in `art/twilight_v2/manifest.json` (21 sprites, 2 tiles, 14 UI, 4 VFX). `scripts/save_data.gd` added (`user://save.cfg`: best_time,
best_kills, wins, sfx_muted). `main.gd`: `State.MENU` first, boot into the live diorama (spawner/timer off, camera offset (0,35),
`player.set_menu_showcase(true)` = 3 showcase blades + OrbitRing), PLAY 0.20 s fade, RETRY via `auto_start_play` meta, MAIN MENU via
reload, back button per state, `--shotmenu=`, `--noinput`, `record_run` gated by harness. `hud.gd`: MenuLayer (logo 560 px sine float,
Best pill, PLAY 440x120, 96x96 sound toggle + guide, HOW TO PLAY modal), storybook pause/end overlays (`ui_btn_primary`/`ui_btn_secondary`
+ sound toggle + MAIN MENU + NEW BEST badge), upgrade cards on `ui_card_bg` 9-slice (`StyleBoxTexture`, margins 64/56), gameplay HUD
hidden while in MENU. S9 audio (2026-12-20): `scripts/sfx_player.gd` on `Main/Audio` (ALWAYS): BGM `music_run.mp3` loop + ducking (-16 MENU/PAUSED/LEVELUP, -10 PLAY, -24 WIN/GAMEOVER), 12-voice SFX pool, cooldown throttle, pitch jitter, gem-streak pitch, mute -> AudioServer bus 0; 9 files in `assets/audio/`. Verified: see section 5 outputs in `docs/CHANGELOG.md` v1.0 + S9 entry.

Still open:
1. Android export not set up: export templates 4.7.2, JDK 17, Android SDK missing -> S12 (package id `com.fikranakbar.twilightorbit`).
2. Audio: done in S9 — 8 SFX WAV + `music_run.mp3` loop wired through `scripts/sfx_player.gd` (`Main/Audio`), BGM ducking, 12-voice pool, cooldown throttle, gem-streak pitch, SaveData.sfx_muted -> AudioServer bus 0; 9/9 streams load (see GDD §10).
3. UI textures: done in S8b — `ui_joystick_base`, `ui_joystick_knob` (`scripts/joystick.gd` `draw_texture_rect`, resting/active alpha 0.34/0.78 and 0.42/0.92) and `ui_hp_bar` (9-slice on player + enemy, see GDD §6).
4. Layout has 1 chest (overview map shows 2); tile_floor pink patches repeat every 512 world px (subtle).
5. Optional polish from the proposals: death particle bursts, muzzle flash, character select arrows `< >` in the menu (v1.1), ranged enemy, exotic weapons (parked in `docs/proposals/main_menu_and_rebrand_twilight_orbit.md` §7).

## 7. Copy-paste prompt for Antigravity (Indonesian)

```
Kamu bekerja di project Godot 4.7.2 "Twilight Orbit" di ~/Projects/games/dungeon-orbit yang sudah dibangun dan diverifikasi
oleh Hermes. SEBELUM menyentuh apa pun, baca docs/HANDOFF_SPEC.md, docs/GDD.md, docs/CONCEPT.md, docs/BACKLOG.md.

Aturan keras:
- JANGAN edit lane Build: project.godot, scenes/**, scripts/**, assets/**/*.png, docs/GDD.md, docs/CONCEPT.md,
  docs/BACKLOG.md, docs/CHANGELOG.md, docs/DECISIONS.md, docs/RUN.md, docs/HANDOFF_SPEC.md. JANGAN sentuh .godot/, build/, *.keystore.
- Tugasmu hanya dua: (a) proposal desain/balancing/konten/art-direction sebagai file BARU di docs/proposals/*.md,
  (b) aset art pack baru di art/<pack>/ + manifest.json yang mematuhi kontrak aset di HANDOFF_SPEC.md section 3:
  PNG 2x retina, full RGBA transparan (tanpa kotak latar), strip horizontal (hframes), frame_w x frames = sheet_w,
  tampil di scale 0.5 (kecuali baris GDD §6 yang menyebut skala lain), filter Linear, tanpa batas jumlah warna, tanpa anti-alias pecah;
  tile_floor 1024x1024 seamless 4 arah, tile_wall 256x144 (horizontal seamless, bibir rumput di atas).
  Pack aktif sekarang: Twilight Storybook v2 di art/twilight_v2/ (raw sheets di raw/, slicer extract_v2.py, manifest.json,
  hasil di sprites/ tiles/ ui/ vfx/; outline tinta umber-indigo #251D2B, cel-shading flat 2-3 tone, padang twilight, tebing ochre + bibir rumput mossy).
- Jangan ubah nama file, ukuran frame, jumlah frame, layout folder, setelan project.godot, atau angka balancing di luar
  scripts/balance.gd. Ide mekanik baru ditulis di proposal dulu (GDD diupdate Hermes).
- Setelah aset di art/<pack>/ siap, jalankan cek dimensi+alpha (sips -g pixelWidth -g pixelHeight -g hasAlpha) dan
  laporkan; Hermes yang menyalin ke assets/ dan menjalankan verify.sh.
- Verifikasi memakai output nyata; jangan mengklaim "sudah jalan" tanpa output perintahnya.
- Laporkan file yang kamu buat/ubah; jangan mengubah file Build.
```

## 8. Read next
`docs/GDD.md` (v0.6, Twilight Storybook v2 asset rows, numbers, zones) -> `docs/CONCEPT.md` -> `docs/RUN.md` (commands) -> `docs/BACKLOG.md` (slices) -> `docs/DECISIONS.md` (why things are the way they are) -> `docs/proposals/rombak_total_v2_twilight_storybook.md`.