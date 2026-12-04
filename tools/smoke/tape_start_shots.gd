extends Node

const CASSETTE: String = "res://scenes/ui/cassette_select.tscn"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(70.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Profile.danger_unlocked = 4
	Profile.last_danger = 0
	Settings.art_style = "new"
	ArtStyle.dock_in_sandbox = true
	_run.call_deferred()


func _run() -> void:
	reparent(get_tree().root)
	get_tree().current_scene = null
	await _wait(0.6)
	for hero: StringName in [&"hobo", &"squid"]:
		Profile.selected = hero
		get_tree().paused = false
		get_tree().change_scene_to_file(CASSETTE)
		await _wait(2.0)
		await _shot("%s_select" % hero)
		_press(&"ui_accept")
		await _wait(4.2)
		_press(&"ui_accept")
		while get_tree().current_scene == null or get_tree().current_scene.name != &"Main":
			await get_tree().process_frame
		var clock: float = 0.0
		ArtStyle.landing.connect(func() -> void:
			await _wait(0.2)
			await _shot("%s_drop" % hero), CONNECT_ONE_SHOT)
		for mark: float in [0.1, 0.9, 1.4, 1.9, 2.2, 2.5, 5.6]:
			await _wait(mark - clock)
			clock = mark
			await _shot("%s_game_%d" % [hero, int(mark * 10.0)])
		await _shot("%s_choice" % hero)
		if GameState.weapons.is_empty():
			_press(&"pick_card_1")
		await _wait(1.8)
		await _shot("%s_after" % hero)
		print("START %s weapons=%d wave=%d paused=%s" % [hero, GameState.weapons.size(), GameState.wave, get_tree().paused])
		await _wait(0.5)
	get_tree().quit()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout


func _press(action: StringName) -> void:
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
