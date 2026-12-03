class_name ItemLibrary
extends RefCounted
## Каталог предметов Ларька: название, иконка, описание из модификаторов. Числа — в Balance.ITEMS.

const TEX: GDScript = preload("res://scripts/systems/tex.gd")
const _TITLES: Dictionary[StringName, String] = {
	&"lottery_ticket": "ГОВНОЛОТО", &"chef_apron": "ФАРТУК ПОВАРА", &"work_gloves": "РАБОЧИЕ ПЕРЧАТКИ", &"bottle_silencer": "ГЛУШИТЕЛЬ ИЗ БУТЫЛКИ",
	&"gas_can": "КАНИСТРА", &"week_socks": "НЕДЕЛЬНЫЕ НОСКИ", &"prison_tattoo": "НАКОЛКА «НЕ ЗАБУДУ»",
	&"pigeon_loft": "ГОЛУБЯТНЯ", &"dog_house": "СОБАЧЬЯ БУДКА",
	&"cursed_cigcase": "ПОРТСИГАР МЕРТВЕЦА", &"cursed_teeth": "ЧУЖИЕ ЗУБЫ", &"cursed_chain": "ЦЕПЬ АЛКАША",
	&"cursed_wallet": "КОШЕЛЁК С КЛАДБИЩА", &"cursed_voodoo": "КУКЛА ВУДУ", &"cursed_shawarma": "ШАУРМА ИЗ МУСОРКИ",
	&"cursed_mirror": "ОСКОЛОК ЗЕРКАЛА", &"cursed_rat_crown": "КОРОНА КРЫСИНОГО КОРОЛЯ",
	&"combo_smoke": "ЗАКУРИЛ", &"combo_rotten_lunch": "ПРОСРОЧЕННЫЙ ОБЕД", &"combo_stink_set": "КОМПЛЕКТ ВОНИ",
	&"combo_double_head": "ДВОЙНАЯ БАШКА", &"combo_golden_poop": "ЗОЛОТОЕ ГОВНО", &"combo_russian_winter": "РУССКАЯ ЗИМА",
	&"combo_dacha_defense": "ОБОРОНА ДАЧИ", &"combo_friendship": "ДРУЖБА НАРОДОВ",
	&"cigarette": "ОКУРОК",
	&"sandwich": "ТУХЛЫЙ СЭНДВИЧ",
	&"holey_sock": "ДЫРЯВЫЙ НОСОК",
	&"pot": "РЖАВАЯ КАСТРЮЛЯ",
	&"energy_can": "БАНКА ЭНЕРГЕТИКА",
	&"poop_wallet": "КОШЕЛЁК С ГОВНОМ",
	&"old_milk": "ТУХЛАЯ СГУЩЁНКА",
	&"nail_knuckles": "КАСТЕТ ИЗ ГВОЗДЕЙ",
	&"dirty_glasses": "ГРЯЗНЫЕ ОЧКИ",
	&"junk_magnet": "МАГНИТ С ПОМОЙКИ",
	&"stinky_pants": "ОБОСРАННЫЕ ШТАНЫ",
	&"foil_hat": "ШАПКА ИЗ ФОЛЬГИ",
	&"shawarma": "ТУХЛАЯ ШАУРМА",
	&"coupon": "ТАЛОН БОМЖА",
	&"barbed_wire": "КОЛЮЧКА",
	&"diarrhea": "ВЗРЫВНОЙ ПОНОС",
	&"bloody_rag": "КРОВАВАЯ ТРЯПКА",
	&"dead_rat": "КРЫСА-ПРИЯТЕЛЬ",
	&"bucket_turret": "ТУРЕЛЬ ИЗ ВЕДРА",
	&"ghost_drunk": "ДУХ ДРУГА-АЛКАША",
	&"ghost_granny": "ДУХ БАБКИ-ПОВИТУХИ",
	&"golden_toilet": "ЗОЛОТОЙ УНИТАЗ",
	&"bottle_cap": "КРЫШКА ОТ ПИВА",
	&"gum": "ЖВАЧКА С АСФАЛЬТА",
	&"ushanka": "УШАНКА БОМЖА",
	&"lighter": "ЗАЖИГАЛКА",
	&"plastic_bag": "ПАКЕТ ИЗ ПРОДМАГА",
	&"rubber_boot": "РЕЗИНОВЫЙ САПОГ",
	&"vodka": "БУТЫЛКА ПАЛЁНКИ",
	&"hot_dog": "ПРОТУХШИЙ ХОТ-ДОГ",
	&"binoculars": "БИНОКЛЬ ИЗ ТРУБ",
	&"scarf": "ШАРФ ИЗ ТРЯПЬЯ",
	&"skateboard": "ДОСКА С КОЛЁСАМИ",
	&"dried_fish": "ВЯЛЕНАЯ РЫБА",
	&"helmet": "КАСКА СТРОИТЕЛЯ",
	&"bandage": "ГРЯЗНЫЙ БИНТ",
	&"crowbar": "ЛОМ",
	&"gold_tooth": "ЗОЛОТОЙ ЗУБ",
	&"battery": "БАТАРЕЙКА ИЗ ПУЛЬТА",
	&"crown": "КОРОНА ИЗ КРЫШЕК",
	&"junk_backpack": "РЮКЗАК С ХЛАМОМ",
	&"bone_club": "ДУБИНА ИЗ БЕДРА",
	&"stray_dog": "ПЁС С ПОМОЙКИ",
	&"bomber_pigeon": "ГОЛУБЬ-БОМБАРДИР",
	&"bottle_mine": "МИНА ИЗ КРЫШЕК",
	&"stink_lamp": "ЛАМПА-ВОНЯЛКА",
	&"cart_mortar": "ТЕЛЕЖКА-МИНОМЁТ",
}
const _SLOTS: Dictionary[StringName, StringName] = {
	&"chef_apron": &"chest", &"work_gloves": &"chest", &"week_socks": &"back", &"prison_tattoo": &"chest", &"gas_can": &"back",
	&"combo_double_head": &"head", &"combo_russian_winter": &"head", &"cursed_rat_crown": &"head",
	&"cursed_mirror": &"face", &"combo_smoke": &"face", &"cursed_chain": &"chest", &"cursed_voodoo": &"chest",
	&"combo_stink_set": &"back", &"cursed_cigcase": &"chest",
	&"pot": &"head",
	&"foil_hat": &"head",
	&"golden_toilet": &"head",
	&"ushanka": &"head",
	&"helmet": &"head",
	&"crown": &"head",
	&"cigarette": &"face",
	&"dirty_glasses": &"face",
	&"gum": &"face",
	&"binoculars": &"face",
	&"dried_fish": &"face",
	&"gold_tooth": &"face",
	&"poop_wallet": &"chest",
	&"coupon": &"chest",
	&"barbed_wire": &"chest",
	&"bloody_rag": &"chest",
	&"bottle_cap": &"chest",
	&"scarf": &"chest",
	&"bandage": &"chest",
	&"stinky_pants": &"chest",
	&"energy_can": &"hand_l",
	&"old_milk": &"hand_l",
	&"vodka": &"hand_l",
	&"plastic_bag": &"hand_l",
	&"lighter": &"hand_l",
	&"sandwich": &"hand_r",
	&"nail_knuckles": &"hand_r",
	&"shawarma": &"hand_r",
	&"hot_dog": &"hand_r",
	&"crowbar": &"hand_r",
	&"bone_club": &"hand_r",
	&"holey_sock": &"feet",
	&"rubber_boot": &"feet",
	&"skateboard": &"feet",
	&"junk_magnet": &"back",
	&"diarrhea": &"back",
	&"battery": &"back",
	&"junk_backpack": &"back",
}
const _STAT_LABELS: Dictionary[StringName, String] = {
	&"max_hp": "МАКС. ХП", &"regen": "РЕГЕН", &"damage": "% УРОНА", &"attack_speed": "% СКОР. АТАКИ",
	&"speed": "% СКОРОСТИ", &"armor": "БРОНИ", &"dodge": "% УВОРОТА", &"pickup": "% ПОДБОРА", &"crit": "% КРИТА",
}
const _PERCENT_STATS: Array[StringName] = [&"damage", &"attack_speed", &"speed", &"dodge", &"pickup", &"crit"]


static func ids() -> Array[StringName]:
	var result: Array[StringName] = []
	for id: StringName in Balance.ITEMS:
		result.append(id)
	return result


static func title(item_id: StringName) -> String:
	if item_id == SHOES:
		return TranslationServer.translate(Balance.SHOES_NAMES.get(GameState.character, "ОБУВЬ"))
	return TranslationServer.translate(_TITLES[item_id])   # ключ перевода = русский текст (translations/ui.csv)


## Обувь героя = рывок (см. Balance.ITEMS dash_shoes).
const SHOES: StringName = &"dash_shoes"
## Н12: лотерейный билет (не в рюкзак).
const TICKET: StringName = &"lottery_ticket"


## Сколько пар обуви (зарядов рывка) может купить текущий герой.
static func shoes_max() -> int:
	return int(DashComponent.profile(GameState.character)["charges"])


## Ещё можно купить обувь (герой босой или есть место под вторую пару).
static func shoes_wanted() -> bool:
	return GameState.item_count(SHOES) < shoes_max()


static func is_cursed(item_id: StringName) -> bool:
	return Balance.ITEMS[item_id].get("cursed", false)


static func is_combo(item_id: StringName) -> bool:
	return Balance.ITEMS[item_id].get("combo", false)


## Комбо, которое можно собрать с этим предметом, если у героя уже есть второй кусок: id комбо или пусто.
static func combo_with_owned(item_id: StringName) -> StringName:
	for combo_id: StringName in Balance.ITEM_COMBOS:
		var parts: Array = Balance.ITEM_COMBOS[combo_id]
		if item_id in parts and GameState.item_count(combo_id) == 0:
			var other: StringName = parts[1] if parts[0] == item_id else parts[0]
			if GameState.item_count(other) > 0:
				return combo_id
	return &""


## Проклятые предметы, которые ещё можно взять.
static func cursed_pool() -> Array[StringName]:
	var result: Array[StringName] = []
	for id: StringName in Balance.ITEMS:
		if is_cursed(id) and not at_limit(id):
			result.append(id)
	return result


static func is_companion(item_id: StringName) -> bool:
	var fx: Dictionary = Balance.ITEMS[item_id].get("fx", {})
	return fx.has(&"pets") or fx.has(&"turrets") or fx.has(&"ghost_drunk") or fx.has(&"ghost_granny") or fx.has(&"dogs") or fx.has(&"pigeons") or fx.has(&"mines") or fx.has(&"lamps") or fx.has(&"mortars")


## Куда предмет крепится на герое (пусто — компаньоны, их видно и так).
static func slot(item_id: StringName) -> StringName:
	return _SLOTS.get(item_id, &"")


static func tier(item_id: StringName) -> int:
	return Balance.ITEMS[item_id]["tier"]


static func icon(item_id: StringName) -> Texture2D:
	if item_id == SHOES:
		var worn: Texture2D = ArtStyle.big_icon("item_shoes_%s" % GameState.character)
		return worn if worn != null else TEX.load_tex("res://assets/ui/item_shoes_%s.png" % GameState.character)
	var big: Texture2D = ArtStyle.big_icon("item_%s" % item_id)
	if big != null:
		return big
	return TEX.load_tex("res://assets/ui/item_%s.png" % item_id)


## Мелкая версия (16 px) для сеток, паузы и надетых на героя предметов.
## Иконка для интерфейса: в новом стиле крупная (её сжимает сам TextureRect с мипмапами - 16 px размывалась).
static func icon_ui(item_id: StringName) -> Texture2D:
	return icon(item_id) if ArtStyle.is_hd() else icon_small(item_id)


static func icon_small(item_id: StringName) -> Texture2D:
	if ArtStyle.is_hd():
		return icon(item_id)
	if item_id == SHOES:
		return TEX.load_tex("res://assets/ui/item_shoes_%s_s.png" % GameState.character)
	return TEX.load_tex("res://assets/ui/item_%s_s.png" % item_id)


static func max_count(item_id: StringName) -> int:
	if item_id == SHOES:
		return shoes_max()
	var limit: int = Balance.ITEMS[item_id]["limit"]
	if limit > 0:
		return limit
	if item_id == TICKET:
		return 0   # билетов сколько угодно
	return Balance.ITEM_LIMIT_COMPANION if is_companion(item_id) else Balance.ITEM_LIMIT_DEFAULT


static func at_limit(item_id: StringName) -> bool:
	var cap: int = max_count(item_id)
	return cap > 0 and GameState.item_count(item_id) >= cap


## Предметы тира `tier`, которые ещё можно взять.
static func pool(tier_value: int) -> Array[StringName]:
	var result: Array[StringName] = []
	for id: StringName in Balance.ITEMS:
		if id == SHOES or id == TICKET:
			continue   # обувь и билеты выкладывает Ларёк отдельно (ShopLibrary.fill_offers)
		if Balance.ITEMS[id]["tier"] == tier_value and not at_limit(id) and not is_cursed(id) and not is_combo(id):
			var weight: int = Balance.SHOP_COMPANION_WEIGHT if is_companion(id) else 1
			for i: int in weight:
				result.append(id)
	return result


## Случайный бесплатный предмет (тир растёт с волной) или пустой id, если брать нечего.
static func roll_free_item(wave_value: int) -> StringName:
	var rolled: int = ShopLibrary.roll_tier(wave_value)
	for t: int in range(rolled, 0, -1):
		var candidates: Array[StringName] = pool(t)
		if not candidates.is_empty():
			return candidates[randi() % candidates.size()]
	return &""


static func _sign(value: float) -> String:
	return "+" if value >= 0.0 else "-"


## Текст карточки: плюсы и минусы построчно, эффекты словами.
static func description(item_id: StringName) -> String:
	return describe(Balance.ITEMS[item_id])


static func class_line(item_id: StringName) -> String:
	var fx: Dictionary = Balance.ITEMS[item_id].get("fx", {})
	var counts: Dictionary = WeaponLibrary.class_counts(GameState.weapons, true)
	var parts: Array[String] = []
	for key: StringName in fx:
		if String(key).begins_with("set_"):
			var class_id: StringName = StringName(String(key).trim_prefix("set_"))
			if WeaponLibrary.CLASS_SHORT.has(class_id):
				parts.append(TranslationServer.translate("КЛАСС %s: У ТЕБЯ %d") % [WeaponLibrary.CLASS_SHORT[class_id], int(counts.get(class_id, 0))])
	return " ".join(parts)


## Строки плюсов/минусов и эффектов из записи с mods/fx (предмет или персонаж).
static func describe(data: Dictionary) -> String:
	var lines: Array[String] = []
	var mods: Dictionary = data.get("mods", {})
	for stat_id: StringName in mods:
		var value: float = mods[stat_id]
		var suffix: String = _STAT_LABELS[stat_id]
		if stat_id in _PERCENT_STATS:
			lines.append("%s%d%s" % [_sign(value), absi(roundi(value)), suffix])
		else:
			lines.append("%s%d %s" % [_sign(value), absi(roundi(value)), suffix])
	var fx: Dictionary = data.get("fx", {})
	for key: StringName in fx:
		var v: int = roundi(fx[key])
		match key:
			&"lottery":
				lines.append(TranslationServer.translate("СОТРЁШЬ В СЛЕДУЮЩЕМ ЛАРЬКЕ"))
				lines.append(TranslationServer.translate("45% ПУСТО, 40% 5-15, 13% ПРЕДМЕТ, 2% ДЖЕКПОТ 100"))
			&"dash":
				lines.append(TranslationServer.translate("+1 РЫВОК"))
				lines.append(TranslationServer.translate("БОСИКОМ НЕ РВАНЁШЬ" if GameState.item_count(SHOES) == 0 else "ВТОРОЙ ЗАРЯД"))
			&"coin_bonus":
				lines.append("+%d%% ГОВНА С ДРОПА" % v)
			&"repel":
				lines.append("%d%% ВРАГ ОТВАЛИВАЕТ ОТ ВОНИ" % v)
			&"thorns":
				lines.append("ВРАГИ РЯДОМ ПОЛУЧАЮТ %d УРОНА" % v)
			&"explode":
				lines.append("%d%% ВЗРЫВ ПРИ УБИЙСТВЕ" % v)
			&"lifesteal":
				lines.append("%d%% ХП ПРИ УБИЙСТВЕ" % v)
			&"pets":
				lines.append("+%d КРЫСА КУСАЕТ ВРАГОВ" % v)
			&"ghost_drunk":
				lines.append("+1 ПЬЯНЫЙ ДУХ КИДАЕТ БУТЫЛКИ")
			&"ghost_granny":
				lines.append("+1 БАБКА КИДАЕТ ТАПКИ, ИНОГДА ЛЕЧИТ")
			&"dogs":
				lines.append("+%d ПЁС РВЁТ ВРАГОВ" % v)
			&"pigeons":
				lines.append("+%d ГОЛУБЬ БОМБИТ ВРАГОВ ПОМЁТОМ" % v)
			&"mines":
				lines.append("+%d МИНЫ НА ВОЛНУ, БАБАХ ПО ПЛОЩАДИ" % v)
			&"lamps":
				lines.append("+%d ЛАМПА КОПТИТ И ТОРМОЗИТ ВРАГОВ" % v)
			&"mortars":
				lines.append("+%d МИНОМЁТ КИДАЕТ БАНКИ НА ВОЛНУ" % v)
			&"turrets":
				lines.append("+%d ТУРЕЛЬ НА ВОЛНУ" % v)
			&"burn":
				lines.append("%d%% ШАНС ПОДЖЕЧЬ ВРАГА" % v)
			&"bash":
				lines.append("%d%% ШАНС СИЛЬНО ОТБРОСИТЬ" % v)
			&"crit_coin":
				lines.append("%d%% +1 ГОВНО С КРИТА" % v)
			&"block":
				lines.append("ГАСИТ %d УДАР В НАЧАЛЕ ВОЛНЫ" % v)
			&"still_regen":
				lines.append("+%d ХП ЗА 2 СЕК, ПОКА СТОИШЬ" % v)
			&"drunk":
				lines.append("%d%% ШАНС ПЬЯНКИ ПОСЛЕ УБИЙСТВА: +30%% СКОР. АТАКИ 5 СЕК" % v)
			&"combo":
				lines.append("КАЖДОЕ УБИЙСТВО ПОДРЯД: +%d%% СКОР. АТАКИ" % v)
			&"slow_field":
				lines.append("ВРАГИ РЯДОМ ТОРМОЗЯТ, КОГДА БЕЖИШЬ")
			&"stash":
				lines.append("%d%% НАЙТИ ПРЕДМЕТ ПОСЛЕ ВОЛНЫ" % v)
			&"crown":
				lines.append("+%d%% КО ВСЕМ ПЛЮСАМ ПРЕДМЕТОВ" % v)
			&"discount":
				lines.append("-%d%% ЦЕН В ЛАРЬКЕ" % v)
			&"hp_drain":
				lines.append("-%d ХП КАЖДЫЕ %d СЕК. ТЛЕЕШЬ" % [v, roundi(Balance.CURSED_HP_DRAIN_SEC)])
			&"enemy_haste":
				lines.append("ВРАГИ НА %d%% БЫСТРЕЕ" % v)
			&"dash_cost":
				lines.append("КАЖДЫЙ РЫВОК СТОИТ %d ХП" % v)
			&"no_regen":
				lines.append("РЕГЕН НЕ РАБОТАЕТ ВООБЩЕ")
			&"set_kitchen", &"set_household", &"set_guns", &"set_fire", &"set_stinky", &"set_prison":
				lines.append("+%d К НАБОРУ %s" % [v, WeaponLibrary.class_title(StringName(String(key).trim_prefix("set_")))])
			&"ink":
				lines.append("%d%% ЗАЛИТЬ ВРАГА ЧЕРНИЛАМИ (ТОРМОЗИТ)" % v)
			&"steal":
				lines.append("%d%% СПЕРЕТЬ ГОВНО УДАРОМ" % v)
			&"salary":
				lines.append("ЗАРПЛАТА: %d ГОВНА x НОМЕР ВОЛНЫ" % v)
			&"nine_lives":
				lines.append(TranslationServer.translate("%d ЖИЗНЕЙ: УДАР = МИНУС ЖИЗНЬ") % v)
			&"clean_heal":
				lines.append("КАЖДЫЕ %d ГОВНИН +1 ХП" % v)
			&"hype":
				lines.append("ХАЙП: +1%% УРОНА ЗА %d УБИЙСТВ" % v)
			&"pies":
				lines.append("ПИРОЖКИ: +%d ХП В НАЧАЛЕ ВОЛНЫ" % v)
			&"rush":
				lines.append("+%d%% СКОРОСТИ ПЕРВЫЕ 5 СЕК ВОЛНЫ" % v)
			&"regen_mult":
				lines.append("РЕГЕН x2")
			&"post":
				lines.append("СТОИШЬ НА ПОСТУ: +%d%% УРОНА" % v)
			&"xp_bonus":
				lines.append("+%d%% ОПЫТА" % v)
			&"trick":
				lines.append("ПОСЛЕ РЫВКА +%d%% УРОНА 2 СЕК" % v)
			&"slime_touch":
				lines.append("ВРАГИ ВПЛОТНУЮ ВЯЗНУТ")
	return "\n".join(lines)
