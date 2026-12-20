extends Area2D
## Arcane Bolt: flies straight, damages each enemy once, pierces `pierce` extra enemies;
## dies on pillars/walls (group "solids"). Visual: assets/vfx/projectile_bolt.png (128x220, 1 frame,
## drawn pointing UP) at scale 0.45 with BLEND_MODE_ADD + a slight scale pulse.

const BASE_SCALE := 0.45

var dir := Vector2.UP
var speed := 900.0
var damage := 20.0
var pierce := 0
var max_dist := 620.0
var travelled := 0.0
var _t := 0.0
var _hit := {}

@onready var sprite: Sprite2D = $Sprite


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _physics_process(delta: float) -> void:
	_t += delta
	var pulse: float = 1.0 + sin(_t * 18.0) * 0.06
	sprite.scale = Vector2(BASE_SCALE * pulse, BASE_SCALE * pulse)
	var step: Vector2 = dir * speed * delta
	global_position += step
	travelled += step.length()
	if travelled >= max_dist:
		queue_free()


func _on_body_entered(body: Node) -> void:
	if body == null:
		return
	if body.has_method("take_damage"):
		var id: int = body.get_instance_id()
		if _hit.has(id):
			return
		_hit[id] = true
		body.call("take_damage", damage)
		_play_sfx("hit")
		if pierce > 0:
			pierce -= 1
		else:
			queue_free()
	elif body.is_in_group("solids"):
		queue_free()


func _play_sfx(id: String) -> void:
	var scene: Node = get_tree().current_scene
	if scene == null:
		return
	var a: Node = scene.get_node_or_null("Audio")
	if a != null:
		a.call("play", id, 0.0)
