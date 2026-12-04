extends Node

const CASSETTE: String = "res://scenes/ui/cassette_select.tscn"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(50.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Profile.danger_unlocked = 5
	Profile.last_danger = 0
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	reparent(get_tree().root)
	get_tree().current_scene = null
	await _wait(0.6)
	get_tree().change_scene_to_file(CASSETTE)
	await _wait(0.55)
	await _shot("pick_enter")
	await _wait(1.4)
	await _shot("pick_start")
	for step: int in 3:
		_action(&"move_right")
		await _wait(0.2)
	await _wait(0.8)
	await _shot("pick_moved")
	_action(&"ui_accept")
	await _wait(1.0)
	await _shot("pick_going_in")
	await _wait(2.2)
	await _shot("pick_ask")
	_action(&"menu_back")
	await _wait(1.0)
	await _shot("pick_back_out")
	await _wait(1.6)
	await _shot("pick_back_shelf")
	_action(&"ui_accept")
	await _wait(3.2)
	for step: int in 5:
		_action(&"move_right")
		await _wait(1.1)
		await _shot("pick_level_%d" % (step + 1))
	_action(&"move_left")
	await _wait(1.0)
	await _shot("pick_danger")
	_action(&"ui_accept")
	var clock: float = 0.0
	for mark: float in [0.5, 0.95, 1.35, 1.75, 2.55]:
		await _wait(mark - clock)
		clock = mark
		await _shot("pick_insert_%d" % int(mark * 10.0))
	await _wait(1.6)
	await _shot("pick_game")
	get_tree().paused = false
	SceneFlow.from_arena = true
	SceneFlow.return_kind = &"death"
	get_tree().change_scene_to_file(CASSETTE)
	clock = 0.0
	for mark: float in [0.5, 1.5, 2.4, 3.1, 3.7, 4.8]:
		await _wait(mark - clock)
		clock = mark
		await _shot("pick_death_%d" % int(mark * 10.0))
	get_tree().quit()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout


func _action(action: StringName) -> void:
	for pressed: bool in [true, false]:
		var event: InputEventAction = InputEventAction.new()
		event.action = action
		event.pressed = pressed
		Input.parse_input_event(event)


func _shot(label: String) -> void:
	await RenderingServer.frame_post_draw
	var image: Image = get_viewport().get_texture().get_image()
	image.resize(image.get_width() / 2, image.get_height() / 2)
	image.save_png("%s/%s.png" % [OS.get_environment("OUT"), label])
