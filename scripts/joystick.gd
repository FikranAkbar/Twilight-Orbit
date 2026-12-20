class_name TouchJoystick
extends Control
## Floating touch joystick, GDD section 3: touch down anywhere with y >= JOY_ZONE_TOP sets the base,
## drag up to JOY_MAX_DRAG px sets the direction, release stops. Mouse works too (emulate_touch_from_mouse).

signal moved(vec: Vector2)

const B := preload("res://scripts/balance.gd")
const TEX_JOY_BASE := preload("res://assets/ui/ui_joystick_base.png")
const TEX_JOY_KNOB := preload("res://assets/ui/ui_joystick_knob.png")

var enabled := true
var _finger := -1
var _base := Vector2.ZERO
var _knob := Vector2.ZERO
var _active := false


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _rest_pos() -> Vector2:
	return Vector2(213.0, size.y - 300.0)


func _input(event: InputEvent) -> void:
	if not enabled:
		return
	if event is InputEventScreenTouch:
		var t := event as InputEventScreenTouch
		if t.pressed and _finger == -1 and t.position.y >= B.JOY_ZONE_TOP:
			_finger = t.index
			_base = t.position
			_knob = t.position
			_active = true
			emit_signal("moved", Vector2.ZERO)
			queue_redraw()
		elif not t.pressed and t.index == _finger:
			_release()
	elif event is InputEventScreenDrag:
		var d := event as InputEventScreenDrag
		if d.index == _finger:
			var off: Vector2 = d.position - _base
			if off.length() > B.JOY_MAX_DRAG:
				off = off.normalized() * B.JOY_MAX_DRAG
			_knob = _base + off
			var v := Vector2.ZERO
			if off.length() > B.JOY_DEADZONE:
				v = off / B.JOY_MAX_DRAG
			emit_signal("moved", v)
			queue_redraw()


func _release() -> void:
	_finger = -1
	_active = false
	emit_signal("moved", Vector2.ZERO)
	queue_redraw()


func _draw() -> void:
	# Storybook compass ring (hollow centre, 256x256) + rune medallion knob (128x128); S8b.
	var base_size := Vector2(B.JOY_BASE_RADIUS * 2.0, B.JOY_BASE_RADIUS * 2.0)
	var knob_size := Vector2(B.JOY_KNOB_RADIUS * 2.0, B.JOY_KNOB_RADIUS * 2.0)
	if _active:
		draw_texture_rect(TEX_JOY_BASE, Rect2(_base - base_size * 0.5, base_size), false, Color(1.0, 1.0, 1.0, 0.78))
		draw_texture_rect(TEX_JOY_KNOB, Rect2(_knob - knob_size * 0.5, knob_size), false, Color(1.0, 1.0, 1.0, 0.92))
	else:
		var rest := _rest_pos()
		draw_texture_rect(TEX_JOY_BASE, Rect2(rest - base_size * 0.5, base_size), false, Color(1.0, 1.0, 1.0, 0.34))
		draw_texture_rect(TEX_JOY_KNOB, Rect2(rest - knob_size * 0.5, knob_size), false, Color(1.0, 1.0, 1.0, 0.42))
