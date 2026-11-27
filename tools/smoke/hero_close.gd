extends Node
## Герой крупным планом в ботинках: tools/_preview/hero_close_<вид>.png. Оконный режим. HERO=<id> выбирает героя.

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	GameState.character = StringName(OS.get_environment("HERO") if OS.get_environment("HERO") != "" else "hobo")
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
	GameState.add_item(ItemLibrary.SHOES)
	var player: Node2D = get_tree().get_first_node_in_group(&"player") as Node2D
	var cam: Camera2D = player.get_node(^"Camera2D")
	cam.zoom = Vector2.ONE * 3.0
	await get_tree().create_timer(0.6).timeout
	for view: Array in [["side", Vector2.LEFT], ["front", Vector2.DOWN], ["back", Vector2.UP]]:
		Input.action_press(&"move_left" if view[1] == Vector2.LEFT else (&"move_down" if view[1] == Vector2.DOWN else &"move_up"))
		await get_tree().create_timer(0.5).timeout
		Input.action_release(&"move_left")
		Input.action_release(&"move_down")
		Input.action_release(&"move_up")
		await get_tree().create_timer(0.1).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/hero_close_%s.png" % view[0]))
	get_tree().quit()
