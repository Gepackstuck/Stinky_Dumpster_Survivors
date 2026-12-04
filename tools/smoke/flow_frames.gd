extends Node

const CASSETTE: String = "res://scenes/ui/cassette_select.tscn"
const STEP: float = 0.16
const SHOTS: int = 30


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(60.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Profile.danger_unlocked = 4
	Profile.last_danger = 1
	Settings.art_style = "new"
	ArtStyle.dock_in_sandbox = true
	OS.set_environment("INTRO", "1")
	_run.call_deferred()


func _run() -> void:
	reparent(get_tree().root)
	get_tree().current_scene = null
	await _wait(0.6)
	Profile.selected = StringName(OS.get_environment("HERO") if OS.get_environment("HERO") != "" else "squid")
	get_tree().change_scene_to_file(CASSETTE)
	await _wait(2.0)
	_press(&"ui_accept")
	await _wait(4.2)
	_press(&"ui_accept")
	for index: int in SHOTS:
		await RenderingServer.frame_post_draw
		var image: Image = get_viewport().get_texture().get_image()
		image.resize(image.get_width() / 4, image.get_height() / 4)
		image.save_png("%s/f_%05.2f.png" % [OS.get_environment("OUT"), index * STEP])
		await _wait(STEP)
	print("FLOW wave=%d weapons=%d" % [GameState.wave, GameState.weapons.size()])
	get_tree().quit()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout


func _press(action: StringName) -> void:
	for pressed: bool in [true, false]:
		var event: InputEventAction = InputEventAction.new()
		event.action = action
		event.pressed = pressed
		Input.parse_input_event(event)
