extends RefCounted

const DEFAULTS: Dictionary = {
	"cb_damage": 4.4, "cb_attack_speed": 3.0, "cb_crit": 1.4, "cb_max_hp": 3.0, "cb_armor": 2.6, "cb_regen": 2.0, "cb_dodge": 2.2, "cb_speed": 2.0, "cb_pickup": 1.4, "cb_other": 1.0,
	"cr_attack_speed_ranged": 0.9, "cr_attack_speed_fire": 0.4, "cr_crit_pellet": 2.6, "cr_crit_ranged": 0.8,
	"cs_max_hp": 2.6, "cs_armor": 3.0, "cs_regen": 1.6, "cs_dodge": 1.2, "cr_speed_melee": 0.6, "cs_pickup": -0.6,
	"card_tier_k": 0.4, "safety_w9": 0.15, "safety_w12": 0.15,
	"wp_base": 8.0, "wp_power": 0.5, "wp_merge": 10.0, "wp_set": 3.0, "wp_fit": 14.0, "wp_miss": -9.0, "wp_swap_mult": 1.4, "wp_swap_gain": 0.4, "wp_weak_skip": 0.9, "wp_keep_off": 0.55,
	"it_base": 3.0, "it_tier": 2.5, "it_mod_pos": 0.35, "it_mod_neg": 0.45, "it_safety_stat": 2.4, "it_companion": 5.0, "it_companion_per": 2.0,
	"it_lifesteal": 4.0, "it_lifesteal_safety": 2.4, "it_thorn": 4.5, "it_still": 3.0, "it_still_safety": 2.0, "it_coin": 3.0, "it_crit_coin": 3.0,
	"it_neg": -6.0, "it_evo": 25.0, "it_curse": -4.0, "it_build_scale": 1.0, "it_shoes": 60.0,
	"rr_below": 9.0, "rr_reserve": 18.0, "rr_wave": 3.0, "rr_cap": 12.0, "rr_min_wave": 2.0, "lock_min": 9.0,
	"bw_free": 1.0, "bw_guns": 1.0, "bw_melee": 1.0, "bw_kitchen": 1.0, "bw_household": 1.0, "bw_fire": 1.0, "bw_stinky": 1.0, "bw_prison": 1.0,
	"bw_tank": 1.0, "bw_runner": 1.0, "bw_crit": 1.0, "bw_army": 1.0, "bw_greed": 1.0,
}
const STAT_IDS: Array[StringName] = [&"damage", &"attack_speed", &"crit", &"max_hp", &"armor", &"regen", &"dodge", &"speed", &"pickup"]

var params: Dictionary = {}
const NET_IN: int = 20
const NET_HIDDEN: int = 8
const NET_SCALE: float = 6.0

var net: Array[float] = []
var items: Dictionary = {}
var weapons: Dictionary = {}
var explore: float = 0.0
var _noise: Dictionary = {}
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func load_file(path: String) -> void:
	params = DEFAULTS.duplicate()
	if not FileAccess.file_exists(path):
		return
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		return
	var loaded: Dictionary = data.get("params", {})
	for key: String in loaded:
		if params.has(key):
			params[key] = float(loaded[key])
	var raw_net: Array = data.get("net", [])
	net.clear()
	if raw_net.size() == NET_IN * NET_HIDDEN + NET_HIDDEN * 2 + 1:
		for v: Variant in raw_net:
			net.append(float(v))
	items = data.get("items", {})
	weapons = data.get("weapons", {})


func start_run(seed_value: int) -> void:
	_noise.clear()
	_rng.seed = seed_value


func rand_index(count: int) -> int:
	return _rng.randi() % maxi(count, 1)


func rand_unit() -> float:
	return _rng.randf()


func p(key: String) -> float:
	return float(params.get(key, DEFAULTS.get(key, 0.0)))


func _jitter(kind: String, id: StringName) -> float:
	if explore <= 0.0:
		return 0.0
	var key: String = kind + String(id)
	if not _noise.has(key):
		_noise[key] = _rng.randfn(0.0, explore)
	return float(_noise[key])


func noise_report() -> Dictionary:
	var out: Dictionary = {"items": {}, "weapons": {}}
	for key: String in _noise:
		var group: String = "items" if key.begins_with("i") else "weapons"
		out[group][key.substr(1)] = snappedf(float(_noise[key]), 0.001)
	return out


func net_score(features: Array[float]) -> float:
	if net.is_empty():
		return 0.0
	var out: float = net[NET_IN * NET_HIDDEN + NET_HIDDEN * 2]
	for h: int in NET_HIDDEN:
		var acc: float = net[NET_IN * NET_HIDDEN + h]
		for i: int in NET_IN:
			acc += net[h * NET_IN + i] * features[i]
		out += net[NET_IN * NET_HIDDEN + NET_HIDDEN + h] * tanh(acc)
	return out * NET_SCALE


func item_bias(id: StringName) -> float:
	return float(items.get(String(id), 0.0)) + _jitter("i", id)


func weapon_bias(id: StringName) -> float:
	return float(weapons.get(String(id), 0.0)) + _jitter("w", id)


func build_weight(build: StringName) -> float:
	return maxf(p("bw_" + String(build)), 0.0)
