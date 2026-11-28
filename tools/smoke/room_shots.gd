extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")

const SIZES: Array[Vector2i] = [Vector2i(3440, 1440), Vector2i(3440, 970), Vector2i(1280, 720)]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.impact = 1
	_run.call_deferred()


func _resize(size: Vector2i) -> void:
	DisplayServer.window_set_size(size)
	await get_tree().create_timer(0.4).timeout


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/room"))
	await get_tree().create_timer(1.0).timeout
	for size: Vector2i in SIZES:
		await _arena(size)
	print("ROOM DONE")
	get_tree().quit()


func _arena(size: Vector2i) -> void:
	await _resize(size)
	get_tree().paused = false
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
	GameState.weapons.clear()
	for w: Array in [[&"mosin", 2], [&"pipe_gun", 2], [&"mop", 3], [&"crossbow", 2], [&"lighter", 2], [&"slingshot", 2]]:
		GameState.add_weapon(w[0], w[1])
	GameState.items[&"dead_rat"] = 3
	GameState.wave = 8
	EventBus.items_changed.emit()
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var hurtbox: HurtboxComponent = player.get_node(^"Hurtbox")
	hurtbox.grant_invulnerability(999.0)
	var ids: Array[StringName] = [&"squid_gopnik", &"chaser", &"microbe", &"cockroach", &"spitter", &"charger", &"bruiser", &"npc_bot", &"healer", &"egg", &"mamka", &"glutton"]
	var holder: Node = level.get_node(^"Enemies")
	for k: int in 60:
		EnemyBase.spawn_enemy(holder, player, ids[k % ids.size()], player.global_position + Vector2.from_angle(k * 0.41) * randf_range(60.0, 260.0), 6.0)
	Settings.fx_quality = 2
	Settings.changed.emit()
	await get_tree().create_timer(2.0).timeout
	await RenderingServer.frame_post_draw
	_save("%dx%d_combat.png" % [size.x, size.y])
	var vis: bool = ArtStyle.room_props().props_visible()
	print("props_visible=%s for %dx%d" % [str(vis), size.x, size.y])
	if size == Vector2i(3440, 970):
		for state: StringName in [&"idle", &"loading", &"chew"]:
			ArtStyle.room_props().set_console_state(state)
			await get_tree().create_timer(0.8).timeout
			await RenderingServer.frame_post_draw
			_crop_save("console_%s.png" % state, 0, 108, 196, 110)
	get_tree().paused = true
	level.queue_free()
	get_tree().current_scene = null
	await get_tree().process_frame
	get_tree().paused = false


func _save(name: String) -> void:
	get_tree().root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/room/" + name))


func _crop_save(name: String, vx: float, vy: float, vw: float, vh: float) -> void:
	var img: Image = get_tree().root.get_texture().get_image()
	var vp: Vector2 = get_viewport().get_visible_rect().size
	var sx: float = float(img.get_width()) / vp.x
	var sy: float = float(img.get_height()) / vp.y
	var rect: Rect2i = Rect2i(int(vx * sx), int(vy * sy), int(vw * sx), int(vh * sy))
	img.get_region(rect).save_png(ProjectSettings.globalize_path("res://tools/_preview/room/" + name))
