extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(30.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	Profile.graffiti = [{"x": 650.0, "y": 640.0, "hero": "squid", "wave": 7}]
	GameState.character = &"squid"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.2).timeout
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	var player: Node2D = level.get_node(^"Player")
	for index: int in 2:
		player.global_position = Vector2(710.0, 690.0) if index == 0 else Vector2(640.0, 680.0)
		await get_tree().create_timer(1.5).timeout
		await RenderingServer.frame_post_draw
		var image: Image = get_viewport().get_texture().get_image()
		image.resize(image.get_width() / 2, image.get_height() / 2)
		image.save_png("%s/grave_%d.png" % [OS.get_environment("OUT"), index])
	get_tree().quit()
