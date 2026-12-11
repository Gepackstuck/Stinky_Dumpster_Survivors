extends Node

var failures: int = 0


func _ready() -> void:
	call_deferred("_test")


func _check(condition: bool, message: String) -> void:
	if not condition:
		failures += 1
		push_error(message)


func _test() -> void:
	var expected: Dictionary = {
		"melee": ["mop", "frying_pan", "rolling_pin", "plunger", "shiv", "shovel"],
		"aura": ["sock", "rotten_cheese"],
		"structure": ["turret", "stink_lamp", "cart_mortar"],
		"ranged": ["lighter", "slingshot", "laser_pointer", "slipper", "condensed_milk", "pipe_gun", "crossbow", "spray_can", "bottle", "mosin", "blowtorch", "syringe", "tin_bomb", "extension_cord"],
	}
	var checked: int = 0
	for style: String in expected:
		var names: Array = expected[style]
		for weapon_id: String in names:
			_check(WeaponLibrary.combat_style(StringName(weapon_id)) == StringName(style), weapon_id + " wrong role")
			checked += 1
	_check(checked == Balance.WEAPONS.size(), "Every weapon must have a checked role")
	_check(WeaponLibrary.combat_style(&"unknown") == &"", "Unknown weapon must not become ranged")
	var mixed: Array[Dictionary] = [{"id": &"mop", "tier": 5}, {"id": &"sock", "tier": 1}, {"id": &"stink_lamp", "tier": 3}, {"id": &"slingshot", "tier": 1}]
	var shares: Dictionary = EnemyDirector.classify_build(mixed)
	for style: String in shares:
		_check(is_equal_approx(float(shares[style]), 0.25), "Mixed role shares")
	var empty: Array[Dictionary] = []
	_check(EnemyDirector.classify_build(empty).values().all(func(v: float) -> bool: return v == 0.0), "Empty build")
	var saved: Array[Dictionary] = GameState.weapons.duplicate(true)
	GameState.weapons.assign([{"id": &"mop", "tier": 1}])
	EnemyDirector._eval_build()
	_check(EnemyDirector.weight_mult(&"spitter") > EnemyDirector.weight_mult(&"chaser"), "Melee should bias ranged threats")
	_check(float(EnemyDirector.snapshot()["build_styles"]["melee"]) == 1.0, "Mop telemetry")
	GameState.weapons.assign([{"id": &"slingshot", "tier": 1}])
	EnemyDirector._eval_build()
	_check(EnemyDirector.weight_mult(&"chaser") > EnemyDirector.weight_mult(&"spitter"), "Ranged should bias interceptors")
	var runner: Node = load("res://tools/bot/bot_runner.gd").new()
	var profile: Dictionary = runner._build_profile()
	_check(is_equal_approx(float(profile["ranged"]), 1.0), "Bot must recognize slingshot as ranged")
	GameState.weapons.assign([{"id": &"stink_lamp", "tier": 1}])
	profile = runner._build_profile()
	_check(is_equal_approx(float(profile["structure"]), 1.0) and float(profile["aura"]) == 0.0, "Bot must not double count aura structures")
	runner.free()
	GameState.weapons.assign(saved)
	EnemyDirector._eval_build()
	print("BUILD ROLES: ", checked, " weapons, mixed/empty builds and threat weights; failures=", failures)
	get_tree().quit(0 if failures == 0 else 1)
