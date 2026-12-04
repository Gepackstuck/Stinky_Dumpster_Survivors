extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const SETUPS: Dictionary = {
	"melee": {"wave": 4, "weapons": [&"shiv", &"shiv", &"rolling_pin", &"rolling_pin"], "tier": 1, "per_sec": 6.0},
	"ranged": {"wave": 4, "weapons": [&"slingshot", &"pipe_gun", &"lighter", &"crossbow"], "tier": 1, "per_sec": 6.0},
	"horde": {"wave": 13, "weapons": [&"mop", &"shovel", &"pipe_gun", &"crossbow", &"tin_bomb", &"rotten_cheese"], "tier": 3, "per_sec": 18.0},
}
const WARM_FRAMES: int = 420
const SHOTS: int = 24
const SHOT_EVERY: int = 3

var _hurt: HurtboxComponent = null
var _frame: int = 0
var _owed: float = 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	seed(5)
	_run.call_deferred()


func _run() -> void:
	var setup: Dictionary = SETUPS[OS.get_environment("FIGHT")]
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(0.5).timeout
	level.find_child("LevelUpScreen", true, false).get_node(^"Root").hide()
	get_tree().paused = false
	GameState.weapons.clear()
	GameState.run_active = true
	GameState.wave = setup["wave"]
	for id: StringName in setup["weapons"]:
		GameState.add_weapon(id, setup["tier"])
	var player: Node2D = level.get_node(^"Player")
	_hurt = player.get_node(^"Hurtbox")
	var root: Node = level.get_node(^"Enemies")
	var shot: int = 0
	while shot < SHOTS:
		await get_tree().physics_frame
		_frame += 1
		_hurt.grant_invulnerability(1.0)
		GameState.hp = GameState.max_hp
		GameState.wave_time_left = 30.0
		GameState.xp = 0
		var turn: float = _frame / 90.0
		for action: Array in [[&"move_right", cos(turn)], [&"move_left", -cos(turn)], [&"move_down", sin(turn)], [&"move_up", -sin(turn)]]:
			if float(action[1]) > 0.1:
				Input.action_press(action[0], action[1])
			else:
				Input.action_release(action[0])
		_owed += float(setup["per_sec"]) / 60.0
		while _owed >= 1.0:
			_owed -= 1.0
			var id: StringName = WaveRules.pick_enemy_id(setup["wave"])
			EnemyBase.spawn_enemy(root, player, id, player.global_position + Vector2.from_angle(randf() * TAU) * randf_range(80.0, 200.0), WaveRules.hp_mult(setup["wave"]))
		if _frame >= WARM_FRAMES and _frame % SHOT_EVERY == 0:
			await RenderingServer.frame_post_draw
			var image: Image = get_viewport().get_texture().get_image()
			image.save_png("%s/%s_%02d.png" % [OS.get_environment("OUT"), OS.get_environment("FIGHT"), shot])
			shot += 1
	get_tree().quit()
