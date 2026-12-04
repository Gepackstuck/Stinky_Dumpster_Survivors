extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	GameState.character = &"courier"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(2.6).timeout
	get_tree().paused = false
	Input.action_press(&"move_right")
	await get_tree().create_timer(1.2).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://tools/_preview/rush.png")
	print("RUSH left=%.1f speed=%.0f" % [GameState.rush_left(), (get_tree().get_first_node_in_group(&"player") as CharacterBody2D).velocity.length()])
	await get_tree().create_timer(5.0).timeout
	print("RUSH left=%.1f speed=%.0f" % [GameState.rush_left(), (get_tree().get_first_node_in_group(&"player") as CharacterBody2D).velocity.length()])
	get_tree().quit()
