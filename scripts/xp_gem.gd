extends Node2D
## XP Gem: drifts to the player inside magnet_radius, collected inside PICKUP_RADIUS.
## Visual: xp_gem.png (emerald, 72x96) for xp < 4, xp_gem_cyan.png for xp >= 4 at 1.15x, scale 0.45,
## 60 fps sine hover + scale glint.

signal collected(amount: int)

const B := preload("res://scripts/balance.gd")
const TEX_GEM := preload("res://assets/sprites/xp_gem.png")
const TEX_GEM_CYAN := preload("res://assets/sprites/xp_gem_cyan.png")
const BASE_SCALE := 0.45

var xp := 1
var target = null
var _t := 0.0
var _scale := BASE_SCALE

@onready var sprite: Sprite2D = $Sprite


func _ready() -> void:
	add_to_group("gems")
	if xp >= 4:
		sprite.texture = TEX_GEM_CYAN
		_scale = BASE_SCALE * 1.15
	sprite.scale = Vector2(_scale, _scale)


func _physics_process(delta: float) -> void:
	_t += delta
	sprite.position.y = sin(_t * 5.0) * 4.0
	var g: float = 1.0 + sin(_t * 6.0) * 0.05
	sprite.scale = Vector2(_scale * g, _scale * g)
	if target == null or not is_instance_valid(target):
		return
	var to_p: Vector2 = target.global_position - global_position
	var d: float = to_p.length()
	if d <= B.PICKUP_RADIUS:
		emit_signal("collected", xp)
		queue_free()
	elif d <= target.magnet_radius:
		global_position += to_p.limit_length(B.MAGNET_SPEED * delta)
