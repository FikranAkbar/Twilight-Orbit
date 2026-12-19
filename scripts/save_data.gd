extends RefCounted
## Local persistence (GDD v0.7 §8, v1.0): user://save.cfg via ConfigFile.
## [records]  best_time (<= 180), best_kills, wins
## [settings] sfx_muted (mutes AudioServer bus 0)
## Static helpers only (no autoload). Harness runs never write the file, so bots
## (--autoplay / --selftest / --shot* / --noinput) cannot pollute the player's records.

const PATH := "user://save.cfg"
const MAX_TIME := 180.0
const HARNESS_FLAGS := ["--autoplay", "--selftest", "--dbg", "--noinput"]
const HARNESS_PREFIXES := ["--shot=", "--shottime=", "--shotlevelup=", "--shotmenu="]


static func is_harness() -> bool:
	for a in OS.get_cmdline_user_args():
		if a in HARNESS_FLAGS:
			return true
		for p in HARNESS_PREFIXES:
			if a.begins_with(p):
				return true
	return false


static func load_data() -> Dictionary:
	var d := {"best_time": 0.0, "best_kills": 0, "wins": 0, "sfx_muted": false}
	var cf := ConfigFile.new()
	if cf.load(PATH) == OK:
		d["best_time"] = clampf(float(cf.get_value("records", "best_time", 0.0)), 0.0, MAX_TIME)
		d["best_kills"] = maxi(0, int(cf.get_value("records", "best_kills", 0)))
		d["wins"] = maxi(0, int(cf.get_value("records", "wins", 0)))
		d["sfx_muted"] = bool(cf.get_value("settings", "sfx_muted", false))
	return d


static func save_data(d: Dictionary) -> void:
	if is_harness():
		return
	var cf := ConfigFile.new()
	cf.set_value("records", "best_time", clampf(float(d.get("best_time", 0.0)), 0.0, MAX_TIME))
	cf.set_value("records", "best_kills", maxi(0, int(d.get("best_kills", 0))))
	cf.set_value("records", "wins", maxi(0, int(d.get("wins", 0))))
	cf.set_value("settings", "sfx_muted", bool(d.get("sfx_muted", false)))
	cf.save(PATH)


static func record_run(run_time: float, kills: int, won: bool) -> Dictionary:
	var d: Dictionary = load_data()
	var nb_time: bool = run_time > float(d["best_time"]) + 0.05
	var nb_kills: bool = kills > int(d["best_kills"])
	if nb_time:
		d["best_time"] = clampf(run_time, 0.0, MAX_TIME)
	if nb_kills:
		d["best_kills"] = kills
	if won:
		d["wins"] = int(d["wins"]) + 1
	save_data(d)
	return {"new_best_time": nb_time, "new_best_kills": nb_kills}


static func set_muted(m: bool) -> void:
	AudioServer.set_bus_mute(0, m)
	var d: Dictionary = load_data()
	d["sfx_muted"] = m
	save_data(d)


static func apply_mute() -> bool:
	var d: Dictionary = load_data()
	var m: bool = bool(d["sfx_muted"])
	AudioServer.set_bus_mute(0, m)
	return m
