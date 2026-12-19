extends RefCounted
## 9 MVP upgrades (GDD §7). Effects are applied in player.gd apply_upgrade().

const LIST := [
	{"id": "damage_up", "name": "ARCANE BOLT", "desc": "+8 damage per bolt", "max": 5},
	{"id": "fire_rate_up", "name": "FIRE RATE", "desc": "-15% time between bolts", "max": 5},
	{"id": "multi_shot", "name": "MULTI-SHOT", "desc": "+1 bolt per shot", "max": 4},
	{"id": "pierce", "name": "PIERCE", "desc": "Bolts pierce +1 enemy", "max": 3},
	{"id": "orbit_blade", "name": "ORBIT BLADE", "desc": "+1 blade circling you", "max": 3},
	{"id": "orbit_damage", "name": "SHARP BLADES", "desc": "+10 blade damage", "max": 4},
	{"id": "move_speed", "name": "SWIFTNESS", "desc": "+40 move speed", "max": 4},
	{"id": "max_hp", "name": "VITALITY", "desc": "+20 max HP, heal 20", "max": 5},
	{"id": "magnet", "name": "XP MAGNET", "desc": "+40 gem magnet radius", "max": 3},
]
