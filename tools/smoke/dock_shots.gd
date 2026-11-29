extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const OUT: String = "res://tools/_preview/y13_2"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_current_screen(0)
	DisplayServer.window_set_size(Vector2i(1500, 640))
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.fx_quality = 2
	ArtStyle.dock_in_sandbox = true
	_run.call_deferred()


func _snap(tag: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [OUT, tag]))


func _wait(sec: float) -> void:
	await get_tree().create_timer(sec, true, false, true).timeout


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	await _wait(1.0)
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await _wait(1.0)
	var down: InputEventKey = InputEventKey.new()
	down.keycode = KEY_1
	down.physical_keycode = KEY_1
	down.pressed = true
	Input.parse_input_event(down)
	await _wait(3.0)
	var pause: Node = level.find_child("PauseMenu", true, false)
	for i: int in 20:
		pause.call("_open")
		await get_tree().create_timer(0.03, true, false, true).timeout
		pause.call("_close")
		await get_tree().create_timer(0.03, true, false, true).timeout
	await _wait(3.5)
	print("SPAM docked=%s phase_busy=%s view=%s live=%s paused=%s" % [ArtStyle.docked(), ArtStyle.dock_busy(), ArtStyle.tv_view_rect(), ArtStyle.get(&"_live_target"), get_tree().paused])
	pause.call("_open")
	for tag: String in ["open_a", "open_b", "open_c", "open_d", "open_e"]:
		await _wait(0.35)
		await _snap(tag)
	await _wait(1.0)
	pause.call("_close")
	for tag: String in ["close_a", "close_b", "close_c", "close_d", "close_e", "close_f"]:
		await _wait(0.4)
		await _snap(tag)
	print("TIMESCALE %s" % Engine.time_scale)
	await _wait(10.0)
	print("CYCLE docked=%s busy=%s view=%s live=%s paused=%s" % [ArtStyle.docked(), ArtStyle.dock_busy(), ArtStyle.tv_view_rect(), ArtStyle.get(&"_live_target"), get_tree().paused])
	print("DOCK DONE")
	get_tree().quit()
