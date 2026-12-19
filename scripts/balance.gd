extends RefCounted
## Tunables for the expanded-arena build (GDD v0.3 §3, §4, §7). Source of truth: docs/GDD.md.
## Change a number here only after it is written into the GDD.

# World / camera
const WORLD_SIZE := 2880.0
const WALL_THICK := 48.0
const CAM_ZOOM := 1.25
const SPAWN_MARGIN := 60.0
const REPOSITION_DIST := 1250.0
const REPOSITION_EVERY := 0.5

# Player
const PLAYER_HP := 100.0
const PLAYER_SPEED := 420.0
const PLAYER_RADIUS := 36.0
const PLAYER_IFRAMES := 0.5
const MAGNET_RADIUS := 160.0
const MAGNET_SPEED := 600.0
const PICKUP_RADIUS := 48.0

# Main weapon: Arcane Bolt
const BOLT_DAMAGE := 20.0
const BOLT_INTERVAL := 0.55
const BOLT_SPEED := 900.0
const BOLT_RANGE := 620.0
const BOLT_MIN_INTERVAL := 0.18
const BOLT_MULTI_SPREAD_DEG := 7.0

# Orbit blades
const ORBIT_RADIUS := 155.0
const ORBIT_SPEED := 2.6
const ORBIT_DAMAGE := 25.0
const ORBIT_BLADE_RADIUS := 24.0

# Run / progression
const RUN_TIME := 180.0
const XP_BASE := 5
const XP_STEP := 3
const GEM_CAP := 120

# Landmarks
const CHEST_RADIUS := 80.0
const SHRINE_RADIUS := 120.0
const SHRINE_CHARGE := 1.2
const SHRINE_HEAL := 30.0
const PILLAR_RADIUS := 24.0

# Spawner
const SPAWN_INTERVAL_START := 1.0
const SPAWN_INTERVAL_STEP := 0.10
const SPAWN_INTERVAL_MIN := 0.35
const SPAWN_MAX_ALIVE := 60
const SPAWN_MIN_DIST := 340.0
const SPAWN_RETRY := 8

# Enemy contact
const CONTACT_COOLDOWN := 0.7

# Physics layers (bit values): 1 player body, 2 enemies, 4 solids (walls, pillars)
const LAYER_PLAYER := 1
const LAYER_ENEMY := 2
const LAYER_SOLID := 4

# HUD (720x1280 logical screen)
const HUD_TOP := 150.0
const JOY_ZONE_TOP := 320.0
const JOY_BASE_RADIUS := 120.0
const JOY_KNOB_RADIUS := 48.0
const JOY_MAX_DRAG := 90.0
const JOY_DEADZONE := 12.0
const INDICATOR_MARGIN_X := 44.0
const INDICATOR_TOP_EXTRA := 130.0
const INDICATOR_BOTTOM_EXTRA := 44.0
const INDICATOR_ICON_SCALE := 2.0

# v2 visual constants
const ORBIT_RING_SPIN := -1.2
const PROP_SEED := 20261219

# Enemy table: GDD §7 (horizontal strips, hframes along x)
const ENEMIES := {
	"slime": {"hp": 30.0, "speed": 115.0, "dmg": 8.0, "xp": 1, "radius": 24.0, "from": 0.0, "hframes": 2, "fps": 5.0, "tex": preload("res://assets/sprites/enemy_slime.png")},
	"imp": {"hp": 45.0, "speed": 230.0, "dmg": 10.0, "xp": 2, "radius": 22.0, "from": 20.0, "hframes": 2, "fps": 7.0, "tex": preload("res://assets/sprites/enemy_imp.png")},
	"skeleton": {"hp": 120.0, "speed": 100.0, "dmg": 16.0, "xp": 4, "radius": 32.0, "from": 60.0, "hframes": 2, "fps": 5.5, "tex": preload("res://assets/sprites/enemy_skeleton.png")},
}
