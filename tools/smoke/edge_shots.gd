extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const OUT: String = "res://tools/_preview/y13_1"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_current_screen(0)
	DisplayServer.window_set_size(Vector2i(3440, 1440))
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.fx_quality = 2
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
	await get_tree().create_timer(2.5).timeout
	var down: InputEventKey = InputEventKey.new()
	down.keycode = KEY_1
	down.physical_keycode = KEY_1
	down.pressed = true
	Input.parse_input_event(down)
	await get_tree().create_timer(2.5).timeout
	var player: Node2D = level.get_node(^"Player")
	var spots: Dictionary = {"left": Vector2(80.0, 700.0), "right": Vector2(Balance.ARENA_SIZE - 80.0, 700.0), "bottom": Vector2(700.0, Balance.ARENA_SIZE - 80.0), "center": Vector2(700.0, 700.0)}
	for tag: String in spots:
		player.global_position = spots[tag]
		await get_tree().create_timer(0.8).timeout
		await _snap(tag)
	print("EDGE DONE")
	get_tree().quit()
