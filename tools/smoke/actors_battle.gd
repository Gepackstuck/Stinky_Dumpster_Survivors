extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DIR: String = "res://tools/_preview/actors"

var _level: Node
var _hurt: HurtboxComponent


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _process(_delta: float) -> void:
	if is_instance_valid(_hurt):
		_hurt.grant_invulnerability(1.0)
		GameState.xp = 0


func _run() -> void:
	seed(3)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	var kept: float = Settings.tilt_zoom
	Settings.tilt_zoom = Balance.TILT_ZOOM_MAX
	GameState.character = StringName(OS.get_environment("HERO") if OS.get_environment("HERO") != "" else "hobo")
	_level = MAIN.instantiate()
	get_tree().root.add_child(_level)
	get_tree().current_scene = _level
	_level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.4).timeout
	var press: InputEventKey = InputEventKey.new()
	press.physical_keycode = KEY_1
	press.keycode = KEY_1
	press.pressed = true
	Input.parse_input_event(press)
	await get_tree().create_timer(1.2).timeout
	get_tree().paused = false
	GameState.weapons.clear()
	EventBus.weapons_changed.emit()
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	_hurt = player.get_node(^"Hurtbox")
	var rows: Array[Array] = [[&"squid_gopnik", &"microbe", &"npc_bot", &"cockroach", &"wifi_ghost", &"chaser"], [&"charger", &"spitter", &"bruiser", &"looter", &"healer", &"blinker"], [&"thief", &"shield_bearer", &"mirror", &"egg", &"mamka", &"glutton"]]
	var spawned: Array[EnemyBase] = []
	for r: int in rows.size():
		for c: int in rows[r].size():
			var at: Vector2 = player.global_position + Vector2((c - 2.5) * 52.0, (r - 1.5) * 62.0 - 10.0)
			spawned.append(EnemyBase.spawn_enemy(_level.get_node(^"Enemies"), player, rows[r][c], at, 400.0))
	spawned.append(EnemyBase.spawn_enemy(_level.get_node(^"Enemies"), player, &"trash_bin", player.global_position + Vector2(-90.0, 80.0), 400.0))
	for enemy: EnemyBase in spawned:
		enemy.set_physics_process(false)
	await get_tree().create_timer(1.0).timeout
	await _shot("lineup")
	await get_tree().create_timer(0.6).timeout
	await _shot("lineup_b")
	for enemy: EnemyBase in spawned:
		enemy.set_physics_process(true)
	await get_tree().create_timer(1.4).timeout
	await _shot("chase")
	Input.action_press(&"move_right")
	await get_tree().create_timer(0.5).timeout
	await _shot("walk_right")
	Input.action_release(&"move_right")
	Input.action_press(&"move_up")
	await get_tree().create_timer(0.5).timeout
	await _shot("walk_up")
	Input.action_release(&"move_up")
	for enemy: EnemyBase in spawned:
		if is_instance_valid(enemy) and enemy.is_alive():
			enemy.hit_by_weapon(100000.0)
	await get_tree().create_timer(0.35).timeout
	await _shot("deaths")
	await get_tree().create_timer(0.6).timeout
	await _shot("deaths_b")
	await get_tree().create_timer(3.0).timeout
	await _shot("hero_idle")
	var bosses: Array[StringName] = Balance.FINAL_BOSS_POOL + Balance.ELITE_POOL
	var from: int = 0
	while from < bosses.size():
		var group: Array[EnemyBase] = []
		for k: int in mini(5, bosses.size() - from):
			group.append(EnemyBase.spawn_enemy(_level.get_node(^"Enemies"), player, bosses[from + k], player.global_position + Vector2((k - 2) * 95.0, -75.0 if k % 2 == 0 else 80.0), 400.0))
		await get_tree().create_timer(0.7).timeout
		await _shot("bosses_%d" % from)
		await get_tree().create_timer(2.0).timeout
		await _shot("bosses_%d_b" % from)
		for boss: EnemyBase in group:
			if boss.is_alive():
				boss.hit_by_weapon(10000000.0)
		await get_tree().create_timer(0.8).timeout
		await _shot("bosses_%d_dead" % from)
		await get_tree().create_timer(3.5).timeout
		get_tree().paused = false
		from += 5
	Settings.tilt_zoom = kept
	Settings.save()
	get_tree().quit()


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, name]))
	print("SHOT %s fps=%d" % [name, Engine.get_frames_per_second()])
