extends CharacterBody2D
## Enemy (GDD v0.6 §7): walks at the player, slides on pillars/walls, deals contact damage,
## drops XP through died(pos, xp). Visual per type via cfg["tex"] (2-frame horizontal strip, hframes 2)
## + 60 fps procedural motion: slime elastic squash/hop, imp hop arc/tilt, skeleton heavy sway.

signal died(pos: Vector2, xp: int)

const B := preload("res://scripts/balance.gd")
const SHADOW_TEX := preload("res://assets/sprites/shadow_soft.png")
const HP_BAR_TEX := preload("res://assets/ui/ui_hp_bar.png")
const SPRITE_SCALE := 0.5
const HIT_TIME := 0.10
const HP_BACK_W := 52.0
const HP_BACK_H := 10.0
const HP_FILL_W := 46.0
const HP_FILL_H := 6.0
const HP_FILL_TINT := Color(0.921569, 0.294118, 0.34902, 1.0)  # "#EB4B59" crimson

static var _hp_back_tex: AtlasTexture
static var _hp_fill_tex: AtlasTexture

var type_id := "slime"
var hp := 30.0
var max_hp := 30.0
var speed := 115.0
var contact_dmg := 8.0
var xp := 1
var radius := 20.0
var tex: Texture2D = null
var hframes := 2
var fps := 5.0
var contact_cd := 0.0
var target = null
var _anim := 0.0
var _hit_t := 0.0
var _sprite_base_y := -24.0
var _hp_back: NinePatchRect
var _hp_fill: NinePatchRect

@onready var sprite: Sprite2D = $Sprite
@onready var shape: CollisionShape2D = $CollisionShape2D


func setup(id: String, cfg: Dictionary, p) -> void:
	type_id = id
	max_hp = cfg["hp"]
	hp = max_hp
	speed = cfg["speed"]
	contact_dmg = cfg["dmg"]
	xp = int(cfg["xp"])
	radius = cfg["radius"]
	tex = cfg["tex"]
	hframes = int(cfg["hframes"])
	fps = float(cfg.get("fps", 5.0))
	target = p


func _ready() -> void:
	add_to_group("enemies")
	collision_layer = B.LAYER_ENEMY
	collision_mask = B.LAYER_SOLID
	var c := CircleShape2D.new()
	c.radius = radius
	shape.shape = c
	sprite.texture = tex
	sprite.hframes = hframes
	sprite.scale = Vector2(SPRITE_SCALE, SPRITE_SCALE)
	_sprite_base_y = -40.0 if type_id == "skeleton" else -24.0
	sprite.position = Vector2(0.0, _sprite_base_y)

	# soft ground shadow under every enemy
	var shadow := Sprite2D.new()
	shadow.name = "Shadow"
	shadow.texture = SHADOW_TEX
	shadow.position = Vector2(0.0, 10.0)
	var sh_scale: float = 0.62 if type_id == "skeleton" else 0.46
	shadow.scale = Vector2(sh_scale, sh_scale * 0.85)
	shadow.modulate = Color(1.0, 1.0, 1.0, 0.5)
	add_child(shadow)
	move_child(shadow, 0)

	var frame_h: float = 48.0
	if tex != null:
		frame_h = float(tex.get_height()) * SPRITE_SCALE
	var top: float = _sprite_base_y - frame_h * 0.5 - 10.0
	# S8b storybook HP bar: shared 2-frame slice of ui_hp_bar.png (160x36 frames). Vertical patch
	# margins are 0 so the 36 px tall art is squashed into the 10 px / 6 px enemy bars instead of
	# keeping 1:1 border rows (6+6 > 10 overlapped and glitched); horizontal caps 12/12.
	if _hp_back_tex == null:
		_hp_back_tex = _make_hp_atlas(Rect2(0, 0, 160, 36))
		_hp_fill_tex = _make_hp_atlas(Rect2(160, 0, 160, 36))
	_hp_back = NinePatchRect.new()
	_hp_back.name = "HpBack"
	_hp_back.texture = _hp_back_tex
	_hp_back.patch_margin_left = 12
	_hp_back.patch_margin_right = 12
	_hp_back.patch_margin_top = 0
	_hp_back.patch_margin_bottom = 0
	_hp_back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hp_back.position = Vector2(-HP_BACK_W * 0.5, top)
	_hp_back.size = Vector2(HP_BACK_W, HP_BACK_H)
	_hp_back.visible = false
	add_child(_hp_back)
	_hp_fill = NinePatchRect.new()
	_hp_fill.name = "HpFill"
	_hp_fill.texture = _hp_fill_tex
	_hp_fill.modulate = HP_FILL_TINT
	_hp_fill.patch_margin_left = 12
	_hp_fill.patch_margin_right = 12
	_hp_fill.patch_margin_top = 0
	_hp_fill.patch_margin_bottom = 0
	_hp_fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hp_fill.position = Vector2(-HP_FILL_W * 0.5, top + (HP_BACK_H - HP_FILL_H) * 0.5)
	_hp_fill.size = Vector2(HP_FILL_W, HP_FILL_H)
	_hp_fill.visible = false
	add_child(_hp_fill)


static func _make_hp_atlas(region: Rect2) -> AtlasTexture:
	var t := AtlasTexture.new()
	t.atlas = HP_BAR_TEX
	t.region = region
	return t


func _physics_process(delta: float) -> void:
	if target == null or not is_instance_valid(target):
		return
	_anim += delta
	contact_cd = maxf(0.0, contact_cd - delta)
	var to_p: Vector2 = target.global_position - global_position
	var dist: float = to_p.length()
	if dist > 0.001:
		velocity = to_p / dist * speed
		move_and_slide()
		sprite.flip_h = to_p.x < 0.0
	_update_anim(delta)
	if dist <= radius + B.PLAYER_RADIUS and contact_cd <= 0.0:
		contact_cd = B.CONTACT_COOLDOWN
		if target.has_method("take_damage"):
			target.call("take_damage", contact_dmg)


func _update_anim(delta: float) -> void:
	var sc := Vector2(SPRITE_SCALE, SPRITE_SCALE)
	if sprite.hframes > 1:
		sprite.frame = int(_anim * fps) % sprite.hframes
	match type_id:
		"slime":
			# elastic 60 fps jelly bounce + hop, 2-frame expression toggle on the apex
			var s: float = sin(_anim * 7.0)
			sc = Vector2(SPRITE_SCALE * (1.0 + s * 0.11), SPRITE_SCALE * (1.0 - s * 0.13))
			sprite.position.y = _sprite_base_y - maxf(0.0, -s) * 12.0
			sprite.rotation = 0.0
		"imp":
			sprite.position.y = _sprite_base_y - absf(sin(_anim * 11.0)) * 10.0
			sprite.rotation = sin(_anim * 11.0) * 0.08
		_:
			sprite.position.y = _sprite_base_y
			sprite.rotation = sin(_anim * 7.0) * 0.06
	if _hit_t > 0.0:
		_hit_t = maxf(0.0, _hit_t - delta)
		var k: float = _hit_t / HIT_TIME
		sc *= Vector2(1.0 + 0.22 * k, 1.0 - 0.18 * k)
	sprite.scale = sc


func take_damage(amount: float) -> void:
	if hp <= 0.0:
		return
	hp -= amount
	_hp_back.visible = true
	_hp_fill.size.x = HP_FILL_W * clampf(hp / max_hp, 0.0, 1.0)
	_hp_fill.visible = hp > 0.0
	# 0.10 s elastic squash punch on the sprite only, collider untouched
	_hit_t = HIT_TIME
	modulate = Color(1.8, 1.8, 1.8)
	var tw := create_tween()
	tw.tween_property(self, "modulate", Color.WHITE, 0.12)
	if hp <= 0.0:
		die()


func die() -> void:
	emit_signal("died", global_position, xp)
	queue_free()
