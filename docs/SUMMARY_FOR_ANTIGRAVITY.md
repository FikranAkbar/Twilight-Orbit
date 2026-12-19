# Ringkasan kerja sejauh ini — untuk Antigravity (paste-ready)

> Ditulis 2026-12-20 oleh Hermes (`godot` profile) setelah v1.0 ter-verifikasi. Repo: https://github.com/FikranAkbar/Twilight-Orbit (branch `main`, commit terakhir `d7113ff`). Folder proyek: `~/Projects/games/dungeon-orbit/` (slug folder TIDAK diubah walau judul gamenya sekarang **Twilight Orbit**).

## 1. Pembagian lane (sudah disepakati user, 2026-12-19)

| Lane | Pemilik | Isi |
|---|---|---|
| **Ide + generate semua aset** | **Antigravity** | proposal desain/balancing/konten/art-direction (`docs/proposals/*.md`, file BARU), semua generate gambar/suara (sprites, tiles, UI, VFX, SFX, musik) ke pack `art/<pack>/`, brainstorming visual & style, mockup referensi (`art/reference/`) |
| **Build lane (jangan diedit Antigravity)** | **Hermes** | `project.godot`, `scenes/**`, `scripts/**`, `assets/**`, `docs/GDD.md`, `CONCEPT.md`, `BACKLOG.md`, `CHANGELOG.md`, `DECISIONS.md`, `RUN.md`, `HANDOFF_SPEC.md`, `progress.html`, `README.md`, git commit + push |
| **Jangan disentuh siapa pun** | — | `.godot/`, `build/`, `*.keystore`, `export_presets.cfg`, `art/.gdignore`, `docs/.gdignore` |

Aturannya lengkap di `docs/HANDOFF_SPEC.md` (§1 lane, §2 invarian, §3 kontrak pack, §3.1 SOP migrasi, §4 kontrak kode/scene, §5 gate verifikasi, §6 snapshot status, §7 prompt siap tempel untuk Antigravity).

## 2. Alur kerja satu siklus (yang sudah kita jalani 9 kali)

1. **Antigravity** kirim proposal `.md` di `docs/proposals/` + pack aset siap pakai di `art/<pack>/` (`raw/` sheet mentah, slicer python kalau ada, PNG hasil slice di `sprites|tiles|ui|vfx/`, dan `manifest.json`).
2. **Hermes** baca proposal + manifest; update dokumen DULU (DECISIONS → GDD §4/§6/§7/§8 → HANDOFF_SPEC).
3. **Probe aset sebelum menyentuh kode**: `sips -g pixelWidth -g pixelHeight -g hasAlpha`, cek sudut transparan, hitung fringe terang, buat contact sheet / preview lalu baca via vision (tidak ada halo putih, tidak ada kotak latar, teks tidak terpotong).
4. **Copy** PNG staged → `assets/{sprites,tiles,ui,vfx}/` (byte-identik, `cmp`).
5. **Integrasi**: `project.godot` (filter Linear=1), `scale` 0.5 / per-row, `hframes`, `region_rect` tile, offset sprite (kaki di dasar collider), `balance.gd` untuk angka, animasi (idle/run swap, flip_h, lean, hop bob, hit squash, blade spin, gem hover, orbit ring).
6. **Gate verifikasi** (wajib output nyata):
   - `verify.sh ~/Projects/games/dungeon-orbit 300` → semua `.gd` ok, `ALL OK`
   - `--headless --quit-after 900 -- --selftest`
   - `--headless --quit-after 40000 -- --autoplay` (bot full run ±3 menit, keluar sendiri saat win/game over)
   - screenshot windowed 720×1280 (`--shotmenu=`, `--shotlevelup=`, `--shot= --shottime=18`), dibaca via vision
7. **Dokumen**: CHANGELOG (entri versi + output asli), BACKLOG (centang slice), progress.html, README, DECISIONS (baris verifikasi).
8. **Commit + push** ke GitHub (satu commit per slice terverifikasi).

## 3. Riwayat versi (semua sudah di CHANGELOG + DECISIONS)

| Versi | Isi |
|---|---|
| v0.2 | docs + visual pertama (mockup HTML 720×1280) |
| v0.3 | greybox Godot 4.7.2: 1 layar, joystick, auto-fire, 1 musuh, level-up 3 kartu, win 3:00, pause/retry |
| v0.4 | arena luas 2880×2880 + Camera2D, 8 pilar, chest/shrine + panah tepi, placeholder pixel 16px |
| v0.5 | verifikasi ulang penuh + placeholder musuh dibesarkan + fix harness |
| v0.6 | override art #1: HD 2D Illustrated (2x retina, scale 0.5, Linear) — pack `art/hd2d/` |
| v0.7 | override art #2: Twilight Storybook Ruins — pack `art/twilight_storybook/` (zero-code drop-in) |
| v0.8 | **Rombak Total v2**: 6 raw sheet hand-drawn (Nano Banana) di-slice `extract_v2.py` → 30 PNG, kamera zoom 0.8→1.25, Y-sort world, props hias, VFX additive, HUD storybook |
| v0.9 | `player_run` 4-frame Flow strip (880×260) + pembersih lubang putih (celah lengan-tongkat) |
| **v1.0** | **Rebrand Twilight Orbit** + **main menu live diorama** (`State.MENU`) + **save lokal** + **UI storybook** dari `sheet_main_menu_ui.jpg` (8 PNG baru) |

## 4. Kondisi proyek sekarang (v1.0, sudah di-verify)

- Engine: Godot 4.7.2 stable, GDScript, `gl_compatibility`, potret 720×1280, `canvas_items/expand/fractional`, `default_texture_filter=1` (Linear), `emulate_touch_from_mouse=true`, `quit_on_go_back=false`. Nama aplikasi: **Twilight Orbit**. Package id rencana: `com.fikranakbar.twilightorbit`.
- Dunia: 2880×2880, tembok 48 px, kamera zoom 1.25 (576×1024 world px kelihatan), 8 pilar, plaza rune (1440,1440), chest (520,2200), shrine (2180,640), maks 60 musuh hidup, maks 120 gem.
- Loop: joystick + auto-aim bolt (0.55 s, 20 dmg, range 620), orbit blade (radius 155, 2.6 rad/s, 25 dmg), 3 musuh (slime 0:00, imp 0:20, skeleton 1:00), 9 upgrade (`damage_up, fire_rate_up, multi_shot, pierce, orbit_blade, orbit_damage, move_speed, max_hp, magnet`), menang 3:00, game over, pause, retry.
- v1.0: `State { MENU, PLAY, PAUSED, LEVELUP, GAMEOVER, WIN }`; menu live diorama (mage di plaza + 3 showcase blade + OrbitRing, logo float, Best pill, PLAY 440×120, tombol suara & Guide 96×96, modal HOW TO PLAY); save `user://save.cfg` (`best_time`, `best_kills`, `wins`, `sfx_muted`) lewat `scripts/save_data.gd`; kartu upgrade pakai `ui_card_bg` 9-slice; overlay Pause/End pakai `ui_btn_primary`/`ui_btn_secondary`, tombol MAIN MENU, badge NEW BEST.
- File: 16 script `.gd`, 9 scene `.tscn`, 39 PNG di `assets/`, manifest 38 aset (21 sprite, 2 tile, 11 UI, 4 VFX), 7 raw sheet + `extract_v2.py` + `extract_ui.py` di `art/twilight_v2/`, 5 proposal di `docs/proposals/`.
- Verifikasi terakhir: `verify.sh` 18 `.gd` ok `ALL OK`; `--selftest` → `menu_ok=true`, `menu_play_ok=true`, `guide_ok=true`, `sound_toggle_ok=true`, `pause_held=true`, `resumed_ok=true`, `win_overlay state=5`; `--autoplay` → `win time=180.0 kills=395 level=21 new_best=true` 0 error; 3 screenshot 720×1280 di `docs/mockups/` (`twilight_orbit_menu.png`, `twilight_orbit_cards.png`, `twilight_orbit_gameplay.png`); harness tidak pernah menulis `save.cfg`.
- Harness flag (argumen setelah `--`): `--autoplay`, `--selftest`, `--dbg`, `--noinput`, `--shot=<png> --shottime=<s>`, `--shotlevelup=<png>`, `--shotmenu=<png>`. Semua kecuali `--shotmenu=` / `--selftest` boot langsung ke PLAY.

## 5. Kontrak pack aset (ringkas; lengkap di HANDOFF_SPEC §3)

- Taruh di `art/<pack>/` dengan `manifest.json`:
  `{"style", "screen_filter": "linear|nearest", "world_scale": 0.5, "assets": [{"id", "file", "kind", "frame_w", "frame_h", "frames", "sheet_w", "sheet_h", "fps", "motion", "seamless", "world_px", "notes"}]}`.
- **38 id tetap**: `player_idle, player_run, enemy_slime, enemy_imp, enemy_skeleton, projectile_bolt, orbit_blade, xp_gem, shadow_soft, tile_floor, tile_wall, landmark_pillar, landmark_chest, landmark_shrine, landmark_plaza, indicator_chest, indicator_shrine` + props (`prop_pine_tree, prop_bush, prop_broken_column, prop_boulder, prop_brazier, prop_flagstones, prop_mushrooms`) + items (`xp_gem_cyan`) + vfx (`orbit_ring, glow_gold, glow_cyan`) + ui (`ui_icon_gem, ui_icon_skull, ui_btn_pause, ui_logo_twilight_orbit, ui_btn_primary, ui_btn_secondary, ui_card_bg, ui_btn_sound_on, ui_btn_sound_off, ui_btn_guide, ui_icon_trophy`). Id baru = ubah GDD dulu.
- Aturan: PNG RGBA transparan (tanpa kotak latar putih), satu sheet = satu strip horizontal (`sheet_w == frame_w × frames`), `fps` + `motion` wajib, tile wajib `seamless` (floor 4 arah, wall horizontal), tanpa teks di dalam tombol/kartu (teks dari Label kode; pengecualian: logo judul), sudut membulat tidak boleh kepotong, tanpa halo putih di tepi.
- Style sekarang (Twilight Storybook v2): ink outline umber-indigo `#251D2B`, cel-shading matte 2–3 tone, padang teal twilight, cliff ochre senja + bibir rumput, rune turkis, aksen emas, VFX additive cyan/gold. Referensi user: `art/reference/storybook_twilight_mockup.jpg`, `art/reference/twilight_orbit_menu_mockup.jpg`.
- Audio (belum ada): 8 SFX WAV 44.1k/16-bit/mono (`sfx_shoot, sfx_hit, sfx_orb_hit, sfx_hurt, sfx_pickup, sfx_levelup, sfx_win, sfx_gameover`) + `music_run.ogg` loop → taruh di `art/audio_drop/{sfx,music}/` + manifest.

## 6. Yang belum selesai / berikutnya

1. **Android export (S12 — Hermes, belum bisa mulai)**: export template 4.7.2 + JDK 17 + Android SDK belum terpasang di Mac → APK debug ke HP.
2. **Audio (S9 — Antigravity generate, Hermes wire)**: 8 SFX + 1 musik; toggle suara sudah ada & menyimpan `sfx_muted` (mute bus 0).
3. **UI sisa (S8b — Antigravity generate)**: `ui_joystick_base.png`, `ui_joystick_knob.png`, `ui_hp_bar.png` (sekarang digambar kode).
4. **Polish**: partikel kematian, muzzle flash, tile_floor patch pink berulang tiap 512 world px (opsional 3-4 varian), chest kedua di peta.
5. **v1.1 (diparkir di proposal §7)**: karakter kedua di showcase menu (panah `< >`), ranged enemy (Imp Firecaster / Bone Archer), exotic weapons (Chain Lightning, Boomerang Rune, Frost Nova).

## 7. Cara kasih tugas ke Hermes (format yang cepat jalan)

```
Baca docs/proposals/<nama>.md (+ art/<pack>/manifest.json).
1. Extract/slice aset ke art/<pack>/...
2. Copy ke assets/...
3. Update docs + implementasikan ... di scripts/scenes ...
4. Verifikasi: verify.sh, --selftest, --autoplay, screenshot 720x1280.
```

Kirim sekaligus: path file aset/raw sheet, daftar id yang berubah (kalau ada), dan aturan animasi (fps/motion) — semua itu sudah tercakup di manifest, jadi manifest yang lengkap = Hermes tinggal eksekusi.

## 8. Dokumen penting

`docs/HANDOFF_SPEC.md` (kontrak + gate) · `docs/GDD.md` v0.7 · `docs/DECISIONS.md` (alasan tiap keputusan) · `docs/CHANGELOG.md` (output verifikasi tiap versi) · `docs/BACKLOG.md` · `docs/RUN.md` (semua perintah) · `docs/progress.html` (papan visual) · `README.md` (deskripsi repo) · `docs/proposals/` (5 proposal terakhir).
