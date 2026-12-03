extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DIR: String = "res://tools/_preview/field"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	seed(5)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	var kept: float = Settings.tilt_zoom
	Settings.tilt_zoom = Balance.TILT_ZOOM_MAX
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.4).timeout
	var press: InputEventKey = InputEventKey.new()
	press.physical_keycode = KEY_1
	press.keycode = KEY_1
	press.pressed = true
	Input.parse_input_event(press)
	await get_tree().create_timer(1.0).timeout
	get_tree().paused = false
	GameState.weapons.clear()
	EventBus.weapons_changed.emit()
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var hurt: HurtboxComponent = player.get_node(^"Hurtbox")
	hurt.grant_invulnerability(60.0)
	var enemies: Node = level.get_node(^"Enemies")
	var at: Vector2 = player.global_position
	var shown: Array[EnemyBase] = []
	var row: Array[StringName] = [&"chaser", &"chaser", &"charger", &"squid_gopnik", &"trash_bin"]
	for k: int in row.size():
		shown.append(EnemyBase.spawn_enemy(enemies, player, row[k], at + Vector2((k - 2) * 62.0, -78.0), 1.0))
	for enemy: EnemyBase in shown:
		enemy.set_physics_process(enemy.enemy_id == &"trash_bin")
	var stash: StashDumpster = StashDumpster.new()
	level.add_child(stash)
	stash.global_position = at + Vector2(-95.0, 30.0)
	var pile: ModPile = ModPile.new()
	level.add_child(pile)
	pile.global_position = at + Vector2(100.0, 30.0)
	for k: int in 14:
		EventBus.xp_drop_requested.emit(at + Vector2((k % 7 - 3) * 18.0, 62.0 + (k / 7) * 14.0), 1)
	await get_tree().create_timer(3.0).timeout
	shown.back().hit_by_weapon(15.0)
	await get_tree().create_timer(0.5).timeout
	await _shot("field")
	player.global_position = stash.global_position
	player.reset_physics_interpolation()
	await get_tree().create_timer(0.55).timeout
	await _shot("stash_half")
	Settings.tilt_zoom = kept
	get_tree().quit()


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, name]))
	print("SHOT %s" % name)
