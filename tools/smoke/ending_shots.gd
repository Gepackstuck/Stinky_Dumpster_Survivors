extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(80.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.victory_cutscene = true
	_run.call_deferred()


func _run() -> void:
	reparent(get_tree().root)
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await _wait(3.0)
	level.find_child("LevelUpScreen", true, false).get_node(^"Root").hide()
	get_tree().paused = false
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	var player: PlayerController = level.get_node(^"Player")
	player.global_position = Vector2(560.0, 760.0)
	await _wait(1.0)
	level.call(&"_open_gate")
	await _wait(1.3)
	await _shot("gate_peek")
	await _wait(1.6)
	await _shot("gate_arrow_far")
	player.global_position = Vector2(Balance.ARENA_SIZE * 0.5 - 60.0, Balance.ARENA_SIZE - 110.0)
	await _wait(1.2)
	await _shot("gate_near")
	player.global_position = Vector2(Balance.ARENA_SIZE * 0.5, Balance.ARENA_SIZE - 12.0)
	var clock: float = 0.0
	for mark: float in [1.2, 2.8, 5.0, 6.7]:
		await _wait(mark - clock)
		clock = mark
		await _shot("exit_%d" % int(mark * 10.0))
	while get_tree().current_scene == null or get_tree().current_scene.name != &"VictoryCutscene":
		await get_tree().process_frame
	clock = 0.0
	for mark: float in [0.2, 2.0, 3.8, 5.6, 6.4, 7.2, 8.6, 10.3, 12.2]:
		await _wait(mark - clock)
		clock = mark
		await _shot("ending_%d" % int(mark * 10.0))
	await _wait(2.5)
	await _shot("ending_after")
	get_tree().quit()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout


func _shot(label: String) -> void:
	await RenderingServer.frame_post_draw
	var image: Image = get_viewport().get_texture().get_image()
	image.resize(image.get_width() / 2, image.get_height() / 2)
	image.save_png("%s/%s.png" % [OS.get_environment("OUT"), label])
