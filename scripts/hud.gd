extends CanvasLayer
## HUD built in code (GDD v0.6 §8): storybook top bar (rounded XP bar with "XP" label, LV gem icon +
## label, outlined timer, skull icon + kill count, stone pause button), subtle twilight vignette,
## floating joystick, off-screen landmark arrows, level-up cards, pause/game-over/win overlays.

signal move_changed(vec: Vector2)
signal pause_pressed
signal resume_pressed
signal retry_pressed
signal upgrade_chosen(id: String)

const TEX_ICON_GEM := preload("res://assets/ui/ui_icon_gem.png")
const TEX_ICON_SKULL := preload("res://assets/ui/ui_icon_skull.png")
const TEX_BTN_PAUSE := preload("res://assets/ui/ui_btn_pause.png")
const INK := Color("#251D2B")
const XP_TRACK := Color("#222938")
const XP_FILL := Color("#68E6FF")
const HUD_TEXT := Color(0.94, 0.97, 1.0)

var safe_top := 28.0
var vw := 720.0
var vh := 1280.0
var cur_level := 1
var root: Control
var joystick: TouchJoystick
var indicator: IndicatorLayer
var overlay: Control
var xp_fill: Panel
var xp_bar_w := 688.0
var lv_label: Label
var timer_label: Label
var kills_label: Label
var pause_btn: TextureButton


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 10
	var vp: Vector2 = get_viewport().get_visible_rect().size
	vw = vp.x
	vh = vp.y
	_apply_safe_area()

	root = Control.new()
	root.name = "Root"
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.size = Vector2(vw, vh)
	add_child(root)

	_build_vignette()
	_build_top_bar()

	indicator = IndicatorLayer.new()
	indicator.mouse_filter = Control.MOUSE_FILTER_IGNORE
	indicator.position = Vector2.ZERO
	indicator.size = Vector2(vw, vh)
	root.add_child(indicator)

	joystick = TouchJoystick.new()
	joystick.process_mode = Node.PROCESS_MODE_ALWAYS
	root.add_child(joystick)
	joystick.position = Vector2.ZERO
	joystick.size = Vector2(vw, vh)
	joystick.moved.connect(_on_joystick_moved)

	overlay = Control.new()
	overlay.name = "Overlay"
	overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	overlay.position = Vector2.ZERO
	overlay.size = Vector2(vw, vh)
	overlay.visible = false
	root.add_child(overlay)


func _build_vignette() -> void:
	# subtle dark radial edge shading so the centre action pops like a storybook illustration
	var sh := Shader.new()
	sh.code = "shader_type canvas_item;\nvoid fragment() {\n\tvec2 d = UV - vec2(0.5);\n\tfloat r = length(d);\n\tfloat a = smoothstep(0.36, 0.72, r) * 0.22;\n\tCOLOR = vec4(0.05, 0.03, 0.09, a);\n}\n"
	var mat := ShaderMaterial.new()
	mat.shader = sh
	var rect := ColorRect.new()
	rect.name = "Vignette"
	rect.material = mat
	rect.position = Vector2.ZERO
	rect.size = Vector2(vw, vh)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(rect)


func _build_top_bar() -> void:
	# --- rounded XP bar: #251D2B 4 px outline, #222938 track, #68E6FF fill, radius 12
	xp_bar_w = vw - 32.0
	var xp_bg := Panel.new()
	xp_bg.name = "XpBar"
	xp_bg.position = Vector2(16.0, safe_top + 4.0)
	xp_bg.size = Vector2(xp_bar_w, 30.0)
	xp_bg.clip_contents = true
	xp_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb := StyleBoxFlat.new()
	sb.bg_color = XP_TRACK
	sb.border_color = INK
	sb.set_border_width_all(4)
	sb.set_corner_radius_all(12)
	xp_bg.add_theme_stylebox_override("panel", sb)
	root.add_child(xp_bg)

	xp_fill = Panel.new()
	xp_fill.name = "XpFill"
	xp_fill.position = Vector2(4.0, 4.0)
	xp_fill.size = Vector2(0.0, 22.0)
	xp_fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sf := StyleBoxFlat.new()
	sf.bg_color = XP_FILL
	sf.set_corner_radius_all(8)
	xp_fill.add_theme_stylebox_override("panel", sf)
	xp_bg.add_child(xp_fill)

	var xp_lbl := _make_label("XP", 20, Vector2(28.0, safe_top + 4.0), Vector2(60.0, 30.0), HORIZONTAL_ALIGNMENT_LEFT)
	xp_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	xp_lbl.add_theme_constant_override("outline_size", 5)

	# --- level: gem icon 42x42 + bold outlined label
	var gem_icon := _make_icon(TEX_ICON_GEM, Vector2(20.0, safe_top + 44.0))
	root.add_child(gem_icon)
	lv_label = _make_label("LV 1", 34, Vector2(68.0, safe_top + 42.0), Vector2(220.0, 46.0), HORIZONTAL_ALIGNMENT_LEFT)

	# --- timer: centred, thick ink outline
	timer_label = _make_label("00:00", 46, Vector2(0.0, safe_top + 38.0), Vector2(vw, 56.0), HORIZONTAL_ALIGNMENT_CENTER)
	timer_label.add_theme_constant_override("outline_size", 7)

	# --- kills: skull icon 42x42 + bold outlined count, left of the pause button
	var pause_x: float = vw - 16.0 - 96.0
	var kills_x: float = pause_x - 12.0 - 110.0
	var skull_icon := _make_icon(TEX_ICON_SKULL, Vector2(kills_x - 48.0, safe_top + 46.0))
	root.add_child(skull_icon)
	kills_label = _make_label("0", 34, Vector2(kills_x, safe_top + 42.0), Vector2(110.0, 46.0), HORIZONTAL_ALIGNMENT_RIGHT)

	# --- stone pause button (96x96 Android tap target)
	pause_btn = TextureButton.new()
	pause_btn.name = "PauseButton"
	pause_btn.texture_normal = TEX_BTN_PAUSE
	pause_btn.ignore_texture_size = true
	pause_btn.stretch_mode = TextureButton.STRETCH_SCALE
	pause_btn.size = Vector2(96.0, 96.0)
	pause_btn.position = Vector2(pause_x, safe_top + 12.0)
	pause_btn.focus_mode = Control.FOCUS_NONE
	pause_btn.pressed.connect(_on_pause_pressed)
	root.add_child(pause_btn)


func _make_icon(tex: Texture2D, pos: Vector2) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.position = pos
	t.size = Vector2(42.0, 42.0)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


func _apply_safe_area() -> void:
	# get_display_safe_area() is in SCREEN coordinates, so subtract the window origin first
	# (Android: window origin is 0,0 and the safe area starts below the status bar / notch).
	var vp_h: float = get_viewport().get_visible_rect().size.y
	var win_size: Vector2i = DisplayServer.window_get_size()
	var win_pos: Vector2i = DisplayServer.window_get_position()
	var inset := 0.0
	if win_size.y > 0 and vp_h > 0.0:
		var safe: Rect2i = DisplayServer.get_display_safe_area()
		var top_px: int = maxi(0, safe.position.y - win_pos.y)
		inset = float(top_px) / float(win_size.y) * vp_h
	safe_top = maxf(28.0, inset)


func _make_label(text: String, font_size: int, pos: Vector2, sz: Vector2, align: HorizontalAlignment) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.size = sz
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", HUD_TEXT)
	l.add_theme_color_override("font_outline_color", INK)
	l.add_theme_constant_override("outline_size", 6)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(l)
	return l


func _overlay_label(text: String, font_size: int, pos: Vector2, sz: Vector2, align: HorizontalAlignment, col: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.size = sz
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", INK)
	l.add_theme_constant_override("outline_size", 6)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overlay.add_child(l)
	return l


func _fmt_time(t: float) -> String:
	var total := int(t)
	return "%02d:%02d" % [int(total / 60.0), total % 60]


func set_time(t: float) -> void:
	timer_label.text = _fmt_time(t)


func set_kills(n: int) -> void:
	kills_label.text = str(n)


func set_level(l: int) -> void:
	cur_level = l
	lv_label.text = "LV %d" % l


func set_xp(ratio: float) -> void:
	xp_fill.size.x = clampf(ratio, 0.0, 1.0) * (xp_bar_w - 8.0)


func set_indicators(targets: Array, cam_center: Vector2, cam_zoom: float) -> void:
	indicator.set_indicators(targets, cam_center, cam_zoom, safe_top)


func _on_pause_pressed() -> void:
	emit_signal("pause_pressed")


func _on_joystick_moved(vec: Vector2) -> void:
	emit_signal("move_changed", vec)


func show_upgrade(options: Array, title: String = "LEVEL UP") -> void:
	_build_overlay_base()
	_overlay_label(title, 56, Vector2(0, 300), Vector2(vw, 70), HORIZONTAL_ALIGNMENT_CENTER, Color(0.92, 0.96, 1.0))
	var sub: String = ("Level %d - tap one card" % cur_level) if title == "LEVEL UP" else "Free upgrade - tap one card"
	_overlay_label(sub, 24, Vector2(0, 372), Vector2(vw, 36), HORIZONTAL_ALIGNMENT_CENTER, Color(0.58, 0.65, 0.72))
	var cards := VBoxContainer.new()
	cards.position = Vector2(40, 450)
	cards.size = Vector2(vw - 80.0, 0)
	cards.add_theme_constant_override("separation", 24)
	overlay.add_child(cards)
	for opt in options:
		var id: String = opt["id"]
		var b := Button.new()
		b.custom_minimum_size = Vector2(vw - 80.0, 200)
		b.text = "%s\n%s   (Lv %d/%d)" % [opt["name"], opt["desc"], int(opt.get("stacks", 0)) + 1, int(opt["max"])]
		b.add_theme_font_size_override("font_size", 28)
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(_on_card_pressed.bind(id))
		cards.add_child(b)


func _on_card_pressed(id: String) -> void:
	emit_signal("upgrade_chosen", id)


func show_pause(time_s: float, kills: int, level: int) -> void:
	_show_end("PAUSED", Color(0.92, 0.96, 1.0), "TIME  %s\nKILLS  %d\nLEVEL  %d" % [_fmt_time(time_s), kills, level], "RESUME", "resume")


func show_game_over(time_s: float, kills: int, level: int) -> void:
	_show_end("GAME OVER", Color(1.0, 0.42, 0.42), "SURVIVED  %s\nKILLS  %d\nLEVEL  %d" % [_fmt_time(time_s), kills, level], "RETRY", "retry")


func show_win(time_s: float, kills: int, level: int) -> void:
	_show_end("SURVIVED!", Color(0.72, 0.96, 1.0), "TIME  %s\nKILLS  %d\nLEVEL  %d" % [_fmt_time(time_s), kills, level], "PLAY AGAIN", "retry")


func _show_end(title_text: String, title_col: Color, stats: String, button_text: String, result: String) -> void:
	_build_overlay_base()
	_overlay_label(title_text, 72, Vector2(0, 340), Vector2(vw, 90), HORIZONTAL_ALIGNMENT_CENTER, title_col)
	_overlay_label(stats, 34, Vector2(0, 480), Vector2(vw, 220), HORIZONTAL_ALIGNMENT_CENTER, Color(0.92, 0.96, 1.0))
	var b := Button.new()
	b.text = button_text
	b.size = Vector2(420, 120)
	b.position = Vector2((vw - 420.0) * 0.5, 880)
	b.add_theme_font_size_override("font_size", 40)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(_on_end_pressed.bind(result))
	overlay.add_child(b)


func _on_end_pressed(result: String) -> void:
	if result == "resume":
		emit_signal("resume_pressed")
	else:
		emit_signal("retry_pressed")


func _build_overlay_base() -> void:
	_clear_overlay()
	overlay.visible = true
	indicator.visible = false
	joystick.enabled = false
	joystick._release()
	pause_btn.disabled = true
	var dim := ColorRect.new()
	dim.color = Color(0.02, 0.04, 0.06, 0.78)
	dim.size = Vector2(vw, vh)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	overlay.add_child(dim)


func hide_overlay() -> void:
	overlay.visible = false
	indicator.visible = true
	_clear_overlay()
	joystick.enabled = true
	pause_btn.disabled = false


func _clear_overlay() -> void:
	for c in overlay.get_children():
		overlay.remove_child(c)
		c.queue_free()
