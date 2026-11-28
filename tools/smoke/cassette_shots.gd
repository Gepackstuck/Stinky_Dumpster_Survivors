extends Node

const CASSETTE: PackedScene = preload("res://scenes/ui/cassette_select.tscn")

const SIZES: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(3440, 970)]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.impact = 1
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/cassette"))
	await get_tree().create_timer(1.0).timeout
	for size: Vector2i in SIZES:
		await _shot(size)
	await _insert()
	print("CASSETTE DONE")
	get_tree().quit()


func _shot(size: Vector2i) -> void:
	await _open(size)
	var tag: String = "%dx%d" % [size.x, size.y]
	await get_tree().create_timer(0.6).timeout
	await _save(tag + "_start.png")
	for _i: int in 3:
		_action(&"move_right")
		await get_tree().create_timer(0.2).timeout
	await get_tree().create_timer(0.6).timeout
	await _save(tag + "_moved.png")
	_action(&"move_down")
	await get_tree().create_timer(0.2).timeout
	await get_tree().create_timer(0.6).timeout
	await _save(tag + "_down.png")
	if get_tree().current_scene != null:
		get_tree().current_scene.queue_free()
		get_tree().current_scene = null
	await get_tree().process_frame


func _insert() -> void:
	var size: Vector2i = Vector2i(1280, 720)
	await _open(size)
	await get_tree().create_timer(0.6).timeout
	_action(&"ui_accept")
	await get_tree().create_timer(0.3).timeout
	await _save("1280x720_insert.png")
	await get_tree().create_timer(1.2).timeout
	if get_tree().current_scene != null:
		get_tree().current_scene.queue_free()
		get_tree().current_scene = null
	await get_tree().process_frame
	await get_tree().process_frame


func _open(size: Vector2i) -> Node:
	DisplayServer.window_set_size(size)
	await get_tree().create_timer(0.4).timeout
	get_tree().paused = false
	var screen: Node = CASSETTE.instantiate()
	get_tree().root.add_child(screen)
	get_tree().current_scene = screen
	return screen


func _save(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_tree().root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/cassette/" + name))
	var vp: Vector2 = get_viewport().get_visible_rect().size
	print("CASSETTE %s viewport=%dx%d selected=%s" % [name, int(vp.x), int(vp.y), _selected(get_tree().current_scene)])


func _selected(node: Node) -> String:
	if node == null:
		return "n/a"
	if "selected_index" in node:
		return str(node.get("selected_index"))
	for child: Node in node.get_children():
		var found: String = _selected(child)
		if found != "n/a":
			return found
	return "n/a"


func _action(action: StringName) -> void:
	var down: InputEventAction = InputEventAction.new()
	down.action = action
	down.pressed = true
	Input.parse_input_event(down)
	var up: InputEventAction = InputEventAction.new()
	up.action = action
	up.pressed = false
	Input.parse_input_event(up)
