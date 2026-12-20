extends Node2D
## Twilight Orbit — main loop (GDD v0.7 §5, §8): live-diorama main menu (State.MENU) -> Play -> Pause/LevelUp ->
## GameOver/Win -> Retry (straight to Play) or Main Menu; local records via scripts/save_data.gd.
## 2880x2880 bounded courtyard, Camera2D following the player, camera-edge enemy spawner,
## straggler repositioning, landmarks (chest / shrine), off-screen arrows, XP/level-up, pause, win/lose, retry.
## Test-harness flags (after `--`): --autoplay, --selftest, --dbg, --noinput, --shot=<png> --shottime=<s>,
## --shotlevelup=<png>, --shotmenu=<png>. Every flag except --shotmenu= / --selftest boots straight into PLAY.

const B := preload("res://scripts/balance.gd")
const L := preload("res://scripts/world_layout.gd")
const UPG := preload("res://scripts/upgrades.gd")
const PlayerScene := preload("res://scenes/gameplay/player.tscn")
const EnemyScene := preload("res://scenes/gameplay/enemy.tscn")
const GemScene := preload("res://scenes/gameplay/xp_gem.tscn")
const LandmarkScene := preload("res://scenes/gameplay/landmark.tscn")
const SaveData := preload("res://scripts/save_data.gd")

enum State { MENU, PLAY, PAUSED, LEVELUP, GAMEOVER, WIN }

var state: int = State.MENU
var run_time := 0.0
var kills := 0
var level := 1
var xp := 0
var xp_need := 5
var stacks := {}
var spawn_timer := 0.4
var reposition_timer := 0.0
var rng := RandomNumberGenerator.new()

var player = null
var hud = null
var cam = null
var chest = null
var shrine = null
var muted := false

# test harness only
var autoplay := false
var auto_pick_id := ""
var shot_path := ""
var shot_levelup := ""
var shot_menu := ""
var noinput := false
var shot_time := 6.0
var shot_wait := 0.0
var shot_done := false
var selftest := false
var dbg := false
var _dbg_last := -1
var _st_phase := 0
var _st_wall := 0.0
var _st_hold := 0.0

@onready var arena: Node2D = $Arena
@onready var ysort_root: Node2D = $YSortWorld
@onready var projectiles_root: Node2D = $Projectiles
@onready var gems_root: Node2D = $Gems
@onready var audio: Node = $Audio


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	rng.randomize()
	_parse_args()
	xp_need = B.XP_BASE
	hud = $HUD
	for n in [arena, ysort_root, projectiles_root, gems_root]:
		n.process_mode = Node.PROCESS_MODE_PAUSABLE
	_setup_input()

	player = PlayerScene.instantiate()
	player.process_mode = Node.PROCESS_MODE_PAUSABLE
	player.position = L.SPAWN_POS
	ysort_root.add_child(player)
	player.died.connect(_on_player_died)
	cam = player.get_node("Camera")

	_spawn_landmark("chest", L.CHEST_POS)
	_spawn_landmark("shrine", L.SHRINE_POS)

	hud.move_changed.connect(_on_move_changed)
	hud.pause_pressed.connect(_pause_game)
	hud.resume_pressed.connect(_resume_game)
	hud.retry_pressed.connect(_retry)
	hud.menu_pressed.connect(_goto_menu)
	hud.play_pressed.connect(_on_play_pressed)
	hud.sound_toggled.connect(_on_sound_toggled)
	hud.upgrade_chosen.connect(_on_upgrade_chosen)
	hud.set_level(level)
	hud.set_xp(0.0)
	hud.set_time(0.0)
	hud.set_kills(0)
	muted = bool(SaveData.apply_mute())
	if audio != null:
		audio.call("apply_mute", muted)
	print("greybox: run start world=", L.WORLD_SIZE, " spawn=", L.SPAWN_POS, " viewport=", get_viewport_rect().size)
	var auto_start := false
	if get_tree().has_meta("auto_start_play"):
		auto_start = bool(get_tree().get_meta("auto_start_play"))
		get_tree().remove_meta("auto_start_play")
	if selftest:
		_enter_menu(true)
	elif auto_start or autoplay or dbg or noinput or shot_path != "" or shot_levelup != "":
		_begin_play(true)
	else:
		_enter_menu(true)


func _parse_args() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg == "--autoplay":
			autoplay = true
		elif arg == "--selftest":
			selftest = true
			autoplay = true
		elif arg == "--dbg":
			dbg = true
		elif arg.begins_with("--shot="):
			shot_path = arg.substr(7)
			autoplay = true
		elif arg.begins_with("--shottime="):
			shot_time = float(arg.substr(11))
		elif arg.begins_with("--shotlevelup="):
			shot_levelup = arg.substr(14)
			autoplay = true
		elif arg.begins_with("--shotmenu="):
			shot_menu = arg.substr(11)
		elif arg == "--noinput":
			noinput = true


func _enter_menu(_instant: bool) -> void:
	# Live-diorama main menu (GDD §5/§8): tree unpaused, mage parked at the plaza with 3 showcase blades + ring.
	state = State.MENU
	get_tree().paused = false
	if audio != null:
		audio.call("set_state", "MENU")
	run_time = 0.0
	if player != null:
		player.call("set_menu_showcase", true)
	if cam != null:
		cam.offset = Vector2(0.0, 35.0)
	var rec: Dictionary = SaveData.load_data()
	hud.call("show_menu", rec, muted)
	print("greybox: menu shown best_time=", rec["best_time"], " best_kills=", rec["best_kills"], " wins=", rec["wins"], " muted=", muted)


func _begin_play(instant: bool) -> void:
	state = State.PLAY
	get_tree().paused = false
	if audio != null:
		audio.call("set_state", "PLAY")
	player.call("set_menu_showcase", false)
	if cam != null:
		cam.offset = Vector2.ZERO
	hud.call("show_gameplay_hud", true)
	if instant:
		hud.call("hide_menu")
	else:
		hud.call("fade_out_menu")
	print("greybox: play start")


func _on_play_pressed() -> void:
	if state == State.MENU:
		_begin_play(false)


func _goto_menu() -> void:
	# clean reset: fresh scene boots into State.MENU with the updated records
	get_tree().paused = false
	if get_tree().has_meta("auto_start_play"):
		get_tree().remove_meta("auto_start_play")
	get_tree().reload_current_scene()


func _on_sound_toggled(m: bool) -> void:
	muted = m
	SaveData.set_muted(m)
	if audio != null:
		audio.call("apply_mute", m)
	print("greybox: sound_muted=", m)


func _spawn_landmark(kind: String, pos: Vector2) -> void:
	var l = LandmarkScene.instantiate()
	l.position = pos
	l.process_mode = Node.PROCESS_MODE_PAUSABLE
	ysort_root.add_child(l)
	l.setup(kind, player)
	l.used.connect(_on_landmark_used)
	if kind == "chest":
		chest = l
	else:
		shrine = l


func _process(delta: float) -> void:
	_tick_shot(delta)
	if selftest:
		_tick_selftest(delta)
	if state == State.LEVELUP and autoplay and shot_levelup == "":
		_on_upgrade_chosen(auto_pick_id)
		return
	if state != State.PLAY:
		return
	run_time += delta
	hud.set_time(run_time)
	_update_indicators()
	reposition_timer -= delta
	if reposition_timer <= 0.0:
		reposition_timer = B.REPOSITION_EVERY
		_reposition_stragglers()
	if run_time >= B.RUN_TIME:
		_win()
		return
	spawn_timer -= delta
	if spawn_timer <= 0.0:
		spawn_timer = _spawn_interval()
		if get_tree().get_nodes_in_group("enemies").size() < B.SPAWN_MAX_ALIVE:
			_spawn_enemy()
	if xp >= xp_need:
		_level_up()
	if autoplay and state == State.PLAY:
		_autoplay_move()


func _cam_center() -> Vector2:
	if cam != null and cam.is_current():
		return cam.get_screen_center_position()
	if player != null:
		return player.global_position
	return Vector2.ZERO


func _view_half() -> Vector2:
	var vp: Vector2 = get_viewport_rect().size
	var z: float = B.CAM_ZOOM
	if cam != null:
		z = cam.zoom.x
	return vp / z * 0.5 + Vector2(B.SPAWN_MARGIN, B.SPAWN_MARGIN)


func _ring_pos() -> Vector2:
	var c: Vector2 = _cam_center()
	var h: Vector2 = _view_half()
	var lo: float = L.WALL_THICK + 48.0
	var hi: float = L.WORLD_SIZE - L.WALL_THICK - 48.0
	var pos := Vector2.ZERO
	match rng.randi_range(0, 3):
		0:
			pos = Vector2(rng.randf_range(c.x - h.x, c.x + h.x), c.y - h.y)
		1:
			pos = Vector2(rng.randf_range(c.x - h.x, c.x + h.x), c.y + h.y)
		2:
			pos = Vector2(c.x - h.x, rng.randf_range(c.y - h.y, c.y + h.y))
		_:
			pos = Vector2(c.x + h.x, rng.randf_range(c.y - h.y, c.y + h.y))
	pos.x = clampf(pos.x, lo, hi)
	pos.y = clampf(pos.y, lo, hi)
	return pos


func _spawn_ok(pos: Vector2) -> bool:
	if pos.distance_to(player.global_position) < B.SPAWN_MIN_DIST:
		return false
	for p in L.PILLARS:
		if pos.distance_to(p) < B.PILLAR_RADIUS + 64.0:
			return false
	for lm in [L.CHEST_POS, L.SHRINE_POS]:
		if pos.distance_to(lm) < 160.0:
			return false
	return true


func _spawn_interval() -> float:
	var step: float = float(int(run_time / 10.0))
	return maxf(B.SPAWN_INTERVAL_MIN, B.SPAWN_INTERVAL_START - B.SPAWN_INTERVAL_STEP * step)


func _spawn_enemy() -> void:
	var id := "slime"
	var roll: float = rng.randf()
	if run_time >= 60.0 and roll < 0.18:
		id = "skeleton"
	elif run_time >= 20.0 and roll < 0.48:
		id = "imp"
	var pos := Vector2.ZERO
	for attempt in B.SPAWN_RETRY:
		pos = _ring_pos()
		if _spawn_ok(pos):
			break
	var e = EnemyScene.instantiate()
	e.setup(id, B.ENEMIES[id], player)
	e.position = pos
	ysort_root.add_child(e)
	e.died.connect(_on_enemy_died)


func _reposition_stragglers() -> void:
	var c: Vector2 = _cam_center()
	for e in get_tree().get_nodes_in_group("enemies"):
		if e.global_position.distance_to(c) > B.REPOSITION_DIST:
			for attempt in 4:
				var pos: Vector2 = _ring_pos()
				if _spawn_ok(pos) or attempt == 3:
					e.global_position = pos
					break


func _on_enemy_died(pos: Vector2, xp_amount: int) -> void:
	kills += 1
	hud.set_kills(kills)
	print("greybox: kill #", kills, " xp=", xp_amount)
	while gems_root.get_child_count() >= B.GEM_CAP:
		var old = gems_root.get_child(0)
		xp_amount += int(old.xp)
		gems_root.remove_child(old)
		old.queue_free()
	var g = GemScene.instantiate()
	g.position = pos
	g.xp = xp_amount
	g.target = player
	gems_root.add_child(g)
	g.collected.connect(_on_gem_collected)


func _on_gem_collected(amount: int) -> void:
	xp += amount
	hud.set_xp(float(xp) / float(xp_need))
	if audio != null:
		audio.call("play", "pickup")


func _level_up() -> void:
	xp -= xp_need
	level += 1
	xp_need = B.XP_BASE + B.XP_STEP * (level - 1)
	hud.set_level(level)
	hud.set_xp(clampf(float(xp) / float(xp_need), 0.0, 1.0))
	if audio != null:
		audio.call("play", "levelup")
	print("greybox: level up -> ", level)
	_open_upgrade_screen("LEVEL UP")


func _open_upgrade_screen(title: String = "LEVEL UP") -> void:
	var choices: Array = _pick_upgrades()
	print("greybox: upgrade screen choices=", choices.size(), " title=", title)
	if choices.is_empty():
		return
	state = State.LEVELUP
	get_tree().paused = true
	if audio != null:
		audio.call("set_state", "LEVELUP")
	hud.show_upgrade(choices, title)
	auto_pick_id = choices[0]["id"]


func _pick_upgrades() -> Array:
	var avail: Array = []
	for u in UPG.LIST:
		var cur: int = int(stacks.get(u["id"], 0))
		if cur < int(u["max"]):
			avail.append({"id": u["id"], "name": u["name"], "desc": u["desc"], "max": u["max"], "stacks": cur})
	avail.shuffle()
	var out: Array = []
	for i in min(3, avail.size()):
		out.append(avail[i])
	return out


func _on_upgrade_chosen(id: String) -> void:
	if state != State.LEVELUP:
		return
	stacks[id] = int(stacks.get(id, 0)) + 1
	player.apply_upgrade(id)
	hud.set_xp(clampf(float(xp) / float(xp_need), 0.0, 1.0))
	hud.hide_overlay()
	get_tree().paused = false
	state = State.PLAY
	if audio != null:
		audio.call("set_state", "PLAY")


func _on_landmark_used(kind: String) -> void:
	if kind == "chest":
		if audio != null:
			audio.call("play", "levelup")
		_open_upgrade_screen("TREASURE!")
	else:
		# shrine heal: same warm harp cue at a slightly lower (warmer) pitch
		if audio != null:
			audio.call("play", "levelup", 0.92)


func _update_indicators() -> void:
	var targets: Array = []
	if chest != null and is_instance_valid(chest) and not chest.used_up:
		targets.append({"pos": chest.global_position, "kind": "chest"})
	if shrine != null and is_instance_valid(shrine) and not shrine.used_up:
		targets.append({"pos": shrine.global_position, "kind": "shrine"})
	var z: float = B.CAM_ZOOM
	if cam != null:
		z = cam.zoom.x
	hud.set_indicators(targets, _cam_center(), z)
	if dbg and int(run_time * 2.0) != _dbg_last:
		_dbg_last = int(run_time * 2.0)
		print("greybox: dbg indicators n=", targets.size(), " cam=", _cam_center(), " ", targets)


func _on_move_changed(vec: Vector2) -> void:
	player.input_vec = vec


func _on_player_died() -> void:
	state = State.GAMEOVER
	get_tree().paused = true
	if audio != null:
		audio.call("set_state", "GAMEOVER")
		audio.call("play", "gameover")
	var res: Dictionary = SaveData.record_run(run_time, kills, false)
	var nb: bool = bool(res["new_best_time"]) or bool(res["new_best_kills"])
	hud.call("show_game_over", run_time, kills, level, nb)
	print("greybox: game over time=", snappedf(run_time, 0.1), " kills=", kills, " level=", level, " new_best=", nb)
	_quit_if_harness()


func _quit_if_harness() -> void:
	# --autoplay runs stop on their own at win / game over; screenshot modes need the process alive.
	if autoplay and shot_path == "" and shot_levelup == "" and shot_menu == "" and not selftest:
		get_tree().quit()


func _win() -> void:
	state = State.WIN
	get_tree().paused = true
	if audio != null:
		audio.call("set_state", "WIN")
		audio.call("play", "win")
	var res: Dictionary = SaveData.record_run(run_time, kills, true)
	var nb: bool = bool(res["new_best_time"]) or bool(res["new_best_kills"])
	hud.call("show_win", run_time, kills, level, nb)
	print("greybox: win time=", snappedf(run_time, 0.1), " kills=", kills, " level=", level, " new_best=", nb)
	_quit_if_harness()


func _pause_game() -> void:
	if state != State.PLAY:
		return
	state = State.PAUSED
	get_tree().paused = true
	if audio != null:
		audio.call("set_state", "PAUSED")
	hud.call("show_pause", run_time, kills, level, muted)


func _resume_game() -> void:
	if state != State.PAUSED:
		return
	hud.hide_overlay()
	get_tree().paused = false
	state = State.PLAY
	if audio != null:
		audio.call("set_state", "PLAY")


func _retry() -> void:
	# RETRY jumps straight back into PLAY (the fresh scene sees the meta flag in _ready)
	get_tree().paused = false
	get_tree().set_meta("auto_start_play", true)
	get_tree().reload_current_scene()


func _on_back_request() -> void:
	match state:
		State.MENU:
			if not bool(hud.call("close_guide")):
				get_tree().quit()
		State.PLAY:
			_pause_game()
		State.PAUSED:
			_resume_game()
		State.GAMEOVER, State.WIN:
			_goto_menu()
		_:
			pass


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		if state == State.PLAY:
			_pause_game()
		elif state == State.PAUSED:
			_resume_game()
		elif state == State.MENU:
			hud.call("close_guide")


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_on_back_request()
	elif what == NOTIFICATION_WM_WINDOW_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED:
		if state == State.PLAY:
			_pause_game()


func _setup_input() -> void:
	_add_key("move_left", KEY_A)
	_add_key("move_left", KEY_LEFT)
	_add_key("move_right", KEY_D)
	_add_key("move_right", KEY_RIGHT)
	_add_key("move_up", KEY_W)
	_add_key("move_up", KEY_UP)
	_add_key("move_down", KEY_S)
	_add_key("move_down", KEY_DOWN)
	_add_key("pause", KEY_ESCAPE)


func _add_key(action: String, key: Key) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
	var ev := InputEventKey.new()
	ev.physical_keycode = key
	InputMap.action_add_event(action, ev)


func _autoplay_move() -> void:
	# Test bot only: dodge enemies within 320 px, else head for the nearest unopened landmark,
	# else the nearest XP gem, with a weak pull toward the plaza.
	var steer := Vector2.ZERO
	var threat := 0.0
	for e in get_tree().get_nodes_in_group("enemies"):
		var off: Vector2 = player.global_position - e.global_position
		var d: float = off.length()
		if d < 320.0 and d > 0.01:
			var w: float = 1.0 - d / 320.0
			threat += w
			steer += off / d * w
	if threat < 0.25:
		var goal = null
		var goal_d := 99999.0
		for lm in [chest, shrine]:
			if lm != null and is_instance_valid(lm) and not lm.used_up:
				var ld: float = player.global_position.distance_to(lm.global_position)
				if ld < goal_d:
					goal_d = ld
					goal = lm
		if goal == null:
			goal_d = 99999.0
			for g in get_tree().get_nodes_in_group("gems"):
				var gd: float = player.global_position.distance_to(g.global_position)
				if gd < goal_d:
					goal_d = gd
					goal = g
		if goal != null:
			steer += (goal.global_position - player.global_position).normalized() * 0.9
	steer += (L.SPAWN_POS - player.global_position) * 0.0006
	player.input_vec = steer.normalized() if steer.length() > 0.05 else Vector2.ZERO


func _tick_selftest(delta: float) -> void:
	# Headless walk of the v1.0 state machine: MENU -> PLAY (via hud.play_pressed) -> pause -> resume -> win overlay.
	_st_wall += delta
	match _st_phase:
		0:
			if _st_wall >= 0.3:
				var blades: int = int(player.call("showcase_blade_count"))
				var ring_on: bool = bool(player.call("is_ring_visible"))
				var menu_ok: bool = state == State.MENU and not get_tree().paused and bool(hud.call("is_menu_visible")) and not bool(hud.call("is_gameplay_hud_visible")) and bool(player.showcase) and blades == 3 and ring_on
				print("greybox: selftest menu_ok=", menu_ok, " state=", state, " tree_paused=", get_tree().paused, " showcase_blades=", blades, " ring=", ring_on)
				hud.call("_open_guide")
				var g_open: bool = bool(hud.call("is_guide_open"))
				var g_closed: bool = bool(hud.call("close_guide"))
				var g_after: bool = bool(hud.call("is_guide_open"))
				print("greybox: selftest guide_ok=", g_open and g_closed and not g_after, " open=", g_open, " closed=", g_closed, " after=", g_after)
				hud.emit_signal("sound_toggled", true)
				var bus_mute_on: bool = AudioServer.is_bus_mute(0)
				hud.emit_signal("sound_toggled", false)
				var bus_mute_off: bool = not AudioServer.is_bus_mute(0)
				print("greybox: selftest sound_toggle_ok=", not muted, " bus_mute_ok=", bus_mute_on and bus_mute_off)
				print("greybox: selftest audio_ok=", bool(audio.call("streams_ok")), " music_playing=", bool(audio.call("is_music_playing")), " music_db=", snappedf(float(audio.call("music_db")), 0.1), " target_db=", snappedf(float(audio.call("duck_target_db")), 0.1))
				hud.emit_signal("play_pressed")
				_st_wall = 0.0
				_st_phase = 1
		1:
			if _st_wall >= 0.5:
				var played: bool = state == State.PLAY and not get_tree().paused and not bool(hud.call("is_menu_visible")) and bool(hud.call("is_gameplay_hud_visible")) and not bool(player.showcase) and int(player.call("showcase_blade_count")) == 0 and not bool(player.call("is_ring_visible"))
				print("greybox: selftest menu_play_ok=", played, " state=", state, " run_time=", snappedf(run_time, 0.1))
				_st_wall = 0.0
				_st_phase = 2
		2:
			if run_time >= 0.8:
				_st_hold = run_time
				_pause_game()
				_st_wall = 0.0
				_st_phase = 3
		3:
			if _st_wall >= 0.5:
				var held: bool = absf(run_time - _st_hold) < 0.0001 and state == State.PAUSED
				print("greybox: selftest pause_held=", held, " state=", state, " tree_paused=", get_tree().paused)
				_resume_game()
				_st_wall = 0.0
				_st_phase = 4
		4:
			if _st_wall >= 0.5:
				var moved: bool = run_time > _st_hold + 0.2 and state == State.PLAY and not get_tree().paused
				print("greybox: selftest resumed_ok=", moved, " state=", state, " run_time=", snappedf(run_time, 0.1))
				_win()
				_st_wall = 0.0
				_st_phase = 5
		5:
			if _st_wall >= 0.3:
				print("greybox: selftest win_overlay state=", state, " tree_paused=", get_tree().paused)
				get_tree().quit()


func _tick_shot(delta: float) -> void:
	if shot_done:
		return
	if shot_menu != "":
		# --shotmenu: stay in State.MENU, let the diorama settle 0.8 s, save, quit
		if state == State.MENU:
			shot_wait += delta
			if shot_wait >= 0.8:
				shot_done = true
				_save_shot(shot_menu)
		return
	var target_path := ""
	if shot_levelup != "":
		if state == State.LEVELUP:
			shot_wait += delta
			if shot_wait >= 0.4:
				target_path = shot_levelup
	elif shot_path != "" and run_time >= shot_time:
		target_path = shot_path
	if target_path == "" and shot_path != "" and (state == State.GAMEOVER or state == State.WIN):
		print("greybox: shot skipped - run ended at ", snappedf(run_time, 0.1), " state=", state)
		shot_done = true
		get_tree().quit()
	if target_path != "":
		shot_done = true
		_save_shot(target_path)


func _save_shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	var err: int = img.save_png(path)
	print("greybox: screenshot ", path, " err=", err, " size=", img.get_size())
	get_tree().quit()