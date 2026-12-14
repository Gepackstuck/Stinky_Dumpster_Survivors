extends Node

func _ready() -> void:
	call_deferred("check")

func check() -> void:
	var state: Node = get_node("/root/GameState")
	state.endless = true
	state.danger = 0
	assert(is_equal_approx(WaveRules.endless_factor(15), 0.0))
	assert(is_equal_approx(WaveRules.endless_factor(16), 0.02))
	assert(is_equal_approx(WaveRules.endless_factor(25), 1.1))
	assert(is_equal_approx(WaveRules.endless_factor(30), 2.4))
	assert(is_equal_approx(WaveRules.endless_factor(31), 2.992))
	var hp: float = WaveRules.hp_mult(25)
	var boss: float = WaveRules.boss_hp_mult(25)
	var damage: float = WaveRules.damage_mult(25)
	var speed: float = WaveRules.speed_mult(10)
	state.endless = false
	assert(is_equal_approx(hp / WaveRules.hp_mult(25), 1.275))
	assert(is_equal_approx(boss / WaveRules.boss_hp_mult(25), 1.275))
	assert(is_equal_approx(damage / WaveRules.damage_mult(25), 1.11))
	assert(is_equal_approx(speed, WaveRules.speed_mult(10)))
	assert(WaveRules.speed_mult(10) > WaveRules.speed_mult(1))
	state.danger = 5
	assert(WaveRules.speed_mult(10) > speed)
	print("ENDLESS_BALANCE_OK")
	get_tree().quit()
