extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DIR: String = "res://tools/_preview/icons"

var _hurt: HurtboxComponent


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _process(_delta: float) -> void:
	if is_instance_valid(_hurt):
		_hurt.grant_invulnerability(1.0)


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	GameState.character = &"guard"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.4).timeout
	get_tree().paused = false
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	_hurt = player.get_node(^"Hurtbox")
	for weapon: StringName in [&"mosin", &"mop", &"sock"]:
		GameState.add_weapon(weapon, 2)
	for item: StringName in [&"pot", &"dirty_glasses", &"dead_rat", &"battery"]:
		GameState.items[item] = 1
	EventBus.items_changed.emit()
	GameState.level += 1
	EventBus.player_leveled_up.emit(GameState.level)
	GameState.coins = 500
	EventBus.wave_ended.emit(1)
	await get_tree().create_timer(2.5).timeout
	await _shot("first")
	await get_tree().create_timer(0.5).timeout
	await _shot("first_b")
	for k: int in 3:
		_tap(KEY_SPACE)
		await get_tree().create_timer(1.6).timeout
		await _shot("step_%d" % k)
		await get_tree().create_timer(0.45).timeout
		await _shot("step_%d_b" % k)
	_tap(KEY_D)
	await get_tree().create_timer(0.8).timeout
	await _shot("moved")
	get_tree().quit()


func _tap(code: Key) -> void:
	for pressed: bool in [true, false]:
		var event: InputEventKey = InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = pressed
		Input.parse_input_event(event)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, name]))
	print("SHOT ", name)
