extends CanvasLayer
## HUD + menus built in code (GDD v0.7 §8): storybook top bar, twilight vignette, floating joystick,
## off-screen landmark arrows, level-up / TREASURE! cards on the ui_card_bg 9-slice, storybook pause /
## game-over / win overlays, and the live-diorama main menu (logo, best pill, PLAY, sound, guide modal).

signal move_changed(vec: Vector2)
signal pause_pressed
signal resume_pressed
signal retry_pressed
signal menu_pressed
signal play_pressed
signal sound_toggled(muted: bool)
signal upgrade_chosen(id: String)

const TEX_ICON_GEM := preload("res://assets/ui/ui_icon_gem.png")
const TEX_ICON_SKULL := preload("res://assets/ui/ui_icon_skull.png")
const TEX_BTN_PAUSE := preload("res://assets/ui/ui_btn_pause.png")
const TEX_LOGO := preload("res://assets/ui/ui_logo_twilight_orbit.png")
const TEX_BTN_PRIMARY := preload("res://assets/ui/ui_btn_primary.png")
const TEX_BTN_SECONDARY := preload("res://assets/ui/ui_btn_secondary.png")
const TEX_CARD_BG := preload("res://assets/ui/ui_card_bg.png")
const TEX_SOUND_ON := preload("res://assets/ui/ui_btn_sound_on.png")
const TEX_SOUND_OFF := preload("res://assets/ui/ui_btn_sound_off.png")
const TEX_GUIDE := preload("res://assets/ui/ui_btn_guide.png")
const TEX_TROPHY := preload("res://assets/ui/ui_icon_trophy.png")

const INK := Color("#251D2B")
const XP_TRACK := Color("#222938")
const XP_FILL := Color("#68E6FF")
const HUD_TEXT := Color(0.94, 0.97, 1.0)
const CREAM := Color("#FFF4DA")
const GOLD := Color("#FFD166")
const MUTED := Color(0.62, 0.70, 0.78)
const CARD_MARGIN_X := 64.0
const CARD_MARGIN_Y := 56.0
const BTN_PRIMARY_MARGIN := Vector2(48.0, 40.0)
const BTN_SECONDARY_MARGIN := Vector2(36.0, 30.0)
const MENU_FADE := 0.20

var safe_top := 28.0
var vw := 720.0
var vh := 1280.0
var cur_level := 1
var muted := false
var root: Control
var game_hud: Control
var joystick: TouchJoystick
var indicator: IndicatorLayer
var overlay: Control
var menu: Control
var guide_modal: Control
var guide_open := false
var xp_fill: Panel
var xp_bar_w := 688.0
var lv_label: Label
var timer_label: Label
var kills_label: Label
var pause_btn: TextureButton
var logo: TextureRect
var logo_base_y := 0.0
var logo_w := 560.0
var best_time_lbl: Label
var best_kills_lbl: Label
var wins_lbl: Label
var sound_btn: TextureButton
var _ov_sound_btn: TextureButton = null
var _menu_t := 0.0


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

	game_hud = Control.new()
	game_hud.name = "GameHud"
	game_hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	game_hud.position = Vector2.ZERO
	game_hud.size = Vector2(vw, vh)
	root.add_child(game_hud)

	_build_top_bar()

	indicator = IndicatorLayer.new()
	indicator.mouse_filter = Control.MOUSE_FILTER_IGNORE
	indicator.position = Vector2.ZERO
	indicator.size = Vector2(vw, vh)
	game_hud.add_child(indicator)

	joystick = TouchJoystick.new()
	joystick.process_mode = Node.PROCESS_MODE_ALWAYS
	game_hud.add_child(joystick)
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

	_build_menu()


func _process(delta: float) -> void:
	if menu != null and menu.visible and logo != null:
		_menu_t += delta
		logo.position.y = logo_base_y + sin(_menu_t * 2.2) * 5.0


# ----------------------------------------------------------------------------- build: vignette / top bar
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
	game_hud.add_child(xp_bg)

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
	game_hud.add_child(gem_icon)
	lv_label = _make_label("LV 1", 34, Vector2(68.0, safe_top + 42.0), Vector2(220.0, 46.0), HORIZONTAL_ALIGNMENT_LEFT)

	# --- timer: centred, thick ink outline
	timer_label = _make_label("00:00", 46, Vector2(0.0, safe_top + 38.0), Vector2(vw, 56.0), HORIZONTAL_ALIGNMENT_CENTER)
	timer_label.add_theme_constant_override("outline_size", 7)

	# --- kills: skull icon 42x42 + bold outlined count, left of the pause button
	var pause_x: float = vw - 16.0 - 96.0
	var kills_x: float = pause_x - 12.0 - 110.0
	var skull_icon := _make_icon(TEX_ICON_SKULL, Vector2(kills_x - 48.0, safe_top + 46.0))
	game_hud.add_child(skull_icon)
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
	game_hud.add_child(pause_btn)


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
	game_hud.add_child(l)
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


# ----------------------------------------------------------------------------- storybook widgets
func _stylebox(tex: Texture2D, margin: Vector2) -> StyleBoxTexture:
	var sb := StyleBoxTexture.new()
	sb.texture = tex
	sb.texture_margin_left = margin.x
	sb.texture_margin_right = margin.x
	sb.texture_margin_top = margin.y
	sb.texture_margin_bottom = margin.y
	sb.content_margin_left = 20.0
	sb.content_margin_right = 20.0
	sb.content_margin_top = 8.0
	sb.content_margin_bottom = 8.0
	return sb


func _tex_button(tex: Texture2D, margin: Vector2, sz: Vector2) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.size = sz
	b.custom_minimum_size = sz
	var sb := _stylebox(tex, margin)
	for st in ["normal", "hover", "pressed", "disabled"]:
		b.add_theme_stylebox_override(st, sb)
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.add_theme_font_size_override("font_size", 34)
	b.add_theme_color_override("font_color", CREAM)
	b.add_theme_color_override("font_hover_color", Color(1.0, 1.0, 1.0))
	b.add_theme_color_override("font_pressed_color", CREAM)
	b.add_theme_color_override("font_focus_color", CREAM)
	b.add_theme_color_override("font_outline_color", INK)
	b.add_theme_constant_override("outline_size", 8)
	b.pivot_offset = sz * 0.5
	b.button_down.connect(func() -> void: b.scale = Vector2(0.97, 0.97))
	b.button_up.connect(func() -> void: b.scale = Vector2.ONE)
	return b


func _icon_button(tex: Texture2D, pos: Vector2) -> TextureButton:
	var tb := TextureButton.new()
	tb.texture_normal = tex
	tb.ignore_texture_size = true
	tb.stretch_mode = TextureButton.STRETCH_SCALE
	tb.size = Vector2(96.0, 96.0)
	tb.position = pos
	tb.focus_mode = Control.FOCUS_NONE
	return tb


# ----------------------------------------------------------------------------- build: main menu
func _build_menu() -> void:
	menu = Control.new()
	menu.name = "MenuLayer"
	menu.mouse_filter = Control.MOUSE_FILTER_STOP
	menu.position = Vector2.ZERO
	menu.size = Vector2(vw, vh)
	menu.visible = false
	root.add_child(menu)

	# logo: 560 px wide, aspect kept (640x240 -> 560x210), centred at y = safe_top + 36, sine float +-5 px
	logo = TextureRect.new()
	logo.name = "Logo"
	logo.texture = TEX_LOGO
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var lh: float = logo_w * float(TEX_LOGO.get_height()) / float(TEX_LOGO.get_width())
	logo.size = Vector2(logo_w, lh)
	logo_base_y = safe_top + 36.0
	logo.position = Vector2((vw - logo_w) * 0.5, logo_base_y)
	menu.add_child(logo)

	# best pill: 420x96 centred, its centre line at vh - 380
	var pill := Panel.new()
	pill.name = "BestPill"
	pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pill.size = Vector2(420.0, 96.0)
	pill.position = Vector2((vw - 420.0) * 0.5, vh - 380.0 - 48.0)
	var psb := StyleBoxFlat.new()
	psb.bg_color = Color(0.106, 0.133, 0.188, 0.85)
	psb.border_color = INK
	psb.set_border_width_all(3)
	psb.set_corner_radius_all(20)
	pill.add_theme_stylebox_override("panel", psb)
	menu.add_child(pill)

	var trophy := TextureRect.new()
	trophy.texture = TEX_TROPHY
	trophy.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	trophy.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	trophy.size = Vector2(34.0, 34.0)
	trophy.position = Vector2(16.0, 31.0)
	trophy.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pill.add_child(trophy)

	best_time_lbl = _pill_label(pill, "BEST --:--", 26, Vector2(56.0, 0.0), Vector2(176.0, 96.0), HORIZONTAL_ALIGNMENT_LEFT, CREAM)
	var skull := TextureRect.new()
	skull.texture = TEX_ICON_SKULL
	skull.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	skull.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	skull.size = Vector2(34.0, 34.0)
	skull.position = Vector2(238.0, 31.0)
	skull.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pill.add_child(skull)
	best_kills_lbl = _pill_label(pill, "0", 26, Vector2(278.0, 0.0), Vector2(56.0, 96.0), HORIZONTAL_ALIGNMENT_LEFT, CREAM)
	wins_lbl = _pill_label(pill, "WINS 0", 20, Vector2(330.0, 0.0), Vector2(78.0, 96.0), HORIZONTAL_ALIGNMENT_RIGHT, GOLD)
	wins_lbl.add_theme_constant_override("outline_size", 4)

	# PLAY CTA: 440x120 primary, centred, top at vh - 295
	var play_b := _tex_button(TEX_BTN_PRIMARY, BTN_PRIMARY_MARGIN, Vector2(440.0, 120.0))
	play_b.name = "PlayButton"
	play_b.text = "PLAY"
	play_b.position = Vector2((vw - 440.0) * 0.5, vh - 295.0)
	play_b.add_theme_font_size_override("font_size", 46)
	play_b.add_theme_constant_override("outline_size", 10)
	play_b.pressed.connect(_on_play_pressed)
	menu.add_child(play_b)

	# secondary row: sound toggle + guide, 96x96 each, gap 36, top at vh - 150
	sound_btn = _icon_button(TEX_SOUND_ON, Vector2(vw * 0.5 - 96.0 - 18.0, vh - 150.0))
	sound_btn.name = "SoundButton"
	sound_btn.pressed.connect(_on_sound_pressed)
	menu.add_child(sound_btn)
	var guide_btn := _icon_button(TEX_GUIDE, Vector2(vw * 0.5 + 18.0, vh - 150.0))
	guide_btn.name = "GuideButton"
	guide_btn.pressed.connect(_open_guide)
	menu.add_child(guide_btn)

	_build_guide_modal()


func _pill_label(parent: Control, text: String, font_size: int, pos: Vector2, sz: Vector2, align: HorizontalAlignment, col: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.size = sz
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", INK)
	l.add_theme_constant_override("outline_size", 6)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	return l


func _build_guide_modal() -> void:
	guide_modal = Control.new()
	guide_modal.name = "GuideModal"
	guide_modal.mouse_filter = Control.MOUSE_FILTER_STOP
	guide_modal.position = Vector2.ZERO
	guide_modal.size = Vector2(vw, vh)
	guide_modal.visible = false
	menu.add_child(guide_modal)

	var dim := ColorRect.new()
	dim.color = Color(0.02, 0.04, 0.06, 0.65)
	dim.size = Vector2(vw, vh)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	guide_modal.add_child(dim)

	var card := Panel.new()
	card.name = "GuideCard"
	card.size = Vector2(620.0, 740.0)
	card.position = Vector2((vw - 620.0) * 0.5, (vh - 740.0) * 0.5)
	card.mouse_filter = Control.MOUSE_FILTER_STOP
	card.add_theme_stylebox_override("panel", _stylebox(TEX_CARD_BG, Vector2(CARD_MARGIN_X, CARD_MARGIN_Y)))
	guide_modal.add_child(card)

	var title := Label.new()
	title.text = "HOW TO PLAY"
	title.position = Vector2(48.0, 64.0)
	title.size = Vector2(524.0, 56.0)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 44)
	title.add_theme_color_override("font_color", CREAM)
	title.add_theme_color_override("font_outline_color", INK)
	title.add_theme_constant_override("outline_size", 9)
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(title)

	var rows: Array = [
		["MOVE", "Drag anywhere on the lower screen to kite the horde.", 140.0],
		["AUTO-ATTACK", "Arcane Bolts and Orbit Blades fire on their own.", 238.0],
		["LANDMARKS", "Follow the edge arrows: the Gold Chest gives a free upgrade; stand in the Cyan Shrine for 1.2 s to heal +30 HP.", 336.0],
		["GOAL", "Survive 3:00 to claim victory!", 476.0],
	]
	for row in rows:
		var l := Label.new()
		l.text = "%s\n%s" % [row[0], row[1]]
		l.position = Vector2(56.0, float(row[2]))
		l.size = Vector2(508.0, 90.0)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_size_override("font_size", 24)
		l.add_theme_color_override("font_color", HUD_TEXT)
		l.add_theme_color_override("font_outline_color", INK)
		l.add_theme_constant_override("outline_size", 5)
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.add_child(l)

	var ok_b := _tex_button(TEX_BTN_SECONDARY, BTN_SECONDARY_MARGIN, Vector2(340.0, 104.0))
	ok_b.text = "GOT IT"
	ok_b.position = Vector2((620.0 - 340.0) * 0.5, 740.0 - 104.0 - 40.0)
	ok_b.add_theme_font_size_override("font_size", 32)
	ok_b.pressed.connect(_close_guide)
	card.add_child(ok_b)


func _open_guide() -> void:
	guide_open = true
	guide_modal.visible = true


func _close_guide() -> void:
	guide_open = false
	guide_modal.visible = false


func is_guide_open() -> bool:
	return guide_open


func close_guide() -> bool:
	if not guide_open:
		return false
	_close_guide()
	return true


func is_menu_visible() -> bool:
	return menu != null and menu.visible


func is_gameplay_hud_visible() -> bool:
	return game_hud != null and game_hud.visible


# ----------------------------------------------------------------------------- menu API (called by main)
func show_menu(records: Dictionary, m: bool) -> void:
	muted = m
	var bt: float = float(records.get("best_time", 0.0))
	best_time_lbl.text = ("BEST %s" % _fmt_time(bt)) if bt > 0.0 else "BEST --:--"
	best_kills_lbl.text = str(int(records.get("best_kills", 0)))
	var w: int = int(records.get("wins", 0))
	wins_lbl.visible = w > 0
	wins_lbl.text = "WINS %d" % w
	_apply_sound_tex()
	guide_open = false
	guide_modal.visible = false
	menu.modulate = Color(1.0, 1.0, 1.0, 1.0)
	menu.visible = true
	_menu_t = 0.0
	overlay.visible = false
	_clear_overlay()
	show_gameplay_hud(false)


func hide_menu() -> void:
	if menu == null:
		return
	menu.visible = false
	menu.modulate = Color(1.0, 1.0, 1.0, 1.0)
	guide_open = false
	guide_modal.visible = false


func fade_out_menu(duration: float = MENU_FADE) -> void:
	if menu == null or not menu.visible:
		return
	if guide_open:
		_close_guide()
	var tw := create_tween()
	tw.tween_property(menu, "modulate:a", 0.0, duration)
	tw.tween_callback(_finish_menu_fade)


func _finish_menu_fade() -> void:
	menu.visible = false
	menu.modulate = Color(1.0, 1.0, 1.0, 1.0)


func show_gameplay_hud(on: bool) -> void:
	game_hud.visible = on
	joystick.enabled = on
	if not on:
		joystick._release()
	indicator.visible = on
	pause_btn.disabled = not on


func set_sound_state(m: bool) -> void:
	muted = m
	_apply_sound_tex()


func _apply_sound_tex() -> void:
	var tex: Texture2D = TEX_SOUND_OFF if muted else TEX_SOUND_ON
	if sound_btn != null:
		sound_btn.texture_normal = tex
	if _ov_sound_btn != null and is_instance_valid(_ov_sound_btn):
		_ov_sound_btn.texture_normal = tex


# ----------------------------------------------------------------------------- gameplay HUD API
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


func _on_play_pressed() -> void:
	emit_signal("play_pressed")


func _on_sound_pressed() -> void:
	muted = not muted
	_apply_sound_tex()
	emit_signal("sound_toggled", muted)


# ----------------------------------------------------------------------------- overlays
func _overlay_button(text: String, w: float, h: float, tex: Texture2D, margin: Vector2, pos: Vector2, font_size: int) -> Button:
	var b := _tex_button(tex, margin, Vector2(w, h))
	b.text = text
	b.position = pos
	b.add_theme_font_size_override("font_size", font_size)
	overlay.add_child(b)
	return b


func _card_label(parent: Control, text: String, font_size: int, pos: Vector2, sz: Vector2, col: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.size = sz
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", INK)
	l.add_theme_constant_override("outline_size", 5)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	return l


func show_upgrade(options: Array, title: String = "LEVEL UP") -> void:
	_build_overlay_base()
	_overlay_label(title, 56, Vector2(0, 236), Vector2(vw, 70), HORIZONTAL_ALIGNMENT_CENTER, CREAM)
	var sub: String = ("Level %d - tap one card" % cur_level) if title == "LEVEL UP" else "Free upgrade - tap one card"
	_overlay_label(sub, 24, Vector2(0, 308), Vector2(vw, 36), HORIZONTAL_ALIGNMENT_CENTER, MUTED)
	var cards := VBoxContainer.new()
	cards.position = Vector2(40, 392)
	cards.size = Vector2(vw - 80.0, 0)
	cards.add_theme_constant_override("separation", 22)
	overlay.add_child(cards)
	var cw: float = vw - 80.0
	for opt in options:
		var id: String = opt["id"]
		var b := _tex_button(TEX_CARD_BG, Vector2(CARD_MARGIN_X, CARD_MARGIN_Y), Vector2(cw, 200.0))
		b.text = ""
		b.pressed.connect(_on_card_pressed.bind(id))
		cards.add_child(b)
		_card_label(b, str(opt["name"]), 30, Vector2(60.0, 34.0), Vector2(cw - 120.0, 44.0), CREAM)
		_card_label(b, str(opt["desc"]), 22, Vector2(60.0, 84.0), Vector2(cw - 120.0, 38.0), Color(0.88, 0.93, 0.97))
		_card_label(b, "Lv %d/%d" % [int(opt.get("stacks", 0)) + 1, int(opt["max"])], 20, Vector2(60.0, 136.0), Vector2(cw - 120.0, 30.0), GOLD)


func _on_card_pressed(id: String) -> void:
	emit_signal("upgrade_chosen", id)


func show_pause(time_s: float, kills: int, level: int, m: bool) -> void:
	muted = m
	_build_overlay_base()
	_overlay_label("PAUSED", 72, Vector2(0, 220), Vector2(vw, 90), HORIZONTAL_ALIGNMENT_CENTER, CREAM)
	_overlay_label("TIME  %s\nKILLS  %d\nLEVEL  %d" % [_fmt_time(time_s), kills, level], 32, Vector2(0, 336), Vector2(vw, 200), HORIZONTAL_ALIGNMENT_CENTER, HUD_TEXT)
	var resume_b := _overlay_button("RESUME", 440.0, 120.0, TEX_BTN_PRIMARY, BTN_PRIMARY_MARGIN, Vector2((vw - 440.0) * 0.5, 580.0), 40)
	resume_b.pressed.connect(func() -> void: emit_signal("resume_pressed"))
	var row_x: float = (vw - 340.0 * 2.0 - 24.0) * 0.5
	var retry_b := _overlay_button("RETRY", 340.0, 104.0, TEX_BTN_SECONDARY, BTN_SECONDARY_MARGIN, Vector2(row_x, 740.0), 32)
	retry_b.pressed.connect(func() -> void: emit_signal("retry_pressed"))
	var menu_b := _overlay_button("MAIN MENU", 340.0, 104.0, TEX_BTN_SECONDARY, BTN_SECONDARY_MARGIN, Vector2(row_x + 364.0, 740.0), 30)
	menu_b.pressed.connect(func() -> void: emit_signal("menu_pressed"))
	_ov_sound_btn = _icon_button(TEX_SOUND_OFF if muted else TEX_SOUND_ON, Vector2((vw - 96.0) * 0.5, 890.0))
	_ov_sound_btn.pressed.connect(_on_sound_pressed)
	overlay.add_child(_ov_sound_btn)


func show_game_over(time_s: float, kills: int, level: int, new_best: bool) -> void:
	_show_end("GAME OVER", Color(1.0, 0.45, 0.45), "SURVIVED  %s\nKILLS  %d\nLEVEL  %d" % [_fmt_time(time_s), kills, level], "RETRY", new_best)


func show_win(time_s: float, kills: int, level: int, new_best: bool) -> void:
	_show_end("SURVIVED!", Color(0.72, 0.96, 1.0), "TIME  %s\nKILLS  %d\nLEVEL  %d" % [_fmt_time(time_s), kills, level], "PLAY AGAIN", new_best)


func _show_end(title_text: String, title_col: Color, stats: String, button_text: String, new_best: bool) -> void:
	_build_overlay_base()
	_overlay_label(title_text, 72, Vector2(0, 210), Vector2(vw, 90), HORIZONTAL_ALIGNMENT_CENTER, title_col)
	if new_best:
		var badge := _overlay_label("NEW BEST!", 38, Vector2(0, 306), Vector2(vw, 50), HORIZONTAL_ALIGNMENT_CENTER, GOLD)
		badge.add_theme_constant_override("outline_size", 8)
	_overlay_label(stats, 32, Vector2(0, 372), Vector2(vw, 200), HORIZONTAL_ALIGNMENT_CENTER, HUD_TEXT)
	var primary := _overlay_button(button_text, 420.0, 112.0, TEX_BTN_PRIMARY, BTN_PRIMARY_MARGIN, Vector2((vw - 420.0) * 0.5, 620.0), 40)
	primary.pressed.connect(func() -> void: emit_signal("retry_pressed"))
	var menu_b := _overlay_button("MAIN MENU", 340.0, 104.0, TEX_BTN_SECONDARY, BTN_SECONDARY_MARGIN, Vector2((vw - 340.0) * 0.5, 770.0), 32)
	menu_b.pressed.connect(func() -> void: emit_signal("menu_pressed"))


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
	_clear_overlay()
	indicator.visible = game_hud.visible
	joystick.enabled = game_hud.visible
	pause_btn.disabled = not game_hud.visible


func _clear_overlay() -> void:
	_ov_sound_btn = null
	for c in overlay.get_children():
		overlay.remove_child(c)
		c.queue_free()
