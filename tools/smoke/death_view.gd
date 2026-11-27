extends Node
## Смерть врагов: ряд из 6 видов, убиваем разом и снимаем 10 кадров падения (tools/_preview/death_<ряд>_<кадр>.png). IDS=a,b,c,... Оконный режим.

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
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
	cam.zoom = Vector2.ONE * 1.4
	cam.position_smoothing_enabled = false
	var ids: PackedStringArray = OS.get_environment("IDS").split(",")
	var foes: Array[EnemyBase] = []
	for i: int in ids.size():
		var e: EnemyBase = EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, StringName(ids[i]), player.global_position + Vector2(-150.0 + i * 60.0, -30.0), 1.0)
		e.set_physics_process(false)
		foes.append(e)
	await get_tree().create_timer(0.5).timeout
	for e: EnemyBase in foes:
		(e.get_node(^"HealthComponent") as HealthComponent).take_damage(99999.0)
	for f: int in 12:
		await get_tree().create_timer(0.05).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.get_region(Rect2i(0, img.get_height() / 2 - 260, img.get_width(), 520)).save_png(ProjectSettings.globalize_path("res://tools/_preview/death_%s_%d.png" % [OS.get_environment("TAG"), f]))
	get_tree().quit()
