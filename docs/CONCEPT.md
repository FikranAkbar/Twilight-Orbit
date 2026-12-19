# Twilight Orbit — Concept (one page)

> Renamed from "Dungeon Orbit" on 2026-12-20 (v1.0 wrapper). Folder slug: `dungeon-orbit`.

## Pitch (one sentence)
A lone hooded mage roams a 2880x2880 px ruined courtyard, auto-casting bolts at the nearest monster while one thumb drags to kite the horde around pillars, crack open a treasure chest, charge a mana shrine and magnet XP gems in for a 3-minute run.

## Core loop
Player drags one thumb to kite the horde through the courtyard -> auto-fired bolts and orbiting blades kill the chasers -> kills drop XP gems that magnet in -> level-up pauses the run and the player picks 1 of 3 upgrades -> edge arrows pull the player toward the one chest and one shrine -> the horde densifies for 3:00 and the run ends in Win or Game Over.
*One-sentence core mechanic: dodge-and-position while weapons fire themselves.*

## Unique twist
The arena is a wide bounded courtyard (~5 x 2.8 screens at camera zoom 1.25), not one screen: pillars are kiting cover for the player and slide the enemies, and two one-shot landmarks (chest = free upgrade card, shrine = +30 HP after standing in it 1.2 s) give the run a route to choose under pressure.

## Session & scope
- Session length: 3 min run (+ <= 30 s retry)
- Content budget (max): 1 bounded arena 2880x2880, 5 zones (plaza, pillar ruins, shrine, chest, bridge posts), 3 enemy types, 9 upgrades, 1 projectile weapon + orbit blades, 1 chest + 1 shrine, 2 edge indicators, 1 live-diorama main menu, 1 local save file (`user://save.cfg`: best time, best kills, wins, sound mute)
- Cut list (drop first if time runs out):
  1. Mini-boss + edge arrow for it (v0.4)
  2. Water/moat tiles and braziers in the bottom-right zone
  3. Second chest (map overview shows two; v0.3 ships one)
  4. Infinite-map chunks
  5. Ricochet / split projectiles
  6. Meta-progression coins + shop

## Platform & screen
- Platform: Android (Godot 4.7.2, gl_compatibility), tested on a physical phone via USB
- Orientation: portrait — viewport 720x1280; world 2880x2880 with Camera2D zoom 1.25 (visible 576x1024)
- Art: Twilight Storybook v2 hand-drawn — 2x retina PNGs at scale 0.5 (Linear filter, full RGBA), 1-2 drawn frames + 60 fps procedural motion, additive VFX (see GDD §4/§6; art from `art/twilight_v2/`)

## Controls (touch)
- Floating joystick: touch anywhere below the HUD row (y >= 320); base 240 px, knob 96 px, max drag 90 px; release = stop.
- Auto-aim + auto-fire (no attack button). Pause button 96x96 top-right.
- Main menu: logo, Best pill, PLAY 440x120, sound toggle 96x96, Guide modal (HOW TO PLAY, GOT IT 340x104).
- Upgrade cards (vw-80)x200 with `ui_card_bg` 9-slice; pause: RESUME / RETRY / MAIN MENU + sound toggle; end screens: RETRY + MAIN MENU + NEW BEST badge.

## Fun question (must be true)
"With only placeholder blocks, does kiting the horde around the pillars, racing the edge arrows to the chest/shrine, and building orbit blades feel tense enough in the last 30 seconds that I press Retry?"

## Open questions / defaults taken
Taken as DEFAULT on 2026-12-19 (user did not answer the v0.2 GDD section 9 questions):
- Bounded arena 2880x2880 (not infinite) — matches the overview map; camera zoom 1.25 (v0.6)
- Shrine = +30 HP after 1.2 s inside, one use; Chest = free 1-of-3 upgrade card, one use
- Run length stays 3:00 Win, no boss yet (boss = v0.4)
- Title **Twilight Orbit** (renamed 2026-12-20 from the v0.3 DEFAULT "Dungeon Orbit"); main menu live diorama + local save added in v1.0
- Art: Twilight Storybook v2 hand-drawn (override 2026-12-19, G3 still open): 2x retina PNGs at scale 0.5, Linear filter, 1-2 drawn frames + procedural motion + additive VFX; every world visual is a file-replaceable PNG (HUD uses 3 `ui_*` icons + code-drawn bars)
- Upgrades: 9 (added XP MAGNET to the v0.2 list)
All override-able until G3 passes.