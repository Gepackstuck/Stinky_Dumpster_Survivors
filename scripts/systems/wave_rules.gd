class_name WaveRules
extends RefCounted
## Чистые правила волн в духе Brotato: длительность, число и размер групп, HP, тип врага.
## Числа — из Balance. См. docs/BROTATO_REFERENCE.md.


static func duration_sec(wave: int) -> float:
	if wave > Balance.WAVE_COUNT:   # бесконечность
		return Balance.WAVE_DURATION_FINAL_SEC if wave % Balance.ENDLESS_BOSS_EVERY == 0 else Balance.WAVE_DURATION_MAX_SEC
	if wave >= Balance.WAVE_COUNT:
		return Balance.WAVE_DURATION_FINAL_SEC
	return minf(Balance.WAVE_DURATION_FIRST_SEC + (wave - 1) * Balance.WAVE_DURATION_STEP_SEC, Balance.WAVE_DURATION_MAX_SEC)


## Сколько групп за волну: общее число врагов (BASE + PER_WAVE × (волна−1)) делим на средний размер группы.
static func group_count(wave: int, kind: StringName) -> int:
	var late: float = float(maxi(wave - Balance.WAVE_LATE_START, 0))
	var total: int = Balance.WAVE_ENEMIES_BASE + Balance.WAVE_ENEMIES_PER_WAVE * (maxi(wave, 1) - 1) + roundi(Balance.WAVE_ENEMIES_LATE * late * late)
	total = roundi(total * early_count(wave))
	var avg_size: float = float(Balance.WAVE_GROUP_SIZE_BASE + floori(float(wave - 1) / float(Balance.WAVE_GROUP_SIZE_WAVES_PER_STEP)) + 1)
	var count: int = maxi(roundi(float(total) / avg_size), Balance.WAVE_MIN_GROUPS)
	count = maxi(count, ceili(duration_sec(wave) / Balance.WAVE_MAX_GAP_SEC))  # поле не должно пустеть надолго
	if kind == &"horde":
		count = int(count * Balance.HORDE_GROUP_MULT)
	if kind == &"elite" and wave >= Balance.ELITE_WAVE_COUNT_FROM_WAVE:
		count = maxi(roundi(float(count) * Balance.ELITE_WAVE_COUNT_MULT), Balance.WAVE_MIN_GROUPS)
	count = maxi(roundi(count * mod_f("enemy_count", 1.0)), 1)
	return count


static func group_size(wave: int) -> int:
	var size: int = Balance.WAVE_GROUP_SIZE_BASE + floori(float(wave - 1) / float(Balance.WAVE_GROUP_SIZE_WAVES_PER_STEP))
	return maxi(size + randi_range(-1, 1) + 1, 1)


static func _late(wave: int) -> float:
	return float(maxi(wave - Balance.WAVE_LATE_START, 0))


## Сила текущей сборки: враги подтягиваются к игроку, а не остаются мясом.
## Множитель ограничен, чтобы слабая сборка не получала непроходимую стену.
static func player_power() -> float:
	var tier_sum: int = 0
	for w: Dictionary in GameState.weapons:
		tier_sum += maxi(int(w.get("tier", 1)) - 1, 0)
	var total_items: int = 0
	for key: Variant in GameState.items:
		total_items += int(GameState.items[key])
	var level_part: float = 0.03 * maxf(GameState.level - 1, 0)
	var tier_part: float = 0.05 * float(tier_sum)
	var damage_part: float = 0.45 * maxf(GameState.damage_mult - 1.0, 0.0)
	var speed_part: float = 0.35 * maxf(GameState.attack_speed_mult - 1.0, 0.0)
	var shots_part: float = 0.18 * float(GameState.extra_projectiles)
	var item_part: float = 0.008 * float(total_items)
	return clampf(1.0 + level_part + tier_part + damage_part + speed_part + shots_part + item_part, 1.0, 4.5)


static func hp_mult(wave: int) -> float:
	return _hp_curve(wave, Balance.ENEMY_HP_MULT, Balance.WAVE_HP_GROWTH, Balance.WAVE_HP_QUAD) * early_hp(wave) * player_power()


static func early_count(wave: int) -> float:
	var index: int = maxi(wave, 1) - 1
	return Balance.WAVE_EARLY_COUNT[index] if index < Balance.WAVE_EARLY_COUNT.size() else 1.0


static func early_damage(wave: int) -> float:
	return Balance.WAVE_EARLY_DAMAGE[clampi(wave - 1, 0, Balance.WAVE_EARLY_DAMAGE.size() - 1)]


static func early_hp(wave: int) -> float:
	return Balance.WAVE_EARLY_HP[clampi(wave - 1, 0, Balance.WAVE_EARLY_HP.size() - 1)]


static func elite_hp(wave: int) -> float:
	return boss_hp_mult(wave) * Balance.ELITE_HP_MULT * Balance.ELITE_HP_BY_WAVE[clampi(wave - 1, 0, Balance.ELITE_HP_BY_WAVE.size() - 1)]


static func boss_hp_mult(wave: int) -> float:
	return _hp_curve(wave, Balance.BOSS_CURVE_BASE, Balance.BOSS_CURVE_GROWTH, Balance.BOSS_CURVE_QUAD)


## Дополнительное давление после финала; обычные 15 волн не меняются.
static func endless_factor(wave: int) -> float:
	if not GameState.endless:
		return 0.0
	var n: float = float(maxi(wave - Balance.WAVE_COUNT, 0))
	var acceleration: float = 1.0 + maxf(n - Balance.ENDLESS_ACCELERATE_AFTER, 0.0) * Balance.ENDLESS_ACCELERATION
	return n * (n + 1.0) * 0.5 * Balance.ENDLESS_FACTOR_GROWTH * acceleration


static func _hp_curve(wave: int, base: float, growth: float, quad: float) -> float:
	var n: float = float(maxi(wave, 1) - 1)
	return (1.0 + n * growth + _late(wave) * _late(wave) * quad) * (1.0 + Balance.WAVE_INTRA_HP * GameState.wave_progress) * (1.0 + GameState.chain_value(3)) * base * mod_f("enemy_hp", 1.0) * danger_f("hp") * season_f("enemy_hp") * (1.0 + endless_factor(wave) * Balance.ENDLESS_HP_FACTOR)


static func damage_mult(wave: int) -> float:
	var n: float = float(maxi(wave, 1) - 1)
	return early_damage(wave) * (1.0 + n * Balance.WAVE_DAMAGE_GROWTH + _late(wave) * _late(wave) * Balance.WAVE_DAMAGE_QUAD) * (1.0 + GameState.chain_value(3) * 0.5) * Balance.ENEMY_DAMAGE_MULT * mod_f("enemy_damage", 1.0) * danger_f("dmg") * season_f("enemy_damage") * (1.0 + (player_power() - 1.0) * 0.35) * (1.0 + endless_factor(wave) * Balance.ENDLESS_DAMAGE_FACTOR)


static func leftover_share() -> float:
	var magnet: float = GameState.pickup_radius_mult * mod_f("pickup", 1.0)
	return clampf(Balance.WAVE_END_LEFTOVER_BASE + maxf(magnet - 1.0, 0.0) * Balance.WAVE_END_LEFTOVER_GAIN, Balance.WAVE_END_LEFTOVER_BASE, Balance.WAVE_END_LEFTOVER_MAX)


## Множитель погоды забега (Balance.SEASONS); нет ключа - 1.0.
static func season_f(key: String) -> float:
	return float(Balance.SEASONS.get(GameState.season, {}).get(key, 1.0))


## Погода волны: сама, без рулетки, только на обычных волнах; не повторяет прошлую подряд.
static func roll_season(wave: int, kind: StringName) -> StringName:
	if kind != &"normal" or wave < Balance.SEASON_FROM_WAVE or randf() >= Balance.SEASON_WAVE_CHANCE:
		return &""
	var pool: Array[StringName] = Balance.SEASON_ORDER.duplicate()
	pool.erase(GameState.last_season)
	GameState.last_season = pool[randi() % pool.size()]
	return GameState.last_season


static func speed_mult(wave: int, growth_max: float = Balance.WAVE_SPEED_MAX_MULT) -> float:
	var mult: float = minf(1.0 + (maxi(wave, 1) - 1) * Balance.WAVE_SPEED_GROWTH, growth_max)
	return mult * (1.0 + Balance.WAVE_INTRA_SPEED * GameState.wave_progress) * (1.0 + GameState.chain_value(3) * 0.5) * season_f("enemy_speed") * mod_f("enemy_speed", 1.0) * (1.0 + GameState.enemy_haste / 100.0) * danger_f("speed") * clampf(1.0 + (player_power() - 1.0) * 0.15, 1.0, 1.35)


## Модификатор волны: только на обычных волнах с WAVE_MOD_FROM. Берётся из «мешка» (Profile.mod_bag):
## пока не выпали все, ни один не повторяется; мешок живёт между забегами.
static func roll_mod(wave: int, kind: StringName, _last: StringName) -> StringName:
	if kind != &"normal" or wave < Balance.WAVE_MOD_FROM or randf() >= Balance.WAVE_MOD_CHANCE + danger_f("mod_add"):
		return &""
	return Profile.next_mod()


## Эффект текущего модификатора волны (Balance.WAVE_MOD_DATA[mod]["fx"][key]) или default.
static func mod_fx(key: String, default: Variant = null) -> Variant:
	if GameState.wave_mod == &"":
		return default
	return Balance.WAVE_MOD_DATA[GameState.wave_mod]["fx"].get(key, default)


## Параметр текущего уровня опасности.
static func danger_f(key: String) -> float:
	return float(Balance.DANGER_LEVELS[clampi(GameState.danger, 0, Balance.DANGER_LEVELS.size() - 1)][key])


static func danger_v(key: String) -> Variant:
	return Balance.DANGER_LEVELS[clampi(GameState.danger, 0, Balance.DANGER_LEVELS.size() - 1)][key]


static func mod_f(key: String, default: float) -> float:
	return float(mod_fx(key, default))


## Сила урона модификаторов (лужи, мусоровоз): мягче, чем у врагов.
static func hazard_mult(wave: int) -> float:
	return pow(damage_mult(wave), 0.7)


## Времена появления групп (сек от начала волны), отсортированы.
static func spawn_times(wave: int, kind: StringName) -> Array[float]:
	var count: int = group_count(wave, kind)
	var last: float = duration_sec(wave) - Balance.WAVE_SPAWN_END_SEC
	var times: Array[float] = [Balance.WAVE_FIRST_GROUP_SEC]
	# равномерно по окну волны (с разбросом внутри своей доли), а не чистый рандом — иначе бывают дыры
	var step: float = (last - Balance.WAVE_FIRST_GROUP_SEC) / float(maxi(count - 1, 1))
	for i: int in range(1, count):
		var centre: float = Balance.WAVE_FIRST_GROUP_SEC + step * i
		var skew: float = Balance.WAVE_FIRST_GROUP_SEC + (last - Balance.WAVE_FIRST_GROUP_SEC) * pow(float(i) / float(maxi(count - 1, 1)), 1.3)   # группы гуще к концу волны
		times.append(clampf(skew + randf_range(-step, step) * 0.3, Balance.WAVE_FIRST_GROUP_SEC, last))
	times.sort()
	return times


## Взвешенный случайный тип среди открытых к этой волне.
static func _weight(id: StringName, wave: int) -> float:
	var w: float = Balance.WAVE_ENEMY_WEIGHTS[id]
	if id == &"spitter" and wave > 5:   # к концу плевунов больше: уворот решает
		w *= 1.0 + (wave - 5) * Balance.SPITTER_LATE_WEIGHT_PER_WAVE
	return w * EnemyDirector.weight_mult(id)


static func pick_enemy_id(wave: int) -> StringName:
	var total: float = 0.0
	for id: StringName in Balance.WAVE_ENEMY_UNLOCK:
		if wave >= Balance.WAVE_ENEMY_UNLOCK[id]:
			total += _weight(id, wave)
	var roll: float = randf() * total
	for id: StringName in Balance.WAVE_ENEMY_UNLOCK:
		if wave >= Balance.WAVE_ENEMY_UNLOCK[id]:
			roll -= _weight(id, wave)
			if roll <= 0.0:
				return id
	return &"squid_gopnik"


static func alive_cap(id: StringName, wave: int) -> int:
	if not Balance.ENEMY_ALIVE_CAPS.has(id):
		return Balance.MAX_ALIVE_ENEMIES
	var cap: Dictionary = Balance.ENEMY_ALIVE_CAPS[id]
	var span: float = float(maxi(cap["to_wave"] - cap["from_wave"], 1))
	var t: float = clampf(float(wave - cap["from_wave"]) / span, 0.0, 1.0)
	return roundi(lerpf(cap["from"], cap["to"], t))


static func enemy_pool(from_wave: int, to_wave: int) -> Array[StringName]:
	var pool: Array[StringName] = []
	for id: StringName in Balance.WAVE_ENEMY_UNLOCK:
		var unlock: int = int(Balance.WAVE_ENEMY_UNLOCK[id])
		if unlock >= from_wave and unlock <= to_wave:
			pool.append(id)
	var extra: Array[StringName] = [&"thief", &"trash_bin"]
	for id: StringName in extra:
		if not pool.has(id):
			pool.append(id)
	return pool


## Вид каждой волны на этот забег: элиты/орды в окнах Brotato, боссы на последней.
static func roll_special_waves() -> Dictionary:
	var kinds: Dictionary = {}
	for i: int in Balance.SPECIAL_WAVE_WINDOWS.size():
		var window: Array = Balance.SPECIAL_WAVE_WINDOWS[i]
		var wave: int = window[randi() % window.size()]
		var is_last: bool = i == Balance.SPECIAL_WAVE_WINDOWS.size() - 1
		kinds[wave] = &"elite" if (is_last or randf() < Balance.ELITE_CHANCE) else &"horde"
	kinds[Balance.WAVE_COUNT] = &"boss"
	return kinds
