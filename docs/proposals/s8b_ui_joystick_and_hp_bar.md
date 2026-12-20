# Proposal — S8b Remaining Storybook UI (`ui_joystick_base`, `ui_joystick_knob`, `ui_hp_bar`)

Date: 2026-12-20  
Author: Antigravity (Art Generation + Planning lane)  
Executor: **Hermes (`godot` profile / DeepSeek Build lane)**  
Staged Raw UI Sheet: `art/twilight_v2/raw/sheet_ui_s8b.jpg`  
Style Reference: `art/reference/storybook_twilight_mockup.jpg` & `art/twilight_v2/raw/sheet_main_menu_ui.jpg`

---

## 1. Goal

Closes the last remaining UI items in Backlog **S8** (`GDD.md` §6 `todo` UI rows):
1. **`assets/ui/ui_joystick_base.png`** — replaces the code-drawn plain white ring in `scripts/joystick.gd` with a hand-drawn carved stone & cyan-notched compass ring (translucent over the meadow).
2. **`assets/ui/ui_joystick_knob.png`** — replaces the code-drawn plain circle in `scripts/joystick.gd` with a hand-drawn twilight-slate & glowing cyan rune thumb medallion.
3. **`assets/ui/ui_hp_bar.png`** — replaces the plain `ColorRect` HP bars on `Player` (`scenes/gameplay/player.tscn`) and `Enemy` (`scripts/enemy.gd`) with a cohesive hand-drawn storybook HP bar frame + tintable fill (2-frame horizontal strip matching GDD §6 `ui_hp_bar.png`, 2 frames!).

After S8b ships, **100% of gameplay HUD & UI elements** are hand-drawn Twilight Storybook assets (zero placeholder boxes left!).

---

## 2. Staged Source Sheet & Extraction Map (`art/twilight_v2/raw/sheet_ui_s8b.jpg`)

Pure `#FFFFFF` background, 2 rows × 2 columns, closed `#251D2B` ink outlines. Extract using the exact same **exterior-border BFS flood-fill + anti-halo** script (`art/twilight_v2/extract_ui.py` or `extract_ui_s8b.py`), stage into `art/twilight_v2/ui/`, update `art/twilight_v2/manifest.json` (+3 ids), and copy into `assets/ui/`:

| Target Path | Source Cell | Frame px (2x retina) | Frames | Sheet px | Cutout Notes |
|---|---|---|---|---|---|
| `assets/ui/ui_joystick_base.png` | Top-Left | `256x256` | 1 | `256x256` | **Important:** Ring has a hollow pure-white center! Seed BFS flood-fill from BOTH exterior borders AND the exact center pixel `(cx, cy)` so the donut interior becomes 100% transparent (`alpha = 0`), leaving only the circular carved ring! |
| `assets/ui/ui_joystick_knob.png` | Top-Right | `128x128` | 1 | `128x128` | Exterior-border flood-fill only (protect cyan core inside!). |
| `assets/ui/ui_hp_bar.png` | Bottom-Left (f0) + Bottom-Right (f1) | `160x36` | 2 | `320x36` | Horizontal strip: **Frame 0 (`0..160`)** = carved dark-slate HP bar housing/track; **Frame 1 (`160..320`)** = neutral pale-white rounded fill capsule (protects pale interior via closed dark outline). Center both frames identically inside their `160x36` cells! |

---

## 3. Build-Lane Wiring Specs

### 3.1 Floating Touch Joystick (`scripts/joystick.gd`)
- Preload:
  - `const TEX_JOY_BASE := preload("res://assets/ui/ui_joystick_base.png")`
  - `const TEX_JOY_KNOB := preload("res://assets/ui/ui_joystick_knob.png")`
- Keep all existing touch input, deadzone (`B.JOY_DEADZONE`), max drag (`B.JOY_MAX_DRAG`), `JOY_ZONE_TOP`, and `_rest_pos()` logic **100% unchanged**.
- Replace `draw_circle`/`draw_arc` inside `_draw()` with `draw_texture_rect`:
  - Base rect centered at `pos` with size `Vector2(B.JOY_BASE_RADIUS * 2.0, B.JOY_BASE_RADIUS * 2.0)` (`240x240`):
    - Resting: `Color(1, 1, 1, 0.34)` (subtle, never blocks view)
    - Active dragging: `Color(1, 1, 1, 0.78)`
  - Knob rect centered at `knob_pos` with size `Vector2(B.JOY_KNOB_RADIUS * 2.0, B.JOY_KNOB_RADIUS * 2.0)` (`96x96`):
    - Resting: `Color(1, 1, 1, 0.42)`
    - Active dragging: `Color(1, 1, 1, 0.92)`

### 3.2 Player & Enemy Storybook HP Bars (`scenes/gameplay/player.tscn`, `scripts/player.gd`, `scripts/enemy.gd`)
- Slice `assets/ui/ui_hp_bar.png` (`320x36`) into two `AtlasTexture` regions (either inline in code or subresources):
  - **Frame 0 (Track/Frame):** `region = Rect2(0, 0, 160, 36)`
  - **Frame 1 (Fill):** `region = Rect2(160, 0, 160, 36)`
- **Player (`scenes/gameplay/player.tscn` + `scripts/player.gd`):**
  - Keep exact node names **`HpBack`** and **`HpFill`** (per `HANDOFF_SPEC.md` §4 contract!).
  - Switch `HpBack` and `HpFill` from `ColorRect` to **`NinePatchRect`** (horizontal patch margins `patch_margin_left = 14`, `patch_margin_right = 14`, `patch_margin_top = 6`, `patch_margin_bottom = 6`):
    - `HpBack`: Frame 0 texture, size `80x18` (`offset_left = -40, offset_top = -128, offset_right = 40, offset_bottom = -110`).
    - `HpFill`: Frame 1 texture, `modulate = Color("#57D76B")` (vibrant emerald HP green), inset `4 px` inside frame (`72x12` max width), updated cleanly in `_update_hp_bar()` (hide `hp_fill` when `hp <= 0` so 9-slice min-width doesn't leave a sliver at 0 HP!).
    - Keep `HpBack`/`HpFill` hidden while `player` is in `menu_showcase` mode (same as v1.0!).
- **Enemy (`scripts/enemy.gd`):**
  - Replace runtime `_hp_back` / `_hp_fill` `ColorRect`s with lightweight `NinePatchRect`s using the exact same shared static `AtlasTexture`s (Frame 0 for `_hp_back` `52x10`, Frame 1 modulated `Color("#EB4B59")` for `_hp_fill` `46x6`, hidden until damaged and hidden when `hp <= 0`).
  - Keep node names `"HpBack"` and `"HpFill"` identical to `HANDOFF_SPEC.md` §4!

---

## 4. Verification Gate for Hermes

1. Extract & verify all 3 PNGs with `sips -g pixelWidth -g pixelHeight -g hasAlpha` + confirm `ui_joystick_base.png` center pixel alpha == `0.00` (hollow see-through ring!) and zero white halos.
2. Update `art/twilight_v2/manifest.json` (total 41 assets), `docs/GDD.md` (§6 S8b rows marked `ready`), `docs/HANDOFF_SPEC.md`, `docs/BACKLOG.md` (mark S8 / S8b `[x]`), `docs/DECISIONS.md`, `docs/CHANGELOG.md`, `docs/progress.html`.
3. Run full verification:
   - `verify.sh ~/Projects/games/dungeon-orbit 300` -> `ALL OK`, 0 errors
   - `--headless --quit-after 900 -- --selftest` -> green, 0 errors
   - `--headless --quit-after 40000 -- --autoplay` -> `win time=180.0`, 0 errors
   - Windowed `720x1280` gameplay screenshot (`--autoplay --shot=docs/mockups/twilight_orbit_s8b.png --shottime=18`) -> visually confirm the storybook floating joystick ring/knob bottom-left and storybook HP bars above the player & damaged enemies look crisp, transparent, and cohesive!
