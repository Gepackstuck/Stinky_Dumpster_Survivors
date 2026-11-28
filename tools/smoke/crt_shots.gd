extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.impact = 1
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/crt"))
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.2).timeout
	var ev: InputEventKey = InputEventKey.new()
	ev.keycode = KEY_1
	ev.physical_keycode = KEY_1
	ev.pressed = true
	Input.parse_input_event(ev)
	await get_tree().create_timer(0.6).timeout
	get_tree().paused = false
	GameState.weapons.clear()
	for w: Array in [[&"mosin", 2], [&"pipe_gun", 2], [&"mop", 3], [&"crossbow", 2], [&"lighter", 2], [&"slingshot", 2]]:
		GameState.add_weapon(w[0], w[1])
	GameState.items[&"dead_rat"] = 3
	GameState.wave = 8
	EventBus.items_changed.emit()
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var hurtbox: HurtboxComponent = player.get_node(^"Hurtbox")
	hurtbox.grant_invulnerability(999.0)
	var ids: Array[StringName] = [&"squid_gopnik", &"chaser", &"microbe", &"cockroach", &"spitter", &"charger", &"bruiser", &"npc_bot", &"healer", &"egg", &"mamka", &"glutton"]
	var holder: Node = level.get_node(^"Enemies")
	for k: int in 120:
		EnemyBase.spawn_enemy(holder, player, ids[k % ids.size()], player.global_position + Vector2.from_angle(k * 0.41) * randf_range(60.0, 260.0), 6.0)
	await get_tree().create_timer(2.0).timeout
	for fx: int in [0, 1, 2]:
		Settings.fx_quality = fx
		Settings.changed.emit()
		await get_tree().create_timer(4.0).timeout
		await RenderingServer.frame_post_draw
		_save("combat_fx%d.png" % fx)
		print("CRT_SHOT combat_fx%d.png flat=%.3f" % [fx, ArtStyle.crt_flat()])
		_send_esc()
		await get_tree().create_timer(0.6).timeout
		await RenderingServer.frame_post_draw
		_save("pause_fx%d.png" % fx)
		print("CRT_SHOT pause_fx%d.png flat=%.3f" % [fx, ArtStyle.crt_flat()])
		_send_esc()
		await get_tree().create_timer(0.6).timeout
		print("CRT resume_fx%d flat=%.3f" % [fx, ArtStyle.crt_flat()])
	get_tree().quit()


func _send_esc() -> void:
	var down: InputEventKey = InputEventKey.new()
	down.keycode = KEY_ESCAPE
	down.physical_keycode = KEY_ESCAPE
	down.pressed = true
	Input.parse_input_event(down)
	var up: InputEventKey = InputEventKey.new()
	up.keycode = KEY_ESCAPE
	up.physical_keycode = KEY_ESCAPE
	up.pressed = false
	Input.parse_input_event(up)


func _save(name: String) -> void:
	get_tree().root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/crt/" + name))
