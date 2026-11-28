extends Node

const MENU: PackedScene = preload("res://scenes/ui/main_menu.tscn")
const CASSETTE: PackedScene = preload("res://scenes/ui/cassette_select.tscn")
const SIZES: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(3440, 1440)]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/screens"))
	await get_tree().create_timer(1.0).timeout
	for size: Vector2i in SIZES:
		DisplayServer.window_set_size(size)
		await get_tree().create_timer(0.5).timeout
		var tag: String = "%dx%d" % [size.x, size.y]
		var menu: Node = await _open(MENU)
		await _snap(tag + "_menu")
		for call_name: String in ["_open_bestiary", "_open_settings", "_open_modes"]:
			menu.call(call_name)
			await get_tree().create_timer(0.5).timeout
			await _snap("%s_%s" % [tag, call_name.trim_prefix("_open_")])
			Input.parse_input_event(_key(&"menu_back"))
			await get_tree().create_timer(0.4).timeout
		menu.queue_free()
		await get_tree().process_frame
		var cas: Node = await _open(CASSETTE)
		for call_name: String in ["_toggle_book", "_toggle_notes", "_toggle_shelf"]:
			cas.call(call_name)
			await get_tree().create_timer(0.5).timeout
			await _snap("%s_%s" % [tag, call_name.trim_prefix("_toggle_")])
			cas.call(call_name)
			await get_tree().create_timer(0.3).timeout
		cas.queue_free()
		await get_tree().process_frame
	print("SCREENS DONE")
	get_tree().quit()


func _key(action: StringName) -> InputEventAction:
	var ev: InputEventAction = InputEventAction.new()
	ev.action = action
	ev.pressed = true
	return ev


func _open(scene: PackedScene) -> Node:
	get_tree().paused = false
	var node: Node = scene.instantiate()
	get_tree().root.add_child(node)
	get_tree().current_scene = node
	await get_tree().create_timer(0.8).timeout
	return node


func _snap(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_tree().root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/screens/%s.png" % name))
