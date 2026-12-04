class_name ModFacts
extends RefCounted

const PERCENT: Array = [["enemy_count", "ЧИСЛО ВРАГОВ"], ["enemy_speed", "СКОРОСТЬ ВРАГОВ"], ["enemy_hp", "ЗДОРОВЬЕ ВРАГОВ"],
		["enemy_damage", "УРОН ВРАГОВ"], ["enemy_size", "РАЗМЕР ВРАГОВ"], ["player_speed", "ТВОЯ СКОРОСТЬ"], ["player_damage", "ТВОЙ УРОН"],
		["attack_speed", "СКОРОСТЬ АТАКИ"], ["coin", "ГОВНА С ВРАГОВ"], ["pickup", "РАДИУС СБОРА"], ["time_scale", "СКОРОСТЬ ИГРЫ"]]
const SPAWNERS: Dictionary = {&"acid": "КАПЛИ ОСТАВЛЯЮТ ЛУЖИ. УРОН %d", &"truck": "МУСОРОВОЗ ПО ПОЛОСЕ. УРОН %d",
		&"lightning": "МОЛНИЯ ПО КРУГУ. УРОН %d, ВРАГАМ ВТРОЕ", &"slippers": "ТАПКИ ИЗ-ЗА КРАЯ. УРОН %d",
		&"pigeons": "СТАЯ БОМБИТ ПОЛОСУ ЛУЖАМИ", &"crates": "ЯЩИКИ: ДАВЯТ НА %d, ВНУТРИ ГОВНО",
		&"roaches": "ТАБУНЫ ТАРАКАНОВ ПО %d ШТУК", &"smoke": "ОБЛАКА ДЫМА ЗАКРЫВАЮТ ОБЗОР"}
const DEATHS: Dictionary = {&"puddle": "ЛУЖА ПОСЛЕ СМЕРТИ: ШАНС %d%%", &"explode": "ВЗРЫВ ПРИ СМЕРТИ. УРОН %d",
		&"revive": "МЁРТВЫЕ ВСТАЮТ: ШАНС %d%%", &"jackpot": "ДЖЕКПОТ В КАРМАНЕ: ШАНС %d%%"}
const OVERLAYS: Dictionary = {&"darkness": "ВИДНО ТОЛЬКО ВОКРУГ ТЕБЯ", &"disco": "МИГАЕТ ВЕСЬ ЭКРАН",
		&"sewer": "ЖИЖА ЗАЛИВАЕТ ПОЛ", &"hangover": "ЭКРАН ДВОИТСЯ"}
const FLAGS: Dictionary = {"ice": "СКОЛЬЗИШЬ: РАЗГОН И ТОРМОЖЕНИЕ ДОЛГИЕ", "wind": "ВЕТЕР СНОСИТ ТЕБЯ В СТОРОНУ"}


static func lines(mod: StringName, wave: int) -> PackedStringArray:
	var fx: Dictionary = Balance.WAVE_MOD_DATA[mod]["fx"]
	var found: PackedStringArray = []
	if fx.has("spawner"):
		found.append(_spawner(fx["spawner"], wave))
	if fx.has("on_death"):
		found.append(_death(fx["on_death"], wave))
	if fx.has("overlay"):
		found.append(TranslationServer.translate(OVERLAYS[fx["overlay"]]))
	for flag: String in FLAGS:
		if fx.has(flag):
			found.append(TranslationServer.translate(FLAGS[flag]))
	if fx.has("spread"):
		found.append(TranslationServer.translate("РАЗБРОС ВЫСТРЕЛОВ: %d ГРАДУСОВ") % roundi(fx["spread"]))
	if fx.has("spawn_near"):
		found.append(TranslationServer.translate("ВРАГИ ВЫЛЕЗАЮТ ВДВОЕ БЛИЖЕ"))
	for pair: Array in PERCENT:
		if fx.has(pair[0]):
			found.append("%s %+d%%" % [TranslationServer.translate(pair[1]), roundi((float(fx[pair[0]]) - 1.0) * 100.0)])
	return found


static func _spawner(kind: StringName, wave: int) -> String:
	var text: String = TranslationServer.translate(SPAWNERS[kind])
	var power: float = WaveRules.hazard_mult(wave)
	match kind:
		&"acid": return text % roundi(Balance.ACID_PUDDLE_DAMAGE * power)
		&"truck": return text % roundi(Balance.TRUCK_DAMAGE * power)
		&"lightning": return text % roundi(Balance.LIGHTNING_DAMAGE * power)
		&"slippers": return text % roundi(Balance.SLIPPER_DAMAGE * power)
		&"crates": return text % roundi(Balance.CRATE_DAMAGE * power)
		&"roaches": return text % Balance.ROACH_GROUP
		_: return text


static func _death(kind: StringName, wave: int) -> String:
	var text: String = TranslationServer.translate(DEATHS[kind])
	match kind:
		&"puddle": return text % roundi(Balance.DEATH_PUDDLE_CHANCE * 100.0)
		&"explode": return text % roundi(Balance.EXPLODE_ON_DEATH_DAMAGE * WaveRules.hazard_mult(wave))
		&"revive": return text % roundi(Balance.REVIVE_CHANCE * 100.0)
		_: return text % roundi(Balance.JACKPOT_CHANCE * 100.0)
