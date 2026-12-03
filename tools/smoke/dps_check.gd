extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const ENEMY: PackedScene = preload("res://scenes/enemies/enemy_base.tscn")
const WEAPONS: Array[StringName] = [&"lighter", &"sock", &"slingshot", &"mop", &"laser_pointer", &"slipper", &"pipe_gun", &"crossbow", &"frying_pan", &"rolling_pin", &"rotten_cheese", &"spray_can", &"bottle", &"mosin", &"plunger", &"shiv", &"shovel", &"blowtorch", &"syringe", &"tin_bomb", &"extension_cord"]
const ENEMY_ID: StringName = &"squid_gopnik"
const COUNT: int = 16
const SECONDS: float = 8.0
const HP_MULT: float = 10000.0


func _ready() -> void:
	Profile.sandbox = true
	process_mode = Node.PROCESS_MODE_ALWAYS
	_run.call_deferred()


func _run() -> void:
	var sum: float = 0.0
	for id: StringName in WEAPONS:
		seed(7)
		GameState.character = &"hobo"
		var level: Node = MAIN.instantiate()
		get_tree().root.add_child(level)
		get_tree().current_scene = level
		await get_tree().create_timer(0.5).timeout
		var screen: Node = level.find_child("LevelUpScreen", true, false)
		screen.get_node(^"Root").hide()
		get_tree().paused = false
		GameState.weapons.clear()
		GameState.add_weapon(id, 1)
		GameState.run_active = true
		await get_tree().create_timer(4.0).timeout
		var player: Node2D = level.get_node(^"Player")
		var root: Node = level.get_node(^"Enemies")
		for i: int in COUNT:
			var enemy: EnemyBase = PoolManager.acquire(ENEMY)
			root.add_child(enemy)
			var ring: float = 40.0 if i % 2 == 0 else 90.0
			enemy.setup(player, player.global_position + Vector2.from_angle(TAU * i / COUNT) * ring, ENEMY_ID, HP_MULT)
		GameState.damage_by_source = {}
		var left: float = SECONDS
		while left > 0.0:
			GameState.hp = GameState.max_hp
			await get_tree().create_timer(0.25).timeout
			left -= 0.25
		var total: float = GameState.damage_by_source.values().reduce(func(acc: float, v: float) -> float: return acc + v, 0.0)
		sum += total
		print("DPS %s %.1f %s" % [id, total / SECONDS, GameState.damage_by_source.keys()])
		for node: Node in get_tree().get_nodes_in_group(&"enemies"):
			if node is EnemyBase:
				node.call(&"vanish")
		level.queue_free()
		await get_tree().create_timer(0.3).timeout
	print("DPS TOTAL %.1f" % (sum / SECONDS))
	get_tree().quit()
