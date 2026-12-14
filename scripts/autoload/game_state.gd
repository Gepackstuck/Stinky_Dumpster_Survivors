extends Node
## Текущее состояние забега. Autoload: GameState.

var hp: float = 0.0
var still_sec: float = 0.0   # сколько секунд игрок стоит на месте (анти-кемпинг: облава)
var max_hp: float = 0.0
var xp: int = 0
var xp_to_next: int = 0
var level: int = 1
var coins: int = 0
var kills: int = 0
var wave: int = 0
var wave_time_left: float = 0.0   # обратный отсчёт текущей волны (как в Brotato)
var wave_kind: StringName = &"normal"  # normal / elite / horde / boss
var wave_note: String = ""       # подпись для баннера (имена боссов и т.п.)
var special_waves: Dictionary = {}  # номер волны -> elite/horde/boss (бросается в начале забега)
var time: float = 0.0
var run_active: bool = false
var last_damage_source: StringName = &""   # кто нанёс последний удар по игроку (экран смерти)

# Перки и производные статы (пересчитываются в _recompute_perk_stats()).
var perk_stacks: Dictionary[StringName, int] = {}
var move_speed_mult: float = 1.0
var pickup_radius_mult: float = 1.0
var extra_projectiles: int = 0
var projectile_damage_mult: float = 1.0
var regen_hp: float = 0.0
# Статы с карточек уровня (суммы значений по тирам).
var stat_totals: Dictionary[StringName, float] = {}
var damage_mult: float = 1.0
var attack_speed_mult: float = 1.0
var armor: float = 0.0
var dodge_percent: float = 0.0
var crit_percent: float = 0.0
var bonus_max_hp: float = 0.0
var reroll_count: int = 0
var weapons: Array[Dictionary] = []    # оружие игрока: {id, tier}, до WEAPON_SLOTS штук
var endless: bool = false            # бесконечный режим после победы
var daily: bool = false              # ежедневный забег (один сид на всех в этот день)
var daily_seed: int = 0
var seed_word: String = ""
var light_rig: String = ""             # выбранная схема света забега: не должна меняться при продолжении
var mode: StringName = &""
var duel_scores: Array = []                  # Н31: итоги раундов битвы героев [{hero, kills, wave, alive}]                   # режим из меню РЕЖИМЫ: endless (Н32), closed (Н33), "" - обычный
var death_position: Vector2 = Vector2.ZERO   # Н30: где сдох герой (граффити ставится на это место)
var last_tickets: Array[Dictionary] = []   # Н12: итог каждого стёртого билета {kind: empty/coins/item/jackpot, coins, item} - для стирания в Ларьке
var last_event_note: String = ""     # что случилось на событии между волнами - Ларёк покажет строкой
var lottery_tickets: int = 0          # Н12: куплено билетов, сотрутся в следующем Ларьке
var card_spent: int = 0               # Н13: говно, потраченное в Ларьке (идёт в штампы карты «Помойка+»)
var card_stamps: int = 0
var card_ready: bool = false          # карта заполнена: следующий Ларёк со скидкой и бесплатным рероллом
var card_discount: float = 0.0        # скидка карты, действует в текущем Ларьке
var free_rerolls: int = 0
var run_spent: int = 0                # ачивки: потрачено говна за забег
var shop_spent: int = 0               # потрачено в текущем Ларьке
var max_shop_spent: int = 0           # больше всего за один Ларёк (ачивка «ЖМОТ»)
var truck_kills: int = 0
var dog_found_run: bool = false        # Н16: в этом забеге подобрал пса              # мусоровоз задавил врагов за волну            # «Шизосид»: слово -> один и тот же забег (пусто - обычный рандом)
var danger: int = 0                  # уровень опасности забега (Balance.DANGER_LEVELS)
var character: StringName = &"hobo"   # выбранный на кладбище персонаж (живёт между забегами)
var run_coins_earned: int = 0
var items: Dictionary[StringName, int] = {}   # рюкзак: id предмета -> штук
var coin_bonus: float = 0.0        # +доля к говну с дропа
var repel_percent: float = 0.0
var thorns_damage: float = 0.0
var explode_percent: float = 0.0
var lifesteal_percent: float = 0.0
var discount_percent: float = 0.0
var pet_count: int = 0
var burn_percent: float = 0.0       # зажигалка: шанс поджечь при попадании
var bash_percent: float = 0.0       # лом: шанс сильно отбросить
var crit_coin_percent: float = 0.0  # золотой зуб: шанс монеты с крита
var block_count: int = 0            # каска: сколько ударов гасит за волну
var still_regen: float = 0.0        # бинт: ХП за тик на месте
var drunk_percent: float = 0.0     # палёнка: шанс пьянки с убийства
var combo_percent: float = 0.0     # батарейка: % скорости атаки за звено серии
var slow_field_count: int = 0      # доска: сколько досок (сила замедления)
var wave_hit_coins: int = 0   # говно с попаданий за эту волну (с пределом)
var stash_percent: float = 0.0     # рюкзак: шанс найти предмет после волны
var temp_attack_bonus: float = 0.0 # временная прибавка к скорости атаки (пьянка, серия)
var block_charges: int = 0          # осталось гашений в этой волне
var turret_count: int = 0
var comp_counts: Dictionary = {}   # пёс, голуби, мины, лампы, миномёты: ключ fx -> штук
var ghost_drunk_count: int = 0
var ghost_granny_count: int = 0
var _item_stats: Dictionary[StringName, float] = {}
var _coin_remainder: float = 0.0
var ink_percent: float = 0.0          # фишки героев (Balance.CHARACTERS fx)
var steal_percent: float = 0.0
var salary: float = 0.0
var clean_heal_every: int = 0
var hype_per: float = 0.0
var pies: float = 0.0
var rush: float = 0.0
var regen_bonus: float = 0.0
var post_bonus: float = 0.0
var xp_bonus: float = 0.0
var trick_bonus: float = 0.0
var nine_lives: bool = false          # Н18 кот: 9 ХП, любой удар - ровно минус жизнь
var trick_left: float = 0.0
var slime_touch: float = 0.0
var class_extra: Dictionary = {}     # +оружий класса в наборах от предметов (set_<класс>)
var hp_drain: float = 0.0            # проклятье: ХП утекает (раз в Balance.CURSED_HP_DRAIN_SEC)
var enemy_haste: float = 0.0         # проклятье: враги быстрее, %
var dash_hp_cost: float = 0.0        # проклятье: рывок стоит ХП
var no_regen: bool = false           # проклятье: реген не работает
var hit_source: StringName = &""     # кто сейчас бьёт (оружие/питомцы/шипы) - для статистики урона
var damage_by_source: Dictionary = {}  # источник -> нанесённый урон за забег
var damage_this_wave: Dictionary = {}
var hp_history: Array[float] = []     # доля ХП раз в секунду боя (график на экране итога)
var hp_wave_marks: Array[int] = []    # индексы hp_history, где началась волна
var wind: Vector2 = Vector2.ZERO     # снос героя ветром (модификатор волны)
var forced_pile: bool = false
var last_bet_result: int = 0          # 1 выиграл пари, -1 проиграл, 0 не спорил (для Ларька)        # гадалка: на следующей волне куча точно будет
var active_bet: Dictionary = {}       # пари на текущую волну (WaveEvent): kind, stake, ...
var piles_this_run: int = 0          # сколько куч-лотерей появилось за забег (макс Balance.PILE_MAX_PER_RUN)
var roulette_pending: bool = false   # вступил в кучу: перед следующей волной крутим рулетку
var pending_mod: StringName = &""     # что выпало на рулетке (станет wave_mod следующей волны)
var season: StringName = &""   # погода текущей волны (Balance.SEASONS) или пусто
var last_season: StringName = &""
var wave_mod: StringName = &""      # модификатор текущей волны (Balance.WAVE_MODS) или пусто
var wave_damage_taken: float = 0.0   # урон за текущую волну (чистая волна = 0)
var last_clean_bonus: int = 0        # бонус за чистую прошлую волну (для Ларька)
var last_leftover_percent: int = 0
var clean_waves: int = 0             # чистых волн за забег (статистика, ачивки)
var nohit_sec: float = 0.0           # серия без урона
var streak_tier: int = 0
var best_streak_sec: float = 0.0
var kill_chain: int = 0              # убийства подряд за KILL_CHAIN_WINDOW (надписи на экране)
var kill_chain_left: float = 0.0
var pending_prizes: Array[String] = []
var resume_data: Dictionary = {}       # снимок забега из user://run_save.json, применится в reset_run
var resume_wave: int = 0               # волна, после которой снят снимок (WaveManager начнёт со следующей)
var shop_offers: Array[Dictionary] = []  # витрина Ларька (замороженные переходят на след. волну)


func rush_left() -> float:
	if rush <= 0.0 or wave <= 0 or not run_active or wave_time_left <= 0.0:
		return 0.0
	return maxf(Balance.HERO_RUSH_SEC - (WaveRules.duration_sec(wave) - wave_time_left), 0.0)


func _ready() -> void:
	EventBus.run_won.connect(clear_saved_run)
	EventBus.enemy_died.connect(_on_enemy_died)
	EventBus.player_died.connect(_on_player_died)
	EventBus.xp_collected.connect(_on_xp_collected)
	EventBus.weapons_changed.connect(_recompute_perk_stats)
	EventBus.weapons_changed.connect(_check_evolutions)
	EventBus.items_changed.connect(_check_evolutions)
	EventBus.player_hit.connect(_on_player_hit)
	EventBus.dash_used.connect(func(_at: Vector2) -> void:
		if not active_bet.is_empty():
			active_bet["dashes"] = int(active_bet["dashes"]) + 1)
	EventBus.wave_ended.connect(_settle_bet)
	EventBus.wave_started.connect(func(_w: int) -> void:
		card_discount = 0.0   # скидка карты - только на один Ларёк
		shop_spent = 0
		truck_kills = 0
		wave_damage_taken = 0.0
		damage_this_wave = {}
		wave_hit_coins = 0
		kill_chain = 0
		kill_chain_left = 0.0
		last_leftover_percent = 0
		hp_wave_marks.append(hp_history.size())
		save_run())
	EventBus.wave_ended.connect(_on_wave_ended_clean)   # бонусы наборов зависят от оружия в слотах


## Сбросить состояние перед новым забегом.
func reset_run() -> void:
	pending_prizes.clear()
	max_hp = Balance.PLAYER_MAX_HP
	hp = max_hp
	xp = 0
	xp_to_next = xp_needed(1)
	level = 1
	coins = 0
	kills = 0
	wave = 0
	wave_time_left = 0.0
	wave_kind = &"normal"
	wave_note = ""
	special_waves = {}
	time = 0.0
	run_active = true
	last_damage_source = &""
	perk_stacks.clear()
	stat_totals.clear()
	items.clear()
	block_charges = 0
	temp_attack_bonus = 0.0
	run_coins_earned = 0
	_coin_remainder = 0.0
	wave_damage_taken = 0.0
	wave_mod = &""
	piles_this_run = 0
	forced_pile = false
	active_bet = {}
	roulette_pending = false
	pending_mod = &""
	lottery_tickets = 0
	last_tickets.clear()
	card_spent = 0
	card_stamps = 0
	card_ready = false
	card_discount = 0.0
	free_rerolls = 0
	run_spent = 0
	shop_spent = 0
	max_shop_spent = 0
	truck_kills = 0
	dog_found_run = false
	endless = mode == &"endless"   # Н32: бесконечная помойка с самого начала
	if daily:
		seed(daily_seed)
	elif seed_word != "":
		seed(seed_word.hash())
	season = &""
	EnemyDirector.reset_run()
	if resume_data.is_empty():
		light_rig = ""
	damage_by_source = {}
	damage_this_wave = {}
	hp_history.clear()
	hp_wave_marks.clear()
	hit_source = &""
	last_clean_bonus = 0
	last_leftover_percent = 0
	clean_waves = 0
	nohit_sec = 0.0
	streak_tier = 0
	best_streak_sec = 0.0
	kill_chain = 0
	kill_chain_left = 0.0
	weapons.clear()
	shop_offers.clear()
	reroll_count = 0
	var start_weapon: StringName = Balance.CHARACTERS[character]["weapon"]
	if start_weapon != &"":
		weapons.append({"id": start_weapon, "tier": 1})
	if mode == &"closed":   # Н33: Ларька нет - обувь (рывок) выдают сразу
		items[ItemLibrary.SHOES] = ItemLibrary.shoes_max()
	var resumed_hp: float = _apply_resume_data()
	_recompute_perk_stats()
	if resumed_hp > 0.0:
		hp = minf(resumed_hp, max_hp)
	EventBus.run_started.emit()


func get_perk_stacks(perk_id: StringName) -> int:
	return perk_stacks.get(perk_id, 0)


## Применить выбранный перк (+1 стак) и пересчитать статы.
func apply_perk(perk_id: StringName) -> void:
	if perk_id in PerkLibrary.WEAPON_PERKS:
		add_weapon(StringName(String(perk_id).trim_prefix("w_")))
		return
	perk_stacks[perk_id] = get_perk_stacks(perk_id) + 1
	_recompute_perk_stats()
	EventBus.perk_chosen.emit(perk_id)


## Добавить оружие в свободный слот. false — слоты заняты.
func add_weapon(weapon_id: StringName, tier: int = 1) -> bool:
	if weapons.size() >= Balance.WEAPON_SLOTS:
		return false
	weapons.append({"id": weapon_id, "tier": tier})
	EventBus.weapons_changed.emit()
	EventBus.perk_chosen.emit(StringName("w_" + String(weapon_id)))
	return true


## Слот с таким же оружием и тиром (для скрещивания при полных слотах), -1 если нет.
func find_weapon(weapon_id: StringName, tier: int) -> int:
	if tier >= 4:
		return -1
	for i: int in weapons.size():
		if weapons[i]["id"] == weapon_id and weapons[i]["tier"] == tier:
			return i
	return -1


## Другой слот с тем же оружием и тиром, чтобы скрестить со слотом `index`; -1 если нет.
func find_merge_partner(index: int) -> int:
	var w: Dictionary = weapons[index]
	if w["tier"] >= 4:
		return -1
	for i: int in weapons.size():
		if i != index and weapons[i]["id"] == w["id"] and weapons[i]["tier"] == w["tier"]:
			return i
	return -1


## Скрестить слот `index` с парой: остаётся одно оружие тиром выше.
func merge_weapons(index: int) -> bool:
	var partner: int = find_merge_partner(index)
	if partner < 0:
		return false
	weapons[index]["tier"] += 1
	weapons.remove_at(partner)
	EventBus.weapons_changed.emit()
	return true


func weapon_recycle_value(index: int) -> int:
	var w: Dictionary = weapons[index]
	var base: float = Balance.WEAPON_PRICE.get(w["id"], 10)
	return maxi(roundi(base * Balance.SHOP_PRICE_TIER_MULT[w["tier"] - 1] * Balance.RECYCLE_FRACTION), 1)


## Сдать оружие: вернуть часть говна. Последнее оружие сдать нельзя.
func recycle_weapon(index: int) -> int:
	if weapons.size() <= 1:
		return 0
	var value: int = weapon_recycle_value(index)
	coins += value
	weapons.remove_at(index)
	EventBus.weapons_changed.emit()
	return value


## Два куска комбо у героя: забираем по одному и выдаём комбо-предмет. Пусто - комбо нет.
func _try_combo(item_id: StringName) -> StringName:
	for combo_id: StringName in Balance.ITEM_COMBOS:
		var parts: Array = Balance.ITEM_COMBOS[combo_id]
		if item_id in parts and item_count(combo_id) == 0 and item_count(parts[0]) > 0 and item_count(parts[1]) > 0:
			for part: StringName in parts:
				items[part] = item_count(part) - 1
				if items[part] <= 0:
					items.erase(part)
			items[combo_id] = 1
			Profile.found_combo(combo_id)
			return combo_id
	return &""


## Применить карточку стата нужного тира.
func apply_stat(stat_id: StringName, tier: int) -> void:
	var value: float = Balance.STAT_VALUES[stat_id][tier - 1]
	stat_totals[stat_id] = stat_totals.get(stat_id, 0.0) + value
	_recompute_perk_stats()
	EventBus.perk_chosen.emit(StringName("stat_" + String(stat_id)))


func stat_total(stat_id: StringName) -> float:
	return stat_totals.get(stat_id, 0.0) + _item_stats.get(stat_id, 0.0)


func item_count(item_id: StringName) -> int:
	return items.get(item_id, 0)


## Положить предмет в рюкзак (+1 штука) и пересчитать статы.
func add_item(item_id: StringName) -> void:
	items[item_id] = item_count(item_id) + 1
	Profile.stat_add(StringName("found_" + String(item_id)), 1)   # книга-коллекция на кладбище
	var combo: StringName = _try_combo(item_id)
	if combo != &"":
		EventBus.item_combo.emit(combo)
	_recompute_perk_stats()
	EventBus.perk_chosen.emit(StringName("item_" + String(item_id)))
	EventBus.items_changed.emit()


func _recompute_items() -> void:
	_item_stats.clear()
	var fx: Dictionary[StringName, float] = {}
	for item_id: StringName in items:
		var count: int = items[item_id]
		var data: Dictionary = Balance.ITEMS[item_id]
		for stat_id: StringName in data.get("mods", {}):
			_item_stats[stat_id] = _item_stats.get(stat_id, 0.0) + data["mods"][stat_id] * count
		for key: StringName in data.get("fx", {}):
			fx[key] = fx.get(key, 0.0) + data["fx"][key] * count
	var hero: Dictionary = Balance.CHARACTERS[character]
	for stat_id: StringName in hero.get("mods", {}):
		_item_stats[stat_id] = _item_stats.get(stat_id, 0.0) + hero["mods"][stat_id]
	for key: StringName in hero.get("fx", {}):
		fx[key] = fx.get(key, 0.0) + hero["fx"][key]
	var counts: Dictionary = WeaponLibrary.class_counts(weapons)   # бонусы наборов оружия по классам
	class_extra = {}
	for key: StringName in fx:   # предметы-синергии: «+1 к набору»
		if String(key).begins_with("set_"):
			var cls: StringName = StringName(String(key).trim_prefix("set_"))
			class_extra[cls] = roundi(fx[key])
			if counts.has(cls) or fx[key] > 0.0:
				counts[cls] = counts.get(cls, 0) + roundi(fx[key])
	for class_id: StringName in counts:
		var bonus: Dictionary = WeaponLibrary.set_bonus(class_id, counts[class_id])
		for stat_id: StringName in bonus.get("mods", {}):
			_item_stats[stat_id] = _item_stats.get(stat_id, 0.0) + bonus["mods"][stat_id]
		for key: StringName in bonus.get("fx", {}):
			fx[key] = fx.get(key, 0.0) + bonus["fx"][key]
	var crown: float = minf(fx.get(&"crown", 0.0), 60.0)
	if crown > 0.0:
		for stat_id: StringName in _item_stats.keys():
			if _item_stats[stat_id] > 0.0:
				_item_stats[stat_id] *= 1.0 + crown / 100.0
	coin_bonus = minf(fx.get(&"coin_bonus", 0.0) / 100.0, Balance.COIN_BONUS_MAX)
	repel_percent = minf(fx.get(&"repel", 0.0), Balance.ITEM_REPEL_MAX_PERCENT)
	thorns_damage = fx.get(&"thorns", 0.0)
	explode_percent = minf(fx.get(&"explode", 0.0), 75.0)
	lifesteal_percent = minf(fx.get(&"lifesteal", 0.0), 60.0)
	discount_percent = minf(fx.get(&"discount", 0.0), 60.0)
	pet_count = mini(roundi(fx.get(&"pets", 0.0)), Balance.COMPANION_CAPS[&"pets"])   # пределы: иначе экран тонет в крысах и псах
	burn_percent = minf(fx.get(&"burn", 0.0), 75.0)
	bash_percent = minf(fx.get(&"bash", 0.0), 60.0)
	crit_coin_percent = minf(fx.get(&"crit_coin", 0.0), 100.0)
	block_count = roundi(fx.get(&"block", 0.0))
	still_regen = fx.get(&"still_regen", 0.0)
	drunk_percent = minf(fx.get(&"drunk", 0.0), 40.0)
	combo_percent = fx.get(&"combo", 0.0)
	slow_field_count = roundi(fx.get(&"slow_field", 0.0))
	stash_percent = minf(fx.get(&"stash", 0.0), 80.0)
	turret_count = mini(roundi(fx.get(&"turrets", 0.0)), Balance.COMPANION_CAPS[&"turrets"])
	comp_counts = {}
	for comp_key: StringName in [&"dogs", &"pigeons", &"mines", &"lamps", &"mortars"]:
		comp_counts[comp_key] = mini(roundi(fx.get(comp_key, 0.0)), Balance.COMPANION_CAPS[comp_key])
	ghost_drunk_count = mini(roundi(fx.get(&"ghost_drunk", 0.0)), Balance.COMPANION_CAPS[&"ghost_drunk"])
	hp_drain = fx.get(&"hp_drain", 0.0)
	ink_percent = fx.get(&"ink", 0.0)
	steal_percent = fx.get(&"steal", 0.0)
	salary = fx.get(&"salary", 0.0)
	clean_heal_every = roundi(fx.get(&"clean_heal", 0.0))
	hype_per = fx.get(&"hype", 0.0)
	pies = fx.get(&"pies", 0.0)
	rush = fx.get(&"rush", 0.0)
	regen_bonus = fx.get(&"regen_mult", 0.0)
	post_bonus = fx.get(&"post", 0.0)
	xp_bonus = fx.get(&"xp_bonus", 0.0)
	trick_bonus = fx.get(&"trick", 0.0)
	nine_lives = fx.get(&"nine_lives", 0.0) > 0.0
	slime_touch = fx.get(&"slime_touch", 0.0)
	enemy_haste = fx.get(&"enemy_haste", 0.0)
	dash_hp_cost = fx.get(&"dash_cost", 0.0)
	no_regen = fx.get(&"no_regen", 0.0) > 0.0
	ghost_granny_count = roundi(fx.get(&"ghost_granny", 0.0))


## Урон выстрела с учётом статов, перков и крита.
## Ступень серии убийств (0 - нет): индекс последней достигнутой строки KILL_CHAIN_TIERS + 1.
func chain_tier() -> int:
	var tier: int = 0
	for i: int in Balance.KILL_CHAIN_TIERS.size():
		if kill_chain >= int(Balance.KILL_CHAIN_TIERS[i][0]):
			tier = i + 1
	return tier


func chain_value(column: int) -> float:
	var tier: int = chain_tier()
	return float(Balance.KILL_CHAIN_TIERS[tier - 1][column]) if tier > 0 else 0.0


var wave_progress: float = 0.0   # доля пройденного времени волны 0..1 (усложнение внутри волны)


func roll_damage(base: float) -> float:
	var result: float = floorf(base * (1.0 + chain_value(1)) * projectile_damage_mult * damage_mult * WaveRules.mod_f("player_damage", 1.0) * hero_damage_mult() * 100.0) / 100.0
	if randf() * 100.0 < crit_percent:
		result = floorf(result * Balance.CRIT_DAMAGE_MULT * 100.0) / 100.0 + CRIT_MARK
		if randf() * 100.0 < crit_coin_percent:
			hit_coin()
	return result


## Говно за попадание (крит-зуб, ворюга): не больше HIT_COINS_* за волну, иначе скорострельность = бесконечные деньги.
func hit_coin() -> void:
	if wave_hit_coins >= Balance.HIT_COINS_WAVE_BASE + Balance.HIT_COINS_PER_WAVE * wave:
		return
	wave_hit_coins += 1
	coins += 1
	run_coins_earned += 1


## Крит помечается микроскопической добавкой к урону — по ней враг красит цифру.
const CRIT_MARK: float = 0.00037


static func is_crit_damage(damage: float) -> bool:
	var rest: float = fposmod(damage, 0.01)
	return rest > 0.0003 and rest < 0.00044


## Фишки героев на урон: хайп блогера, пост Саныча, трюк скейтера.
func hero_damage_mult() -> float:
	var mult: float = 1.0
	if hype_per > 0.0:
		mult += minf(floorf(kills / hype_per), Balance.HERO_HYPE_MAX) / 100.0
	if post_bonus > 0.0 and still_sec >= Balance.HERO_POST_SEC:
		mult += post_bonus / 100.0
	if trick_bonus > 0.0 and trick_left > 0.0:
		mult += trick_bonus / 100.0
	return mult


func cooldown_for(base_sec: float) -> float:
	return base_sec / ((attack_speed_mult + temp_attack_bonus) * WaveRules.mod_f("attack_speed", 1.0))


func _recompute_perk_stats() -> void:
	_recompute_items()
	var speed: int = get_perk_stacks(PerkLibrary.SPEED)
	var goblin: int = get_perk_stacks(PerkLibrary.LOOT_GOBLIN)
	var shots: int = get_perk_stacks(PerkLibrary.DOUBLE_SHOT)
	var regen: int = get_perk_stacks(PerkLibrary.REGEN)
	move_speed_mult = (1.0 + Balance.PERK_SPEED_BONUS * speed + stat_total(&"speed") / 100.0) * pow(Balance.PERK_LOOT_GOBLIN_MOVE_SPEED_MULT, goblin) * WaveRules.season_f("player_speed")
	move_speed_mult = maxf(move_speed_mult, Balance.MOVE_SPEED_MIN_MULT)   # с -106% герой стоял колом и не мог дойти до ворот
	pickup_radius_mult = 1.0 + (Balance.PERK_LOOT_GOBLIN_PICKUP_RADIUS_MULT - 1.0) * goblin + stat_total(&"pickup") / 100.0
	damage_mult = 1.0 + stat_total(&"damage") / 100.0
	attack_speed_mult = 1.0 + stat_total(&"attack_speed") / 100.0
	armor = stat_total(&"armor")
	dodge_percent = minf(stat_total(&"dodge"), Balance.DODGE_MAX_PERCENT)
	crit_percent = minf(stat_total(&"crit"), Balance.CRIT_MAX_PERCENT)
	bonus_max_hp = stat_total(&"max_hp")
	extra_projectiles = Balance.PERK_DOUBLE_SHOT_EXTRA_PROJECTILES * shots
	projectile_damage_mult = pow(Balance.PERK_DOUBLE_SHOT_DAMAGE_MULT, shots)
	regen_hp = 0.0 if no_regen else (Balance.PERK_REGEN_HP * regen + Balance.REGEN_HP_PER_POINT * stat_total(&"regen")) * (1.0 + regen_bonus / 100.0)


func _process(delta: float) -> void:
	if kill_chain_left <= 0.0:
		return
	kill_chain_left -= delta
	if kill_chain_left <= 0.0:
		kill_chain = 0


func _on_enemy_died(enemy_id: StringName, position: Vector2) -> void:
	if Balance.ENEMIES.get(enemy_id, {}).get("neutral", false):
		return
	kills += 1
	kill_chain = kill_chain + 1 if kill_chain_left > 0.0 else 1
	kill_chain_left = Balance.KILL_CHAIN_WINDOW
	EventBus.kill_chain.emit(kill_chain, position)


## Очки забега (ежедневка, бесконечность): убийства + волны + чистые волны + победа.
func run_score(won: bool) -> int:
	return kills + wave * Balance.SCORE_PER_WAVE + clean_waves * Balance.SCORE_PER_CLEAN_WAVE + (Balance.SCORE_WIN if won or (endless and wave > Balance.WAVE_COUNT) else 0)


## Номер дня для ежедневки (ГГГГММДД).
static func today_seed() -> int:
	var d: Dictionary = Time.get_date_dict_from_system()
	return int(d["year"]) * 10000 + int(d["month"]) * 100 + int(d["day"])


## Урон врагу засчитываем источнику (выставляется прямо перед ударом).
func record_damage(amount: float) -> void:
	var src: StringName = hit_source if hit_source != &"" else &"other"
	damage_by_source[src] = damage_by_source.get(src, 0.0) + amount
	damage_this_wave[src] = damage_this_wave.get(src, 0.0) + amount
	hit_source = &""


## Серия без урона: тикает из игрока (только в бою), ступени из Balance.NOHIT_STREAK_TIERS.
func tick_streak(delta: float) -> void:
	nohit_sec += delta
	best_streak_sec = maxf(best_streak_sec, nohit_sec)
	var tier: int = 0
	for t: Array in Balance.NOHIT_STREAK_TIERS:
		if nohit_sec >= float(t[0]):
			tier += 1
	if tier != streak_tier:
		streak_tier = tier
		EventBus.streak_changed.emit(tier, streak_bonus(), false)


func streak_bonus() -> float:
	return 0.0 if streak_tier == 0 else float(Balance.NOHIT_STREAK_TIERS[streak_tier - 1][1])


## Эволюции: оружие IV тира + нужный предмет в рюкзаке -> тир 5 (Balance.WEAPON_EVOLUTIONS).
func _check_evolutions() -> void:
	for w: Dictionary in weapons:
		var evo: Dictionary = Balance.WEAPON_EVOLUTIONS.get(w["id"], {})
		if w["tier"] == 4 and not evo.is_empty() and item_count(evo["item"]) > 0:
			w["tier"] = 5
			EventBus.weapon_evolved.emit(w["id"])
			EventBus.weapons_changed.emit.call_deferred()


## Пари: проверяем в конце волны, на которую спорили.
func _settle_bet(_w: int) -> void:
	if active_bet.is_empty() or not run_active:
		return
	var won: bool = false
	match StringName(active_bet["kind"]):
		&"no_dash": won = int(active_bet["dashes"]) == 0
		&"kills": won = kills - int(active_bet["kills0"]) >= int(active_bet["kills"])
		&"few_hits": won = int(active_bet["hits"]) <= 3
		&"half_hp": won = hp >= max_hp * 0.5
	if won:
		coins += int(active_bet["stake"]) * Balance.BET_WIN_MULT
		var item: StringName = ItemLibrary.roll_free_item(wave)
		if item != &"":
			add_item(item)
	last_bet_result = 1 if won else -1
	active_bet = {}


func _on_player_hit(damage: float) -> void:
	if not active_bet.is_empty():
		active_bet["hits"] = int(active_bet["hits"]) + 1
	wave_damage_taken += damage
	var had: int = streak_tier
	nohit_sec = 0.0
	streak_tier = 0
	if kill_chain >= 10:
		EventBus.kill_chain_broken.emit(kill_chain)
	kill_chain = 0
	kill_chain_left = 0.0
	if had > 0:
		EventBus.streak_changed.emit(0, 0.0, true)


## Чистая волна: ни одного попадания - бонус говна (растёт с номером волны).
func _on_wave_ended_clean(wave_number: int) -> void:
	last_clean_bonus = 0
	if run_active and salary > 0.0:   # планктон: зарплата
		var pay: int = roundi(salary * wave_number)
		coins += pay
		run_coins_earned += pay
	if not run_active or wave_damage_taken > 0.0:
		return
	last_clean_bonus = Balance.CLEAN_WAVE_BONUS_BASE + Balance.CLEAN_WAVE_BONUS_PER_WAVE * wave_number
	coins += last_clean_bonus
	run_coins_earned += last_clean_bonus
	clean_waves += 1


## Сколько XP нужно, чтобы выйти с уровня `at_level` на следующий.
static func xp_needed(at_level: int) -> int:
	return ceili(Balance.XP_LEVEL_FACTOR * pow(at_level + 3, 2))


func _on_xp_collected(amount: int) -> void:
	if not run_active:
		return
	amount = roundi(amount * (1.0 + xp_bonus / 100.0)) if xp_bonus > 0.0 else amount
	amount = roundi(amount * WaveRules.season_f("xp"))
	xp += amount
	var late_k: float = clampf(1.0 - Balance.COIN_LATE_DECAY * float(maxi(wave - Balance.COIN_LATE_START, 0)), Balance.COIN_LATE_MIN, 1.0)
	_coin_remainder += float(amount) * Balance.COIN_PER_XP * late_k * (1.0 + coin_bonus + streak_bonus() + chain_value(2)) * WaveRules.mod_f("coin", 1.0) * WaveRules.season_f("coin")  # деньги — доля от опыта, копить придётся
	var whole: int = floori(_coin_remainder)
	coins += whole
	run_coins_earned += whole
	_coin_remainder -= float(whole)
	while xp >= xp_to_next:
		xp -= xp_to_next
		grant_level()


func grant_level() -> void:
	level += 1
	xp_to_next = xp_needed(level)
	EventBus.player_leveled_up.emit(level)


func _on_player_died() -> void:
	run_active = false
	clear_saved_run()
	EventBus.run_ended.emit()


## Н13: говно потрачено в Ларьке (покупка/реролл) - копим штампы карты «Помойка+».
func card_spend(amount: int) -> void:
	run_spent += amount
	shop_spent += amount
	max_shop_spent = maxi(max_shop_spent, shop_spent)
	if run_spent >= 1000:
		Achievements.unlock(&"spend_1000")
	if card_ready:
		return
	card_spent += amount
	while card_spent >= Balance.CARD_STAMP_COINS and card_stamps < Balance.CARD_STAMPS:
		card_spent -= Balance.CARD_STAMP_COINS
		card_stamps += 1
	if card_stamps >= Balance.CARD_STAMPS:
		card_ready = true


## Н13: открылся новый Ларёк. Заполненная карта даёт бесплатный реролл и скидку на этот Ларёк. true - сработала.
func card_open_shop() -> bool:
	card_discount = 0.0
	if not card_ready:
		return false
	card_ready = false
	card_stamps = 0
	card_spent = 0
	free_rerolls += 1
	card_discount = Balance.CARD_DISCOUNT
	Profile.stat_add(&"card_filled", 1)
	if Profile.stat(&"card_filled") >= 10:
		Achievements.unlock(&"card_10")
	return true


## Н12: стереть все купленные билеты. Возвращает строку итога для тоста Ларька ("" - билетов не было).
func scratch_tickets() -> String:
	last_tickets.clear()   # без этого итоги прошлого стирания показывались после КАЖДОЙ волны
	if lottery_tickets <= 0:
		return ""
	var won_coins: int = 0
	var won_items: Array[String] = []
	var jackpot: bool = false
	last_tickets.clear()
	for i: int in lottery_tickets:
		var r: float = randf()
		var odds: Array[float] = Balance.TICKET_ODDS
		if r < odds[0]:
			last_tickets.append({"kind": &"empty"})
			continue
		elif r < odds[0] + odds[1]:
			var small: int = randi_range(Balance.TICKET_SMALL.x, Balance.TICKET_SMALL.y)
			won_coins += small
			last_tickets.append({"kind": &"coins", "coins": small})
		elif r < odds[0] + odds[1] + odds[2]:
			var item: StringName = ItemLibrary.roll_free_item(wave)
			if item != &"":
				add_item(item)
				won_items.append(ItemLibrary.title(item))
				last_tickets.append({"kind": &"item", "item": item})
			else:
				last_tickets.append({"kind": &"empty"})
		else:
			won_coins += Balance.TICKET_JACKPOT
			jackpot = true
			last_tickets.append({"kind": &"jackpot", "coins": Balance.TICKET_JACKPOT})
	Profile.stat_add(&"tickets", lottery_tickets)
	if Profile.stat(&"tickets") >= 50:
		Achievements.unlock(&"tickets_50")
	lottery_tickets = 0
	coins += won_coins
	if jackpot:
		Achievements.unlock(&"ticket_jackpot")
		return TranslationServer.translate("ДЖЕКПОТ! +%d ГОВНА") % won_coins
	if won_coins == 0 and won_items.is_empty():
		return TranslationServer.translate("БИЛЕТЫ: ПУСТО. ВОНЬ И ВСЁ.")
	var parts: PackedStringArray = []
	if won_coins > 0:
		parts.append("+%d" % won_coins)
	parts.append_array(won_items)
	return TranslationServer.translate("БИЛЕТЫ: %s") % ", ".join(parts)


## Н33 «Ларёк закрыт»: подарок после волны (предмет, каждая 3-я - оружие). Возвращает подпись или "".
func closed_gift() -> String:
	if mode != &"closed":
		return ""
	if wave % Balance.CLOSED_WEAPON_EVERY == 0:
		var pool: Array[StringName] = []
		for perk_id: StringName in PerkLibrary.WEAPON_PERKS:
			pool.append(StringName(String(perk_id).trim_prefix("w_")))
		var id: StringName = pool[randi() % pool.size()]
		var tier: int = ShopLibrary.roll_tier(wave)
		if not add_weapon(id, tier):
			var same: int = find_weapon(id, tier)
			if same < 0:
				return ""
			weapons[same]["tier"] = mini(int(weapons[same]["tier"]) + 1, 4)
			EventBus.weapons_changed.emit()
		return TranslationServer.translate("НАХОДКА: %s") % PerkLibrary.title(StringName("w_" + String(id)))
	var item: StringName = ItemLibrary.roll_free_item(wave)
	if item == &"":
		return ""
	add_item(item)
	return TranslationServer.translate("НАХОДКА: %s") % ItemLibrary.title(item)


const SAVE_PATH: String = "user://run_save.json"
const _SAVE_FIELDS: Array[String] = ["wave", "coins", "xp", "xp_to_next", "level", "hp", "max_hp", "kills", "time", "run_coins_earned", "run_spent", "card_spent",
		"card_stamps", "card_ready", "free_rerolls", "piles_this_run", "clean_waves", "endless", "daily", "daily_seed", "seed_word", "light_rig", "danger"]


func has_saved_run() -> bool:
	return FileAccess.file_exists(SAVE_PATH)


func clear_saved_run() -> void:
	if has_saved_run():
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE_PATH))


## Автосохранение: в начале каждой волны (после Ларька), чтобы вылет не стирал забег.
func save_run() -> void:
	if wave < 2 or mode == &"duel" or not run_active:
		return
	var data: Dictionary = {"version": 1, "character": String(character), "mode": String(mode), "wave": wave - 1}
	for field: String in _SAVE_FIELDS:
		if field != "wave":
			data[field] = get(field)
	var perks: Dictionary = {}
	for id: StringName in perk_stacks:
		perks[String(id)] = perk_stacks[id]
	data["perk_stacks"] = perks
	var bag: Dictionary = {}
	for id: StringName in items:
		bag[String(id)] = items[id]
	data["items"] = bag
	var weapon_list: Array = []
	for w: Dictionary in weapons:
		weapon_list.append({"id": String(w["id"]), "tier": w["tier"]})
	data["weapons"] = weapon_list
	var specials: Dictionary = {}
	for w: Variant in special_waves:
		specials[str(w)] = String(special_waves[w])
	data["special_waves"] = specials
	var file: FileAccess = FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify(data))


## Подготовить продолжение из сохранения: герой, режим, сид; остальное применит reset_run. false - сохранения нет или оно битое.
func begin_resume() -> bool:
	if not has_saved_run():
		return false
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if typeof(parsed) != TYPE_DICTIONARY or not parsed.has("weapons") or not Balance.CHARACTERS.has(StringName(parsed.get("character", ""))):
		clear_saved_run()
		return false
	resume_data = parsed
	character = StringName(parsed["character"])
	mode = StringName(parsed.get("mode", ""))
	daily = bool(parsed.get("daily", false))
	daily_seed = int(parsed.get("daily_seed", 0))
	seed_word = String(parsed.get("seed_word", ""))
	light_rig = String(parsed.get("light_rig", ""))
	danger = int(parsed.get("danger", 0))
	return true


## Применить снимок поверх свежего reset_run. Возвращает сохранённое ХП (0 - продолжения нет).
func _apply_resume_data() -> float:
	if resume_data.is_empty():
		return 0.0
	var data: Dictionary = resume_data
	resume_data = {}
	for field: String in _SAVE_FIELDS:
		if data.has(field) and field != "hp":
			set(field, data[field])
	level = int(data.get("level", 1))
	xp = int(data.get("xp", 0))
	coins = int(data.get("coins", 0))
	perk_stacks.clear()
	for id: String in data.get("perk_stacks", {}):
		perk_stacks[StringName(id)] = int(data["perk_stacks"][id])
	items.clear()
	for id: String in data.get("items", {}):
		items[StringName(id)] = int(data["items"][id])
	weapons.clear()
	for w: Dictionary in data["weapons"]:
		weapons.append({"id": StringName(w["id"]), "tier": int(w["tier"])})
	special_waves = {}
	for w: String in data.get("special_waves", {}):
		special_waves[int(w)] = StringName(data["special_waves"][w])
	resume_wave = int(data["wave"])
	return maxf(float(data.get("hp", 1.0)), 1.0)
