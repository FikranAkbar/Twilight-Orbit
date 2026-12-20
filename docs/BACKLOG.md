# Backlog — Twilight Orbit (folder `dungeon-orbit`)

Slices of <= 1 sitting. Top = next. Mechanic changes go into docs/GDD.md before the code.

- [x] S0 Docs (CONCEPT, GDD v0.3, DECISIONS) + first visual HTML mockup at 720x1280 + docs/HANDOFF_SPEC.md
- [x] S1 Godot project + greybox loop: player move (joystick + debug keys), 1 enemy type spawning and chasing, auto-aim bolt, contact damage, HP, game over + retry — runs headless via verify.sh (verify.sh ALL OK, autoplay win 180.0 s, selftest pause/resume OK)
- [x] S2a Expanded build re-verified headless: verify.sh ALL OK; --selftest ok; --autoplay `win time=180.0 kills=405 level=21`; shrine heal + chest upgrade screen exercised; no-input run dies at 33.4 s; screenshots expanded_start (both edge arrows), greybox_gameplay, greybox_levelup
- [x] S2b G3 playtest: user played v0.8 (Rombak Total v2) and confirmed the core loop is fun (reported to Antigravity -> recorded in docs/proposals/main_menu_and_rebrand_twilight_orbit.md §1; written into DECISIONS.md with v1.0)
- [ ] S3 Android spike: export templates 4.7.2 + JDK 17 + Android SDK + APK debug install on the phone (right after G3)
- [ ] S4 Fill GDD §8-12 (UI flow, juice, audio, release notes, out of scope) from what the greybox taught
- [x] S5 HD 2D env pass: tile_floor 256x256 (128 px world, 4-way seamless) + tile_wall 256x96 (48 px wall band) repeating sprites, landmark_plaza/pillar/chest/shrine HD; TileMapLayer migration remains deferred
- [x] S6a Placeholder spine done (v0.5)
- [x] S6b HD 2D art for the spine: player_idle 6f + player_run 8f (swap, flip_h, lean, breathing), enemies 8f @10-12 fps (flip_h, tilt, hit squash), all at scale 0.5 Linear
- [x] S6c Polish: chest-specific overlay title ("TREASURE!"), floor tile repetition softened (1024 px painted tile = 512 world px), shadow_soft wired on player/enemies/pillars, 3-card overlay restyle still open
- [x] S7 HD 2D combat spine: projectile_bolt 4f @16 fps, orbit_blade spin 12 rad/s, xp_gem 6f @10 fps + sine hover, enemy hit squash (hit flash already in)
- [x] S7a Twilight Storybook Ruins pack migration (SOP §3.1): 17/17 PNGs swapped over the same ids/frame sizes/frames/fps (zero code change), `default_texture_filter=1` written explicitly, docs refreshed, gate re-run
- [x] S7b Combat/Loot polish: additive projectile bolt, orbit ring VFX, glow_gold/glow_cyan halos on chest/shrine/plaza/braziers/obelisks, twilight vignette
- [x] S7c Rombak Total v2 (SOP §3.1): 6 raw hand-drawn sheets sliced by `art/twilight_v2/extract_v2.py` into 30 PNGs + manifest, camera zoom 1.25, Y-sort world, arena dressing, storybook HUD, docs refreshed, gate re-run
- [ ] S7d Remaining polish: death particle bursts, muzzle flash
- [x] S8 Storybook UI set (v1.0): 8 UI PNGs sliced from `raw/sheet_main_menu_ui.jpg` by `art/twilight_v2/extract_ui.py` — logo, primary/secondary buttons, `ui_card_bg` 9-slice (upgrade cards + guide modal), sound on/off, guide, trophy; wired into the main menu, pause, end screens and cards
- [x] S8b Remaining UI textures (done 2026-12-20): 3 PNGs sliced from `raw/sheet_ui_s8b.jpg` by `art/twilight_v2/extract_ui_s8b.py` — `ui_joystick_base` 256x256 (hollow centre alpha 0), `ui_joystick_knob` 128x128, `ui_hp_bar` 320x36 (2 frames 160x36); wired into `scripts/joystick.gd` (`draw_texture_rect`, resting/active alpha), `player.tscn` (`HpBack`/`HpFill` NinePatchRect, emerald `#57D76B`) and `enemy.gd` (runtime NinePatchRects, crimson `#EB4B59`); manifest 41 assets; verify.sh ALL OK, selftest green, autoplay win 180.0 s, screenshot `docs/mockups/twilight_orbit_s8b.png`
- [x] S11 v1.0 wrapper: rebrand to Twilight Orbit (`project.godot` + all docs), `State.MENU` live diorama main menu (3 showcase orbit blades + OrbitRing), `scripts/save_data.gd` (`user://save.cfg`: best_time, best_kills, wins, sfx_muted), Guide modal, NEW BEST badge, MAIN MENU buttons, `--shotmenu=` harness flag, `--noinput` alias
- [ ] S12 Android export: templates 4.7.2 + JDK 17 + Android SDK -> debug APK on the phone (package id `com.fikranakbar.twilightorbit`)
- [x] S9 Audio: 8 SFX WAV (44.1k/16-bit/mono) + music_run.mp3 loop via `scripts/sfx_player.gd` (`Main/Audio`, ALWAYS): BGM ducking -16/-10/-24 dB per state, 12-voice pool, per-SFX cooldown, pitch jitter, XP gem streak pitch, SaveData.sfx_muted -> AudioServer bus 0; wired in player/projectile/orbit_blade/main; verified 9/9 streams load, selftest audio_ok + bus_mute_ok, autoplay 0 errors
- [ ] S10 Release: keystore, AAB via Android build template, icons 192x192 + adaptive 432x432, multi-ratio + safe-area test on the phone

## Deferred / not in v0.1
Mini-boss + skull arrow, infinite-map chunks, water/moat tiles, braziers, second chest, enemy pathfinding, meta-progression coins + shop, ricochet/split projectiles, second character, pixel font, menu screen, high-score persistence, TileMapLayer migration, screenshot/banner for Play Console.