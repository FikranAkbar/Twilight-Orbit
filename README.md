# Twilight Orbit

A 2D top-down **survivor-like roguelite** built with **Godot 4.7.2** (GDScript, `gl_compatibility`), portrait **720x1280**, made for Android.

You play a hooded mage in a ruined twilight courtyard: one thumb drags to kite the horde, Arcane Bolts and orbiting chakrams fire on their own, and you survive **3:00** while grabbing XP gems, opening a treasure chest, charging a mana shrine and picking 1 of 3 upgrades on every level-up. The app opens on a live-diorama main menu (the real arena keeps breathing behind the logo), tracks your best run locally and lets you replay in one tap.

> Project folder / slug: `dungeon-orbit`. Game title: **Twilight Orbit** (renamed 2026-12-20, v1.0; earlier drafts called it "Dungeon Orbit").

![main menu](docs/mockups/twilight_orbit_menu.png)

| Upgrade cards (`TREASURE!`) | Gameplay (t = 18 s) |
|---|---|
| ![cards](docs/mockups/twilight_orbit_cards.png) | ![gameplay](docs/mockups/twilight_orbit_gameplay.png) |

## Status — v1.0 playable prototype (wrapper complete, desktop verified)

| Check | Result |
|---|---|
| Import + parse + 5 s headless run (`verify.sh`) | 18 `.gd` ok, exit 0, `ALL OK` |
| State machine `--selftest` | `menu_ok=true`, `menu_play_ok=true`, `pause_held=true`, `resumed_ok=true`, `win_overlay state=5` |
| Full bot run `--autoplay` (~180 s real time) | `win time=180.0 kills=409 level=21`, 0 errors |
| Stationary run (no input) | `game over time=30.5` (dies before 0:45) |
| Screenshots 720x1280 | main menu (live diorama), storybook upgrade cards, gameplay |

Honest gaps: **no Android export yet** (export templates 4.7.2, JDK 17 and the Android SDK are not installed on the build Mac). All gameplay HUD/UI art is hand-drawn since S8b — floating joystick (`ui_joystick_base`, `ui_joystick_knob`) and 9-slice HP bars (`ui_hp_bar`, player emerald / enemy crimson). Audio is in since S9: 8 SFX WAV + `music_run.mp3` loop through `scripts/sfx_player.gd`, sound toggle persists `sfx_muted` and mutes the master bus.

## What is in v1.0

- **Live-diorama main menu** (`State.MENU`): the real arena at the Rune Plaza stays alive behind the UI; the mage idles at the plaza with 3 showcase orbit blades + the glowing OrbitRing; logo (sine float), Best pill (trophy + best time + skull + best kills + wins), `PLAY` 440x120, 96x96 sound toggle, 96x96 Guide button with a "HOW TO PLAY" modal, 0.20 s fade into the run.
- **Local save** (`scripts/save_data.gd` → `user://save.cfg`): `best_time`, `best_kills`, `wins`, `sfx_muted`; a golden `NEW BEST!` badge on the end screen; bots/harness runs never write the file.
- **Rebrand**: title `Twilight Orbit` in `project.godot`, docs and README.
- **Storybook UI**: pause overlay (RESUME / RETRY / MAIN MENU / sound), end screens (RETRY / MAIN MENU / NEW BEST), and upgrade cards drawn on the carved `ui_card_bg` 9-slice (name + description + Lv n/max).
- **Android back button**: menu closes the guide or quits; Play pauses; Pause resumes; Game Over / Win returns to the menu.

## Gameplay

- **Move:** floating virtual joystick (touch down anywhere in the lower 60% of the screen, drag up to 90 px). Desktop: WASD / arrows; mouse emulates touch.
- **Attack:** none to press — Arcane Bolt auto-aims the nearest enemy within 620 px (0.55 s interval, 20 dmg, blocked by pillars and cliffs). Orbit blades circle at radius 155 px (2.6 rad/s, 25 dmg, hit an enemy once per pass).
- **XP:** kills drop gems (emerald < 4 XP, cyan >= 4 XP); they magnet in within 160 px. Floor cap 120 gems (oldest merges).
- **Level-up:** pauses the run and offers 3 of 9 upgrades:

  | id | Name | Effect | Max |
  |---|---|---|---|
  | `damage_up` | ARCANE BOLT | +8 damage per bolt | 5 |
  | `fire_rate_up` | FIRE RATE | -15% time between bolts | 5 |
  | `multi_shot` | MULTI-SHOT | +1 bolt per shot (7 deg spread) | 4 |
  | `pierce` | PIERCE | Bolts pierce +1 enemy | 3 |
  | `orbit_blade` | ORBIT BLADE | +1 blade circling you | 3 |
  | `orbit_damage` | SHARP BLADES | +10 blade damage | 4 |
  | `move_speed` | SWIFTNESS | +40 move speed | 4 |
  | `max_hp` | VITALITY | +20 max HP, heal 20 | 5 |
  | `magnet` | XP MAGNET | +40 gem magnet radius | 3 |

- **Enemies** (spawn off-camera, interval ramps 1.0 s -> 0.35 s, cap 60 alive): **Slime** from 0:00 (30 HP, 115 px/s, 8 dmg), **Imp** from 0:20 (45 HP, 230 px/s, 10 dmg), **Skeleton** from 1:00 (120 HP, 100 px/s, 16 dmg). Contact damage has a 0.7 s cooldown per enemy.
- **World:** 2880x2880 courtyard, 48 px walls, Camera2D zoom 1.25 (576x1024 world px visible), Y-sorted world. 8 rune pillars (kiting cover, solid), rune plaza spawn at (1440, 1440).
- **Landmarks** (screen-edge arrows point to them while unused): **Treasure Chest** (520, 2200) gives a free 3-card upgrade; **Mana Shrine** (2180, 640) heals +30 HP after standing inside its 120 px radius for 1.2 s.
- **Win / lose:** survive 3:00 -> win; HP <= 0 -> game over.

## Art — "Twilight Storybook v2" hand-drawn pack

Hand-drawn storybook look: deep umber-indigo ink outlines (`#251D2B`), matte cel-shading, twilight meadow floor (512 world px, 4-way seamless), dusk-ochre cliff bands with mossy grass lip (128x72 world px), turquoise runes, warm gold treasures, additive cyan/gold VFX.

**41 PNGs** sliced from 8 hand-drawn sheets (`art/twilight_v2/raw/*.jpg`) by `art/twilight_v2/extract_v2.py` (world sheets), `extract_ui.py` (menu/UI sheet) and `extract_ui_s8b.py` (joystick + HP bar sheet): 21 sprites, 2 tiles, 14 UI, 4 VFX, listed in `art/twilight_v2/manifest.json`. 2x-retina sprites displayed at `scale 0.5`, `default_texture_filter = Linear`; 1-4 drawn frames per animation plus 60 fps procedural motion (idle/run swap, `flip_h`, lean, hop bob, hit squash, blade spin, gem hover, additive orbit ring).

Older packs are kept for reference only: `art/twilight_storybook/` (v1 storybook cutouts), `art/hd2d/` (HD 2D illustrated), `art/placeholder/` (16 px placeholder set).

![corner of the world](docs/mockups/twilight_v2_corner.png)

## Run it

Requires **Godot 4.7.2 stable**.

```bash
# editor: open the folder and press F5 (boots into the main menu), or:
/Applications/Godot.app/Contents/MacOS/Godot --path ~/Projects/games/dungeon-orbit --resolution 720x1280

# automated gates (arguments after "--")
G=/Applications/Godot.app/Contents/MacOS/Godot; P=~/Projects/games/dungeon-orbit
bash ~/.hermes/profiles/godot/skills/game-dev/godot-2d-android/scripts/verify.sh "$P" 300   # import + parse + 5 s headless (boots into the menu)
$G --headless --path "$P" --quit-after 900   -- --selftest     # MENU -> PLAY -> pause -> resume -> win state machine
$G --headless --path "$P" --quit-after 40000 -- --autoplay     # full-run bot, quits itself at win / game over
$G --headless --path "$P" --quit-after 30000                   # stationary player -> should die before 0:45
$G --path "$P" --resolution 720x1280 -- --shotmenu=/ABS/menu.png
$G --path "$P" --resolution 720x1280 -- --autoplay --shot=/ABS/shot.png --shottime=18
$G --path "$P" --resolution 720x1280 -- --autoplay --shotlevelup=/ABS/cards.png
```

Godot exits 0 even on script errors, so always read the output. Headless cannot render screenshots. Test-harness flags live in `scripts/main.gd`: `--autoplay`, `--selftest`, `--dbg`, `--noinput`, `--shot=<png> --shottime=<s>`, `--shotlevelup=<png>`, `--shotmenu=<png>`. Every flag except `--shotmenu=` (and `--selftest`, which walks MENU -> PLAY itself) boots straight into PLAY.

## Repository layout

```
project.godot            Godot 4.7.2 project (720x1280 portrait, gl_compatibility, Linear filter, name "Twilight Orbit")
scenes/                  main.tscn + gameplay/{player,enemy,projectile,orbit_blade,xp_gem,pillar,landmark}.tscn + ui/hud.tscn
scripts/                 main, player, enemy, projectile, orbit_blade, xp_gem, hud, joystick, arena, world_layout,
                         landmark, pillar, indicator_layer, upgrades, balance.gd (all tuning numbers), save_data.gd (user://save.cfg)
assets/                  sprites/ tiles/ ui/ vfx/ audio/ — build copies of the staged art in art/
art/                     asset packs: twilight_v2/ (current: raw sheets, extract_v2.py, extract_ui.py, manifest.json,
                         sprites/tiles/ui/vfx), earlier packs, reference/ concept images
docs/                    GDD, CONCEPT, DECISIONS, CHANGELOG, BACKLOG, RUN, HANDOFF_SPEC, proposals, mockups, progress.html
```

## Docs

- [`docs/GDD.md`](docs/GDD.md) — game design document (v0.7: title, states incl. MENU, UI flow/save, numbers, world, asset table)
- [`docs/CONCEPT.md`](docs/CONCEPT.md) — one-page concept
- [`docs/DECISIONS.md`](docs/DECISIONS.md) — append-only log of every design decision
- [`docs/CHANGELOG.md`](docs/CHANGELOG.md) — version history with the real verification output of each build
- [`docs/BACKLOG.md`](docs/BACKLOG.md) — slices done / open
- [`docs/RUN.md`](docs/RUN.md) — every command (run, verify, re-slice art, screenshots)
- [`docs/HANDOFF_SPEC.md`](docs/HANDOFF_SPEC.md) — lanes, invariants, asset pack contract, verification gate
- [`docs/progress.html`](docs/progress.html) — visual progress board
- [`docs/proposals/`](docs/proposals/) — design and art proposals

## Roadmap

1. ~~v1.0 wrapper~~ done: rebrand, live-diorama main menu, local save, storybook UI.
2. **Android export (next)** — export templates 4.7.2 + JDK 17 + Android SDK, debug APK (`com.fikranakbar.twilightorbit`), test on a physical phone (touch feel, safe area, FPS).
3. ~~UI textures~~ done in S8b (2026-12-20): `ui_joystick_base` 256x256, `ui_joystick_knob` 128x128, `ui_hp_bar` 320x36 wired into the joystick and HP bars.
4. **v1.1 content (parked)** — character #2 in the menu showcase, ranged enemy, exotic weapons (chain lightning, boomerang rune, frost nova), mini-boss, second chest, meta-progression.

## How it is built

Two AI lanes work on the same project:

- **Antigravity (Gemini)** — ideas, visual brainstorming, and **all asset generation** (art, style packs, audio), delivered as proposals in `docs/proposals/` and staged packs in `art/<pack>/` with a `manifest.json`.
- **Hermes (`godot` profile, DeepSeek)** — build lane: docs first, integrates packs (`assets/`, scale / `hframes` / filter / animation code), writes scenes and scripts, runs every headless check and screenshot, records the output in `docs/CHANGELOG.md`.

Rules that keep it from breaking are in `docs/HANDOFF_SPEC.md`.
