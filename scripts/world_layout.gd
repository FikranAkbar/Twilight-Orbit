extends RefCounted
## Fixed 2880x2880 courtyard layout (GDD §4, matches art/reference/expanded_map_overview.jpg):
## centre rune plaza, top-left pillar ruins, top-right mana shrine, bottom-left treasure chest,
## bottom-right bridge-post chokepoint. World px; all values multiples of 48 (16 px grid x3).

const WORLD_SIZE := 2880.0
const WALL_THICK := 48.0
const SPAWN_POS := Vector2(1440.0, 1440.0)
const PLAZA_POS := Vector2(1440.0, 1440.0)
const PLAZA_SCALE := 0.65  # landmark_plaza.png is 560x420 (2x retina) -> 364x273 world px

const PILLARS := [
	Vector2(520.0, 760.0), Vector2(700.0, 640.0), Vector2(860.0, 520.0),
	Vector2(600.0, 520.0), Vector2(790.0, 820.0), Vector2(470.0, 560.0),
	Vector2(2080.0, 2060.0), Vector2(2320.0, 2240.0),
]

const CHEST_POS := Vector2(520.0, 2200.0)
const SHRINE_POS := Vector2(2180.0, 640.0)
