extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const OUT: String = "res://tools/_preview/season"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_current_screen(0)
	DisplayServer.window_set_size(Vector2i(1720, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _snap(tag: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [OUT, tag]))


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	await get_tree().create_timer(1.0).timeout
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(1.0).timeout
	var down: InputEventKey = InputEventKey.new()
	down.keycode = KEY_1
	down.physical_keycode = KEY_1
	down.pressed = true
	Input.parse_input_event(down)
	await get_tree().create_timer(2.0).timeout
	GameState.season = &"winter"
	EventBus.wave_started.emit(GameState.wave)
	GameState.kill_chain_left = 6.0
	for tag: String in ["s0", "s1"]:
		await get_tree().create_timer(3.5 if tag != "m0" else 1.0).timeout
		await _snap(tag)
	print("MON DONE")
	get_tree().quit()
