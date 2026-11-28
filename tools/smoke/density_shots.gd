extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.impact = 1
	ArtStyle.sheet_suffix = OS.get_environment("DENSITY")
	_run.call_deferred()


func _run() -> void:
	var variant: String = OS.get_environment("DENSITY")
	if variant == "":
		variant = "base"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/density"))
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
	GameState.items[&"dash_shoes"] = 2
	GameState.items[&"dead_rat"] = 3
	GameState.wave = 8
	EventBus.items_changed.emit()
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var hurtbox: HurtboxComponent = player.get_node(^"Hurtbox")
	hurtbox.grant_invulnerability(999.0)
	var ids: Array[StringName] = [&"cockroach", &"microbe", &"spitter"]
	var holder: Node = level.get_node(^"Enemies")
	var n: int = 0
	for id: StringName in ids:
		for j: int in 8:
			EnemyBase.spawn_enemy(holder, player, id, player.global_position + Vector2.from_angle(n * 0.5) * randf_range(60.0, 260.0), 6.0)
			n += 1
	EnemyBase.spawn_enemy(holder, player, &"boss_minion", player.global_position + Vector2.from_angle(3.0) * 220.0, 500.0)
	await get_tree().create_timer(2.0).timeout
	Settings.fx_quality = 2
	Settings.changed.emit()
	await get_tree().create_timer(4.0).timeout
	await RenderingServer.frame_post_draw
	_save("combat_%s.png" % variant)
	print("DENSITY combat_%s.png suffix=%s" % [variant, ArtStyle.sheet_suffix])
	await get_tree().create_timer(1.5).timeout
	await RenderingServer.frame_post_draw
	_save("combat_%s_close.png" % variant)
	print("DENSITY combat_%s_close.png suffix=%s" % [variant, ArtStyle.sheet_suffix])
	print("DENSITY DONE %s" % variant)
	get_tree().quit()


func _save(name: String) -> void:
	get_tree().root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/density/" + name))
