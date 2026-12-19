extends Node2D
## One-shot landmark (GDD §4, §7):
##  chest  - touch (radius 80) -> emits used("chest"); main opens a free 3-card upgrade pick.
##  shrine - stay inside radius 120 for 1.2 s -> heals the player 30 HP, emits used("shrine").
## Visuals: landmark_chest.png (220x220, 2 frames: closed / opened) and landmark_shrine.png
## (220x260, 2 frames: active / spent) at scale 0.5, feet at the bottom of the frame, plus an additive
## glow_gold / glow_cyan halo that pulses while the landmark is still usable.

signal used(kind: String)

const B := preload("res://scripts/balance.gd")
const TEX_CHEST := preload("res://assets/sprites/landmark_chest.png")
const TEX_SHRINE := preload("res://assets/sprites/landmark_shrine.png")
const GLOW_GOLD := preload("res://assets/vfx/glow_gold.png")
const GLOW_CYAN := preload("res://assets/vfx/glow_cyan.png")
const SPRITE_SCALE := 0.5

var kind := "chest"
var radius := 80.0
var charge_time := 1.2
var charge := 0.0
var used_up := false
var player = null
var _t := 0.0
var _glow: Sprite2D = null
var _glow_alpha := 0.45

@onready var sprite: Sprite2D = $Sprite


func setup(k: String, p) -> void:
	kind = k
	player = p
	sprite.hframes = 2
	sprite.frame = 0
	sprite.scale = Vector2(SPRITE_SCALE, SPRITE_SCALE)
	if kind == "chest":
		radius = B.CHEST_RADIUS
		sprite.texture = TEX_CHEST
		sprite.position = Vector2(0.0, -30.0)
		_add_glow(GLOW_GOLD, Vector2(0.0, -34.0), 0.95, 0.5)
	else:
		radius = B.SHRINE_RADIUS
		charge_time = B.SHRINE_CHARGE
		sprite.texture = TEX_SHRINE
		sprite.position = Vector2(0.0, -40.0)
		_add_glow(GLOW_CYAN, Vector2(0.0, -52.0), 1.15, 0.46)


func _add_glow(tex: Texture2D, pos: Vector2, sc: float, alpha: float) -> void:
	_glow = Sprite2D.new()
	_glow.name = "Glow"
	_glow.texture = tex
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_glow.material = mat
	_glow.position = pos
	_glow.scale = Vector2(sc, sc)
	_glow.modulate = Color(1.0, 1.0, 1.0, alpha)
	_glow.z_index = -1
	_glow_alpha = alpha
	add_child(_glow)
	move_child(_glow, 0)


func _process(delta: float) -> void:
	_t += delta
	if _glow != null and not used_up:
		_glow.modulate.a = _glow_alpha * (0.72 + 0.28 * sin(_t * 2.6))


func _physics_process(delta: float) -> void:
	if used_up or player == null or not is_instance_valid(player):
		return
	var d: float = global_position.distance_to(player.global_position)
	if kind == "chest":
		if d <= radius:
			_use()
	else:
		if d <= radius:
			charge += delta
			if charge >= charge_time:
				_use()
				if player.has_method("heal"):
					player.call("heal", B.SHRINE_HEAL)
		else:
			charge = maxf(0.0, charge - delta * 2.0)


func _use() -> void:
	used_up = true
	sprite.frame = 1
	if _glow != null:
		_glow.visible = false
	emit_signal("used", kind)
	print("greybox: landmark used ", kind)
