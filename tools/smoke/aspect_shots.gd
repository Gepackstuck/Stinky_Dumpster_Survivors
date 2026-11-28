extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const MENU: PackedScene = preload("res://scenes/ui/main_menu.tscn")

const SIZES: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(1280, 800), Vector2i(3440, 1440), Vector2i(3440, 970)]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.impact = 1
	_run.call_deferred()


func _resize(size: Vector2i) -> void:
	DisplayServer.window_set_size(size)
	await get_tree().create_timer(0.4).timeout


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/aspect"))
	await get_tree().create_timer(1.0).timeout
	for size: Vector2i in SIZES:
		await _arena(size)
	await _menu()
	print("ASPECT DONE")
	get_tree().quit()


func _arena(size: Vector2i) -> void:
	await _resize(size)
	get_tree().paused = false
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
	for k: int in 60:
		EnemyBase.spawn_enemy(holder, player, ids[k % ids.size()], player.global_position + Vector2.from_angle(k * 0.41) * randf_range(60.0, 260.0), 6.0)
	Settings.fx_quality = 2
	Settings.changed.emit()
	await get_tree().create_timer(2.0).timeout
	await RenderingServer.frame_post_draw
	_save("%dx%d_combat.png" % [size.x, size.y])
	_send_esc()
	await get_tree().create_timer(0.6).timeout
	await RenderingServer.frame_post_draw
	_save("%dx%d_pause.png" % [size.x, size.y])
	_send_esc()
	await get_tree().create_timer(0.6).timeout
	var vp: Vector2 = get_viewport().get_visible_rect().size
	var mode: String = "EXPAND" if get_window().content_scale_aspect == Window.CONTENT_SCALE_ASPECT_EXPAND else "KEEP"
	print("viewport=%dx%d aspect=%s wide=%.3f" % [int(vp.x), int(vp.y), mode, ArtStyle.wide()])
	level.queue_free()
	get_tree().current_scene = null
	await get_tree().process_frame


func _menu() -> void:
	await _resize(Vector2i(3440, 1440))
	var menu: Node = MENU.instantiate()
	get_tree().root.add_child(menu)
	get_tree().current_scene = menu
	await get_tree().create_timer(1.5).timeout
	await RenderingServer.frame_post_draw
	_save("menu_3440x1440.png")
	menu.queue_free()
	get_tree().current_scene = null
	await get_tree().process_frame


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
	get_tree().root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/aspect/" + name))
