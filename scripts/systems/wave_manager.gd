class_name WaveManager
extends Node
## Ведёт забег как в Brotato: 15 волн по таймеру, группы врагов с красными крестами,
## элиты/орды в окнах 11–12 / 14–15 / 17–18, боссы на 20-й. Между волнами — уровни, затем «Дальше».
## См. docs/BROTATO_REFERENCE.md.

@export var spawner: Spawner
@export var player: Node2D

var _fighting: bool = false
var _spawn_times: Array[float] = []
var _wave_elapsed: float = 0.0
var _special: Dictionary = {}
var _bosses_alive: int = 0
var _elite_spawned: bool = false
var _thief_at: float = -1.0   # Н21: секунда волны, когда придёт щипач (-1 - не придёт)
var _bosses_spawned: bool = false


var _camp_timer: float = 0.0
var _camp_warned: bool = false


var _last_mod: StringName = &""
var _boss_cleanup: bool = false
var _heat_timer: float = 0.0
var _pursuit_timer: float = 0.0


func _ready() -> void:
	EventBus.endless_requested.connect(_on_endless_requested)
	if GameState.resume_wave > 0:
		_special = GameState.special_waves
	else:
		_special = WaveRules.roll_special_waves()
		GameState.special_waves = _special
	EventBus.next_wave_requested.connect(_on_next_wave_requested)
	EventBus.enemy_died.connect(_on_enemy_died)
	EventBus.player_died.connect(func() -> void: _fighting = false)
	# Первая волна стартует после выбора стартового оружия (первый perk_chosen).
	if GameState.resume_wave > 0:   # продолжение из автосохранения: сразу следующая волна
		var resumed: int = GameState.resume_wave
		GameState.resume_wave = 0
		_start_wave.call_deferred(resumed + 1)
	else:
		EventBus.perk_chosen.connect(func(_id: StringName) -> void: _start_wave(1), CONNECT_ONE_SHOT)


## Вид волны (normal/elite/horde/boss) — нужен экрану между волнами для превью следующей.
func wave_kind(wave: int) -> StringName:
	if GameState.mode == &"endless":   # Н32: босс-рандом каждые 5 волн, элита каждую 3-ю
		if wave % Balance.ENDLESS_BOSS_EVERY == 0:
			return &"boss"
		return &"elite" if wave >= Balance.MODE_ENDLESS_ELITE_FROM and wave % Balance.ENDLESS_ELITE_EVERY == 0 else &"normal"
	if wave > Balance.WAVE_COUNT:
		if wave % Balance.ENDLESS_BOSS_EVERY == 0:
			return &"boss"
		return &"elite" if wave % Balance.ENDLESS_ELITE_EVERY == 0 else &"normal"
	if int(WaveRules.danger_v("early_elite")) == wave:
		return &"elite"
	return _special.get(wave, &"normal")


func _process(delta: float) -> void:
	if not _fighting or not GameState.run_active:
		return
	_wave_elapsed += delta
	GameState.time += delta
	GameState.wave_time_left = maxf(WaveRules.duration_sec(GameState.wave) - _wave_elapsed, 0.0)
	GameState.wave_progress = clampf(_wave_elapsed / maxf(WaveRules.duration_sec(GameState.wave), 1.0), 0.0, 1.0)
	_chain_heat(delta)
	_spawn_due_groups()
	_fill_empty_field()
	if _thief_at >= 0.0 and _wave_elapsed >= _thief_at:
		_thief_at = -1.0
		spawner.spawn_single(&"thief", WaveRules.hp_mult(GameState.wave))
	_spawn_special_units()
	_camp_raid(delta)
	_pursuit(delta)
	EnemyDirector.tick(delta, player)
	if GameState.wave_kind != &"boss" and GameState.wave_time_left <= 0.0:
		_end_wave()
	elif GameState.wave_kind == &"boss" and GameState.wave_time_left <= 0.0 and not _boss_cleanup:
		_boss_cleanup = true   # время вышло: рядовые враги лопаются, остаются только боссы - добей и победа
		_spawn_times.clear()
		for node: Node in get_tree().get_nodes_in_group(&"enemies"):
			var foe: EnemyBase = node as EnemyBase
			if foe != null and not Balance.FINAL_BOSS_POOL.has(foe.enemy_id):
				foe.vanish()
		HitFx.popup(get_tree(), player.global_position + Vector2(0.0, -30.0), "ВРЕМЯ ВЫШЛО. ДОБЕЙ БОССА!", Color(1.0, 0.1, 0.2), 20.0, 3.0, true)


## Серия убийств зовёт подкрепление: на 25+ каждые CHAIN_EXTRA_GROUP_SEC секунд лезет ещё одна группа.
func _chain_heat(delta: float) -> void:
	if GameState.chain_tier() < Balance.CHAIN_EXTRA_GROUP_FROM_TIER or GameState.wave_kind == &"boss":
		_heat_timer = 0.0
		return
	_heat_timer += delta
	if _heat_timer >= Balance.CHAIN_EXTRA_GROUP_SEC:
		_heat_timer = 0.0
		var enemy_id: StringName = _pick_limited(GameState.wave)
		spawner.spawn_group(enemy_id, _limited_size(enemy_id, GameState.wave, 1), WaveRules.hp_mult(GameState.wave))


## Анти-кемпинг: пока игрок стоит, вокруг него появляются новые группы — стоять нельзя, надо маневрировать.
func _camp_raid(delta: float) -> void:
	if GameState.wave < 2 or GameState.still_sec < Balance.CAMP_WAIT_SEC:
		_camp_timer = 0.0
		return
	if _camp_timer == 0.0 and not _camp_warned:
		_camp_warned = true
		var camper: Node2D = get_tree().get_first_node_in_group(&"player") as Node2D
		if camper != null:
			HitFx.popup(get_tree(), camper.global_position + Vector2(0.0, -22.0), "НЕ СТОЙ, БОМЖ! ОБЛАВА!", Color(1.0, 0.1, 0.2), 14.0, 1.2)
	_camp_timer += delta
	if _camp_timer >= Balance.CAMP_RAID_PERIOD_SEC:
		_camp_timer = 0.0001
		var player2: Node2D = get_tree().get_first_node_in_group(&"player") as Node2D
		if player2 == null:
			return
		var wave: int = GameState.wave
		var enemy_id: StringName = _pick_limited(wave)
		spawner.spawn_group_near(enemy_id, _limited_size(enemy_id, wave, 2), WaveRules.hp_mult(wave), player2.global_position)


## Группа по ходу бега: прямой кайт перестаёт быть бесплатным, но крест виден заранее.
func _pursuit(delta: float) -> void:
	if GameState.wave < Balance.PURSUIT_FROM_WAVE or GameState.wave_kind != &"normal":
		_pursuit_timer = 0.0
		return
	var mover: CharacterBody2D = get_tree().get_first_node_in_group(&"player") as CharacterBody2D
	if mover == null or GameState.still_sec > 1.0 or mover.velocity.length() < 20.0:
		_pursuit_timer = 0.0
		return
	if spawner.pressure() >= int(float(Balance.MAX_ALIVE_ENEMIES) * Balance.PURSUIT_PRESSURE_SHARE):
		_pursuit_timer = 0.0
		return
	_pursuit_timer += delta
	if _pursuit_timer < Balance.PURSUIT_GROUP_SEC:
		return
	_pursuit_timer = 0.0
	var ahead: Vector2 = mover.global_position + mover.velocity.normalized() * Balance.PURSUIT_DISTANCE
	var enemy_id: StringName = _pick_limited(GameState.wave)
	spawner.spawn_group_near(enemy_id, _limited_size(enemy_id, GameState.wave, 2), WaveRules.hp_mult(GameState.wave), ahead)


func _start_wave(wave: int) -> void:
	GameState.wave = wave
	GameState.wave_kind = wave_kind(wave)
	GameState.wave_mod = GameState.pending_mod   # модификатор - только с рулетки (куча-лотерея)
	GameState.pending_mod = &""
	GameState.season = WaveRules.roll_season(wave, GameState.wave_kind)
	GameState.wave_note = ""
	GameState.last_leftover_percent = 0
	_wave_elapsed = 0.0
	_camp_warned = false
	GameState.wave_time_left = WaveRules.duration_sec(wave)
	_spawn_times = WaveRules.spawn_times(wave, GameState.wave_kind)
	_elite_spawned = false
	_thief_at = randf_range(Balance.THIEF_SPAWN_AT.x, Balance.THIEF_SPAWN_AT.y) if GameState.wave_kind == &"normal" and wave >= Balance.THIEF_FROM_WAVE and randf() < Balance.THIEF_CHANCE else -1.0
	_bosses_spawned = false
	_boss_cleanup = false
	_heat_timer = 0.0
	GameState.wave_progress = 0.0
	_bosses_alive = 0
	_fighting = true
	@warning_ignore("integer_division")
	var bins: int = Balance.BIN_COUNT_BASE + (wave - 1) / Balance.BIN_COUNT_WAVES_PER_EXTRA
	for i: int in bins:
		spawner.spawn_single(&"trash_bin", 1.0)
	EventBus.wave_started.emit(wave)
	if GameState.wave_kind == &"boss":
		AudioManager.silence_pre_boss(Balance.BOSS_SILENCE_SEC)


func _spawn_due_groups() -> void:
	var wave: int = GameState.wave
	while not _spawn_times.is_empty() and _spawn_times[0] <= _wave_elapsed:
		_spawn_times.remove_at(0)
		var enemy_id: StringName = _pick_limited(wave)
		spawner.spawn_group(enemy_id, _limited_size(enemy_id, wave, 1), WaveRules.hp_mult(wave))


func _fill_empty_field() -> void:
	if _boss_cleanup or _wave_elapsed < Balance.WAVE_FIELD_FILL_FROM_SEC or GameState.wave_time_left < Balance.WAVE_SPAWN_END_SEC:
		return
	if spawner.pressure() >= Balance.WAVE_FIELD_MIN:
		return
	var wave: int = GameState.wave
	var enemy_id: StringName = _pick_limited(wave)
	spawner.spawn_group(enemy_id, _limited_size(enemy_id, wave, Balance.WAVE_FIELD_MIN), WaveRules.hp_mult(wave), true)


## Выбор типа врага с потолком живых (Balance.ENEMY_ALIVE_CAPS).
func _pick_limited(wave: int) -> StringName:
	for attempt: int in Balance.ENEMY_PICK_ATTEMPTS:
		var id: StringName = WaveRules.pick_enemy_id(wave)
		if spawner.count_of(id) < WaveRules.alive_cap(id, wave):
			return id
	return &"squid_gopnik"


func _limited_size(enemy_id: StringName, wave: int, minimum: int) -> int:
	var size: int = maxi(roundi(WaveRules.group_size(wave) * float(Balance.ENEMIES[enemy_id].get("group_mult", 1.0))), minimum)
	return mini(size, WaveRules.alive_cap(enemy_id, wave) - spawner.count_of(enemy_id))


func _spawn_special_units() -> void:
	var wave: int = GameState.wave
	if GameState.wave_kind == &"elite" and not _elite_spawned and _wave_elapsed >= Balance.ELITE_SPAWN_SEC:
		_elite_spawned = true
		var elite: StringName = Balance.ELITE_POOL[randi() % Balance.ELITE_POOL.size()]
		spawner.spawn_single(elite, WaveRules.elite_hp(wave))
		EventBus.boss_spawned.emit(elite)
	elif GameState.wave_kind == &"boss" and not _bosses_spawned and _wave_elapsed >= Balance.FINAL_BOSS_SPAWN_SEC:
		_bosses_spawned = true
		var pool: Array[StringName] = Balance.FINAL_BOSS_POOL.duplicate()
		pool.shuffle()
		var count: int = Balance.FINAL_BOSS_MAX if WaveRules.danger_v("both_bosses") else randi_range(1, Balance.FINAL_BOSS_MAX)
		var hp: float = WaveRules.boss_hp_mult(wave) * Balance.BOSS_HP_MULT * (Balance.BOSS_SOLO_HP_MULT if count == 1 else 1.0)
		for i: int in count:
			spawner.spawn_single(pool[i], hp)
			_bosses_alive += 1
			EventBus.boss_spawned.emit(pool[i])


func _on_enemy_died(enemy_id: StringName, at: Vector2) -> void:
	if Balance.ELITE_POOL.has(enemy_id) and GameState.wave_kind == &"elite":
		_elite_reward(at)
	if GameState.wave_kind == &"boss" and Balance.FINAL_BOSS_POOL.has(enemy_id):
		_bosses_alive -= 1
		if _bosses_alive <= 0 and _bosses_spawned:
			if GameState.endless:
				_end_wave()   # в бесконечности боссы - просто веха, идём дальше
			else:
				_win()


## Награда за убитую элиту: куча говна и бесплатный предмет (тир растёт с волной).
func _elite_reward(at: Vector2) -> void:
	for i: int in Balance.ELITE_REWARD_XP_DROPS:
		EventBus.xp_drop_requested.emit(at + Vector2.from_angle(randf() * TAU) * randf_range(4.0, 20.0), Balance.ELITE_REWARD_XP_VALUE)
	var item_id: StringName = ItemLibrary.roll_free_item(GameState.wave + 4)
	if item_id == &"":
		return
	GameState.add_item(item_id)
	HitFx.popup(get_tree(), at + Vector2(0.0, -26.0), "ЭЛИТА ВЫРОНИЛА: %s" % ItemLibrary.title(item_id), Color(0.968627, 1.0, 0.0), 22.0, 2.6, true)
	HitFx.explosion(get_tree(), at, 40.0, Color(1.0, 0.85, 0.1))
	HitFx.burst(get_tree(), at, Color(1.0, 0.85, 0.1), 28, 170.0, 3.0, 0.8, true)
	HitFx.hitstop(get_tree(), Balance.HITSTOP_BIG_KILL_SEC)
	EventBus.shake_requested.emit(Balance.SHAKE_BOSS_SLAM)
	AudioManager.play_sfx(&"level_up")
	GameState.coins += Balance.ELITE_REWARD_COINS


func _end_wave() -> void:
	if GameState.wave_mod != &"":
		_last_mod = GameState.wave_mod
	GameState.wave_mod = &""
	GameState.season = &""
	_fighting = false
	spawner.clear_all()
	_sweep_field()
	await _gather_pickups()
	_sweep_field()
	if GameState.run_active and GameState.mode == &"duel" and GameState.wave >= Balance.DUEL_WAVES:
		EventBus.duel_round_over.emit()   # Н31: раунд пройден
		return
	if GameState.run_active:
		var bonus: int = Balance.WAVE_END_BONUS_XP_BASE + Balance.WAVE_END_BONUS_XP_PER_WAVE * GameState.wave
		EventBus.xp_collected.emit(bonus)
		HitFx.popup(get_tree(), player.global_position + Vector2(0.0, -16.0), "+%d XP: ПОКОПАЛСЯ В ПОМОЙКЕ" % bonus, Color(0.968627, 1, 0, 1), 18.0, 1.4)
		if player.has_method(&"heal_full"):
			player.call(&"heal_full")
		var gift: String = GameState.closed_gift()   # Н33: без Ларька - находка после волны
		if gift != "":
			HitFx.popup(get_tree(), player.global_position + Vector2(0.0, -30.0), gift, Color(0.22, 1.0, 0.08), 18.0, 2.2, true)
		EventBus.wave_ended.emit(GameState.wave)


func _gather_pickups() -> void:
	if player == null:
		return
	var nodes: Array[Node] = get_tree().get_nodes_in_group(&"pickups")
	var anchor: Vector2 = player.global_position
	var waiting: Array[XpPickup] = []
	var total: int = 0
	for node: Node in nodes:
		if not (node is XpPickup):
			continue
		var pickup: XpPickup = node
		if not pickup.idle():
			continue
		waiting.append(pickup)
		total += pickup.amount()
	if total > 0:
		var share: float = WaveRules.leftover_share()
		var keep: int = maxi(roundi(float(total) * share), 1)
		waiting.sort_custom(func(a: XpPickup, b: XpPickup) -> bool:
			return a.global_position.distance_squared_to(anchor) < b.global_position.distance_squared_to(anchor))
		for pickup: XpPickup in waiting:
			if keep <= 0:
				pickup.discard()
				continue
			var amount: int = pickup.amount()
			if amount > keep:
				pickup.trim_to(keep)
				amount = keep
			keep -= amount
			pickup.rush(player)
		var percent: int = roundi(share * 100.0)
		GameState.last_leftover_percent = percent
		HitFx.popup(get_tree(), anchor + Vector2(0.0, -34.0), "ДОБОР ОСТАТКА %d%%" % percent, Color(0.968627, 1.0, 0.0), 16.0, 1.4)
	var waited: float = 0.0
	var chained: int = 0
	while GameState.run_active and (waited < Balance.WAVE_END_COLLECT_SEC or not get_tree().get_nodes_in_group(&"pickups").is_empty()):
		for node: Node in get_tree().get_nodes_in_group(&"pickups"):
			if not (node is XpPickup):
				continue
			var pickup: XpPickup = node
			if pickup.discarded():
				continue
			if chained < Balance.WAVE_END_CHAIN_LINES:
				chained += 1
				HitFx.chain(get_tree(), pickup.global_position, anchor)
			if waited >= Balance.WAVE_END_FORCE_SEC:
				pickup.global_position = anchor
			pickup.rush(player)
		await get_tree().create_timer(Balance.WAVE_END_STEP_SEC, false).timeout
		waited += Balance.WAVE_END_STEP_SEC


func _sweep_field() -> void:
	for node: Node in get_tree().get_nodes_in_group(&"wave_scoped"):
		node.queue_free()
	for node: Node in get_tree().current_scene.get_children():
		if node is Projectile or node is EnemyProjectile:
			PoolManager.release(node)


func _win() -> void:
	_fighting = false
	spawner.clear_all()
	GameState.run_active = false
	EventBus.run_won.emit()


## Бесконечный режим: после победы продолжаем - сначала Ларёк, потом 16-я волна и дальше.
func _on_endless_requested() -> void:
	GameState.endless = true
	GameState.run_active = true
	get_tree().paused = false
	EventBus.wave_ended.emit(GameState.wave)


func _on_next_wave_requested() -> void:
	if GameState.roulette_pending:   # вступил в кучу: сначала рулетка
		GameState.roulette_pending = false
		EventBus.roulette_requested.emit()
		GameState.pending_mod = await EventBus.roulette_done
	_start_wave(GameState.wave + 1)
