extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DIR: String = "res://tools/_preview/tilt_arena"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.tilt_view = OS.get_environment("FLAT") == ""
	_run.call_deferred()


func _run() -> void:
	GameState.character = &"guard"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	level.get_node(^"Spawner").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.5).timeout
	get_tree().paused = false
	if OS.get_environment("SHOTS") == "":
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var arena: float = Balance.ARENA_SIZE
	var spots: Dictionary = {
		"center": Vector2(arena, arena) * 0.5,
		"top": Vector2(arena * 0.5, 60.0),
		"bottom": Vector2(arena * 0.4, arena - 20.0),
		"left": Vector2(24.0, arena * 0.5),
		"right": Vector2(arena - 24.0, arena * 0.5),
		"corner": Vector2(30.0, 30.0),
	}
	for spot: String in spots:
		player.global_position = spots[spot]
		await get_tree().create_timer(1.8).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, spot]))
		print("SHOT %s fps=%d" % [spot, Engine.get_frames_per_second()])
	get_tree().quit()
