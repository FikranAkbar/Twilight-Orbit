extends StaticBody2D
## Pillar obstacle (GDD §4): solid for the player, enemies and bolts -> kiting cover.
## Placeholder visual: assets/sprites/landmark_pillar.png (16x32, x3 = 48x96 world px).

const B := preload("res://scripts/balance.gd")


func _ready() -> void:
	add_to_group("solids")
	collision_layer = B.LAYER_SOLID
	collision_mask = 0
