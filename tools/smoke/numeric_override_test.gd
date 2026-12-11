extends Node

func _ready() -> void:
	var hook: GDScript = load("res://tools/bot/lab_overrides.gd")
	var enemy: Dictionary = Balance.ENEMIES[&"chaser"]
	var hp_before: float = float(enemy["hp"])
	var speed_before: float = float(enemy["speed"])
	var cooldown_before: float = float(Balance.WEAPONS[&"slingshot"]["cooldown"])
	var group_before: int = Balance.WAVE_GROUP_SIZE_BASE
	var pellets_before: int = int(Balance.WEAPONS[&"pipe_gun"]["pellets"])
	var curve_before: float = Balance.WAVE_EARLY_HP[0]
	hook.apply({"_lab_enemy": {"chaser": {"hp": 1.05, "speed": 0.95}},
		"_lab_weapon": {"slingshot": {"cooldown": 1.05}},
		"_lab_integer": {"WAVE_GROUP_SIZE_BASE": 1},
		"_lab_weapon_integer": {"pipe_gun": {"pellets": -1}},
		"_lab_global": {"WAVE_EARLY_HP": 1.05}})
	var passed: bool = is_equal_approx(float(enemy["hp"]), hp_before * 1.05)
	passed = passed and is_equal_approx(float(enemy["speed"]), speed_before * 0.95)
	passed = passed and is_equal_approx(float(Balance.WEAPONS[&"slingshot"]["cooldown"]), cooldown_before * 1.05)
	passed = passed and Balance.WAVE_GROUP_SIZE_BASE == group_before + 1
	passed = passed and int(Balance.WEAPONS[&"pipe_gun"]["pellets"]) == pellets_before - 1
	passed = passed and is_equal_approx(Balance.WAVE_EARLY_HP[0], curve_before * 1.05)
	print("NUMERIC OVERRIDES: hp/speed/cooldown/group/pellets/curve passed=", passed)
	get_tree().quit(0 if passed else 1)
