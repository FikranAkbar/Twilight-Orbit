# How to run and verify (Twilight Orbit, folder `dungeon-orbit`)

Godot 4.7.2 binary on this Mac is not on PATH: `G=/Applications/Godot.app/Contents/MacOS/Godot`, project `~/Projects/games/dungeon-orbit`.

| What | Command |
|---|---|
| Play in the editor | `$G -e --path ~/Projects/games/dungeon-orbit` then F5 (or the play button) |
| Play windowed 720x1280 without editor | `$G --path ~/Projects/games/dungeon-orbit --resolution 720x1280` |
| Full check (import + parse + headless run) | `bash ~/.hermes/profiles/godot/skills/game-dev/godot-2d-android/scripts/verify.sh ~/Projects/games/dungeon-orbit 300` |
| Headless full-run smoke test (bot dodges, opens chest/shrine, picks cards) | `$G --headless --path ~/Projects/games/dungeon-orbit --quit-after 40000 -- --autoplay` (~3 min wall; quits itself on `win time=...` / `game over ...`) |
| Headless `--quit-after` counts frames, not seconds (headless is not throttled to 60 fps) - keep the budget >= 40000 for the 180 s run.
| Menu -> Play + pause/resume/win state-machine check | `$G --headless --path ~/Projects/games/dungeon-orbit --quit-after 900 -- --selftest` (expect `menu_ok=true`, `menu_play_ok=true`, `pause_held=true`, `resumed_ok=true`, `win_overlay state=5`) |
| Screenshot of the main menu (live diorama) | `$G --path ~/Projects/games/dungeon-orbit --resolution 720x1280 -- --shotmenu=/ABS/menu.png` |
| Plain PLAY start without a bot (alias of any harness flag booting into PLAY) | `$G --headless --path ~/Projects/games/dungeon-orbit --quit-after 300 -- --noinput` (logs `play start`) |
| Screenshot of gameplay (windowed, quits after shot) | `$G --path ~/Projects/games/dungeon-orbit --resolution 720x1280 -- --autoplay --shot=/ABS/path.png --shottime=18` (18 s = mid-run with plaza + enemies; 75 s = orbit ring + mixed enemies) |
| Screenshot of the level-up / treasure cards | `$G --path ~/Projects/games/dungeon-orbit --resolution 720x1280 -- --autoplay --shotlevelup=/ABS/png.png` |
| Print off-screen indicator targets (debug) | `$G --headless --path ~/Projects/games/dungeon-orbit --quit-after 240 -- --dbg` |
| Headless no-input balance check (stands still) | `$G --headless --path ~/Projects/games/dungeon-orbit --quit-after 30000` (expect `game over time=...` before 0:45 game time) |
| Re-slice the 8 UI/logo PNGs from `raw/sheet_main_menu_ui.jpg` | `/Users/fikranakbar/.hermes/installs/90aa735833317daa/environments/bf4115123e9b4928ba124e120a5c8597/venv/bin/python3 ~/Projects/games/dungeon-orbit/art/twilight_v2/extract_ui.py` (writes `art/twilight_v2/ui/ui_{logo_twilight_orbit,btn_primary,btn_secondary,card_bg,btn_sound_on,btn_sound_off,btn_guide,icon_trophy}.png`, `preview_ui.png`, updates `manifest.json`) |
| Re-slice the S8b UI PNGs from `raw/sheet_ui_s8b.jpg` | `/Users/fikranakbar/.hermes/installs/90aa735833317daa/environments/bf4115123e9b4928ba124e120a5c8597/venv/bin/python3 ~/Projects/games/dungeon-orbit/art/twilight_v2/extract_ui_s8b.py` (writes `art/twilight_v2/ui/ui_{joystick_base,joystick_knob,hp_bar}.png`, `preview_ui_s8b.png`, updates `manifest.json`; then copy the 3 PNGs to `assets/ui/`) |
| Re-slice the v2 raw sheets into staged PNGs | `/Users/fikranakbar/.hermes/installs/90aa735833317daa/environments/bf4115123e9b4928ba124e120a5c8597/venv/bin/python3 ~/Projects/games/dungeon-orbit/art/twilight_v2/extract_v2.py` (Pillow + NumPy; writes `art/twilight_v2/{sprites,tiles,ui,vfx}/*.png`, `manifest.json`, `preview_cutouts.png`) |
| Copy staged pack assets into the game | `cd ~/Projects/games/dungeon-orbit && cp art/twilight_v2/sprites/*.png assets/sprites/ && cp art/twilight_v2/tiles/*.png assets/tiles/ && cp art/twilight_v2/ui/*.png assets/ui/ && cp art/twilight_v2/vfx/*.png assets/vfx/` then `verify.sh` (re-imports) |
| Copy the audio pack into the game | `cd ~/Projects/games/dungeon-orbit && cp art/audio_drop/sfx/*.wav assets/audio/sfx/ && cp art/audio_drop/music/music_run.mp3 assets/audio/music/` then `verify.sh` (re-imports); sanity: `afinfo art/audio_drop/sfx/*.wav art/audio_drop/music/music_run.mp3` -> 8x `1 ch, 44100 Hz, Int16`, mp3 `2 ch, 48000 Hz, 179.64 s`; headless boot log must show `audio: streams loaded 8/8 music_ok=true loop=true pool=12` |
| Check pack sheet dims + alpha | `sips -g pixelWidth -g pixelHeight -g hasAlpha ~/Projects/games/dungeon-orbit/assets/sprites/<id>.png` (must equal `art/twilight_v2/manifest.json` sheet_w x sheet_h, hasAlpha: yes) |

Desktop debug keys: WASD / arrows move, Esc pause. Mouse drag in the bottom 60% of the window works as the touch joystick (`emulate_touch_from_mouse=true`).

On the phone: main menu first (PLAY / sound toggle / guide); drag anywhere below the HUD row (y >= 320 of 1280) to spawn the joystick, release to stop; `II` top-right pauses (RESUME / RETRY / MAIN MENU + sound toggle); Android back button: menu closes the guide or quits, Play pauses, Pause resumes, GameOver/Win returns to the menu. Local save: `user://save.cfg` (`best_time`, `best_kills`, `wins`, `sfx_muted`) - harness runs never write it.

Art: Twilight Storybook v2 (hand-drawn, 2x retina PNGs at scale 0.5 or the per-row scale in GDD §6, Linear filter, `default_texture_filter=1`) — 7 raw sheets in `art/twilight_v2/raw/` (6 world sheets + `sheet_main_menu_ui.jpg`), slicers `art/twilight_v2/extract_v2.py` + `extract_ui.py`, manifest `art/twilight_v2/manifest.json`, staged PNGs in `art/twilight_v2/{sprites,tiles,ui,vfx}/`, copied into `assets/{sprites,tiles,ui,vfx}/`. Previous packs (`art/twilight_storybook/`, `art/hd2d/`, `art/placeholder/`) are superseded. Numbers live in `scripts/balance.gd` (mirrors GDD §7).
Remote: `origin` = https://github.com/FikranAkbar/Twilight-Orbit (branch `main`; `.gitignore` excludes `.godot/`, `build/`, `*.keystore`, `export_presets.cfg`, `__pycache__/`). Commit style: one commit per verified build slice, verify before commit.

Contract for other agents (Antigravity = ideas + asset generation; Hermes = build-lane integration): `docs/HANDOFF_SPEC.md` (section 3 = pack `manifest.json` schema, section 3.1 = migration SOP for a new asset pack). Current progress page: `docs/progress.html`.