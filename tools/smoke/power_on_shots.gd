extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")

const SIZES: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(3440, 970)]
const DELAYS: Array[float] = [0.05, 0.20, 0.35, 0.50, 0.65, 0.80, 0.95, 1.30, 2.00]
const OUT_DIR: String = "res://tools/_preview/power"
const CELL_W: int = 640
const GRID: int = 3


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_current_screen(0)
	DisplayServer.window_set_size(SIZES[0])
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.impact = 1
	Settings.fx_quality = 2
	Settings.changed.emit()
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	await get_tree().create_timer(1.0).timeout
	for size: Vector2i in SIZES:
		await _shots(size)
	print("POWER DONE")
	get_tree().quit()


func _shots(size: Vector2i) -> void:
	DisplayServer.window_set_size(size)
	await get_tree().create_timer(0.4).timeout
	get_tree().paused = false
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	var player: Node2D = level.get_node(^"Player")
	var start: int = Time.get_ticks_msec()
	await get_tree().process_frame
	_press_one()
	for delay: float in DELAYS:
		await _wait_until(start, delay)
		await RenderingServer.frame_post_draw
		_save(size, delay)
		_log(delay, player)
	level.queue_free()
	get_tree().current_scene = null
	await get_tree().process_frame
	_contact(size)


func _press_one() -> void:
	var down: InputEventKey = InputEventKey.new()
	down.keycode = KEY_1
	down.physical_keycode = KEY_1
	down.pressed = true
	Input.parse_input_event(down)
	var up: InputEventKey = InputEventKey.new()
	up.keycode = KEY_1
	up.physical_keycode = KEY_1
	up.pressed = false
	Input.parse_input_event(up)


func _wait_until(start: int, delay: float) -> void:
	var target: int = start + roundi(delay * 1000.0)
	while Time.get_ticks_msec() < target:
		await get_tree().process_frame


func _file_name(size: Vector2i, delay: float) -> String:
	return "%04d_%dx%d.png" % [roundi(delay * 1000.0), size.x, size.y]


func _save(size: Vector2i, delay: float) -> void:
	var path: String = OUT_DIR + "/" + _file_name(size, delay)
	get_tree().root.get_texture().get_image().save_png(ProjectSettings.globalize_path(path))


func _log(delay: float, player: Node2D) -> void:
	var power_text: String = "n/a"
	if ArtStyle.has_method(&"power"):
		power_text = "%.3f" % ArtStyle.call(&"power")
	var physics_text: String = "true" if player.is_physics_processing() else "false"
	print("POWER t=%.2f hero=%s physics=%s power=%s" % [delay, str(player.position), physics_text, power_text])


func _contact(size: Vector2i) -> void:
	var frames: Array[Image] = []
	var cell_h: int = 0
	for delay: float in DELAYS:
		var path: String = OUT_DIR + "/" + _file_name(size, delay)
		var img: Image = Image.load_from_file(ProjectSettings.globalize_path(path))
		var h: int = maxi(roundi(float(img.get_height()) * float(CELL_W) / float(img.get_width())), 1)
		img.resize(CELL_W, h, Image.INTERPOLATE_BILINEAR)
		cell_h = maxi(cell_h, h)
		frames.append(img)
	var sheet: Image = Image.create(CELL_W * GRID, cell_h * GRID, false, frames[0].get_format())
	for i: int in frames.size():
		var col: int = i % GRID
		var row: int = (i - col) / GRID
		sheet.blit_rect(frames[i], Rect2i(0, 0, CELL_W, cell_h), Vector2i(col * CELL_W, row * cell_h))
	var out: String = "%s/contact_%dx%d.png" % [OUT_DIR, size.x, size.y]
	sheet.save_png(ProjectSettings.globalize_path(out))
