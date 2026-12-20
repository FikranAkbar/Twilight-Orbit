extends Area2D
## Orbit blade: damages every enemy body it overlaps (one hit per pass).

var damage := 25.0


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	# continuous chakram spin (GDD §6, 11 rad/s); the orbit position is set by player.gd.
	rotation += 11.0 * delta


func _on_body_entered(body: Node) -> void:
	if body != null and body.has_method("take_damage"):
		body.call("take_damage", damage)
		var scene: Node = get_tree().current_scene
		if scene != null:
			var a: Node = scene.get_node_or_null("Audio")
			if a != null:
				a.call("play", "orb_hit", 0.0)
