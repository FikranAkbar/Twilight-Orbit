extends Node
## S9 Audio Integration (docs/proposals/s9_audio_integration.md, GDD §6/§9/§10).
## Child node `Main/Audio` (process_mode = ALWAYS so SFX and ducked BGM keep running while the tree is paused):
##  - BGM: music_run.mp3 (AudioStreamMP3, loop=true) at -10 dB in PLAY, ducked to -16 dB in MENU/PAUSED/LEVELUP,
##    faded to -24 dB on WIN/GAMEOVER (10 dB/s move_toward in _process, always-processing).
##  - Polyphonic SFX pool: 12 pooled AudioStreamPlayers round-robin, per-SFX cooldown throttle, pitch jitter.
##  - sfx_pickup streak pitch: +0.035 per rapid gem within 0.45 s, clamped 1.00..1.38, resets after 0.45 s gap.
##  - Mute: AudioServer bus 0 via apply_mute() (wired to SaveData.sfx_muted + Sound ON/OFF button).

const SFX_STREAMS := {
	"shoot": preload("res://assets/audio/sfx/sfx_shoot.wav"),
	"hit": preload("res://assets/audio/sfx/sfx_hit.wav"),
	"orb_hit": preload("res://assets/audio/sfx/sfx_orb_hit.wav"),
	"hurt": preload("res://assets/audio/sfx/sfx_hurt.wav"),
	"pickup": preload("res://assets/audio/sfx/sfx_pickup.wav"),
	"levelup": preload("res://assets/audio/sfx/sfx_levelup.wav"),
	"win": preload("res://assets/audio/sfx/sfx_win.wav"),
	"gameover": preload("res://assets/audio/sfx/sfx_gameover.wav"),
}
const MUSIC_STREAM := preload("res://assets/audio/music/music_run.mp3")

# vol = manifest volume_db; pitch = [min, max] jitter (pickup uses the streak rule instead); cd = min seconds between triggers
const CFG := {
	"shoot": {"vol": -9.0, "pitch": [0.94, 1.08], "cd": 0.05},
	"hit": {"vol": -7.0, "pitch": [0.92, 1.10], "cd": 0.045},
	"orb_hit": {"vol": -8.0, "pitch": [0.95, 1.08], "cd": 0.045},
	"hurt": {"vol": -3.0, "pitch": [0.97, 1.03], "cd": 0.08},
	"pickup": {"vol": -6.0, "pitch": [1.0, 1.0], "cd": 0.045},
	"levelup": {"vol": -3.0, "pitch": [1.0, 1.0], "cd": 0.15},
	"win": {"vol": -2.0, "pitch": [1.0, 1.0], "cd": 0.5},
	"gameover": {"vol": -3.0, "pitch": [1.0, 1.0], "cd": 0.5},
}
const DUCK_DB := {
	"MENU": -16.0,
	"PLAY": -10.0,
	"PAUSED": -16.0,
	"LEVELUP": -16.0,
	"WIN": -24.0,
	"GAMEOVER": -24.0,
}
const POOL_SIZE := 12
const MUSIC_FADE_DB_PER_S := 10.0
const PICKUP_STREAK_WINDOW_MS := 450
const PICKUP_STREAK_STEP := 0.035
const PICKUP_STREAK_MAX := 1.38

var _pool: Array[AudioStreamPlayer] = []
var _next := 0
var _last_ms := {}
var _pickup_last_ms := -100000
var _pickup_streak := 0
var _music: AudioStreamPlayer = null
var _duck_target_db := -16.0
var _streams_loaded := 0
var _music_looped := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_music = AudioStreamPlayer.new()
	_music.name = "MusicPlayer"
	_music.process_mode = Node.PROCESS_MODE_ALWAYS
	_music.stream = MUSIC_STREAM
	if _music.stream is AudioStreamMP3:
		(_music.stream as AudioStreamMP3).loop = true
		_music_looped = (_music.stream as AudioStreamMP3).loop
	_music.volume_db = -16.0
	add_child(_music)
	_music.play()
	for i in POOL_SIZE:
		var p := AudioStreamPlayer.new()
		p.name = "SfxPlayer%d" % i
		p.process_mode = Node.PROCESS_MODE_ALWAYS
		add_child(p)
		_pool.append(p)
	_streams_loaded = 0
	for k in SFX_STREAMS:
		if SFX_STREAMS[k] != null:
			_streams_loaded += 1
	print("audio: streams loaded ", _streams_loaded, "/", SFX_STREAMS.size(), " music_ok=", MUSIC_STREAM != null, " loop=", _music_looped, " pool=", _pool.size())


func _process(delta: float) -> void:
	if _music == null:
		return
	_music.volume_db = move_toward(_music.volume_db, _duck_target_db, MUSIC_FADE_DB_PER_S * delta)


func _exit_tree() -> void:
	# stop players and give the audio thread a moment to release the playback so
	# quitting/reloading never prints "resources still in use at exit".
	# 250 ms: measured on Godot 4.7.2 headless — 80 ms leaked 2/20 (project) + 3/15 (probe),
	# 200 ms 0/15, 250 ms 0/20.
	if _music != null:
		_music.stop()
		_music.stream = null
	for p in _pool:
		p.stop()
		p.stream = null
	OS.delay_msec(250)


## Trigger one SFX. pitch_override <= 0 picks the per-SFX jitter (pickup: gem-streak pitch).
func play(id: String, pitch_override: float = 0.0) -> void:
	if not SFX_STREAMS.has(id) or _pool.is_empty():
		return
	var now: int = Time.get_ticks_msec()
	var cfg: Dictionary = CFG[id]
	var cd_ms: int = int(float(cfg["cd"]) * 1000.0)
	if now - int(_last_ms.get(id, -100000)) < cd_ms:
		return
	_last_ms[id] = now
	var pitch: float = pitch_override
	if pitch <= 0.0:
		if id == "pickup":
			if now - _pickup_last_ms <= PICKUP_STREAK_WINDOW_MS:
				_pickup_streak += 1
			else:
				_pickup_streak = 0
			_pickup_last_ms = now
			pitch = clampf(1.0 + PICKUP_STREAK_STEP * float(_pickup_streak), 1.0, PICKUP_STREAK_MAX)
		else:
			var r: Array = cfg["pitch"]
			pitch = randf_range(float(r[0]), float(r[1]))
	var p: AudioStreamPlayer = _pool[_next]
	_next = (_next + 1) % _pool.size()
	p.stream = SFX_STREAMS[id]
	p.volume_db = float(cfg["vol"])
	p.pitch_scale = pitch
	p.play()


## BGM ducking target: "MENU" / "PLAY" / "PAUSED" / "LEVELUP" / "WIN" / "GAMEOVER".
func set_state(state_name: String) -> void:
	if DUCK_DB.has(state_name):
		_duck_target_db = float(DUCK_DB[state_name])


func apply_mute(m: bool) -> void:
	AudioServer.set_bus_mute(0, m)


func streams_ok() -> bool:
	return _streams_loaded == SFX_STREAMS.size() and MUSIC_STREAM != null and _music != null


func music_db() -> float:
	return _music.volume_db if _music != null else -999.0


func duck_target_db() -> float:
	return _duck_target_db


func is_music_playing() -> bool:
	return _music != null and _music.playing


func pickup_streak() -> int:
	return _pickup_streak
