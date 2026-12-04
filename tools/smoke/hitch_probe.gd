extends Node

const CASSETTE: String = "res://scenes/ui/cassette_select.tscn"

var _watch: bool = false
var _last: int = 0
var _began: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(60.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Settings.art_style = "new"
	ArtStyle.dock_in_sandbox = true
	_run.call_deferred()


func _process(_delta: float) -> void:
	var now: int = Time.get_ticks_msec()
	if _watch and now - _last > 25:
		var scene: Node = get_tree().current_scene
		print("GAP %d ms at %d scene=%s" % [now - _last, now - _began, scene.name if scene != null else &"-"])
	_last = now


func _run() -> void:
	reparent(get_tree().root)
	get_tree().current_scene = null
	await get_tree().create_timer(0.6).timeout
	for hero: StringName in [&"squid", &"squid"]:
		Profile.selected = hero
		get_tree().paused = false
		get_tree().change_scene_to_file(CASSETTE)
		await get_tree().create_timer(2.0).timeout
		_began = Time.get_ticks_msec()
		_watch = true
		print("PICK %s" % hero)
		for turn: int in 2:
			for pressed: bool in [true, false]:
				var event: InputEventAction = InputEventAction.new()
				event.action = &"ui_accept"
				event.pressed = pressed
				Input.parse_input_event(event)
			await get_tree().create_timer(0.3).timeout
			if turn == 0 and Profile.danger_unlocked <= 0:
				break
		await get_tree().create_timer(9.0, true, false, true).timeout
		_watch = false
	var t: int = Time.get_ticks_msec()
	var packed: PackedScene = load("res://scenes/levels/main.tscn")
	print("LOAD %d" % (Time.get_ticks_msec() - t))
	t = Time.get_ticks_msec()
	var level: Node = packed.instantiate()
	print("INSTANCE %d" % (Time.get_ticks_msec() - t))
	level.free()
	get_tree().quit()
