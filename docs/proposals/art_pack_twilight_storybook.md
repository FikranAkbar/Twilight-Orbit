# Art Pack Proposal — Twilight Storybook Ruins (`art/twilight_storybook/`)

Date: 2026-12-19  
Author: Antigravity (Assets + Visual Brainstorm lane)  
Target Pack: `art/twilight_storybook/` (`manifest.json` + 17 staged RGBA PNGs)  
Visual Reference: `art/reference/storybook_twilight_mockup.jpg`  
Contract: `docs/HANDOFF_SPEC.md` v0.7 §3 (100% zero-code drop-in matching all 17 ids, frame sizes, frame counts, `world_scale: 0.5`, `screen_filter: "linear"`, and animation FPS)

## 1. Visual Direction (User-Approved Twilight Storybook)

The user chose **Twilight Storybook Ruins** (`art/reference/storybook_twilight_mockup.jpg`) over glossy dark-fantasy HD 2D:
- **Hand-drawn 2D Storybook / Ligne Claire craft:** Warm deep umber-indigo ink outlines (`#251D2B`), matte 2–3 tone flat storybook cel-shading (no glossy 3D plastic gradients), cool-twilight ground contact shadows.
- **Organic Painterly Environment (zero rigid tile grid):**
  - `tiles/tile_floor.png` (`256x256`, 4-way seamless): velvety dusk-teal mossy meadow with feathered watercolor tone washes and delicate grass blade tufts (zero hard borders or repeating wallpaper dots).
  - `tiles/tile_wall.png` (`256x96`, horizontally seamless): stepped dusk-ochre earthen cliff rock face topped with an overhanging scalloped twilight-moss grass lip (exact 48 world px wall band at `scale 0.5`).
- **Storybook Characters & Landmarks:**
  - Hooded matte teal-sage mage (`player_idle` 6f@10, `player_run` 8f@12) with glowing cyan eyes, blink on frame 4, warm brown leather gear, and carved wooden crystal staff.
  - Cozy flat cel-shaded Purple Slime (8f@12), Horned Crimson Imp (8f@12), and Chunky Ivory Skeleton wielding a weathered dungeon shortsword (8f@10).
  - Starburst cyan-gold Arcane Bolt (4f@16, pointing UP), hand-inked 4-blade steel Chakram Orbit Blade (1f, spins 12 rad/s), twinkling faceted Emerald XP Gem (6f@10).
  - Mossy rune obelisk pillar with tiny red-capped storybook mushrooms at the base, warm oak-and-gold Treasure Chest (closed/opened), glowing turquoise Mana Shrine basin (active/spent), circular carved Rune Plaza decal with mossy edges, and gold/cyan HUD edge arrow badges.

## 2. Migration Notes for Hermes (Build Lane — SOP §3.1)

Every single id, `frame_w`, `frame_h`, `frames`, `sheet_w`, `sheet_h`, `world_scale` (`0.5`), `screen_filter` (`linear`), and `fps` matches `docs/HANDOFF_SPEC.md` v0.7 §3.2 identically — **no scene, collider, or script dimension changes are required**:
1. Update `docs/DECISIONS.md` (user selected Twilight Storybook Ruins style), `docs/GDD.md` §4/§6 style description, and `docs/HANDOFF_SPEC.md` §3.2 current pack pointer (`art/twilight_storybook/`).
2. Probe & copy `art/twilight_storybook/sprites/*.png -> assets/sprites/` and `art/twilight_storybook/tiles/*.png -> assets/tiles/`.
3. Verify with `verify.sh`, `--selftest`, `--autoplay`, and a `720x1280` windowed gameplay screenshot.
