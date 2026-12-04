extends Node

const CASSETTE: String = "res://scenes/ui/cassette_select.tscn"

var _aspect: int = -1
var _flat: float = -1.0
var _changes: int = 0
var _watch: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = 1000
	get_tree().create_timer(60.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Profile.danger_unlocked = 4
	Profile.last_danger = 1
	Settings.art_style = "new"
	ArtStyle.dock_in_sandbox = true
	_run.call_deferred()


func _process(_delta: float) -> void:
	var aspect: int = get_window().content_scale_aspect
	var flat: float = snappedf(ArtStyle.frame_flat(), 0.01)
	if _watch and (aspect != _aspect or absf(flat - _flat) > 0.005):
		_changes += 1
		var scene: Node = get_tree().current_scene
		print("JUMP aspect=%d frame_flat=%.2f scene=%s" % [aspect, flat, scene.name if scene != null else &"none"])
	_aspect = aspect
	_flat = flat


func _run() -> void:
	reparent(get_tree().root)
	get_tree().current_scene = null
	await _wait(0.6)
	Profile.selected = &"squid"
	get_tree().change_scene_to_file(CASSETTE)
	await _wait(2.0)
	_watch = true
	print("STEP insert")
	_press(&"ui_accept")
	await _wait(4.2)
	print("STEP back")
	_press(&"menu_back")
	await _wait(4.0)
	print("STEP insert again")
	_press(&"ui_accept")
	await _wait(4.2)
	print("STEP play")
	_press(&"ui_accept")
	await _wait(5.0)
	print("ASPECT changes=%d" % _changes)
	get_tree().quit()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout


func _press(action: StringName) -> void:
	for pressed: bool in [true, false]:
		var event: InputEventAction = InputEventAction.new()
		event.action = action
		event.pressed = pressed
		Input.parse_input_event(event)
