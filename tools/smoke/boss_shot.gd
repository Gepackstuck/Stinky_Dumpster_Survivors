extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	Profile.sandbox = true
	Settings.art_style = "new"
	process_mode = Node.PROCESS_MODE_ALWAYS
	_run.call_deferred()


func _run() -> void:
	var ids: Array[StringName] = [&"boss_mega_hamster", &"boss_zakhar", &"boss_uk", &"boss_blue_whale"]
	var k: int = 0
	for id: StringName in ids:
		GameState.character = &"hobo"
		var level: Node = MAIN.instantiate()
		get_tree().root.add_child(level)
		await get_tree().create_timer(3.4).timeout
		var ev: InputEventKey = InputEventKey.new()
		ev.keycode = KEY_1
		ev.physical_keycode = KEY_1
		ev.pressed = true
		Input.parse_input_event(ev)
		await get_tree().create_timer(1.2).timeout
		get_tree().paused = false
		var player: Node2D = get_tree().get_first_node_in_group(&"player") as Node2D
		EnemyBase.spawn_enemy(level, player, id, player.global_position + Vector2(80.0, 10.0), 1.0)
		await get_tree().create_timer(1.6).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/boss_%d.png" % k))
		k += 1
		level.queue_free()
		await get_tree().process_frame
	print("BOSS SHOT DONE")
	get_tree().quit()
