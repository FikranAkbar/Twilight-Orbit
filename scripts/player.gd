extends CharacterBody2D
## Player on the wide arena (GDD v0.6 §2, §3, §7): joystick/debug movement with move_and_slide against
## pillars and walls, Camera2D that follows with limits (zoom 1.25), auto-fire bolts at the nearest enemy,
## orbit blades + additive orbit ring, HP + i-frames, upgrade effects.
## Visual: player_idle.png (220x260, 1 frame) / player_run.png (880x260, 4 frames @ 10 fps) at scale 0.5,
## sprite offset y -48 (feet at the collider bottom), 60 fps procedural breathing / hop bob / lean.

signal died

const B := preload("res://scripts/balance.gd")
const L := preload("res://scripts/world_layout.gd")
const ProjectileScene := preload("res://scenes/gameplay/projectile.tscn")
const BladeScene := preload("res://scenes/gameplay/orbit_blade.tscn")
const TEX_IDLE := preload("res://assets/sprites/player_idle.png")
const TEX_RUN := preload("res://assets/sprites/player_run.png")
const TEX_RING := preload("res://assets/vfx/orbit_ring.png")
const IDLE_FRAMES := 1
const RUN_FRAMES := 4
const RUN_FPS := 10.0
const SPRITE_SCALE := 0.5
const SPRITE_BASE_Y := -48.0

var max_hp := B.PLAYER_HP
var hp := B.PLAYER_HP
var move_speed := B.PLAYER_SPEED
var invuln := 0.0
var input_vec := Vector2.ZERO
var bolt_damage := B.BOLT_DAMAGE
var bolt_interval := B.BOLT_INTERVAL
var bolt_speed := B.BOLT_SPEED
var bolt_range := B.BOLT_RANGE
var multi_shot := 1
var pierce := 0
var orbit_damage := B.ORBIT_DAMAGE
var orbit_angle := 0.0
var magnet_radius := B.MAGNET_RADIUS
var fire_timer := 0.4
var alive := true
var showcase := false
var _anim_t := 0.0
var _facing := 1
var _blades: Array = []
var _ring: Sprite2D = null

@onready var hp_back: NinePatchRect = $HpBack
@onready var hp_fill: NinePatchRect = $HpFill
@onready var orbit_pivot: Node2D = $OrbitPivot
@onready var sprite: Sprite2D = $Sprite
@onready var camera: Camera2D = $Camera


func _ready() -> void:
	collision_layer = B.LAYER_PLAYER
	collision_mask = B.LAYER_SOLID
	camera.zoom = Vector2(B.CAM_ZOOM, B.CAM_ZOOM)
	camera.limit_left = 0
	camera.limit_top = 0
	camera.limit_right = int(L.WORLD_SIZE)
	camera.limit_bottom = int(L.WORLD_SIZE)
	camera.make_current()
	sprite.texture = TEX_IDLE
	sprite.hframes = IDLE_FRAMES
	sprite.frame = 0
	sprite.position = Vector2(0.0, SPRITE_BASE_Y)
	sprite.scale = Vector2(SPRITE_SCALE, SPRITE_SCALE)
	_build_ring()
	_update_hp_bar()


func _build_ring() -> void:
	# additive cyan ring framing the blades; diameter = ORBIT_RADIUS * 2 (GDD §6 orbit_ring)
	_ring = Sprite2D.new()
	_ring.name = "OrbitRing"
	_ring.texture = TEX_RING
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_ring.material = mat
	var d: float = B.ORBIT_RADIUS * 2.0
	_ring.scale = Vector2(d / 480.0, d / 480.0)
	_ring.modulate = Color(0.85, 0.98, 1.0, 0.72)
	_ring.z_index = -1
	_ring.visible = false
	orbit_pivot.add_child(_ring)


func _physics_process(delta: float) -> void:
	if not alive:
		return
	invuln = maxf(0.0, invuln - delta)
	if showcase:
		# live-diorama main menu: idle breathing + slowly circling showcase blades, no input, no auto-fire
		velocity = Vector2.ZERO
		_update_anim(delta, Vector2.ZERO)
		_update_orbit(delta)
		return
	var dir: Vector2 = input_vec
	if dir.length() < 0.01:
		dir = Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if dir.length() > 1.0:
		dir = dir.normalized()
	velocity = dir * move_speed
	move_and_slide()
	var lo: float = L.WALL_THICK + B.PLAYER_RADIUS
	var hi: float = L.WORLD_SIZE - L.WALL_THICK - B.PLAYER_RADIUS
	global_position.x = clampf(global_position.x, lo, hi)
	global_position.y = clampf(global_position.y, lo, hi)
	_update_anim(delta, dir)
	_update_orbit(delta)
	fire_timer -= delta
	if fire_timer <= 0.0:
		var target = _nearest_enemy()
		if target != null:
			_fire_at(target)
			fire_timer = bolt_interval
		else:
			fire_timer = 0.05


func _update_anim(delta: float, dir: Vector2) -> void:
	# 1-frame idle (breathing scale) / 4-frame run @ 10 fps + 60 fps hop bob + lean + flip_h
	_anim_t += delta
	var moving: bool = dir.length() > 0.05
	if absf(dir.x) > 0.1:
		_facing = 1 if dir.x > 0.0 else -1
	var want: Texture2D = TEX_RUN if moving else TEX_IDLE
	if sprite.texture != want:
		sprite.texture = want
		sprite.hframes = RUN_FRAMES if moving else IDLE_FRAMES
		sprite.frame = 0
	sprite.flip_h = _facing < 0
	if moving:
		sprite.frame = int(_anim_t * RUN_FPS) % sprite.hframes
		sprite.position.y = SPRITE_BASE_Y - absf(sin(_anim_t * 14.0)) * 7.0
		sprite.rotation = lerpf(sprite.rotation, clampf(dir.x * 0.07, -0.07, 0.07), minf(1.0, 10.0 * delta))
		sprite.scale = Vector2(SPRITE_SCALE, SPRITE_SCALE)
	else:
		sprite.frame = 0
		sprite.position.y = lerpf(sprite.position.y, SPRITE_BASE_Y, minf(1.0, 12.0 * delta))
		sprite.rotation = lerpf(sprite.rotation, 0.0, minf(1.0, 12.0 * delta))
		var b: float = sin(_anim_t * 3.5) * 0.025
		sprite.scale = Vector2(SPRITE_SCALE * (1.0 + b), SPRITE_SCALE * (1.0 - b))


func _update_orbit(delta: float) -> void:
	if _blades.is_empty():
		if _ring != null:
			_ring.visible = false
		return
	var spd: float = B.ORBIT_SPEED * (0.6 if showcase else 1.0)
	orbit_angle = fposmod(orbit_angle + spd * delta, TAU)
	for i in _blades.size():
		var a: float = orbit_angle + TAU * float(i) / float(_blades.size())
		(_blades[i] as Node2D).position = Vector2(cos(a), sin(a)) * B.ORBIT_RADIUS
	if _ring != null:
		_ring.visible = true
		_ring.rotation += B.ORBIT_RING_SPIN * delta
		_ring.modulate.a = 0.72 * (0.82 + 0.18 * sin(_anim_t * 3.0))


func set_menu_showcase(on: bool) -> void:
	# Live-diorama main menu (GDD §5/§8): park the mage at the plaza with 3 showcase orbit blades + OrbitRing,
	# input and auto-fire off, HP bar hidden. Off: clear the showcase blades and restore the normal loadout.
	showcase = on
	input_vec = Vector2.ZERO
	fire_timer = 0.4
	_clear_blades()
	if on:
		global_position = L.SPAWN_POS
		velocity = Vector2.ZERO
		orbit_angle = 0.6
		for i in 3:
			_add_blade()
		_set_hp_bar_visible(false)
	else:
		orbit_angle = 0.0
		_set_hp_bar_visible(true)
		_update_hp_bar()


func _clear_blades() -> void:
	for b in _blades:
		if is_instance_valid(b):
			b.queue_free()
	_blades.clear()


func _set_hp_bar_visible(on: bool) -> void:
	if hp_back != null:
		hp_back.visible = on
	if hp_fill != null:
		hp_fill.visible = on


func showcase_blade_count() -> int:
	return _blades.size()


func is_ring_visible() -> bool:
	return _ring != null and _ring.visible


func _nearest_enemy():
	var best = null
	var best_d: float = bolt_range
	for e in get_tree().get_nodes_in_group("enemies"):
		if e.hp <= 0.0:
			continue
		var d: float = global_position.distance_to(e.global_position)
		if d <= best_d:
			best_d = d
			best = e
	return best


func _fire_at(target) -> void:
	var container: Node = get_tree().current_scene.get_node("Projectiles")
	var base_angle: float = (target.global_position - global_position).angle()
	_play_sfx("shoot")
	for i in multi_shot:
		var ang: float = base_angle
		if multi_shot > 1:
			ang += deg_to_rad(B.BOLT_MULTI_SPREAD_DEG) * (float(i) - float(multi_shot - 1) * 0.5)
		var p = ProjectileScene.instantiate()
		p.dir = Vector2.from_angle(ang)
		p.speed = bolt_speed
		p.damage = bolt_damage
		p.pierce = pierce
		p.max_dist = bolt_range
		p.rotation = ang + PI * 0.5
		container.add_child(p)
		p.global_position = global_position + p.dir * 44.0


func _play_sfx(id: String, pitch: float = 0.0) -> void:
	var scene: Node = get_tree().current_scene
	if scene == null:
		return
	var a: Node = scene.get_node_or_null("Audio")
	if a != null:
		a.call("play", id, pitch)


func take_damage(amount: float) -> void:
	if not alive or invuln > 0.0:
		return
	hp -= amount
	invuln = B.PLAYER_IFRAMES
	_play_sfx("hurt")
	_update_hp_bar()
	modulate = Color(1.0, 0.45, 0.45)
	var tw := create_tween()
	tw.tween_property(self, "modulate", Color.WHITE, 0.18)
	if hp <= 0.0:
		hp = 0.0
		alive = false
		emit_signal("died")


func heal(amount: float) -> void:
	if not alive:
		return
	hp = minf(max_hp, hp + amount)
	_update_hp_bar()
	print("greybox: player heal +", amount, " hp=", hp)


func apply_upgrade(id: String) -> void:
	match id:
		"damage_up":
			bolt_damage += 8.0
		"fire_rate_up":
			bolt_interval = maxf(B.BOLT_MIN_INTERVAL, bolt_interval * 0.85)
		"multi_shot":
			multi_shot += 1
		"pierce":
			pierce += 1
		"orbit_blade":
			_add_blade()
		"orbit_damage":
			orbit_damage += 10.0
			for b in _blades:
				b.damage = orbit_damage
		"move_speed":
			move_speed += 40.0
		"max_hp":
			max_hp += 20.0
			hp = minf(max_hp, hp + 20.0)
			_update_hp_bar()
		"magnet":
			magnet_radius += 40.0
	print("greybox: upgrade ", id)


func _add_blade() -> void:
	var blade = BladeScene.instantiate()
	blade.damage = orbit_damage
	orbit_pivot.add_child(blade)
	if _ring != null:
		orbit_pivot.move_child(_ring, 0)
	_blades.append(blade)
	var n: int = _blades.size()
	var a: float = orbit_angle + TAU * float(n - 1) / float(n)
	blade.position = Vector2(cos(a), sin(a)) * B.ORBIT_RADIUS


func _update_hp_bar() -> void:
	# S8b: 9-slice fill capsule (72x12 max, inset 4 px inside the 80x18 frame), hidden at 0 HP
	# so the patch margins never leave a sliver.
	var ratio := clampf(hp / max_hp, 0.0, 1.0)
	hp_fill.size.x = 72.0 * ratio
	hp_fill.visible = ratio > 0.0 and not showcase and hp_back.visible