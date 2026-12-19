class_name TouchJoystick
extends Control
## Floating touch joystick, GDD section 3: touch down anywhere with y >= JOY_ZONE_TOP sets the base,
## drag up to JOY_MAX_DRAG px sets the direction, release stops. Mouse works too (emulate_touch_from_mouse).

signal moved(vec: Vector2)

const B := preload("res://scripts/balance.gd")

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
	if _active:
		draw_circle(_base, B.JOY_BASE_RADIUS, Color(0.92, 0.96, 1.0, 0.10))
		draw_arc(_base, B.JOY_BASE_RADIUS, 0.0, TAU, 48, Color(0.92, 0.96, 1.0, 0.45), 3.0)
		draw_circle(_knob, B.JOY_KNOB_RADIUS, Color(0.92, 0.96, 1.0, 0.28))
		draw_arc(_knob, B.JOY_KNOB_RADIUS, 0.0, TAU, 32, Color(0.92, 0.96, 1.0, 0.55), 3.0)
	else:
		var rest := _rest_pos()
		draw_arc(rest, B.JOY_BASE_RADIUS, 0.0, TAU, 48, Color(0.92, 0.96, 1.0, 0.18), 3.0)
		draw_circle(rest, B.JOY_KNOB_RADIUS, Color(0.92, 0.96, 1.0, 0.16))
