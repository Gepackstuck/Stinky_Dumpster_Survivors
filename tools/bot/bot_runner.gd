extends Node
## БОТ-ИГРОК для фермы прогонов баланса. Играет забеги сам: движение (уворот, сбор говна), карточки уровней, Ларёк.
## Три уровня скилла (SKILLS): noob - рукожоп, mid - средний, pro - задрот. Профиль игрока не трогает (Profile.sandbox).
## Запуск без окна (не мешает работать):
##   Godot --headless --fixed-fps 60 --path . res://tools/bot/bot_runner.tscn -- --skill=pro --runs=5 --seed=1 --out=/abs/dir
## --fixed-fps 60: игровое время идёт ровно по 1/60 с за кадр, но так быстро, как тянет процессор.
## Каждый забег - JSON в --out. Сводка: python3 tools/bot/report.py <dir>. Ферма целиком: tools/bot/farm.sh.

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const GAME_TIMEOUT_SEC: float = 3600.0
const STALL_REAL_SEC: int = 120000
const RUN_REAL_LIMIT_SEC: int = 1500000
const ALIVE_SAMPLE_FRAMES: int = 15
const SHOP_ACTIONS_MAX: int = 300         # защита от зацикливания в Ларьке (человек скупает всё - бот тоже)
const SKILLS: Dictionary = {
	# react - как часто бот пересматривает направление (с); noise - ошибка оценки позиции врагов (px);
	# mistake - шанс дёрнуться не туда при решении; look - насколько вперёд предсказывает (с);
	# see_proj - видит ли вражеские снаряды; shop/cards - как закупается и выбирает карточки.
	&"pro": {"dash": &"smart", "react": 0.0, "dirs": 32, "noise": 0.0, "mistake": 0.0, "look": [0.1, 0.25, 0.45, 0.8], "see_proj": true, "shop": &"sets", "cards": &"weighted"},
}
# «Мозг» бота: веса манёвров. Подбираются обучением (tools/bot/train.py) и лежат в tools/bot/brain.json.
# Скилл (SKILLS) - это помехи поверх мозга: реакция, шум, ошибки, закупка. Мозг у всех уровней общий.
const BRAIN_DEFAULT: Dictionary = {
	"danger_w": 90.0, "danger_pad": 32.0, "proj_w": 10.0, "hazard_w": 30.0, "edge_w": 60.0, "wall_w": 200.0, "space_w": 0.12,
	"pickup_w": 0.25, "range_w": 0.08, "inertia_w": 4.0, "goal_w": 9.0, "orbit_w": 6.0, "orbit_flip_sec": 2.5,
	"gap_w": 40.0, "surround_at": 0.45, "surround_r": 90.0, "hp_caution": 1.0, "melee_bold": 0.3,
	"dash_surround": 0.6, "dash_proj_dist": 28.0, "dash_melee_dist": 16.0, "strafe_w": 8.0,
	"boss_w": 1.8, "crowd_w": 0.0, "early_pad": 0.0, "boss_pad": 0.0, "low_hp_pad": 0.0, "dash_save": 0.0, "dash_low_hp": 0.4,
}
const STYLES: Array[String] = ["melee", "ranged", "aura", "structure"]
const BRAIN_PATH: String = "res://tools/bot/brain.json"
const BUILDS: GDScript = preload("res://tools/bot/bot_builds.gd")
const POLICY: GDScript = preload("res://tools/bot/bot_policy.gd")
const POLICY_PATH: String = "res://tools/bot/policy.json"
const KEEN: Array[StringName] = [&"spitter", &"charger", &"boss_zakhar", &"boss_minion", &"boss_mega_hamster", &"boss_rat_queen", &"boss_blue_whale", &"boss_roach_king", &"boss_mother_in_law", &"boss_uk", &"boss_trash_golem", &"boss_pigeon_papa"]
const KEEN_SIGHT: float = 220.0
const SHOT_REACH: float = 22.0
const SHOT_HORIZON: float = 0.8
const SHOT_RISK: float = 2.5
const REROLL_CAP_PLAIN: int = 4
const SECTORS: int = 24   # круг вокруг героя для поиска дыр в окружении
const DANGEROUS: Array[StringName] = [&"charger", &"bruiser", &"boss_zakhar", &"boss_minion", &"boss_mega_hamster", &"boss_rat_queen", &"boss_blue_whale", &"boss_roach_king", &"boss_mother_in_law", &"boss_uk", &"boss_trash_golem", &"boss_pigeon_papa"]

var _skill_id: StringName = &"pro"
var _skill: Dictionary = {}
var _brain: Dictionary = {}
var _raw_brain: Dictionary = {}
var _pol: RefCounted = POLICY.new()
var _dangers: Array[int] = [0]
var _ab: String = ""
var _ab_arm: String = ""
var _policy_tag: String = ""
var _probe: String = ""
var _cards: Array = []
var _bought_log: Array = []
var _kills_by: Dictionary = {}
var _dealt_mark: Dictionary = {}
var _stall_game_mark: float = 0.0
var _stall_real_mark: int = 0
var _balance_tag: String = ""
var _experiment_balance: String = ""
var _experiment_code: String = ""
var _force_style: String = ""
var _give: String = ""
var _max_wave: int = 0
var _god: bool = false
var _orbit_sign: float = 1.0
var _orbit_left: float = 0.0
var _surround_max: float = 0.0   # макс. окружённость за волну (0..1), для отчёта
var _heroes: Array[StringName] = []
var _runs_total: int = 1
var _seed: int = 1
var _out_dir: String = ""
var _run_index: int = -1
var _hero: StringName = &"hobo"
var _level: Node = null
var _ui: Node = null
var _player: Node2D = null
var _running: bool = false
var _finished: bool = false
var _game_time: float = 0.0
var _shop_visits: int = 0
var _shop_actions: int = 0
var _waves: Array[Dictionary] = []
var _wave: Dictionary = {}
var _last_hp: float = 0.0
var _rerolls: int = 0
var _builds: Array[StringName] = []
var _build: StringName = &"free"
var _rolled: int = 0
var _bought: Array[String] = []
var _real_start: int = 0
# управление
var _projectiles: Array[Node] = []
var _hazards: Array[Node] = []
var _telegraphs: Array[Node] = []   # зоны будущих ударов (видит и обходит)   # лужи говна, облака вони: [узел], радиус берём из формы
var _frame: int = 0
var _last_dir: Vector2 = Vector2.ZERO
var _decide_left: float = 0.0
var _pos_hist: Array[Vector2] = []
var _escape_dir: Vector2 = Vector2.ZERO
var _escape_left: float = 0.0
var _goal: Vector2 = Vector2.ZERO
var _goal_left: float = 0.0
var _last_coverage: float = 0.0
var _dash_release: bool = false
var _dashes: int = 0
var _ults: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	# Sandbox experiments must not inherit the human player's saved habits.
	Profile.enemy_dodge = 0.0
	Profile.enemy_kite = 0.0
	Profile.enemy_stand = 0.0
	Settings.tilt_view = OS.get_environment("TILT_BOT") != ""
	_parse_args()
	seed(_seed)
	DirAccess.make_dir_recursive_absolute(_out_dir)
	EventBus.player_died.connect(func() -> void: _end_run("death"))
	EventBus.run_won.connect(func() -> void: _end_run("win"))
	EventBus.wave_started.connect(_on_wave_started)
	EventBus.wave_ended.connect(_on_wave_ended)
	EventBus.player_hit.connect(_on_hit)
	EventBus.enemy_died.connect(_on_enemy_died)
	_next_run.call_deferred()


func _parse_args() -> void:
	var args: Dictionary = {}
	for arg: String in OS.get_cmdline_user_args():
		var parts: PackedStringArray = arg.trim_prefix("--").split("=", true, 1)
		args[parts[0]] = parts[1] if parts.size() > 1 else "1"
	_skill_id = StringName(args.get("skill", "pro"))
	_skill = SKILLS.get(_skill_id, SKILLS[&"pro"])
	_runs_total = int(args.get("runs", "1"))
	_dangers.clear()
	for d: String in String(args.get("dangers", args.get("danger", "0"))).split(","):
		_dangers.append(int(d))
	_ab = String(args.get("ab", ""))
	_probe = String(args.get("probe", ""))
	_force_style = String(args.get("force_style", ""))
	_give = String(args.get("give", ""))
	_max_wave = int(args.get("max_wave", "0"))
	_god = String(args.get("god", "0")) == "1"
	if args.has("react"):
		_skill = _skill.duplicate()
		_skill["react"] = float(args["react"])
	if args.has("art"):   # рисовка на время прогона (в настройки не пишется): у новой другие размеры тел
		Settings.art_style = String(args["art"])
		ArtStyle.apply_ui()
	if args.has("impact"):
		Settings.impact = int(args["impact"])
	_seed = int(args.get("seed", "1"))
	_experiment_balance = String(args.get("experiment_balance", ""))
	_experiment_code = String(args.get("experiment_code", ""))
	var builds: String = args.get("builds", "all")
	if builds == "all":
		_builds.assign(BUILDS.ORDER)
	else:
		for b: String in builds.split(","):
			_builds.append(StringName(b))
	_out_dir = args.get("out", ProjectSettings.globalize_path("res://tools/_bot_runs/manual"))
	var brain_path: String = args.get("brain", ProjectSettings.globalize_path(BRAIN_PATH))
	_raw_brain = {}
	if FileAccess.file_exists(brain_path):
		var loaded: Variant = JSON.parse_string(FileAccess.get_file_as_string(brain_path))
		if loaded is Dictionary:
			for key: String in loaded:
				if BRAIN_DEFAULT.has(key.get_slice("@", 0)):
					_raw_brain[key] = float(loaded[key])
	_mix_brain()
	if args.has("balance") and FileAccess.file_exists(String(args["balance"])):
		var overrides: Variant = JSON.parse_string(FileAccess.get_file_as_string(String(args["balance"])))
		if overrides is Dictionary:
			Balance.apply_overrides(overrides)
			_balance_tag = FileAccess.get_file_as_string(String(args["balance"])).md5_text().substr(0, 10)
	var policy_path: String = String(args.get("policy", ProjectSettings.globalize_path(POLICY_PATH)))
	_pol.load_file(policy_path)
	_policy_tag = (FileAccess.get_file_as_string(policy_path) + FileAccess.get_file_as_string(brain_path)).md5_text().substr(0, 10)
	_pol.explore = float(args.get("explore", "0"))
	var heroes: String = args.get("heroes", "all")
	if heroes == "all":
		_heroes.assign(Balance.CHARACTER_ORDER)
	else:
		for h: String in heroes.split(","):
			_heroes.append(StringName(h))


func _style_shares() -> Dictionary:
	var prof: Dictionary = _build_profile()
	var sum: float = STYLES.reduce(func(acc: float, style: String) -> float: return acc + float(prof[style]), 0.0)
	var shares: Dictionary = {}
	for style: String in STYLES:
		shares[style] = snappedf(float(prof[style]) / sum, 0.01) if sum > 0.001 else 0.0
	return shares


func _mix_brain() -> void:
	var prof: Dictionary = _build_profile()
	var sum: float = STYLES.reduce(func(acc: float, style: String) -> float: return acc + float(prof[style]), 0.0)
	_brain = {}
	for key: String in BRAIN_DEFAULT:
		var base: float = float(_raw_brain.get(key, BRAIN_DEFAULT[key]))
		var mixed: float = 0.0
		for style: String in STYLES:
			var share: float = float(prof[style]) / sum if sum > 0.001 else 1.0 / STYLES.size()
			mixed += share * float(_raw_brain.get(key + "@" + style, base))
		_brain[key] = mixed


func _pick_build() -> StringName:
	if _ab != "":
		return &"free"
	var total: float = _builds.reduce(func(sum: float, b: StringName) -> float: return sum + _pol.build_weight(b), 0.0)
	if total <= 0.0:
		return _builds[(_seed * 3 + _run_index) % _builds.size()]
	var roll: float = _pol.rand_unit() * total
	for b: StringName in _builds:
		roll -= _pol.build_weight(b)
		if roll <= 0.0:
			return b
	return _builds[0]


func _next_run() -> void:
	if _level != null:
		_level.queue_free()
		_level = null
		await get_tree().process_frame
		await get_tree().process_frame
	_run_index += 1
	if _run_index >= _runs_total:
		print("BOT DONE skill=%s seed=%d runs=%d" % [_skill_id, _seed, _runs_total])
		get_tree().quit()
		return
	get_tree().paused = false
	var stream: int = floori(_run_index / 2.0) if _ab != "" else _run_index
	_ab_arm = "" if _ab == "" else ("with" if _run_index % 2 == 0 else "without")
	seed(_seed * 1000 + stream)
	GameState.danger = _dangers[(_seed + stream) % _dangers.size()]
	_pol.start_run(_seed * 7919 + stream)
	_hero = _heroes[_pol.rand_index(_heroes.size())]
	GameState.character = _hero
	_build = _pick_build() if _skill["shop"] == &"sets" or _skill["shop"] == &"greedy" else &"free"
	_rolled = 0
	_bought = []
	_cards = []
	_bought_log = []
	_kills_by = {}
	_dealt_mark = {}
	_level = MAIN.instantiate()
	get_tree().root.add_child(_level)
	_running = true
	_finished = false
	_game_time = 0.0
	_dashes = 0
	_ults = 0
	_shop_visits = 0
	_waves.clear()
	_wave = {}
	_real_start = Time.get_ticks_msec()
	_stall_game_mark = 0.0
	_stall_real_mark = _real_start
	await get_tree().process_frame
	await get_tree().process_frame
	var found: Array[Node] = _level.find_children("*", "LevelUpScreen", true, false)
	_ui = found[0] if not found.is_empty() else null
	_player = get_tree().get_first_node_in_group(&"player") as Node2D
	_last_hp = GameState.hp
	if _ab_arm == "with":
		var parts: PackedStringArray = _ab.split(":")
		if parts[0] == "weapon":
			GameState.add_weapon(StringName(parts[1]), 1)
		else:
			GameState.add_item(StringName(parts[1]))
	if _give != "":
		GameState.add_weapon(StringName(_give), 1)


func _on_enemy_died(enemy_id: StringName, _pos: Vector2) -> void:
	if not _running:
		return
	var key: String = String(enemy_id)
	_kills_by[key] = int(_kills_by.get(key, 0)) + 1
	if not _wave.is_empty():
		var by: Dictionary = _wave["kills_by"]
		by[key] = int(by.get(key, 0)) + 1


func _on_hit(damage: float) -> void:
	if _wave.is_empty():
		return
	var key: String = String(GameState.last_damage_source) if GameState.last_damage_source != &"" else "?"
	var src: Dictionary = _wave["src"]
	src[key] = src.get(key, 0.0) + damage


func _on_wave_started(wave: int) -> void:
	_wave = {"w": wave, "kind": String(GameState.wave_kind), "min_hp": GameState.hp, "max_hp": GameState.max_hp,
			"dmg": 0.0, "kills0": GameState.kills, "coins0": GameState.coins, "src": {}, "kills_by": {}, "t0": _game_time, "real0": Time.get_ticks_msec(), "left": 0, "alive_max": 0}
	_rerolls = 0
	_surround_max = 0.0
	_mix_brain()


func _close_wave() -> void:
	if _wave.is_empty():
		return
	_wave["kills"] = GameState.kills - int(_wave["kills0"])
	_wave.erase("kills0")
	_wave["sec"] = snappedf(_game_time - float(_wave["t0"]), 0.1)
	_wave.erase("t0")
	_wave["real_sec"] = snappedf((Time.get_ticks_msec() - int(_wave["real0"])) / 1000.0, 0.1)
	_wave.erase("real0")
	_wave["min_hp_ratio"] = snappedf(float(_wave["min_hp"]) / maxf(float(_wave["max_hp"]), 1.0), 0.01)
	_wave["surround_max"] = snappedf(_surround_max, 0.01)
	_wave["coins"] = GameState.coins
	_wave["earned"] = GameState.coins - int(_wave["coins0"])
	_wave.erase("coins0")
	_wave["level"] = GameState.level
	var dealt: Dictionary = {}
	for src: Variant in GameState.damage_by_source:
		var diff: float = float(GameState.damage_by_source[src]) - float(_dealt_mark.get(src, 0.0))
		if diff > 0.5:
			dealt[String(src)] = roundi(diff)
	_dealt_mark = GameState.damage_by_source.duplicate()
	_wave["dealt"] = dealt
	_wave["weapons"] = GameState.weapons.map(func(w: Dictionary) -> String: return "%s:%d" % [w["id"], w["tier"]])
	_wave["items_n"] = GameState.items.size()
	_wave["director"] = EnemyDirector.snapshot()
	_waves.append(_wave)
	_wave = {}


func _on_wave_ended(_wave_number: int) -> void:
	if _running:
		_close_wave()


func _end_run(result: String) -> void:
	if _finished or not _running:
		return
	_finished = true
	_running = false
	_close_wave()
	_release_keys()
	var weapons: Array = []
	for w: Dictionary in GameState.weapons:
		weapons.append({"id": String(w["id"]), "tier": w["tier"]})
	var sets: Dictionary = {}
	var counts: Dictionary = WeaponLibrary.class_counts(GameState.weapons)
	for c: StringName in counts:
		sets[String(c)] = counts[c]
	var items: Dictionary = {}
	for id: StringName in GameState.items:
		items[String(id)] = GameState.items[id]
	var record: Dictionary = {
		"hero": String(_hero), "build": String(_build), "rerolls": _rolled, "bought": _bought, "skill": String(_skill_id), "danger": GameState.danger, "seed": _seed, "run": _run_index, "result": result,
		"wave": GameState.wave, "waves_total": Balance.WAVE_COUNT, "game_sec": snappedf(_game_time, 0.1),
		"piles": GameState.piles_this_run, "ults": _ults, "shop_visits": _shop_visits, "dashes": _dashes, "clean_waves": GameState.clean_waves, "best_streak": snappedf(GameState.best_streak_sec, 0.1), "killer": String(GameState.last_damage_source) if result == "death" else "",
		"surrounded_at_end": snappedf(_last_coverage, 0.01), "hp_end_ratio": snappedf(GameState.hp / maxf(GameState.max_hp, 1.0), 0.01), "level": GameState.level,
		"kills": GameState.kills, "weapons": weapons, "sets": sets, "items": items, "waves": _waves.duplicate(true),
		"real_sec": snappedf((Time.get_ticks_msec() - _real_start) / 1000.0, 0.1),
		"cards": _cards, "bought_log": _bought_log, "kills_by": _kills_by, "dealt": GameState.damage_by_source.duplicate(), "max_hp_end": snappedf(GameState.max_hp, 0.1),
		"styles": _style_shares(), "explore": _pol.explore, "policy_tag": _policy_tag, "balance_tag": _balance_tag, "ab": _ab, "ab_arm": _ab_arm, "probe": _probe, "noise": _pol.noise_report(),
	}
	var path: String = _out_dir.path_join("%s_s%d_r%d.json" % [_skill_id, _seed, _run_index])
	record["experiment_balance"] = _experiment_balance
	record["experiment_code"] = _experiment_code
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify(record))
		file.close()
	print("RUN %s %s %s %s wave %d game %.0fs real %.0fs" % [_skill_id, _hero, _build, result, GameState.wave, _game_time, record["real_sec"]])
	await get_tree().create_timer(0.5).timeout
	_next_run()


func _release_keys() -> void:
	for action: StringName in [&"move_left", &"move_right", &"move_up", &"move_down"]:
		Input.action_release(action)


func _physics_process(delta: float) -> void:
	_frame += 1
	if not _running or _player == null or not is_instance_valid(_player):
		return
	if get_tree().paused:
		_release_keys()
		return
	if _god:
		GameState.max_hp = 1000000.0
		GameState.hp = GameState.max_hp
	_game_time += delta
	if _max_wave > 0 and GameState.wave > _max_wave:
		_end_run("probe")
		return
	if _dash_release:
		_dash_release = false
		Input.action_release(&"dash")
	if not _wave.is_empty():
		if GameState.hp < _last_hp:
			_wave["dmg"] = float(_wave["dmg"]) + _last_hp - GameState.hp
		_wave["min_hp"] = minf(float(_wave["min_hp"]), GameState.hp)
		if _frame % ALIVE_SAMPLE_FRAMES == 0 and GameState.wave_time_left > 0.0:
			var alive: int = get_tree().get_nodes_in_group(&"enemies").size()
			_wave["left"] = alive
			_wave["alive_max"] = maxi(_wave["alive_max"], alive)
	_last_hp = GameState.hp
	if _game_time > GAME_TIMEOUT_SEC:
		_end_run("timeout")
		return
	if _probe == "afk":
		_release_keys()
		return
	_steer(delta)


# ---------------------------------------------------------------- движение

func _steer(delta: float) -> void:
	var pos: Vector2 = _player.global_position
	var arena: float = Balance.ARENA_SIZE
	_pos_hist.append(pos)
	if _pos_hist.size() > 36:
		_pos_hist.pop_front()
	if _escape_left > 0.0:
		_escape_left -= delta
		_drive(_escape_dir)
		return
	_decide_left -= delta
	if _decide_left > 0.0:   # медленная реакция: держим прежнее направление
		_drive(_last_dir)
		return
	_decide_left = float(_skill["react"])
	var b: Dictionary = _brain
	var enemies: Array[Node] = get_tree().get_nodes_in_group(&"enemies")
	if _skill["see_proj"]:
		_scan_threats()
	else:
		_projectiles = []
		_hazards = []
	var noise: float = float(_skill["noise"])
	var speed: float = Balance.PLAYER_MOVE_SPEED * GameState.move_speed_mult
	var near: Array = []   # [pos, vel, danger, id]
	for node: Node in enemies:
		var enemy: Node2D = node as Node2D
		var sight: float = Balance.DARKNESS_RADIUS + 12.0 if GameState.wave_mod == &"darkness" else 200.0   # в темноте не видно
		if enemy.global_position.distance_squared_to(pos) < sight * sight:
			var vel: Vector2 = (enemy as CharacterBody2D).velocity if enemy is CharacterBody2D else Vector2.ZERO
			var id: Variant = enemy.get("enemy_id")
			var danger: float = float(b["boss_w"]) if _is_boss_id(id) else (1.8 if id != null and DANGEROUS.has(id) else 1.0)
			var seen: Vector2 = enemy.global_position + Vector2(randf_range(-noise, noise), randf_range(-noise, noise))
			near.append([seen, vel, danger, id])
	var pickups: Array = []
	for node: Node in get_tree().get_nodes_in_group(&"pickups"):
		var pk: Node2D = node as Node2D
		if pk.global_position.distance_squared_to(pos) < 220.0 * 220.0:
			pickups.append(pk.global_position)
	var crowd: int = 0
	for e: Array in near:
		if pos.distance_to(e[0]) < 38.0:
			crowd += 1
	var crowd_mult: float = 1.0 + float(b["crowd_w"]) * clampf(float(crowd - 1) / 5.0, 0.0, 1.0)
	if crowd_mult > 1.0:
		for e: Array in near:
			e[2] = float(e[2]) * crowd_mult
	var boss_near: bool = false
	for e: Array in near:
		if _is_boss_id(e[3]):
			boss_near = true
			break
	# зажали толпой: пробиваемся в сторону самого пустого просвета
	if _pos_hist.size() >= 36 and crowd >= 1 and _pos_hist[0].distance_to(pos) < 14.0:
		_escape_dir = _escape_direction(pos, near)
		_escape_left = 0.7
		_pos_hist.clear()
		return
	_goal_left -= maxf(float(_skill["react"]), delta)
	if _goal_left <= 0.0 or pos.distance_to(_goal) < 30.0:
		_pick_goal(pos, near)
	var hp_ratio: float = clampf(GameState.hp / maxf(GameState.max_hp, 1.0), 0.0, 1.0)
	var pad_bonus: float = float(b["early_pad"]) * (1.0 if GameState.wave <= 2 else 0.0) + (float(b["boss_pad"]) if boss_near else 0.0) + float(b["low_hp_pad"]) * (1.0 - hp_ratio)
	var want: float = clampf(_want_range() + pad_bonus, 0.0, 180.0)
	var danger_r: float = clampf(want + float(b["danger_pad"]), 55.0, 110.0 + pad_bonus)
	var bold: float = float(b["melee_bold"]) if want < 70.0 and GameState.hp > GameState.max_hp * 0.5 else 1.0   # ближнему бою надо подходить
	var caution: float = 1.0 + float(b["hp_caution"]) * (1.0 - hp_ratio)   # мало ХП - осторожнее
	var dirs: int = int(_skill["dirs"])
	var looks: Array = _skill["look"]
	var calm: bool = true
	for e: Array in near:
		if pos.distance_to(e[0]) < danger_r:
			calm = false
			break
	var centroid: Vector2 = Vector2.ZERO
	for e: Array in near:
		centroid += e[0]
	if not near.is_empty():
		centroid /= near.size()
	# окружение: какая доля круга вокруг занята врагами и где самая широкая дыра
	var ring: Array = _ring_gap(pos, near, float(b["surround_r"]))
	var coverage: float = ring[0]
	var gap_dir: Vector2 = ring[1]
	_last_coverage = coverage
	_surround_max = maxf(_surround_max, coverage)
	var surrounded: bool = coverage >= float(b["surround_at"])
	# стрейф: обходим толпу по кругу, направление обхода иногда меняем (и у стены)
	_orbit_left -= maxf(float(_skill["react"]), delta)
	if _orbit_left <= 0.0:
		_orbit_left = float(b["orbit_flip_sec"]) * randf_range(0.6, 1.4)
		_orbit_sign = -_orbit_sign if randf() < 0.5 else _orbit_sign
	var tangent: Vector2 = Vector2.ZERO
	if not near.is_empty() and pos.distance_to(centroid) > 1.0:
		tangent = (pos - centroid).normalized().orthogonal() * _orbit_sign
		var ahead: Vector2 = pos + tangent * 60.0
		if ahead.x < 50.0 or ahead.y < 50.0 or ahead.x > arena - 50.0 or ahead.y > arena - 50.0:
			_orbit_sign = -_orbit_sign
			tangent = -tangent
	var shots: Array = _shot_paths(pos)
	var keen: Vector2 = _keen_enemy(pos)
	var best_dir: Vector2 = Vector2.ZERO
	var best_score: float = -INF
	for i: int in dirs + 1:
		var dir: Vector2 = Vector2.ZERO if i == dirs else Vector2.from_angle(TAU * i / dirs)
		var score: float = 0.0
		for t: float in looks:
			var me: Vector2 = pos + dir * speed * t
			var w: float = 1.0 if t < 0.6 else 0.7
			for e: Array in near:
				var d: float = me.distance_to((e[0] as Vector2) + (e[1] as Vector2) * t)
				if d < danger_r:
					score -= w * float(e[2]) * pow((danger_r - d) / danger_r, 2.0) * float(b["danger_w"]) * bold * caution
			for node: Node in _telegraphs:
				if is_instance_valid(node) and (node as Telegraph).contains(me):
					score -= w * float(b["hazard_w"]) * 1.5
			for node: Node in _hazards:
				if not is_instance_valid(node):
					continue
				var hz: Node2D = node as Node2D
				var hr: float = _hazard_radius(hz) + 6.0
				var hd: float = me.distance_to(hz.global_position)
				if hd < hr:
					score -= w * (hr - hd) / hr * float(b["hazard_w"])
			var edge: float = minf(minf(me.x, arena - me.x), minf(me.y, arena - me.y))
			if edge < 70.0:
				score -= w * pow((70.0 - edge) / 70.0, 2.0) * float(b["edge_w"])
			if edge < 44.0:
				score -= w * float(b["wall_w"])
		score -= _shot_risk(shots, dir * speed) * float(b["proj_w"])
		if keen != Vector2.ZERO and dir != Vector2.ZERO:
			score += absf(dir.cross((keen - pos).normalized())) * float(b["strafe_w"])
		if not near.is_empty():
			score += (pos + dir * speed * 0.8).distance_to(centroid) * float(b["space_w"])
		if calm and not pickups.is_empty():
			var closest: float = 9999.0
			for pk: Vector2 in pickups:
				closest = minf(closest, (pos + dir * speed * 0.5).distance_to(pk))
			score -= closest * float(b["pickup_w"])
		elif calm and not near.is_empty():
			score -= absf((pos + dir * speed * 0.5).distance_to(_nearest(near, pos)) - want) * float(b["range_w"])
		if dir != Vector2.ZERO:
			score += dir.dot(_last_dir) * float(b["inertia_w"])
			score += dir.dot((_goal - pos).normalized()) * float(b["goal_w"]) * (0.3 if surrounded else 1.0)
			score += dir.dot(tangent) * float(b["orbit_w"])
			if surrounded:
				score += dir.dot(gap_dir) * float(b["gap_w"]) * coverage   # кольцо смыкается - рвёмся в дыру
		else:
			score -= 1000.0 if not near.is_empty() else 6.0   # стоять среди врагов нельзя
		if score > best_score:
			best_score = score
			best_dir = dir
	if randf() < float(_skill["mistake"]):
		best_dir = Vector2.from_angle(randf() * TAU)   # дёрнулся не туда
	_maybe_dash(pos, near, coverage, gap_dir, best_dir, hp_ratio)
	_maybe_ult(near, hp_ratio)
	_last_dir = best_dir
	_drive(best_dir)


func _shot_paths(pos: Vector2) -> Array:
	return _projectiles.reduce(func(found: Array, node: Node) -> Array:
		if not is_instance_valid(node):
			return found
		var shot: EnemyProjectile = node
		var velocity: Vector2 = (shot.get("_direction") as Vector2) * float(shot.get("_speed"))
		var at: Vector2 = shot.global_position - pos
		var until: float = SHOT_HORIZON
		if shot.get("_ricochet") and int(shot.get("_bounces_left")) > 0:
			for axis: int in 2:
				if velocity[axis] == 0.0:
					continue
				var wall: float = Balance.ARENA_SIZE if velocity[axis] > 0.0 else 0.0
				var hit: float = (wall - shot.global_position[axis]) / velocity[axis]
				if hit < SHOT_HORIZON:
					var image: Vector2 = at
					var turned: Vector2 = velocity
					image[axis] = 2.0 * wall - shot.global_position[axis] - pos[axis]
					turned[axis] = -velocity[axis]
					found.append([image, turned, hit, SHOT_HORIZON])
					until = minf(until, hit)
		if at.length() < velocity.length() * SHOT_HORIZON + 150.0:
			found.append([at, velocity, 0.0, until])
		return found
	, [])


func _shot_risk(shots: Array, mine: Vector2) -> float:
	return shots.reduce(func(risk: float, path: Array) -> float:
		var at: Vector2 = path[0]
		var relative: Vector2 = (path[1] as Vector2) - mine
		var when: float = clampf(-at.dot(relative) / maxf(relative.length_squared(), 0.001), float(path[2]), float(path[3]))
		var gap: float = (at + relative * when).length()
		if gap >= SHOT_REACH:
			return risk
		return risk + (SHOT_REACH - gap) * (1.2 - when) * SHOT_RISK
	, 0.0)


func _is_boss_id(id: Variant) -> bool:
	return id != null and String(id).begins_with("boss_")


func _keen_enemy(pos: Vector2) -> Vector2:
	var closest: Vector2 = Vector2.ZERO
	var reach: float = KEEN_SIGHT * KEEN_SIGHT
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var enemy: EnemyBase = node as EnemyBase
		if enemy == null or not KEEN.has(enemy.enemy_id):
			continue
		var d: float = enemy.global_position.distance_squared_to(pos)
		if d < reach:
			reach = d
			closest = enemy.global_position
	return closest


## Вражеские снаряды и лужи/облака: игра кладёт их в корень текущей сцены (у бота это сам бот), не в уровень.
func _scan_threats() -> void:
	if _frame % 2 != 0:
		return
	_projectiles = []
	_hazards = []
	_telegraphs = []
	var ground: Node = _level.get_node_or_null(^"Ground") if _level != null else null
	if ground != null:
		for child: Node in ground.get_children():
			if child is Telegraph:
				_telegraphs.append(child)
	for holder: Node in [get_tree().current_scene, _level]:
		if holder == null:
			continue
		for child: Node in holder.get_children():
			if child is EnemyProjectile and child.get("_active"):
				_projectiles.append(child)
			elif child is TimedHazard:
				_hazards.append(child)


func _hazard_radius(hz: Node2D) -> float:
	var shape_node: Variant = hz.get("_shape")
	if shape_node is CollisionShape2D and (shape_node as CollisionShape2D).shape is CircleShape2D:
		return ((shape_node as CollisionShape2D).shape as CircleShape2D).radius
	return 16.0


## Ульта: когда полная и вокруг толпа (или мало ХП). Рукожоп - когда попало.
func _maybe_ult(near: Array, hp_ratio: float) -> void:
	var ult: Node = _player.get_node_or_null(^"Ultimate")
	if ult == null or not ult.call(&"ready_to_fire"):
		return
	if near.size() >= 10 or hp_ratio < 0.4:
		ult.call(&"fire")
		_ults += 1


## Рывок: задрот рвётся в дыру, когда кольцо смыкается, и уходит из-под снаряда/удара; рукожоп жмёт наугад.
func _maybe_dash(pos: Vector2, near: Array, coverage: float, gap_dir: Vector2, best_dir: Vector2, hp_ratio: float) -> void:
	if _probe == "nodash":
		return
	var dash_node: Node = _player.get_node_or_null(^"Dash")
	var charges: Variant = dash_node.get("_charges") if dash_node != null else null
	if charges == null or int(charges) <= 0:
		return
	var mode: StringName = _skill["dash"]
	var dir: Vector2 = Vector2.ZERO
	if mode == &"random":
		if randf() < 0.02:
			dir = best_dir if best_dir != Vector2.ZERO else Vector2.from_angle(randf() * TAU)
	else:
		var b: Dictionary = _brain
		var cover_need: float = clampf(float(b["dash_surround"]) + float(b["dash_save"]) * hp_ratio, 0.0, 1.0)
		if coverage >= cover_need and gap_dir != Vector2.ZERO:
			dir = gap_dir
		else:
			for node: Node in _projectiles:
				if not is_instance_valid(node):
					continue
				var proj: Node2D = node as Node2D
				var heading: Vector2 = proj.get("_direction")
				var to_me: Vector2 = pos - proj.global_position
				if to_me.length() < float(b["dash_proj_dist"]) and heading.dot(to_me.normalized()) > 0.8:
					dir = heading.orthogonal() if heading.orthogonal().dot(best_dir) >= 0.0 else -heading.orthogonal()
					break
			if dir == Vector2.ZERO and hp_ratio < float(b["dash_low_hp"]):
				for e: Array in near:
					if pos.distance_to(e[0]) < float(b["dash_melee_dist"]):
						dir = best_dir
						break
	if dir == Vector2.ZERO:
		return
	_drive(dir)
	Input.action_press(&"dash")
	_dash_release = true
	_dashes += 1


## Окружённость: [доля секторов круга радиуса r, занятых врагами; направление в центр самой широкой дыры].
func _ring_gap(pos: Vector2, near: Array, r: float) -> Array:
	var busy: Array[bool] = []
	busy.resize(SECTORS)
	busy.fill(false)
	var count: int = 0
	for e: Array in near:
		var off: Vector2 = (e[0] as Vector2) - pos
		var dist: float = off.length()
		if dist > r or dist < 0.01:
			continue
		var spread: int = 1 if dist > r * 0.5 else 2   # близкий враг перекрывает больше круга
		var sector: int = int(floor(posmod(off.angle(), TAU) / TAU * SECTORS))
		for k: int in range(-spread + 1, spread):
			busy[posmod(sector + k, SECTORS)] = true
	for v: bool in busy:
		if v:
			count += 1
	if count == 0:
		return [0.0, Vector2.ZERO]
	if count == SECTORS:
		return [1.0, _escape_direction(pos, near)]
	var best_len: int = 0
	var best_mid: float = 0.0
	for start: int in SECTORS:
		if busy[start] or not busy[posmod(start - 1, SECTORS)]:
			continue
		var length: int = 0
		while length < SECTORS and not busy[posmod(start + length, SECTORS)]:
			length += 1
		if length > best_len:
			best_len = length
			best_mid = (start + length * 0.5) / float(SECTORS) * TAU
	var arena: float = Balance.ARENA_SIZE
	var dir: Vector2 = Vector2.from_angle(best_mid)
	var after: Vector2 = pos + dir * 50.0
	if after.x < 30.0 or after.y < 30.0 or after.x > arena - 30.0 or after.y > arena - 30.0:
		dir = _escape_direction(pos, near)   # дыра в стену - не дыра
	return [float(count) / SECTORS, dir]


func _escape_direction(pos: Vector2, near: Array) -> Vector2:
	var arena: float = Balance.ARENA_SIZE
	var center: Vector2 = Vector2(arena, arena) * 0.5
	var pick: Vector2 = Vector2.ZERO
	var pick_score: float = -INF
	for k: int in 16:
		var d2: Vector2 = Vector2.from_angle(TAU * k / 16.0)
		var sc: float = d2.dot((center - pos).normalized()) * 2.0
		for e: Array in near:
			var off: Vector2 = (e[0] as Vector2) - pos
			if off.length() < 90.0 and off.normalized().dot(d2) > 0.6:
				sc -= 1.5
		var after: Vector2 = pos + d2 * 40.0
		if after.x < 30.0 or after.y < 30.0 or after.x > arena - 30.0 or after.y > arena - 30.0:
			sc -= 4.0
		if sc > pick_score:
			pick_score = sc
			pick = d2
	return pick


## Цель манёвра: точка простора подальше от толпы и стен.
func _pick_goal(pos: Vector2, near: Array) -> void:
	var pile: Node2D = get_tree().get_first_node_in_group(&"mod_pile") as Node2D
	if pile != null:   # куча-лотерея: азарт - идём вступать
		_goal = pile.global_position
		_goal_left = 1.0
		return
	var arena: float = Balance.ARENA_SIZE
	var best: Vector2 = Vector2(arena, arena) * 0.5
	var best_score: float = -INF
	for i: int in 14:
		var cand: Vector2 = Vector2(randf_range(80.0, arena - 80.0), randf_range(80.0, arena - 80.0))
		var sc: float = -cand.distance_to(pos) * 0.15
		var heading: Vector2 = (cand - pos).normalized()
		for e: Array in near:
			var d: float = cand.distance_to(e[0])
			if d < 110.0:
				sc -= (110.0 - d) * 0.6
			var off: Vector2 = (e[0] as Vector2) - pos
			var along: float = off.dot(heading)
			if along > 0.0 and absf(off.dot(heading.orthogonal())) < 26.0 and along < pos.distance_to(cand):
				sc -= 14.0
		if sc > best_score:
			best_score = sc
			best = cand
	_goal = best
	_goal_left = 2.5


func _drive(dir: Vector2) -> void:
	_press(&"move_left", maxf(-dir.x, 0.0))
	_press(&"move_right", maxf(dir.x, 0.0))
	_press(&"move_up", maxf(-dir.y, 0.0))
	_press(&"move_down", maxf(dir.y, 0.0))


func _press(action: StringName, strength: float) -> void:
	if strength > 0.05:
		Input.action_press(action, strength)
	else:
		Input.action_release(action)


func _nearest(near: Array, pos: Vector2) -> Vector2:
	var best: Vector2 = near[0][0]
	for e: Array in near:
		if pos.distance_squared_to(e[0]) < pos.distance_squared_to(best):
			best = e[0]
	return best


## Желаемая дистанция до врагов: ближний бой - вплотную, стрелки - подальше.
func _want_range() -> float:
	var shortest: float = 110.0
	for w: Dictionary in GameState.weapons:
		var data: Dictionary = Balance.WEAPONS.get(w["id"], {})
		if data.has("reach"):
			shortest = minf(shortest, float(data["reach"]) * 0.6)
		elif data.has("radius"):
			shortest = minf(shortest, float(data["radius"]) * 0.6)
		elif data.has("range"):
			shortest = minf(shortest, float(data["range"]) * 0.7)
		elif data.has("proj_life"):
			shortest = minf(shortest, float(data["proj_life"]) * Balance.PROJECTILE_SPEED * 0.7)
	return shortest


# ---------------------------------------------------------------- экраны между волнами

func _watchdog() -> bool:
	var now: int = Time.get_ticks_msec()
	if _game_time - _stall_game_mark >= 1.0:
		_stall_game_mark = _game_time
		_stall_real_mark = now
	if now - _real_start > RUN_REAL_LIMIT_SEC:
		_end_run("timeout")
		return true
	if now - _stall_real_mark > STALL_REAL_SEC:
		_end_run("stuck")
		return true
	return false


func _process(_delta: float) -> void:
	if _running and _watchdog():
		return
	if not _running or _ui == null or not is_instance_valid(_ui):
		return
	var prize: PrizePick = get_tree().get_first_node_in_group(&"prize_pick") as PrizePick
	if prize != null and not prize.is_queued_for_deletion():
		_take_prize(prize)
		return
	var ev: Node = get_tree().get_first_node_in_group(&"wave_event")
	if ev != null and is_instance_valid(ev) and not ev.is_queued_for_deletion():
		ev.call(&"choose", 0 if _pol.rand_unit() < 0.5 else 1)   # события: пока наугад
		return
	var root: Control = _ui.get("_root")
	if not root.visible:
		_shop_actions = 0
		return
	if _ui.get("_start_mode"):
		_ui.call("_on_card_pressed", _start_pick())
	elif _ui.get("_shop_mode"):
		if _shop_actions == 0:
			_shop_visits += 1
			_rerolls = 0   # рерроллы считаем на каждый Ларёк, а не на весь забег (иначе бот копил тысячи говна)
		_shop_actions += 1
		if _shop_actions > SHOP_ACTIONS_MAX:
			_ui.call("_on_next_pressed")
			return
		_shop()
	else:
		_level_up()


func _take_prize(prize: PrizePick) -> void:
	var items: Array[StringName] = prize.get("_items")
	var best: int = 0
	for i: int in items.size():
		if _item_score(items[i], 3) + _item_build_bonus(items[i]) > _item_score(items[best], 3) + _item_build_bonus(items[best]):
			best = i
	prize.choose(best)


func _start_pick() -> int:
	var fitting: Array = range(PerkLibrary.START_WEAPONS.size()).reduce(func(found: Array, i: int) -> Array:
		if BUILDS.fits(_build, StringName(String(PerkLibrary.START_WEAPONS[i]).trim_prefix("w_"))):
			found.append(i)
		return found
	, [])
	return _pol.rand_index(PerkLibrary.START_WEAPONS.size()) if fitting.is_empty() else fitting[_pol.rand_index(fitting.size())]


func _level_up() -> void:
	var offers: Array = _ui.get("_stat_offers")
	if offers.is_empty():
		return
	var best: int = 0
	var best_score: float = -1.0
	for i: int in offers.size():
		var score: float = _card_score(offers[i]["id"], offers[i]["tier"])
		if score > best_score:
			best_score = score
			best = i
	_cards.append([GameState.wave, GameState.level, String(offers[best]["id"]), int(offers[best]["tier"]), offers.map(func(o: Dictionary) -> String: return "%s:%d" % [o["id"], o["tier"]])])
	_ui.call("_on_card_pressed", best)


func _card_score(id: StringName, tier: int) -> float:
	var prof: Dictionary = _build_profile()
	var safety: float = _safety_demand()
	var base: float = _pol.p("cb_other")
	match id:
		&"damage":
			base = _pol.p("cb_damage")
		&"attack_speed":
			base = _pol.p("cb_attack_speed") + _pol.p("cr_attack_speed_ranged") * float(prof["ranged"]) + _pol.p("cr_attack_speed_fire") * float(prof["fire"])
		&"crit":
			base = _pol.p("cb_crit") + _pol.p("cr_crit_pellet") * float(prof["pellet"]) + _pol.p("cr_crit_ranged") * float(prof["ranged"])
		&"max_hp":
			base = _pol.p("cb_max_hp") + _pol.p("cs_max_hp") * safety
		&"armor":
			base = _pol.p("cb_armor") + _pol.p("cs_armor") * safety
		&"regen":
			base = _pol.p("cb_regen") + _pol.p("cs_regen") * safety
		&"dodge":
			base = _pol.p("cb_dodge") + _pol.p("cs_dodge") * safety
		&"speed":
			base = _pol.p("cb_speed") + _pol.p("cr_speed_melee") * float(prof["melee"])
		&"pickup":
			base = _pol.p("cb_pickup") + _pol.p("cs_pickup") * safety
	return base * (1.0 - _pol.p("card_tier_k") + _pol.p("card_tier_k") * float(tier)) * BUILDS.stat_mult(_build, id)


func _safety_demand() -> float:
	var ratio: float = 1.0
	if GameState.max_hp > 0.0:
		ratio = GameState.hp / GameState.max_hp
	var demand: float = clampf(1.0 - ratio, 0.0, 1.0)
	if GameState.wave >= 9:
		demand += _pol.p("safety_w9")
	if GameState.wave >= 12:
		demand += _pol.p("safety_w12")
	return clampf(demand, 0.0, 1.0)


## Из чего собран билд: доли силы по стилям оружия (0..1, без нормировки на единицу - нужны именно веса).
func _offer_style(id: StringName) -> String:
	# К какому стилю относится оружие: те же правила, что в _build_profile, но для одного предмета.
	var data: Dictionary = Balance.WEAPONS.get(id, {})
	if data.get("structure", false):
		return "structure"
	if data.has("radius") and not data.has("reach"):
		return "aura"
	if data.has("reach") and not (data.has("projectile") or data.has("pellets")):
		return "melee"
	if data.has("projectile") or data.has("pellets") or data.has("pierce") or data.has("proj_life"):
		return "ranged"
	return "melee"


func _build_profile() -> Dictionary:
	var p: Dictionary = {"melee": 0.0, "ranged": 0.0, "aura": 0.0, "structure": 0.0, "fire": 0.0, "pellet": 0.0, "chain": 0.0, "total": 0.0}
	for w: Dictionary in GameState.weapons:
		var id: StringName = w["id"]
		var tier: int = w["tier"]
		var data: Dictionary = Balance.WEAPONS.get(id, {})
		var pw: float = _weapon_power(id, tier)
		p["total"] = float(p["total"]) + pw
		if data.has("reach"):
			p["melee"] = float(p["melee"]) + pw
		if data.has("projectile") or data.has("pellets") or data.has("pierce") or data.has("proj_life"):
			p["ranged"] = float(p["ranged"]) + pw
		if data.has("radius") and not data.has("reach"):
			p["aura"] = float(p["aura"]) + pw
		if data.get("structure", false):
			p["structure"] = float(p["structure"]) + pw
		if data.has("burn_dps"):
			p["fire"] = float(p["fire"]) + pw
		if int(data.get("pellets", 1)) > 1:
			p["pellet"] = float(p["pellet"]) + pw
		if data.has("chain_jumps"):
			p["chain"] = float(p["chain"]) + pw
	var total: float = maxf(float(p["total"]), 0.001)
	for key: String in ["melee", "ranged", "aura", "structure", "fire", "pellet", "chain"]:
		p[key] = float(p[key]) / total
	return p


## Сила оружия как настоящий урон в секунду по толпе: дробинки, пробитие, отскоки, площадь, огонь и цепь.
## Раньше считалось «урон / кд», и дешёвый мусор выглядел лучше хорошей пушки.
func _weapon_power(id: StringName, tier: int) -> float:
	var data: Dictionary = Balance.WEAPONS.get(id, {})
	if data.is_empty() or tier < 1:
		return 0.0
	var dmg: float = float(WeaponLibrary.stat(id, tier, "damage", 5.0)) * Balance.WEAPON_TIER_DAMAGE[clampi(tier, 1, 5) - 1]
	var pellets: float = maxf(float(WeaponLibrary.stat(id, tier, "pellets", 1)), 1.0)
	var cd: float = maxf(float(WeaponLibrary.stat(id, tier, "cooldown", 1.0)) * Balance.WEAPON_TIER_COOLDOWN[clampi(tier, 1, 5) - 1], 0.05)
	var dps: float = dmg * pellets / cd
	dps *= 1.0 + 0.35 * float(WeaponLibrary.stat(id, tier, "pierce", 0))       # пробитие бьёт несколько врагов за выстрел
	dps *= 1.0 + 0.25 * float(WeaponLibrary.stat(id, tier, "ricochets", 0))    # отскоки - второй и третий враг
	var aoe: float = float(WeaponLibrary.stat(id, tier, "aoe_radius", 0))
	if aoe > 0.0:
		dps *= 1.0 + 0.012 * aoe                                              # взрыв берёт пачку
	var radius: float = float(WeaponLibrary.stat(id, tier, "radius", 0))
	if radius > 0.0:
		dps *= 1.0 + 0.010 * radius                                            # аура бьёт всех в круге
	var reach: float = float(WeaponLibrary.stat(id, tier, "reach", 0))
	var arc: float = float(WeaponLibrary.stat(id, tier, "arc_deg", 0))
	if reach > 0.0 and arc > 0.0:
		dps *= 1.0 + 0.006 * reach * (arc / 100.0)                             # широкий взмах - несколько целей
	var burn: float = float(WeaponLibrary.stat(id, tier, "burn_dps", 0))
	if burn > 0.0:
		dps += burn * float(WeaponLibrary.stat(id, tier, "burn_duration", 1.0)) * 0.5
	var chain: float = float(WeaponLibrary.stat(id, tier, "chain_jumps", 0))
	if chain > 0.0:
		dps *= 1.0 + 0.25 * chain
	if data.get("structure", false):
		dps *= 1.15                                                            # структура бьёт, пока ты бегаешь
	return dps


func _avg_power() -> float:
	var total: float = 0.0
	for w: Dictionary in GameState.weapons:
		total += _weapon_power(w["id"], w["tier"])
	return total / maxf(float(GameState.weapons.size()), 1.0)


func _worst_weapon() -> int:
	var worst: int = -1
	var worst_power: float = INF
	for i: int in GameState.weapons.size():
		var pw: float = _weapon_power(GameState.weapons[i]["id"], GameState.weapons[i]["tier"]) * _weapon_keep(GameState.weapons[i]["id"])
		if pw < worst_power:
			worst_power = pw
			worst = i
	return worst


func _set_bonus_score(weapon_id: StringName) -> float:
	if _skill["shop"] != &"sets":
		return 0.0
	var counts: Dictionary = WeaponLibrary.class_counts(GameState.weapons)
	var score: float = 0.0
	for c: StringName in WeaponLibrary.classes(weapon_id):
		score += minf(float(counts.get(c, 0)), 4.0) * _pol.p("wp_set")
	return score


func _weapon_fit_bonus(weapon_id: StringName) -> float:
	if not BUILDS.picks_weapons(_build):
		return 0.0
	return _pol.p("wp_fit") if BUILDS.fits(_build, weapon_id) else _pol.p("wp_miss")


func _weapon_keep(weapon_id: StringName) -> float:
	return 1.0 if BUILDS.fits(_build, weapon_id) else _pol.p("wp_keep_off")


func _offer_score(offer: Dictionary) -> float:
	var hand: float = _hand_offer_score(offer)
	if hand <= -40.0 or _pol.net.is_empty():
		return hand
	return hand + _pol.net_score(_offer_features(offer, hand))


func _offer_features(offer: Dictionary, hand: float) -> Array[float]:
	var prof: Dictionary = _build_profile()
	var kind: StringName = offer["kind"]
	var price: float = float(offer["price"])
	var f: Array[float] = []
	f.assign([1.0 if kind == &"weapon" else 0.0, 1.0 if kind == &"item" else 0.0, 1.0 if kind != &"weapon" and kind != &"item" else 0.0,
			float(offer["tier"]) / 5.0, price / 100.0, float(GameState.coins) / 100.0, 1.0 if GameState.coins >= price else 0.0,
			float(GameState.wave) / 15.0, GameState.hp / maxf(GameState.max_hp, 1.0), float(GameState.weapons.size()) / 6.0,
			1.0 if GameState.weapons.size() >= Balance.WEAPON_SLOTS else 0.0, 1.0 if kind == &"weapon" and GameState.find_weapon(offer["id"], offer["tier"]) >= 0 else 0.0,
			clampf(hand / 30.0, -1.5, 1.5), float(GameState.danger) / 5.0, float(GameState.level) / 30.0, float(_rerolls) / 12.0,
			float(prof["ranged"]), float(prof["melee"]), float(prof["aura"]) + float(prof["structure"]), _safety_demand()])
	return f


func _hand_offer_score(offer: Dictionary) -> float:
	var tier: int = offer["tier"]
	if offer["kind"] == &"weapon":
		var merge: float = _pol.p("wp_merge") if GameState.find_weapon(offer["id"], tier) >= 0 else 0.0
		var power: float = _weapon_power(offer["id"], tier)
		var synergy: float = _set_bonus_score(offer["id"]) + _weapon_fit_bonus(offer["id"]) + _pol.weapon_bias(offer["id"])
		if _force_style != "" and _offer_style(offer["id"]) == _force_style:
			synergy += 30.0   # условие «играем этим стилем»: так обучаются наборы манёвров построек и ауры
		if GameState.weapons.size() < Balance.WEAPON_SLOTS:
			if merge == 0.0 and GameState.weapons.size() >= 3 and power < _avg_power() * _pol.p("wp_weak_skip") and synergy < 6.0:
				return -50.0
			return _pol.p("wp_base") + power * _pol.p("wp_power") + merge + synergy
		if merge > 0.0:
			return _pol.p("wp_base") + merge + synergy
		var worst: int = _worst_weapon()
		var worst_power: float = _weapon_power(GameState.weapons[worst]["id"], GameState.weapons[worst]["tier"])
		var upgrade: bool = BUILDS.fits(_build, offer["id"]) and not BUILDS.fits(_build, GameState.weapons[worst]["id"]) and power >= worst_power * _pol.p("wp_weak_skip")
		if (upgrade or power > worst_power * _pol.p("wp_swap_mult")) and GameState.weapons.size() > 1:
			return 6.0 + (power - worst_power) * _pol.p("wp_swap_gain") + synergy
		return -50.0
	if offer["kind"] == &"item":
		return _item_score(offer["id"], tier) + _item_build_bonus(offer["id"])
	return 4.0 + _card_score(offer["id"], tier) * 0.5


func _item_build_bonus(id: StringName) -> float:
	return BUILDS.item_bonus(_build, id) * _pol.p("it_build_scale")


func _item_score(id: StringName, tier: int) -> float:
	if id == ItemLibrary.SHOES:
		return _pol.p("it_shoes")
	var data: Dictionary = Balance.ITEMS.get(id, {})
	if data.is_empty():
		return _pol.p("it_base")
	var score: float = _pol.p("it_base") + tier * _pol.p("it_tier") + _pol.item_bias(id)
	var safety: float = _safety_demand()
	for stat: StringName in data.get("mods", {}):
		var v: float = float(data["mods"][stat])
		var weight: float = _card_score(stat, 1)
		if stat == &"max_hp" or stat == &"armor" or stat == &"regen" or stat == &"dodge":
			weight += _pol.p("it_safety_stat") * safety
		score += weight * v * (_pol.p("it_mod_pos") if v > 0.0 else _pol.p("it_mod_neg"))
	var fx: Dictionary = data.get("fx", {})
	for key: StringName in fx:
		var amount: float = float(fx[key])
		match key:
			&"pets", &"turrets", &"dogs", &"pigeons", &"mines", &"lamps", &"mortars", &"ghost_granny", &"ghost_drunk":
				score += _pol.p("it_companion") + minf(amount, 3.0) * _pol.p("it_companion_per")
			&"lifesteal":
				score += _pol.p("it_lifesteal") + _pol.p("it_lifesteal_safety") * safety
			&"thorns", &"explode", &"bash", &"repel", &"slow_field":
				score += _pol.p("it_thorn")
			&"still_regen", &"bandage":
				score += _pol.p("it_still") + _pol.p("it_still_safety") * safety
			&"coin_bonus", &"stash", &"discount":
				score += _pol.p("it_coin")
			&"crit_coin", &"combo", &"burn", &"set_fire":
				score += _pol.p("it_crit_coin")
			&"dash_cost", &"hp_drain", &"no_regen", &"enemy_haste", &"diarrhea":
				score += _pol.p("it_neg")
	if WeaponLibrary.evolution_by_item(id) != "":
		score += _pol.p("it_evo")
	if String(id).begins_with("cursed_"):
		score += _pol.p("it_curse")
	return score


func _refresh_build() -> void:
	if not BUILDS.picks_weapons(_build) or GameState.weapons.is_empty():
		return
	var total: float = 0.0
	var fit_power: Dictionary = {}
	var candidates: Array[StringName] = [&"melee"]
	candidates.append_array(BUILDS.CLASSES)
	for w: Dictionary in GameState.weapons:
		var power: float = _weapon_power(w["id"], w["tier"])
		total += power
		for cand: StringName in candidates:
			if BUILDS.fits(cand, w["id"]):
				fit_power[cand] = float(fit_power.get(cand, 0.0)) + power
	if total <= 0.0 or float(fit_power.get(_build, 0.0)) >= total * 0.5:
		return
	for cand: StringName in candidates:
		if float(fit_power.get(cand, 0.0)) >= total * 0.5:
			_build = cand
			return


func _shop() -> void:
	_refresh_build()
	var offers: Array[Dictionary] = GameState.shop_offers
	for slot: int in GameState.weapons.size():   # слить одинаковые
		if GameState.find_merge_partner(slot) >= 0:
			GameState.merge_weapons(slot)
			_ui.call("_refresh_shop")
			return
	var best: int = -1
	var best_score: float = -30.0
	for i: int in offers.size():
		if offers[i]["sold"]:
			continue
		var score: float = _offer_score(offers[i])
		if score <= best_score:
			continue
		var full_swap: bool = offers[i]["kind"] == &"weapon" and GameState.weapons.size() >= Balance.WEAPON_SLOTS and GameState.find_weapon(offers[i]["id"], offers[i]["tier"]) < 0
		if full_swap:
			if GameState.coins < offers[i]["price"]:
				continue
		elif ShopLibrary.why_not(offers[i]) != "":
			continue
		best_score = score
		best = i
	if best >= 0:
		var offer: Dictionary = offers[best]
		if offer["kind"] == &"weapon" and GameState.weapons.size() >= Balance.WEAPON_SLOTS and GameState.find_weapon(offer["id"], offer["tier"]) < 0:
			GameState.recycle_weapon(_worst_weapon())
		_bought.append(String(offer["id"]))
		_bought_log.append([GameState.wave, String(offer["id"]), String(offer["kind"]), int(offer["price"])])
		_ui.call("_on_card_pressed", best)
		return
	var locked_any: bool = false   # заморозить дорогое, но нужное
	for offer: Dictionary in offers:
		if not offer["sold"] and not offer["locked"] and offer["price"] > GameState.coins and _offer_score(offer) >= _pol.p("lock_min"):
			offer["locked"] = true
			locked_any = true
	if locked_any:
		_ui.call("_show_choices")
		return
	var cost: int = _ui.call("_reroll_cost")
	var best_left: float = offers.reduce(func(top: float, offer: Dictionary) -> float:
		return top if offer["sold"] else maxf(top, _offer_score(offer))
	, -1.0)
	var cap: int = int(_pol.p("rr_cap")) if _skill["shop"] == &"sets" else REROLL_CAP_PLAIN
	var reserve: int = int(_pol.p("rr_reserve") + _pol.p("rr_wave") * float(GameState.wave))
	if best_left < _pol.p("rr_below") and GameState.wave >= int(_pol.p("rr_min_wave")) and _rerolls < cap and GameState.coins >= cost + reserve:
		_rerolls += 1
		_rolled += 1
		_ui.call("_on_reroll_pressed")
		return
	_ui.call("_on_next_pressed")
