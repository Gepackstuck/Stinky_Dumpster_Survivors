extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const SIZES: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(3440, 1440)]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.impact = 1
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/arena"))
	await get_tree().create_timer(1.0).timeout
	var sizes: Array[Vector2i] = SIZES.duplicate()
	if OS.get_environment("ARENA_ALL") == "":
		sizes = [SIZES[0]]
	for size: Vector2i in sizes:
		DisplayServer.window_set_size(size)
		await get_tree().create_timer(0.5).timeout
		await _flow("%dx%d" % [size.x, size.y])
	print("ARENA SCREENS DONE")
	get_tree().quit()


func _flow(tag: String) -> void:
	get_tree().paused = false
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(2.0).timeout
	await _snap(tag + "_1_start_choice")
	var lu: Node = level.get_node("LevelUpScreen")
	lu.call("_on_card_pressed", 0)
	get_tree().paused = false
	await get_tree().create_timer(1.5).timeout
	var pause: Node = level.get_node("PauseMenu")
	pause.call("_open")
	await get_tree().create_timer(0.4).timeout
	await _snap(tag + "_2_pause")
	pause.call("_open_inventory")
	await get_tree().create_timer(0.3).timeout
	await _snap(tag + "_3_inventory")
	pause.call("_close")
	GameState.coins = 123
	GameState.wave = 6
	EventBus.player_leveled_up.emit(7)
	EventBus.player_leveled_up.emit(8)
	EventBus.wave_ended.emit(6)
	await get_tree().create_timer(0.6).timeout
	await _snap(tag + "_4_levelup")
	lu.call("_on_card_pressed", 0)
	await get_tree().create_timer(0.2).timeout
	lu.call("_on_card_pressed", 0)
	await get_tree().create_timer(0.6).timeout
	await _snap(tag + "_5_shop")
	lu.call("_open_menu", 1)
	await get_tree().create_timer(0.3).timeout
	await _snap(tag + "_6_shop_menu")
	lu.call("_close_menu")
	GameState.last_damage_source = &"spitter"
	lu.call("_on_next_pressed")
	GameState.kills = 77
	EventBus.player_died.emit()
	await get_tree().create_timer(0.8).timeout
	await _snap(tag + "_7_death")
	get_tree().paused = false
	level.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame


func _snap(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_tree().root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/arena/%s.png" % name))
