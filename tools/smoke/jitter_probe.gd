extends Node
## Замер ровности движения: герой бежит по диагонали, каждый кадр сохраняется срез центра экрана и время кадра.
## Результат: OUT=<папка> (frames/f_NNN.png + times.csv). Оконный режим. Разбор: tools/smoke/jitter_probe.py

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const FRAMES: int = 140


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	var out: String = OS.get_environment("OUT")
	DirAccess.make_dir_recursive_absolute(out)
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.2).timeout
	var ev: InputEventKey = InputEventKey.new()
	ev.keycode = KEY_1
	ev.physical_keycode = KEY_1
	ev.pressed = true
	Input.parse_input_event(ev)
	await get_tree().create_timer(0.6).timeout
	get_tree().paused = false
	for n: Node in level.get_children():
		if n is WaveManager or n is Spawner:
			n.queue_free()
	var player: Node2D = get_tree().get_first_node_in_group(&"player") as Node2D
	var cam: Camera2D = player.get_node(^"Camera2D")
	if OS.get_environment("NOSMOOTH") != "":
		cam.position_smoothing_enabled = false
	player.global_position = Vector2(Balance.ARENA_SIZE, Balance.ARENA_SIZE) * 0.5
	await get_tree().create_timer(0.8).timeout
	var dir: String = OS.get_environment("DIR") if OS.get_environment("DIR") != "" else "ul"
	var acts: Array[StringName] = [&"move_left"]
	if dir == "ul":
		acts = [&"move_left", &"move_up"]
	elif dir == "dr":
		acts = [&"move_right", &"move_down"]
	for a: StringName in acts:
		Input.action_press(a)
	await get_tree().create_timer(0.6).timeout
	var shots: Array[Image] = []
	var lines: PackedStringArray = []
	for i: int in FRAMES:
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		var w: int = img.get_width()
		var h: int = img.get_height()
		shots.append(img.get_region(Rect2i(w / 2 - 150, h / 2 - 150, 300, 300)))
		lines.append("%d,%d,%f,%f" % [i, Time.get_ticks_usec(), player.global_position.x, player.global_position.y])
	var csv: FileAccess = FileAccess.open(out + "/times.csv", FileAccess.WRITE)
	for l: String in lines:
		csv.store_line(l)
	csv.close()
	for i: int in shots.size():
		shots[i].save_png("%s/f_%03d.png" % [out, i])
	get_tree().quit()
