class_name EnemyDirector
extends RefCounted
## Адаптивный режиссёр боя: учится на движении и уклонениях игрока.
## Не меняет числа баланса — меняет состав волн, упреждение атак и очередь выпадов.
## Внутри забега копит наблюдения; между забегами осторожно переносит привычку в профиль.

const MODE_BALANCED: StringName = &"balanced"
const MODE_INTERCEPT: StringName = &"intercept"
const MODE_SIEGE: StringName = &"siege"

const FAST: Array[StringName] = [&"chaser", &"charger", &"cockroach", &"blinker", &"glutton"]
const RANGED: Array[StringName] = [&"spitter", &"healer", &"mirror", &"wifi_ghost"]
const TANK: Array[StringName] = [&"bruiser", &"mamka", &"shield_bearer", &"npc_bot"]

static var _mode: StringName = MODE_BALANCED
static var _dodge: float = 0.0
static var _kite: float = 0.0
static var _stand: float = 0.0
static var _wall: float = 0.0
static var _ranged: float = 0.0
static var _melee: float = 0.0
static var _build_styles: Dictionary = {}
static var _sample_left: float = 0.0
static var _build_left: float = 0.0
static var _active_lunges: int = 0
static var _lunge_cap: int = 2
static var _samples: int = 0
static var _hits: int = 0


static func reset_run() -> void:
	_mode = MODE_BALANCED
	_dodge = clampf(Profile.enemy_dodge, -0.6, 0.6)
	_kite = clampf(Profile.enemy_kite * 0.4, 0.0, 4.0)
	_stand = clampf(Profile.enemy_stand * 0.4, 0.0, 4.0)
	_wall = 0.0
	_ranged = 0.0
	_melee = 0.0
	_sample_left = 0.0
	_build_left = 0.0
	_active_lunges = 0
	_lunge_cap = 2
	_samples = 0
	_hits = 0
	_eval_build()
	if not EventBus.player_died.is_connected(finish_run):
		EventBus.player_died.connect(finish_run, CONNECT_ONE_SHOT)
	if not EventBus.run_won.is_connected(finish_run):
		EventBus.run_won.connect(finish_run, CONNECT_ONE_SHOT)


static func finish_run() -> void:
	if Profile.sandbox:
		return
	Profile.enemy_dodge = clampf(lerpf(Profile.enemy_dodge, _dodge, 0.35), -0.6, 0.6)
	Profile.enemy_kite = clampf(lerpf(Profile.enemy_kite, _kite, 0.35), 0.0, 10.0)
	Profile.enemy_stand = clampf(lerpf(Profile.enemy_stand, _stand, 0.35), 0.0, 10.0)
	if _samples > 0:
		Profile.enemy_runs += 1
	Profile.save()


## Раз в 0.5 с обновляет наблюдение; режим — не число, а намерение врагов.
static func tick(delta: float, player: Node2D) -> void:
	if player == null or not is_instance_valid(player):
		return
	_build_left -= delta
	if _build_left <= 0.0:
		_build_left = 3.0
		_eval_build()
	_sample_left -= delta
	if _sample_left > 0.0:
		return
	_sample_left = 0.5
	var velocity: Vector2 = Vector2.ZERO
	if player is CharacterBody2D:
		velocity = (player as CharacterBody2D).velocity
	var speed: float = velocity.length()
	var nearest: float = _nearest_distance(player)
	if speed > 30.0 and nearest > 90.0:
		_kite = minf(_kite + 0.35, 10.0)
	else:
		_kite = maxf(_kite - 0.2, 0.0)
	if GameState.still_sec > 1.5 and nearest < 110.0:
		_stand = minf(_stand + 0.4, 10.0)
	else:
		_stand = maxf(_stand - 0.2, 0.0)
	var arena: float = Balance.ARENA_SIZE
	var edge: float = minf(minf(player.global_position.x, arena - player.global_position.x),
		minf(player.global_position.y, arena - player.global_position.y))
	if edge < 90.0 and speed > 20.0:
		_wall = minf(_wall + 0.3, 10.0)
	else:
		_wall = maxf(_wall - 0.2, 0.0)
	var next_mode: StringName = MODE_BALANCED
	if _wall > 3.0 or (_kite > 2.5 and _kite > _stand * 1.25):
		next_mode = MODE_INTERCEPT
	elif _stand > 2.5 and _stand > _kite * 1.25:
		next_mode = MODE_SIEGE
	if next_mode != _mode:
		_mode = next_mode
		_lunge_cap = 2 if _mode == MODE_BALANCED else 3


static func _eval_build() -> void:
	_build_styles = classify_build(GameState.weapons)
	# Ауры требуют близости игрока; постройки действуют независимо от него.
	_melee = float(_build_styles["melee"]) + float(_build_styles["aura"])
	_ranged = float(_build_styles["ranged"]) + float(_build_styles["structure"])


static func classify_build(weapons: Array[Dictionary]) -> Dictionary:
	var shares: Dictionary = {"melee": 0.0, "ranged": 0.0, "aura": 0.0, "structure": 0.0}
	var total: float = 0.0
	for weapon: Dictionary in weapons:
		var style: StringName = WeaponLibrary.combat_style(StringName(weapon.get("id", "")))
		if style == &"":
			continue
		shares[String(style)] = float(shares[String(style)]) + 1.0
		total += 1.0
	if total > 0.0:
		for style: String in shares:
			shares[style] = float(shares[style]) / total
	return shares


static func _nearest_distance(player: Node2D) -> float:
	var nearest: float = 9999.0
	for node: Node in player.get_tree().get_nodes_in_group(&"enemies"):
		var enemy: Node2D = node as Node2D
		if enemy == null:
			continue
		nearest = minf(nearest, player.global_position.distance_to(enemy.global_position))
	return nearest


## Насколько охотнее волна выбирает этот тип: перехват/осада/контр-сборка.
static func weight_mult(id: StringName) -> float:
	var mult: float = 1.0
	if _mode == MODE_INTERCEPT:
		if id in FAST:
			mult *= 1.55
		elif id in RANGED:
			mult *= 0.85
		elif id in TANK:
			mult *= 0.9
	elif _mode == MODE_SIEGE:
		if id in RANGED:
			mult *= 1.5
		elif id in TANK:
			mult *= 1.2
		elif id in FAST:
			mult *= 0.85
	if _ranged > _melee + 0.1:
		if id in FAST:
			mult *= 1.25
	elif _melee > _ranged + 0.1:
		if id in RANGED:
			mult *= 1.25
	return mult


## Упреждение следующего выпада/плевка: если игрок всегда уходит в одну сторону, туда и целятся.
static func aim_turn() -> float:
	return clampf(_dodge, -0.6, 0.6) * 0.32


static func request_lunge() -> bool:
	if _active_lunges >= _lunge_cap:
		return false
	_active_lunges += 1
	return true


static func release_lunge() -> void:
	_active_lunges = maxi(_active_lunges - 1, 0)


## hit — выпад попал; side — куда игрок ушёл от линии (−1/0/+1). Это и есть «обучение».
static func observe_lunge(side: float, hit: bool) -> void:
	_samples += 1
	if hit:
		_hits += 1
	var target: float = 0.0 if hit else clampf(side, -1.0, 1.0)
	_dodge = lerpf(_dodge, target, 0.22)


static func snapshot() -> Dictionary:
	return {"mode": String(_mode), "dodge": snappedf(_dodge, 0.01), "kite": snappedf(_kite, 0.1),
		"stand": snappedf(_stand, 0.1), "wall": snappedf(_wall, 0.1), "ranged": snappedf(_ranged, 0.01),
		"melee": snappedf(_melee, 0.01), "build_styles": _build_styles.duplicate(),
		"lunges": _active_lunges, "samples": _samples, "hits": _hits}
