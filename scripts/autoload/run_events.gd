class_name RunEvents
extends Node
## Подробный журнал забега для балансировки: срез состояния каждую секунду и каждое событие (удары, смерти врагов, выстрелы,
## подбор, уровни, рывки, боссы, торговля, провалы кадров, ошибки движка). Один файл на забег: user://playlog/events_<забег>.jsonl.
## Боты и тесты (Profile.sandbox) не пишутся, кроме запуска с переменной RUNLOG_EVENTS=1. Читать: tools/events_report.py.

const FLUSH_SEC: float = 2.0
const TICK_SEC: float = 1.0
const SPIKE_SEC: float = 0.05
const MAX_ERRORS_PER_TICK: int = 8

var dir: String = "user://playlog"

var _file: FileAccess = null
var _buf: PackedStringArray = PackedStringArray()
var _t0: int = 0
var _tick_left: float = 0.0
var _flush_left: float = 0.0
var _spike_gap: float = 0.0
var _frame_max: float = 0.0
var _dmg_prev: Dictionary = {}
var _items_prev: Dictionary = {}
var _count: Dictionary = {}
var _killed: Dictionary = {}
var _hit_taken: Dictionary = {}
var _fired: Dictionary = {}
var _xp_got: int = 0
var _coin_got: int = 0
var _crits: int = 0
var _hurts: int = 0
var _telegraphs: int = 0
var _shake_max: float = 0.0
var _errors: Array[Dictionary] = []
var _err_mutex: Mutex = Mutex.new()
var _logger: _ErrLogger = null
var _perf_left: float = 0.0
var _draws: int = 0
var _vram_mb: int = 0
var _perf_detail: bool = OS.get_environment("DIAG_PERF") == "1"


class _ErrLogger extends Logger:
	var sink: Callable

	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		sink.call({"fn": function, "file": file, "line": line, "msg": rationale if rationale != "" else code, "type": error_type})


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_logger = _ErrLogger.new()
	_logger.sink = _push_error
	OS.add_logger(_logger)
	EventBus.player_hit.connect(_on_player_hit)
	EventBus.player_leveled_up.connect(func(l: int) -> void: event("level_up", {"level": l}))
	EventBus.perk_chosen.connect(func(p: StringName) -> void: event("perk", {"id": p}))
	EventBus.dash_used.connect(func(at: Vector2) -> void: event("dash", {"at": _v(at)}))
	EventBus.ult_used.connect(func(k: StringName) -> void: event("ult", {"kind": k}))
	EventBus.parried.connect(func(at: Vector2) -> void: event("parry", {"at": _v(at)}))
	EventBus.streak_changed.connect(func(tier: int, bonus: float, broken: bool) -> void: event("streak", {"tier": tier, "bonus": snappedf(bonus, 0.01), "broken": broken}))
	EventBus.weapon_fired.connect(func(_sfx: StringName, w: StringName) -> void: _fired[w] = int(_fired.get(w, 0)) + 1)
	EventBus.shake_requested.connect(func(a: float) -> void: _shake_max = maxf(_shake_max, a))
	EventBus.telegraph_shown.connect(func() -> void: _telegraphs += 1)
	EventBus.enemy_died.connect(_on_enemy_died)
	EventBus.enemy_hurt.connect(func(crit: bool, _weight: float) -> void:
		_hurts += 1
		if crit:
			_crits += 1)
	EventBus.melee_hit.connect(func(w: StringName, hits: int) -> void: _fired[String(w) + "_hits"] = int(_fired.get(String(w) + "_hits", 0)) + hits)
	EventBus.xp_collected.connect(func(a: int) -> void: _xp_got += a)
	EventBus.coin_collected.connect(func(a: int) -> void: _coin_got += a)
	EventBus.bin_destroyed.connect(func(at: Vector2) -> void: event("bin", {"at": _v(at)}))
	EventBus.item_combo.connect(func(c: StringName) -> void: event("combo", {"id": c}))
	EventBus.weapon_evolved.connect(func(w: StringName) -> void: event("evolve", {"id": w}))
	EventBus.weapons_changed.connect(_on_weapons_changed)
	EventBus.items_changed.connect(_on_items_changed)
	EventBus.boss_spawned.connect(func(b: StringName) -> void: event("boss", {"id": b, "wave": GameState.wave}))
	EventBus.wave_started.connect(_on_wave_started)
	EventBus.wave_ended.connect(func(w: int) -> void: event("wave_end", {"wave": w, "alive": _alive_total(), "kills": GameState.kills}))
	EventBus.shop_action.connect(func(kind: StringName, id: StringName, price: int) -> void: event("shop", {"do": kind, "id": id, "price": price, "coins": GameState.coins}))
	EventBus.pile_stepped.connect(func() -> void: event("pile", {}))
	EventBus.roulette_done.connect(func(m: StringName) -> void: event("roulette", {"mod": m}))
	EventBus.next_wave_requested.connect(func() -> void: event("next_wave", {"coins": GameState.coins}))


func _exit_tree() -> void:
	if _logger != null:
		OS.remove_logger(_logger)
	_flush()


func enabled() -> bool:
	return not Profile.sandbox or OS.get_environment("RUNLOG_EVENTS") != ""


func begin(run_id: String) -> void:
	end()
	if not enabled():
		return
	DirAccess.make_dir_recursive_absolute(dir)
	_file = FileAccess.open("%s/events_%s.jsonl" % [dir, run_id], FileAccess.WRITE)
	_t0 = Time.get_ticks_msec()
	_tick_left = TICK_SEC
	_dmg_prev = GameState.damage_by_source.duplicate()
	_items_prev = GameState.items.duplicate()
	_reset_counters()
	event("run", {"hero": GameState.character, "danger": GameState.danger, "mode": GameState.mode, "seed": GameState.seed_word,
		"godot": Engine.get_version_info()["string"], "os": OS.get_name(), "gpu": RenderingServer.get_video_adapter_name(),
		"art": Settings.art_style, "build": ProjectSettings.get_setting("application/config/version", "")})


func end() -> void:
	if _file == null:
		return
	_flush()
	_file.close()
	_file = null


func event(kind: String, data: Dictionary) -> void:
	if _file == null:
		return
	var d: Dictionary = {"ev": kind, "ms": Time.get_ticks_msec() - _t0, "t": snappedf(GameState.time, 0.01), "w": GameState.wave}
	d.merge(data)
	_buf.append(JSON.stringify(d))


func _process(delta: float) -> void:
	if _file == null:
		return
	_frame_max = maxf(_frame_max, delta)
	_spike_gap -= delta
	if delta > SPIKE_SEC and _spike_gap <= 0.0:
		_spike_gap = 1.0
		event("spike", {"frame_ms": roundi(delta * 1000.0), "alive": _alive_total(), "nodes": int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
			"draws": _draws})
	_perf_left -= delta
	if _perf_left <= 0.0:
		_perf_left = 10.0
		if _perf_detail:
			_draws = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
			_vram_mb = roundi(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0)
	_tick_left -= delta
	if _tick_left <= 0.0:
		_tick_left = TICK_SEC
		_tick()
	_flush_left -= delta
	if _flush_left <= 0.0:
		_flush_left = FLUSH_SEC
		_flush()


func _tick() -> void:
	var player: Node2D = get_tree().get_first_node_in_group(&"player") as Node2D
	var alive: Dictionary = {}
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var id: String = String(node.get(&"enemy_id"))
		alive[id] = int(alive.get(id, 0)) + 1
	var dealt: Dictionary = {}
	for src: Variant in GameState.damage_by_source:
		var diff: float = float(GameState.damage_by_source[src]) - float(_dmg_prev.get(src, 0.0))
		if diff > 0.05:
			dealt[String(src)] = snappedf(diff, 0.1)
	_dmg_prev = GameState.damage_by_source.duplicate()
	var d: Dictionary = {
		"left": snappedf(GameState.wave_time_left, 0.1), "hp": snappedf(GameState.hp, 0.1), "max_hp": snappedf(GameState.max_hp, 0.1),
		"xp": GameState.xp, "lvl": GameState.level, "coins": GameState.coins, "kills": GameState.kills,
		"pos": _v(player.global_position) if player != null else [], "vel": snappedf(player.get(&"velocity").length(), 1.0) if player != null else 0.0,
		"alive": alive, "alive_n": _alive_total(), "pickups": get_tree().get_nodes_in_group(&"pickups").size(),
		"fps": Engine.get_frames_per_second(), "frame_max_ms": roundi(_frame_max * 1000.0), "proc_ms": snappedf(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, 0.1),
		"phys_ms": snappedf(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, 0.1),
		"nodes": int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), "draws": _draws,
		"mem_mb": roundi(Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0), "vram_mb": _vram_mb,
		"dealt": dealt, "killed": _killed.duplicate(), "taken": _hit_taken.duplicate(), "fired": _fired.duplicate(),
		"director": EnemyDirector.snapshot(),
		"xp_got": _xp_got, "coin_got": _coin_got, "hurts": _hurts, "crits": _crits, "tele": _telegraphs, "shake": snappedf(_shake_max, 0.1),
		"sfx": AudioManager.take_stats(), "dash": GameState.trick_left > 0.0, "still": snappedf(GameState.still_sec, 0.1)}
	event("tick", d)
	_reset_counters()
	_drain_errors()


func _reset_counters() -> void:
	_killed = {}
	_hit_taken = {}
	_fired = {}
	_xp_got = 0
	_coin_got = 0
	_hurts = 0
	_crits = 0
	_telegraphs = 0
	_shake_max = 0.0
	_frame_max = 0.0


func _on_player_hit(dmg: float) -> void:
	var src: String = String(GameState.last_damage_source)
	var row: Dictionary = _hit_taken.get(src, {"n": 0, "dmg": 0.0})
	row["n"] = int(row["n"]) + 1
	row["dmg"] = snappedf(float(row["dmg"]) + dmg, 0.1)
	_hit_taken[src] = row
	event("hit", {"src": src, "dmg": snappedf(dmg, 0.1), "hp": snappedf(GameState.hp, 0.1), "armor": GameState.armor, "alive": _alive_total()})


func _on_enemy_died(id: StringName, at: Vector2) -> void:
	_killed[id] = int(_killed.get(id, 0)) + 1
	if GameState.wave_kind == &"boss" or GameState.wave_kind == &"elite" or String(id).begins_with("boss_"):
		event("kill_special", {"id": id, "at": _v(at)})


func _on_wave_started(wave: int) -> void:
	event("wave_start", {"wave": wave, "kind": GameState.wave_kind, "mod": GameState.wave_mod, "season": GameState.season, "light": GameState.light_rig, "time_total": snappedf(GameState.wave_time_left, 0.1),
		"hp_x": snappedf(WaveRules.hp_mult(wave), 0.01), "dmg_x": snappedf(WaveRules.damage_mult(wave), 0.01), "groups": WaveRules.group_count(wave, GameState.wave_kind),
		"hp": snappedf(GameState.hp, 0.1), "coins": GameState.coins, "level": GameState.level})


func _on_weapons_changed() -> void:
	var ws: Array[String] = []
	for w: Dictionary in GameState.weapons:
		ws.append("%s:%d" % [w["id"], w["tier"]])
	event("weapons", {"list": ws})


func _on_items_changed() -> void:
	var gained: Dictionary = {}
	for id: Variant in GameState.items:
		var diff: int = int(GameState.items[id]) - int(_items_prev.get(id, 0))
		if diff != 0:
			gained[String(id)] = diff
	for id: Variant in _items_prev:
		if not GameState.items.has(id):
			gained[String(id)] = -int(_items_prev[id])
	_items_prev = GameState.items.duplicate()
	if not gained.is_empty():
		event("items", {"diff": gained})


func _push_error(e: Dictionary) -> void:
	_err_mutex.lock()
	if _errors.size() < 64:
		_errors.append(e)
	_err_mutex.unlock()


func _drain_errors() -> void:
	_err_mutex.lock()
	var batch: Array[Dictionary] = _errors.duplicate()
	_errors.clear()
	_err_mutex.unlock()
	for i: int in mini(batch.size(), MAX_ERRORS_PER_TICK):
		event("error", batch[i])


func _alive_total() -> int:
	return get_tree().get_nodes_in_group(&"enemies").size()


func _v(p: Vector2) -> Array:
	return [roundi(p.x), roundi(p.y)]


func _flush() -> void:
	if _file == null or _buf.is_empty():
		return
	for line: String in _buf:
		_file.store_line(line)
	_file.flush()
	_buf.clear()
