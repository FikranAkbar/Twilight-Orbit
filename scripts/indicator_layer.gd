class_name IndicatorLayer
extends Control
## Off-screen arrows for the landmarks (GDD §3, §8). Draws a 96x96 arrow icon at 40 px
## clamped to the screen edge in the direction of the target; hidden while the target is on screen.

const TEX_CHEST := preload("res://assets/sprites/indicator_chest.png")
const TEX_SHRINE := preload("res://assets/sprites/indicator_shrine.png")

const ICON_DRAW_PX := 40.0  # indicator_*.png are 96x96 v2 badges, drawn at 40 px on the HUD

var _items: Array = []
var _cam_center := Vector2.ZERO
var _cam_zoom := 1.0
var _safe_top := 28.0


func set_indicators(targets: Array, cam_center: Vector2, cam_zoom: float, safe_top: float) -> void:
	_items = targets
	_cam_center = cam_center
	_cam_zoom = cam_zoom
	_safe_top = safe_top
	queue_redraw()


func _draw() -> void:
	var sv: Vector2 = size
	if sv.x <= 0.0 or sv.y <= 0.0:
		return
	var mx: float = 44.0
	var top: float = _safe_top + 130.0
	var bottom: float = 44.0
	var area := Rect2(Vector2(mx, top), Vector2(maxf(1.0, sv.x - mx * 2.0), maxf(1.0, sv.y - top - bottom)))
	var half := ICON_DRAW_PX * 0.5
	for item in _items:
		var world_pos: Vector2 = item["pos"]
		var screen_pos: Vector2 = (world_pos - _cam_center) * _cam_zoom + sv * 0.5
		if area.has_point(screen_pos):
			continue
		var p := Vector2(clampf(screen_pos.x, area.position.x, area.end.x), clampf(screen_pos.y, area.position.y, area.end.y))
		var tex: Texture2D = TEX_CHEST if item["kind"] == "chest" else TEX_SHRINE
		draw_texture_rect(tex, Rect2(p - Vector2(half, half), Vector2(half, half) * 2.0), false)
