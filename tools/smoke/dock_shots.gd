extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const MENU: PackedScene = preload("res://scenes/ui/main_menu.tscn")
const OUT: String = "res://tools/_preview/dock"
const DELAYS: Array[float] = [0.1, 0.3, 0.9]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_current_screen(0)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.fx_quality = 2
	ArtStyle.dock_in_sandbox = true
	_run.call_deferred()


func _snap(tag: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [OUT, tag]))


func _sequence(tag: String, open: Callable, close: Callable) -> void:
	open.call()
	var start: int = Time.get_ticks_msec()
	for delay: float in DELAYS:
		while float(Time.get_ticks_msec() - start) / 1000.0 < delay:
			await get_tree().process_frame
		await _snap("%s_open_%d" % [tag, int(delay * 10.0)])
	close.call()
	start = Time.get_ticks_msec()
	for delay: float in DELAYS:
		while float(Time.get_ticks_msec() - start) / 1000.0 < delay:
			await get_tree().process_frame
		await _snap("%s_close_%d" % [tag, int(delay * 10.0)])
	await get_tree().create_timer(1.5).timeout
	print("DOCK %s docked=%s view=%s live=%s" % [tag, ArtStyle.docked(), ArtStyle.tv_view_rect(), ArtStyle.get(&"_live_target")])


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	await get_tree().create_timer(1.0).timeout
	var menu: Node = MENU.instantiate()
	get_tree().root.add_child(menu)
	get_tree().current_scene = menu
	await get_tree().create_timer(1.5).timeout
	await _sequence("menu_settings", func() -> void: menu.call("_open_settings"), func() -> void: Input.parse_input_event(_key(&"menu_back")))
	menu.queue_free()
	get_tree().current_scene = null
	await get_tree().process_frame
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.0).timeout
	var pause: Node = level.find_child("PauseMenu", true, false)
	await _sequence("battle_pause", func() -> void: pause.call("_open"), func() -> void: pause.call("_close"))
	print("DOCK DONE")
	get_tree().quit()


func _key(action: StringName) -> InputEventAction:
	var e: InputEventAction = InputEventAction.new()
	e.action = action
	e.pressed = true
	return e
