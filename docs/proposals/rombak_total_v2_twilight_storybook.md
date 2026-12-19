# Rombak Total v2 — Hand-Drawn Twilight Storybook Overhaul (Build-Lane Spec for Hermes)

Date: 2026-12-19  
Author: Antigravity (Art Generation + Design Spec)  
Executor: **Hermes (`godot` profile / DeepSeek Build lane)**  
Visual Target: `art/reference/storybook_twilight_mockup.jpg`  
Staged Raw Hand-Drawn Sheets: `art/twilight_v2/raw/*.jpg` (6 studio-painted Nano Banana sheets, ready to slice & alpha-extract)

---

## 1. Goal — Closing the Gap Between In-Game & Mockup

Comparing the v0.7 screenshot against `art/reference/storybook_twilight_mockup.jpg` exposed 5 concrete gaps that this overhaul fixes together in one cohesive pass:

1. **Real Hand-Drawn Painted Art (no more programmatic SVG primitives):** All characters, landmarks, environment props, seamless meadow floor, combat items, HUD icons, and additive magic VFX are now real hand-drawn storybook illustrations in `art/twilight_v2/raw/`.
2. **Closer, Intimate 3/4 Camera Zoom:** Raise `Camera2D.zoom` from `0.8` -> **`1.25`** (so the hooded mage reads ~12–14% of screen height, monumental obelisks loom large, and combat feels punchy and personal instead of ants on an empty field).
3. **Rich Layered Environment Dressing + Y-Sorting:** Replace the empty arena with `y_sort_enabled = true` world depth + decorative storybook props (evergreen pine trees framing the perimeter cliffs, flowering bushes, broken stone columns, mossy boulders, weathered flagstone clusters under landmarks, red mushrooms & wildflowers, and glowing warm fire braziers).
4. **Luminous Combat VFX & Twilight Atmosphere:** Add `BLEND_MODE_ADD` glowing cyan orbit ring around the player's blades, blazing cyan-gold arcane bolt sprites, soft golden light halos on chest & braziers, soft turquoise light halos on rune plaza, obelisk runes & mana shrine, and a subtle twilight screen vignette.
5. **Storybook HUD Polish:** Replace plain flat HUD boxes with dark-ink-outlined rounded XP bar, hand-drawn cyan gem icon (`LV`), ivory skull icon (kills), chunky stone pause button (`||`), and bold outlined typography (`outline_size = 6`, `#251D2B`).

---

## 2. Inventory of Staged Hand-Drawn Source Sheets (`art/twilight_v2/raw/`)

All 6 source sheets were generated to match `art/reference/storybook_twilight_mockup.jpg` with wide margins and clean separation:

| File | Layout | Background | Contents (Left → Right, Top → Bottom) |
|---|---|---|---|
| `art/twilight_v2/raw/sheet_characters.jpg` | 4 rows × 2 cols | Pure `#FFFFFF` (closed dark ink outlines) | R1: Mage Idle, Mage Run · R2: Slime Idle, Slime Hop/Squish · R3: Imp Idle, Imp Sprint · R4: Skeleton w/ Sword Idle, Skeleton March |
| `art/twilight_v2/raw/sheet_landmarks.jpg` | 2 rows × 3 cols | Pure `#FFFFFF` (closed dark ink outlines) | R1: Monumental Rune Obelisk, Circular Rune Plaza, Closed Treasure Chest · R2: Opened Gold Chest, Active Mana Shrine, Spent Mana Shrine |
| `art/twilight_v2/raw/sheet_env_props.jpg` | 2 rows × 4 cols | Pure `#FFFFFF` (closed dark ink outlines) | R1: Evergreen Pine Tree, Flowering Bush, Broken Column Stump, Mossy Boulder · R2: Fire Brazier, Flagstone Ruin Cluster, Mushrooms & Wildflowers, Stepped Ochre Cliff Block |
| `art/twilight_v2/raw/tile_floor_painted.jpg` | 1×1 full-bleed square | Opaque full-bleed | Seamless hand-painted twilight mossy meadow with earthy dapples & sparse ink grass tufts |
| `art/twilight_v2/raw/sheet_combat_ui.jpg` | 2 rows × 4 cols | Pure `#FFFFFF` (closed dark ink outlines) | R1: 4-Blade Chakram Orbit Blade, Emerald XP Gem, Cyan XP Gem, Gold Chest Arrow (right) · R2: Cyan Shrine Arrow (right), HUD Level Gem Icon, HUD Kill Skull Icon, HUD Stone Pause Button |
| `art/twilight_v2/raw/sheet_vfx_additive.jpg` | 2 rows × 2 cols | Pure `#000000` (for `BLEND_MODE_ADD`) | R1: Arcane Bolt (pointing UP), 360° Luminous Cyan Orbit Ring · R2: Warm Gold Radial Glow Halo, Turquoise Cyan Radial Glow Halo |

---

## 3. Asset Extraction & Alpha Cutout Pipeline (Hermes Step 1)

Write a clean extraction script (Python + Pillow/NumPy or GDScript `Image` tool) into `art/twilight_v2/extract_v2.py` (or `.gd`) that slices the 6 raw sheets into clean RGBA PNGs in `art/twilight_v2/{sprites,tiles,ui,vfx}/` and copies them into `assets/{sprites,tiles,ui,vfx}/`:

### 3.1 Critical Cutout Rules (Zero Halo, Protect Internal Whites!)
- **For `#FFFFFF` sheets (`sheet_characters`, `sheet_landmarks`, `sheet_env_props`, `sheet_combat_ui`):**
  - **DO NOT** globally threshold all white pixels to transparent (that would erase skeleton bones, eye highlights, mushroom spots, and white flower petals!).
  - **USE EXTERIOR BORDER FLOOD-FILL (BFS from all 4 edges of each cropped cell):**
    1. Crop each grid cell tightly using connected-components / cell bounds.
    2. Run BFS flood-fill starting from the cell perimeter where pixel brightness is near-white (`r > 238 and g > 238 and b > 238` and low saturation `max-min < 22`), marking exterior background pixels `alpha = 0`.
    3. **Anti-fringe / soft edge pass (1–2 px around the flooded mask):** for non-background pixels immediately bordering `alpha == 0` that have light luminance (`luma > 180` and low saturation), reduce alpha proportionally or darken fringe RGB slightly toward `#251D2B` ink so there is **zero white fringe halo** on the dark twilight meadow!
    4. **Special note for `orbit_blade`:** The chakram has a hollow circular center hub showing pure white inside! Also seed flood-fill at the exact center pixel of the chakram hub so the center hole becomes transparent too!
    5. **Special note for `landmark_shrine` (Active):** The floating crystal has a soft cyan glow halo on white; let the flood-fill stop when blue/cyan saturation rises (`b - r > 18`), and convert semi-white cyan glow pixels to smooth translucent cyan alpha (`alpha = clamp((255 - r) * 1.4, 0, 255)`) so the crystal aura blends seamlessly onto the twilight background!
  - Trim bounding box per sprite, then center onto consistent canvas sizes (feet/base aligned for characters & 2-frame pairs so `hframes = 2` never jitter!).
- **For `#000000` VFX sheet (`sheet_vfx_additive.jpg`):**
  - Crop each 2×2 quadrant cleanly.
  - Keep pure `#000000` black (zero out faint JPEG compression noise `rgb < 10 -> 0`) OR compute smooth luminance alpha (`alpha = max(r, g, b)`), AND render in Godot with `CanvasItemMaterial` (`blend_mode = CanvasItemMaterial.BLEND_MODE_ADD`) so black vanishes 100% cleanly!
- **For `tile_floor_painted.jpg`:**
  - Resize cleanly to **`512x512`** (`assets/tiles/tile_floor.png`, `scale = 0.5` -> `256x256` world px) or **`768x768`** (`scale = 0.5` -> `384x384` world px).
  - Run a quick 24 px cross-fade edge-wrap check (offset by half width/height and blend any residual seam smoothly) so the meadow floor tiles across `2880x2880` with **zero visible seams and zero polka-dot repetition**!
- **For `tile_wall.png`:**
  - Slice the Stepped Dusk-Ochre Cliff Block (bottom-right of `sheet_env_props.jpg`), flood-fill exterior white above the grass lip so the scalloped grass overhang sits organically over the floor, make it horizontally seamless (`256x144` or `256x128`), and repeat along the top/bottom/side wall borders.

### 3.2 Target Output PNG Table (`assets/`)

| Target Path | Frame px (2x) | Frames | World Scale | Displayed World px | Animation / Usage |
|---|---|---|---|---|---|
| `assets/sprites/player_idle.png` | 220x260 | 1 (or 2) | 0.5 | 110x130 | Idle pose + smooth 60fps breathing scale tween |
| `assets/sprites/player_run.png` | 220x260 | 2 | 0.5 | 110x130 | 2-frame swap (Idle/Run stride @ 7–8 fps) + smooth 60fps hop bob + lean tilt + `flip_h` |
| `assets/sprites/enemy_slime.png` | 180x180 | 2 | 0.5 | 90x90 | 2-frame swap (Idle/Squish @ 5 fps) + smooth 60fps elastic squash/stretch sine wave |
| `assets/sprites/enemy_imp.png` | 180x180 | 2 | 0.5 | 90x90 | 2-frame swap (Idle/Sprint @ 7 fps) + snappy hop arc + tilt + `flip_h` |
| `assets/sprites/enemy_skeleton.png` | 240x240 | 2 | 0.5 | 120x120 | 2-frame swap (Idle/March @ 5.5 fps) + heavy walk wobble + `flip_h` |
| `assets/sprites/orbit_blade.png` | 128x128 | 1 | 0.5 | 64x64 | Spins continuously at `11 rad/s` |
| `assets/sprites/xp_gem.png` | 72x96 | 1 | 0.45 | 32x43 | Emerald gem + 60fps sine hover & scale glint (tint or swap `xp_gem_cyan.png` for `xp >= 4`!) |
| `assets/sprites/xp_gem_cyan.png` | 72x96 | 1 | 0.45 | 32x43 | Dedicated cyan crystal for high-XP gems (`xp >= 4`) |
| `assets/sprites/landmark_pillar.png` | 240x340 | 1 | 0.55 | 132x187 | **Monumental Rune Obelisk** (collider stays `r 28` at plinth base, sprite anchored at base for Y-sort!) |
| `assets/sprites/landmark_plaza.png` | 560x420 | 1 | 0.65 | 364x273 | 3/4 oval carved Rune Plaza decal on floor (`z_index = -5`) + soft cyan glow |
| `assets/sprites/landmark_chest.png` | 220x220 | 2 | 0.5 | 110x110 | Frame 0 closed, frame 1 opened gold chest + warm `glow_gold` halo |
| `assets/sprites/landmark_shrine.png` | 220x260 | 2 | 0.5 | 110x130 | Frame 0 active, frame 1 spent + pulsing `glow_cyan` halo when active |
| `assets/sprites/indicator_chest.png` | 96x96 | 1 | HUD 40px | 40x40 HUD | Ornate gold arrow pointing right |
| `assets/sprites/indicator_shrine.png` | 96x96 | 1 | HUD 40px | 40x40 HUD | Ornate silver-cyan arrow pointing right |
| `assets/sprites/prop_pine_tree.png` | 260x320 | 1 | 0.65 | 169x208 | Lush evergreen pine framing perimeter cliffs & outer zones (Y-sorted) |
| `assets/sprites/prop_bush.png` | 200x180 | 1 | 0.5 | 100x90 | Flowering twilight bush (Y-sorted decorative) |
| `assets/sprites/prop_broken_column.png` | 160x220 | 1 | 0.5 | 80x110 | Short broken mossy ruin column near obelisks (Y-sorted decorative) |
| `assets/sprites/prop_boulder.png` | 200x160 | 1 | 0.5 | 100x80 | Mossy twilight boulder cluster (Y-sorted decorative) |
| `assets/sprites/prop_brazier.png` | 140x200 | 1 | 0.5 | 70x100 | Stone fire brazier + warm flickering `glow_gold` halo (Y-sorted decorative) |
| `assets/sprites/prop_flagstones.png` | 240x160 | 1 | 0.55 | 132x88 | Weathered irregular stone slab cluster placed **under** chest, obelisks, braziers & plaza edges (`z_index = -6`) |
| `assets/sprites/prop_mushrooms.png` | 140x120 | 1 | 0.45 | 63x54 | Cozy red mushrooms & white wildflowers scattered on meadow (`z_index = -4`) |
| `assets/tiles/tile_floor.png` | 512x512 | 1 | 0.5 | 256x256 | Seamless hand-painted twilight meadow floor (`z_index = -10`) |
| `assets/tiles/tile_wall.png` | 256x144 | 1 | 0.5 | 128x72 | Stepped dusk-ochre cliff wall with scalloped mossy grass lip |
| `assets/vfx/projectile_bolt.png` | 128x220 | 1 | 0.45 | 58x99 | Drawn pointing UP, `BLEND_MODE_ADD`, slight scale pulse |
| `assets/vfx/orbit_ring.png` | 480x480 | 1 | 1.0 | 480x480 | Circular cyan arcane ring (`BLEND_MODE_ADD`, scaled to match `ORBIT_RADIUS * 2`, gentle counter-rotation!) |
| `assets/vfx/glow_gold.png` | 256x256 | 1 | varies | varies | Soft warm amber-gold halo (`BLEND_MODE_ADD`) for chest & braziers |
| `assets/vfx/glow_cyan.png` | 256x256 | 1 | varies | varies | Soft turquoise-cyan halo (`BLEND_MODE_ADD`) for shrine, plaza & obelisk runes |
| `assets/ui/ui_icon_gem.png` | 96x96 | 1 | HUD 42px | 42x42 HUD | Level gem icon beside `LV N` |
| `assets/ui/ui_icon_skull.png` | 96x96 | 1 | HUD 42px | 42x42 HUD | Kill counter skull icon beside kill count |
| `assets/ui/ui_btn_pause.png` | 96x96 | 1 | HUD 88px | 88x88 HUD | Rounded stone pause button top-right |

---

## 4. Build-Lane Gameplay, Camera, Environment, VFX & HUD Upgrades (Hermes Steps 2–6)

### Step A — Camera & Scale Overhaul (The #1 Visual Fix!)
- Update `scripts/balance.gd` & `docs/GDD.md`:
  - **`CAM_ZOOM := 1.25`** (was `0.8`). At `720x1280` viewport, visible world becomes **`576x1024`** world px -> Player Mage (~110x130 world px) now displays at **~138x162 screen px (~13% of screen height)**, matching `storybook_twilight_mockup.jpg`!
  - Adjust enemy spawn distances in `balance.gd` so enemies still spawn just outside the new `576x1024` visible frame:
    - `SPAWN_MIN_DIST := 340.0` (was `420.0`), `REPOSITION_DIST := 1250.0` (was `1700.0`).
  - Keep `ORBIT_RADIUS := 155.0` (was `210.0`, so all 3 orbiting blades + the glowing cyan orbit ring frame the mage tightly and dramatically on screen just like the mockup!).
  - Keep `BOLT_RANGE := 620.0` (matches the tighter camera so bolts fire visibly inside the viewport).

### Step B — True 3/4 Depth via Y-Sorting + Ground Shadows
- Enable `y_sort_enabled = true` on a shared gameplay world container (or put `Player`, `Enemies`, `Landmarks`, `PropsY` as children of a `YSortWorld` `Node2D` with `y_sort_enabled = true`, while keeping `Projectiles` and `Gems` clearly readable).
- Anchor sprite vertical offsets so **every tall object's origin (`y = 0`) sits at its ground feet / plinth base**:
  - `player.tscn`: Sprite offset `y = -48`, ground shadow `shadow_soft.png` at `y = 6`, `HpBack/HpFill` at `y = -118`.
  - `pillar.tscn`: Sprite offset `y = -68` (monumental obelisk towering above its `r 24` base collider!), ground shadow at `y = 8`.
  - `enemy.tscn`: Sprite offset `y = -24` (slime/imp) or `-40` (skeleton), soft ground shadow child `shadow_soft.png` beneath every enemy!
- **60 fps Smooth Procedural Storybook Animation (Eliminates Choppy 2-Frame Feel!):**
  - **Player (`player.gd`):** Swap `player_idle` / `player_run`; when moving: `sprite.frame` cycles 2 frames @ 8 fps + smooth sine bounce (`sprite.position.y = base_y - abs(sin(t*14))*7.0`) + gentle lean rotation (`lerpf(rot, sign(vx)*0.07, 10*delta)`) + `flip_h`; when idle: gentle breathing scale (`1.0 + sin(t*3.5)*0.025`, `1.0 - sin(t*3.5)*0.025`).
  - **Slime (`enemy.gd`):** Elastic 60 fps jelly bounce (`scale.x = base * (1 + sin(t*7)*0.11)`, `scale.y = base * (1 - sin(t*7)*0.13)`, vertical hop `-max(0, -sin(t*7))*12`) + 2-frame expression toggle on jump apex!
  - **Imp (`enemy.gd`):** Energetic 2-frame sprint @ 8 fps + snappy hop arc `-abs(sin(t*11))*10` + tilt `sin(t*11)*0.08` + `flip_h`.
  - **Skeleton (`enemy.gd`):** Heavy 2-frame march @ 5.5 fps + lumbering sway `sin(t*7)*0.06` + `flip_h`.
  - **Hit feedback:** Crisp white flash + `0.10 s` elastic squash punch `(1.22, 0.82) -> (1.0, 1.0)`.

### Step C — Lush Storybook Arena Dressing (`scripts/arena.gd`)
Turn the empty `2880x2880` square into a living **Twilight Storybook Ruins Courtyard** (purely decorative props — **zero extra colliders** so kiting remains buttery smooth!):
1. **Seamless Painted Floor (`z_index = -10`):** Repeating `tile_floor.png` (`512x512` @ `scale 0.5`).
2. **Perimeter Stepped Cliff Walls + Pine Forest Frame:**
   - Repeat `tile_wall.png` along the outer borders.
   - Scatter **24–36 `prop_pine_tree.png` & `prop_bush.png`** organically framing all 4 perimeter edges (slightly overlapping the outer wall band so the courtyard feels nestled inside an enchanted twilight pine forest like the mockup!).
3. **Zone Landmarks Dressed with Flagstones, Braziers & Ruin Props:**
   - **Rune Plaza `(1440, 1440)`:** Place `landmark_plaza.png` (`z_index = -5`) + pulsing `glow_cyan.png` (`BLEND_MODE_ADD`, `modulate.a = 0.45`) + 4 clusters of `prop_flagstones.png` around its rim + 2 glowing `prop_brazier.png` (with flickering `glow_gold.png`!) flanking the north corners.
   - **Pillar Ruins (top-left) & Bridge Posts (bottom-right):** Beneath each of the 8 monumental obelisks (`landmark_pillar.png`), lay a `prop_flagstones.png` base decal (`z_index = -6`) + subtle `glow_cyan.png` over the carved runes; tuck 4–5 decorative `prop_broken_column.png`, `prop_boulder.png`, and `prop_brazier.png` nearby (keeping clear of colliders).
   - **Treasure Chest `(520, 2200)`:** Lay `prop_flagstones.png` underneath + warm pulsing `glow_gold.png` (`BLEND_MODE_ADD`) when closed (fades out when opened).
   - **Mana Shrine `(2180, 640)`:** Lay `prop_flagstones.png` underneath + pulsing `glow_cyan.png` (`BLEND_MODE_ADD`) when active (turns off when spent).
   - **Meadow Details:** Deterministic seeded scatter (`RandomNumberGenerator` with fixed seed `20261219` so screenshots are deterministic!) of ~25 `prop_mushrooms.png`, ~12 `prop_boulder.png`, and ~14 `prop_bush.png` away from the spawn plaza center.

### Step D — Luminous Combat VFX & Twilight Atmosphere
- **Orbit Magic Ring (`player.gd`):** Add an `OrbitRing` `Sprite2D` (`assets/vfx/orbit_ring.png`, `CanvasItemMaterial` `BLEND_MODE_ADD`, scaled so ring diameter matches `ORBIT_RADIUS * 2`, `modulate = Color(0.85, 0.98, 1.0, 0.72)`) inside `OrbitPivot`. Visible whenever `orbit_pivot` has >= 1 blade; counter-rotates smoothly at `-1.2 rad/s` with a subtle alpha pulse!
- **Arcane Bolt (`projectile.tscn` / `projectile.gd`):** Use `assets/vfx/projectile_bolt.png` with `CanvasItemMaterial` `BLEND_MODE_ADD` so the cyan-gold starburst & sparks glow vividly over the twilight meadow!
- **XP Gems (`xp_gem.gd`):** Use `xp_gem.png` (emerald) for `xp < 4` and swap texture to `xp_gem_cyan.png` (sapphire-cyan) for `xp >= 4` (with slight scale `1.15x` for high-XP gems) + soft additive glint!
- **Subtle Twilight Vignette (`hud.gd`):** Optional low-alpha (`0.22`) dark radial edge shading behind HUD elements so the center action pops like a storybook illustration.

### Step E — Cozy Storybook HUD (`scripts/hud.gd`)
Upgrade the top HUD bar to match `storybook_twilight_mockup.jpg` (still 100% code-driven using the 3 new `assets/ui/` textures + Godot `StyleBoxFlat`):
- **XP Bar:** Full-width rounded `ProgressBar` / styled `Panel` with `#251D2B` `4 px` outline, `#222938` dark background, `#68E6FF` bright cyan rounded fill, corner radius `12 px`, plus bold `"XP"` label on left edge.
- **Level (`LV N`):** `TextureRect` (`assets/ui/ui_icon_gem.png`, `42x42`) + bold outlined label (`outline_size = 6`, `outline_color = Color("#251D2B")`).
- **Timer (`MM:SS`):** Centered bold white label with thick `#251D2B` ink outline (`outline_size = 7`).
- **Kill Counter:** `TextureRect` (`assets/ui/ui_icon_skull.png`, `42x42`) + bold outlined kill number.
- **Pause Button:** `TextureButton` using `assets/ui/ui_btn_pause.png` (`96x96` touch target top-right, keeping >= 96 px Android tap target invariant!).
- **Chest Upgrade Title Polish:** While touching `hud.gd` / `main.gd`, show `"TREASURE!"` (instead of `"LEVEL UP"`) when the 3-card overlay is triggered by opening the chest (closes open item #3 in `HANDOFF_SPEC.md` §6!).

---

## 5. Verification Gate for Hermes

After executing Sections 3 & 4:
1. Verify all extracted PNGs (`sips -g pixelWidth -g pixelHeight -g hasAlpha`) + confirm transparent exterior corners (zero white/black boxes!) and intact internal whites (skeleton skull, eyes, mushroom spots).
2. Update `docs/DECISIONS.md`, `docs/GDD.md` (§4, §6, §7 `CAM_ZOOM`/`ORBIT_RADIUS`/`SPAWN_MIN_DIST`), `docs/HANDOFF_SPEC.md`, `docs/CHANGELOG.md`, `docs/BACKLOG.md`, and `docs/progress.html`.
3. Run full verification gate:
   - `bash ~/.hermes/profiles/godot/skills/game-dev/godot-2d-android/scripts/verify.sh ~/Projects/games/dungeon-orbit 300` -> **`ALL OK`**
   - `$G --headless --path $P --quit-after 900 -- --selftest` -> `pause_held=true`, `resumed_ok=true`, `win overlay state=4`
   - `$G --headless --path $P --quit-after 40000 -- --autoplay` -> `greybox: win time=180.0 ...`, 0 ERROR lines
   - `$G --path $P --resolution 720x1280 -- --autoplay --shot=docs/mockups/twilight_v2_gameplay.png --shottime=18` -> inspect via vision side-by-side against `art/reference/storybook_twilight_mockup.jpg` (confirm: close camera framing, lush meadow floor with zero polka-dot tiling, pine trees & flagstones & glowing brazier/plaza/chest, clean alpha cutouts with zero white halo, cyan orbit ring around blades, storybook HUD with gem/skull/pause icons!).
