# How to run and verify (Dungeon Orbit greybox)

Godot 4.7.2 binary on this Mac is not on PATH: `G=/Applications/Godot.app/Contents/MacOS/Godot`, project `~/Projects/games/dungeon-orbit`.

| What | Command |
|---|---|
| Play in the editor | `$G -e --path ~/Projects/games/dungeon-orbit` then F5 (or the play button) |
| Play windowed 720x1280 without editor | `$G --path ~/Projects/games/dungeon-orbit --resolution 720x1280` |
| Full check (import + parse + headless run) | `bash ~/.hermes/profiles/godot/skills/game-dev/godot-2d-android/scripts/verify.sh ~/Projects/games/dungeon-orbit 300` |
| Headless full-run smoke test (bot dodges, opens chest/shrine, picks cards) | `$G --headless --path ~/Projects/games/dungeon-orbit --quit-after 40000 -- --autoplay` (~3 min wall; quits itself on `win time=...` / `game over ...`) |
| Headless `--quit-after` counts frames, not seconds (headless is not throttled to 60 fps) - keep the budget >= 40000 for the 180 s run.
| Pause/resume/win state-machine check | `$G --headless --path ~/Projects/games/dungeon-orbit --quit-after 900 -- --selftest` |
| Screenshot of gameplay (windowed, quits after shot) | `$G --path ~/Projects/games/dungeon-orbit --resolution 720x1280 -- --autoplay --shot=/ABS/path.png --shottime=18` (18 s = mid-run with plaza + enemies; 75 s = orbit ring + mixed enemies) |
| Screenshot of the level-up overlay | `$G --path ~/Projects/games/dungeon-orbit --resolution 720x1280 -- --autoplay --shotlevelup=/ABS/png.png` |
| Print off-screen indicator targets (debug) | `$G --headless --path ~/Projects/games/dungeon-orbit --quit-after 240 -- --dbg` |
| Headless no-input balance check (stands still) | `$G --headless --path ~/Projects/games/dungeon-orbit --quit-after 30000` (expect `game over time=...` before 0:45 game time) |
| Re-slice the v2 raw sheets into staged PNGs | `/Users/fikranakbar/.hermes/installs/90aa735833317daa/environments/bf4115123e9b4928ba124e120a5c8597/venv/bin/python3 ~/Projects/games/dungeon-orbit/art/twilight_v2/extract_v2.py` (Pillow + NumPy; writes `art/twilight_v2/{sprites,tiles,ui,vfx}/*.png`, `manifest.json`, `preview_cutouts.png`) |
| Copy staged pack assets into the game | `cd ~/Projects/games/dungeon-orbit && cp art/twilight_v2/sprites/*.png assets/sprites/ && cp art/twilight_v2/tiles/*.png assets/tiles/ && cp art/twilight_v2/ui/*.png assets/ui/ && cp art/twilight_v2/vfx/*.png assets/vfx/` then `verify.sh` (re-imports) |
| Check pack sheet dims + alpha | `sips -g pixelWidth -g pixelHeight -g hasAlpha ~/Projects/games/dungeon-orbit/assets/sprites/<id>.png` (must equal `art/twilight_v2/manifest.json` sheet_w x sheet_h, hasAlpha: yes) |

Desktop debug keys: WASD / arrows move, Esc pause. Mouse drag in the bottom 60% of the window works as the touch joystick (`emulate_touch_from_mouse=true`).

On the phone: drag anywhere below the HUD row (y >= 320 of 1280) to spawn the joystick, release to stop; `II` top-right pauses; Android back button pauses/resumes (quits only on game-over/win screens).

Art: Twilight Storybook v2 (hand-drawn, 2x retina PNGs at scale 0.5 or the per-row scale in GDD §6, Linear filter, `default_texture_filter=1`) — 6 raw sheets in `art/twilight_v2/raw/`, slicer `art/twilight_v2/extract_v2.py`, manifest `art/twilight_v2/manifest.json`, staged PNGs in `art/twilight_v2/{sprites,tiles,ui,vfx}/`, copied into `assets/{sprites,tiles,ui,vfx}/`. Previous packs (`art/twilight_storybook/`, `art/hd2d/`, `art/placeholder/`) are superseded. Numbers live in `scripts/balance.gd` (mirrors GDD §7).
Remote: `origin` = https://github.com/FikranAkbar/Twilight-Orbit (branch `main`; `.gitignore` excludes `.godot/`, `build/`, `*.keystore`, `export_presets.cfg`, `__pycache__/`). Commit style: one commit per verified build slice, verify before commit.

Contract for other agents (Antigravity = ideas + asset generation; Hermes = build-lane integration): `docs/HANDOFF_SPEC.md` (section 3 = pack `manifest.json` schema, section 3.1 = migration SOP for a new asset pack). Current progress page: `docs/progress.html`.