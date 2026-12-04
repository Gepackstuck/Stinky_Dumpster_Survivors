extends RefCounted

const ORDER: Array[StringName] = [&"free", &"guns", &"melee", &"kitchen", &"household", &"fire", &"stinky", &"prison", &"tank", &"runner", &"crit", &"army", &"greed"]
const CLASSES: Array[StringName] = [&"guns", &"kitchen", &"household", &"fire", &"stinky", &"prison"]
const WEAPON_FIT: float = 14.0
const WEAPON_MISS: float = -9.0
const OFF_BUILD_KEEP: float = 0.55
const STATS: Dictionary = {
	&"tank": {&"max_hp": 2.2, &"armor": 2.2, &"regen": 1.8, &"damage": 0.8, &"speed": 0.7},
	&"runner": {&"speed": 2.6, &"dodge": 2.2, &"attack_speed": 1.4, &"armor": 0.7},
	&"crit": {&"crit": 2.8, &"damage": 1.3, &"attack_speed": 1.1},
	&"army": {&"max_hp": 1.2, &"armor": 1.2},
	&"greed": {&"pickup": 3.0, &"speed": 1.3},
	&"melee": {&"armor": 1.6, &"max_hp": 1.5, &"speed": 1.2},
	&"guns": {&"crit": 1.5, &"attack_speed": 1.3},
	&"fire": {&"attack_speed": 1.3, &"damage": 1.2},
}
const FX: Dictionary = {
	&"tank": {&"lifesteal": 9.0, &"thorns": 6.0, &"block": 8.0, &"still_regen": 5.0},
	&"crit": {&"crit_coin": 8.0, &"crown": 6.0},
	&"army": {&"pets": 12.0, &"turrets": 12.0, &"dogs": 12.0, &"pigeons": 12.0, &"mines": 10.0, &"lamps": 10.0, &"mortars": 10.0, &"ghost_granny": 12.0, &"ghost_drunk": 12.0},
	&"greed": {&"coin_bonus": 16.0, &"discount": 14.0, &"stash": 10.0, &"lottery": 4.0},
	&"fire": {&"burn": 8.0, &"set_fire": 10.0},
	&"guns": {&"set_guns": 10.0},
	&"kitchen": {&"set_kitchen": 10.0},
	&"household": {&"set_household": 10.0},
	&"stinky": {&"set_stinky": 10.0, &"repel": 5.0},
	&"prison": {&"set_prison": 10.0, &"lifesteal": 6.0},
}


static func fits(build: StringName, weapon: StringName) -> bool:
	if build == &"melee":
		return Balance.MEAT_WEAPONS.has(weapon)
	if CLASSES.has(build):
		return WeaponLibrary.classes(weapon).has(build)
	return true


static func picks_weapons(build: StringName) -> bool:
	return build == &"melee" or CLASSES.has(build)


static func weapon_bonus(build: StringName, weapon: StringName) -> float:
	if not picks_weapons(build):
		return 0.0
	return WEAPON_FIT if fits(build, weapon) else WEAPON_MISS


static func keep_value(build: StringName, weapon: StringName) -> float:
	return 1.0 if fits(build, weapon) else OFF_BUILD_KEEP


static func stat_mult(build: StringName, stat: StringName) -> float:
	return float(STATS.get(build, {}).get(stat, 1.0))


static func item_bonus(build: StringName, item: StringName) -> float:
	var data: Dictionary = Balance.ITEMS.get(item, {})
	var mods: Dictionary = data.get("mods", {})
	var score: float = mods.keys().reduce(func(sum: float, stat: StringName) -> float:
		return sum + float(mods[stat]) * (stat_mult(build, stat) - 1.0) * 0.35
	, 0.0)
	var fx: Dictionary = data.get("fx", {})
	var wanted: Dictionary = FX.get(build, {})
	return fx.keys().reduce(func(sum: float, key: StringName) -> float:
		return sum + float(wanted.get(key, 0.0))
	, score)
