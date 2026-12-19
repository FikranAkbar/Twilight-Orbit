# Proposal — Rebrand to "Twilight Orbit" + Live Diorama Main Menu & Local Save (v0.9 / v1.0 Wrapper)

Date: 2026-12-20  
Author: Antigravity (Brainstorming + Art Generation lane)  
Executor: **Hermes (`godot` profile / DeepSeek Build lane)**  
Visual Mockup: `art/reference/twilight_orbit_menu_mockup.jpg`  
Staged Raw UI & Logo Sheet: `art/twilight_v2/raw/sheet_main_menu_ui.jpg`

---

## 1. Goal & Strategic Context

The user playtested v0.8 (`Rombak Total v2`) and confirmed the core loop feels genuinely fun (**Gate G3 moving positive!**). Before adding v1.1 content (more characters, exotic projectiles, ranged enemies), we are wrapping the game into a **complete, shippable v1.0 experience**:
1. **Rebrand title:** Override the `DEFAULT` title `"Dungeon Orbit"` → **`Twilight Orbit`** (matches the Twilight Storybook Ruins identity & core orbiting-blade mechanic).
   - Keep the project directory slug `~/Projects/games/dungeon-orbit/` unchanged (hard invariant: no renamed project folder!).
   - Update `project.godot` `application/config/name="Twilight Orbit"`, plus docs (`GDD.md`, `CONCEPT.md`, `DECISIONS.md`, `HANDOFF_SPEC.md`, `progress.html`). Android package id proposal: `com.fikranakbar.twilightorbit` (can stay `dungeonorbit` if preferred; record in `DECISIONS.md`).
2. **Add Live Diorama Main Menu (`State.MENU`):** Launching the app opens a living, atmospheric **Twilight Orbit** title screen (instead of dropping straight into combat), featuring the hooded mage standing at the glowing Rune Plaza with 3 orbiting blades slowly circling, best-record badge, chunky **`PLAY`** CTA, Sound toggle, and a 1-page **`Guide`** modal.
3. **Add Lightweight Local Persistence (`user://save.cfg`):** Save `best_time`, `best_kills`, `wins`, and `sfx_muted` locally via Godot `ConfigFile`, rewarding replayability with a **`NEW BEST!`** badge on end screens.
4. **Restyle Upgrade Cards & Overlays with Storybook UI Art:** Slice the staged `art/twilight_v2/raw/sheet_main_menu_ui.jpg` so Main Menu, Pause, End screens, and 3-card Level-Up / Treasure overlays all share cohesive hand-drawn Twilight Storybook UI frames (closing Backlog S8 `ui_card_bg`).

---

## 2. Staged Art Assets (`art/twilight_v2/raw/sheet_main_menu_ui.jpg`)

Pure `#FFFFFF` background with closed `#251D2B` ink outlines — extract using the exact same **exterior-border BFS flood-fill + anti-halo** pipeline in `art/twilight_v2/extract_v2.py`, then copy to `assets/ui/`:

| Target Path | Source Region in `sheet_main_menu_ui.jpg` | Recommended Output px | Usage in Godot |
|---|---|---|---|
| `assets/ui/ui_logo_twilight_orbit.png` | Row 1 (centered title logo) | `640x240` (keep aspect, trimmed + padded) | Main Menu hero title logo (gentle sine float `±5 px`) |
| `assets/ui/ui_btn_primary.png` | Row 2 Left (blank golden storybook button) | `440x120` (or `NinePatchRect` / `StyleBoxTexture`) | `PLAY`, `RETRY`, `RESUME` primary CTA buttons (`>= 96 px` tall) |
| `assets/ui/ui_card_bg.png` | Row 2 Right (blank dark-slate carved card panel) | `640x200` (clean `NinePatchRect` / `StyleBoxTexture`, margins ~`28 px`) | 3-card Level Up / `TREASURE!` upgrade buttons + Guide/Pause/End modal card |
| `assets/ui/ui_btn_sound_on.png` | Row 3 #1 (rounded stone sound-on icon) | `96x96` | Main Menu & Pause Sound ON toggle (`96x96` tap target) |
| `assets/ui/ui_btn_sound_off.png` | Row 3 #2 (rounded stone sound-off icon) | `96x96` | Main Menu & Pause Sound OFF toggle (`96x96` tap target) |
| `assets/ui/ui_btn_guide.png` | Row 3 #3 (rounded stone book/`?` icon) | `96x96` | Main Menu Guide modal button (`96x96` tap target) |
| `assets/ui/ui_icon_trophy.png` | Row 3 #4 (golden trophy icon) | `64x64` | Main Menu Best Time badge (`36x36` drawn) |
| `assets/ui/ui_btn_secondary.png` | Row 3 #5 (blank slate-stone button) | `340x104` (or `StyleBoxTexture`) | `MAIN MENU` / `CLOSE` secondary buttons (`>= 96 px` tall) |

*(Note: No text is baked into any button or card texture — all button labels use Godot `Label` / `Button` text with bold `#251D2B` ink outline! Only `ui_logo_twilight_orbit.png` is a title graphic. When extracting `ui_logo_twilight_orbit.png`, also clear pure-white interior letter-counter holes — e.g. inside `O`, `B`, `R`, and small white pockets between the letters and stone rune crest — while preserving the pale-ivory/gold letter fills and cyan crystal highlights.)*

---

## 3. State Machine & Seamless Live Diorama Architecture

### 3.1 `scripts/main.gd` State Machine
Extend `enum State`:
```gdscript
enum State { MENU, PLAY, PAUSED, LEVELUP, GAMEOVER, WIN }
```
- **Normal boot (no harness flags):** starts in **`State.MENU`**!
  - `get_tree().paused = false` so the live background diorama animates smoothly at 60 fps!
  - In `State.MENU`:
    - Enemy spawner is **inactive** (`state != State.PLAY`).
    - Run timer does **not** advance.
    - Player stays parked at the Rune Plaza `(1440, 1440)` in `player_idle` breathing animation, with **3 showcase orbit blades + luminous cyan `OrbitRing`** gently orbiting around the mage (`player.set_menu_showcase(true)` — disables movement input & auto-fire while keeping idle bob + orbit rotation alive!).
    - Camera stays centered on the player at `(1440, 1440)` with `CAM_ZOOM = 1.25`, slightly offset upward (`camera.offset = Vector2(0, 35)`) if needed so the mage sits nicely in the visual center between the top Logo and bottom `PLAY` button!
    - Gameplay HUD (XP bar, timer, kill count, pause button, joystick, player HP bar, edge arrows) is **hidden** while in `State.MENU`; Main Menu overlay is **visible**.
- **Starting a run (`PLAY` tapped):**
  - Short smooth fade-out of the Main Menu panel (`0.20 s`), reset `camera.offset = Vector2.ZERO`, call `player.set_menu_showcase(false)` (clears the 3 showcase blades back to normal starting loadout, shows player HP bar), show gameplay HUD, set `state = State.PLAY`!
  - Zero scene reload lag on first Play!
- **Returning to Main Menu (from Pause, Game Over, or Win):**
  - Clean `get_tree().reload_current_scene()` (guaranteed clean state reset back to `State.MENU` with updated `SaveData` best records!).
- **Retry (from Pause, Game Over, or Win):**
  - Set a lightweight static/autoload flag or `SceneTree` metadata (`get_tree().set_meta("auto_start_play", true)`) before `reload_current_scene()` so `RETRY` jumps straight back into `State.PLAY` without bouncing through Main Menu!
- **CRITICAL — CLI Test Harness Compatibility (MUST NOT BREAK EXISTING GATES):**
  - If ANY of `--autoplay`, `--selftest`, `--shot=`, `--shotlevelup=`, or `--noinput` is passed after `--`, auto-start directly into `State.PLAY` (preserving 100% compatibility with existing `verify.sh`, `--selftest`, `--autoplay`, and gameplay screenshot commands!).
  - Add a new optional harness flag: **`--shotmenu=/ABS/path.png`** — boots in `State.MENU`, waits ~`0.8 s` for the diorama & orbit ring to settle, saves `720x1280` screenshot, prints `greybox: screenshot <path> err=0 size=(720, 1280)`, and quits!
  - Extend `--selftest` (or verify explicitly) to test `MENU -> PLAY -> PAUSED -> RESUME -> WIN` cleanly.

### 3.2 Android Back Button Behavior (`NOTIFICATION_WM_GO_BACK_REQUEST`)
- `State.PLAY` → `State.PAUSED`
- `State.PAUSED` → `State.PLAY` (resume)
- `State.MENU`:
  - If **Guide** modal is open → close Guide modal
  - Otherwise → `get_tree().quit()` (standard Android exit from title screen)
- `State.GAMEOVER` / `State.WIN` → return to `State.MENU` (or quit per existing preference; returning to `MENU` is friendlier on mobile!)

---

## 4. Lightweight Local Persistence (`scripts/save_data.gd`)

Create a small static helper script `scripts/save_data.gd` (no autoload needed, pure `RefCounted` static methods reading/writing `user://save.cfg` via `ConfigFile`):
- Fields under `[records]`:
  - `best_time: float` (default `0.0`, clamped `<= 180.0`)
  - `best_kills: int` (default `0`)
  - `wins: int` (default `0`)
- Fields under `[settings]`:
  - `sfx_muted: bool` (default `false`; also syncs `AudioServer.set_bus_mute(0, sfx_muted)` so it works automatically the moment SFX/Music land in S9!)
- Method `record_run(run_time: float, kills: int, won: bool) -> Dictionary`:
  - Updates `best_time`, `best_kills`, `wins`, saves `user://save.cfg`, and returns `{"new_best_time": bool, "new_best_kills": bool}`.
  - Skip writing to `user://save.cfg` when `--autoplay` or `--selftest` is active so automated bots don't pollute the player's real personal records!

---

## 5. Main Menu, Guide Modal & Overlay UI Specs (`scripts/hud.gd`)

Reference layout: `art/reference/twilight_orbit_menu_mockup.jpg` (portrait `720x1280`, safe-area aware, all tap targets `>= 96 px`):

### 5.1 Main Menu Overlay (`MenuLayer` inside `HUD`)
- **Top (`y = safe_top + 36`):** `TextureRect` displaying `assets/ui/ui_logo_twilight_orbit.png`, centered (`~560 px` wide, aspect-preserved), subtle vertical bob `sin(t * 2.2) * 5.0 px`.
- **Middle (`y ≈ 340..840`):** **Completely open clear view** of the live hooded mage + 3 spinning chakrams + glowing turquoise Rune Plaza! *(Future v1.1 Character Select arrows `< >` will sit right here cleanly.)*
- **Best Record Pill (`y = vh - 380`):** Centered dark-slate rounded pill (`StyleBoxFlat`, `#1B2230` @ 0.85 alpha, `#251D2B` 3px border, radius 20) showing:
  - `ui_icon_trophy.png` (`34x34`) + `BEST MM:SS` (e.g. `BEST 03:00` or `--:--` if 0)
  - `ui_icon_skull.png` (`34x34`) + `N` (best kills)
  - *(If `wins > 0`, optionally show `★ W` wins count too!)*
- **Primary CTA (`y = vh - 295`):** **`PLAY`** button (`440x120 px`), textured with `ui_btn_primary.png`, bold white/cream label `"PLAY"` (`font_size = 46`, `outline_size = 8`, `outline_color = #251D2B`), subtle scale pulse on press!
- **Secondary Row (`y = vh - 150`):** Centered `HBoxContainer` (gap `36 px`):
  - **Sound Toggle Button (`96x96`):** swaps `ui_btn_sound_on.png` / `ui_btn_sound_off.png` and persists `sfx_muted`.
  - **Guide Button (`96x96`):** `ui_btn_guide.png` — opens the 1-page **How to Play** storybook modal!

### 5.2 Guide Modal (1-Page Quick Reference)
Centered storybook card (`620x740`, styled with `ui_card_bg.png` / `StyleBoxTexture`) over a `0.65` dark dim backdrop:
- Title: **`HOW TO PLAY`**
- 4 crisp bullet rows (concise, scannable, mobile-friendly):
  1. **Move:** Drag anywhere on the lower screen to kite the horde.
  2. **Auto-Attack:** Arcane Bolts & Orbit Blades fire automatically.
  3. **Landmarks:** Follow edge arrows — **Gold Chest** gives a free upgrade; stand in the **Cyan Shrine** (`1.2 s`) to heal `+30 HP`.
  4. **Goal:** Survive **3:00** to claim victory!
- Bottom button: **`GOT IT`** (`340x104`, `ui_btn_primary.png` or `ui_btn_secondary.png`).

### 5.3 Pause, Upgrade Cards & End Screens Polish
- **Upgrade Cards (`LEVEL UP` / `TREASURE!`):** Replace default Godot `Button` style with `StyleBoxTexture` using **`assets/ui/ui_card_bg.png`** (9-slice margins ~28 px), crisp `#251D2B` outlined title & description text.
- **Pause Overlay:** Add **`MAIN MENU`** button (`360x100`, `ui_btn_secondary.png`) + **`Sound` toggle** alongside **`RESUME`** (`ui_btn_primary.png`) and **`RETRY`** (`ui_btn_secondary.png`).
- **Game Over & Win Overlays:**
  - Show **`NEW BEST!`** golden badge when `new_best_time` or `new_best_kills` is true.
  - Two buttons stacked neatly: **`RETRY`** (`420x112`, `ui_btn_primary.png`) and **`MAIN MENU`** (`360x100`, `ui_btn_secondary.png`).

---

## 6. Verification Gate for Hermes

1. Extract & verify all 8 new UI PNGs from `art/twilight_v2/raw/sheet_main_menu_ui.jpg` (`sips` + visual check: zero white halos, crisp outlines, blank interiors on buttons/cards).
2. Update `project.godot` (`config/name="Twilight Orbit"`), `docs/DECISIONS.md`, `docs/GDD.md`, `docs/CONCEPT.md`, `docs/HANDOFF_SPEC.md`, `docs/BACKLOG.md`, `docs/CHANGELOG.md`, `docs/progress.html`.
3. Run full verification:
   - `verify.sh ~/Projects/games/dungeon-orbit 300` -> `ALL OK`
   - `--headless --quit-after 900 -- --selftest` -> passes cleanly (verify both `PLAY` flow & `MENU -> PLAY` transition)
   - `--headless --quit-after 40000 -- --autoplay` -> `win time=180.0`, 0 errors
   - Windowed `720x1280` screenshots:
     - `--shotmenu=docs/mockups/twilight_orbit_menu.png` (inspect side-by-side against `art/reference/twilight_orbit_menu_mockup.jpg`!)
     - `--autoplay --shotlevelup=docs/mockups/twilight_orbit_cards.png` (verify new storybook `ui_card_bg.png` cards!)
     - `--autoplay --shot=docs/mockups/twilight_orbit_gameplay.png --shottime=18`

---

## 7. Parked for v1.1 (Recorded so Ideas Are Not Lost)
After v1.0 (Main Menu + Audio + Android APK) ships cleanly:
- **Character #2** in the Main Menu Hero Showcase (`< Mage >` / Pyromancer or Orbit Knight).
- **Ranged Enemy** (e.g., Imp Firecaster / Bone Archer firing dodgeable slow projectiles).
- **Exotic Weapons / Upgrades:** Chain Lightning, Boomerang Rune, Frost Nova.
