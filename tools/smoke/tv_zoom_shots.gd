extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const MENU: PackedScene = preload("res://scenes/ui/main_menu.tscn")

const SIZES: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(3440, 1440)]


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
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/tv"))
	await get_tree().create_timer(1.0).timeout
	for size: Vector2i in SIZES:
		await _menu(size)
		await _arena(size)
	await _mouse_check()
	await _zoom()


func _mouse_check() -> void:
	await _resize(Vector2i(1280, 720))
	ArtStyle.set_tv_view(Rect2(Vector2.ZERO, Balance.TV_BODY_SIZE))
	var win: Vector2 = Vector2(get_window().size)
	var s: float = minf(win.x / Balance.TV_BODY_SIZE.x, win.y / Balance.TV_BODY_SIZE.y)
	var off: Vector2 = Vector2((win.x - Balance.TV_BODY_SIZE.x * s) * 0.5, (win.y - Balance.TV_BODY_SIZE.y * s) * 0.5)
	var center: Vector2 = off + Balance.TV_MAIN_RECT.get_center() * s
	var tl: Vector2 = off + Balance.TV_MAIN_RECT.position * s
	var br: Vector2 = off + (Balance.TV_MAIN_RECT.position + Balance.TV_MAIN_RECT.size) * s
	print("MOUSE center %s -> %s" % [center, ArtStyle.mouse_to_view(center)])
	print("MOUSE tl %s -> %s" % [tl, ArtStyle.mouse_to_view(tl)])
	print("MOUSE br %s -> %s" % [br, ArtStyle.mouse_to_view(br)])
	print("MOUSE wincenter %s -> %s" % [win * 0.5, ArtStyle.mouse_to_view(win * 0.5)])


func _menu(size: Vector2i) -> void:
	await _resize(size)
	get_tree().paused = false
	var menu: Node = MENU.instantiate()
	get_tree().root.add_child(menu)
	get_tree().current_scene = menu
	await get_tree().create_timer(1.5).timeout
	await RenderingServer.frame_post_draw
	_save("%dx%d_menu_main.png" % [size.x, size.y])
	menu.queue_free()
	get_tree().current_scene = null
	await get_tree().process_frame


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
	_save("%dx%d_combat_main.png" % [size.x, size.y])
	level.queue_free()
	get_tree().current_scene = null
	await get_tree().process_frame


func _zoom() -> void:
	await _resize(Vector2i(1280, 720))
	get_tree().paused = false
	var menu: Node = MENU.instantiate()
	get_tree().root.add_child(menu)
	get_tree().current_scene = menu
	await get_tree().create_timer(1.5).timeout
	ArtStyle.tv_zoom(&"top")
	await get_tree().create_timer(0.15).timeout
	await RenderingServer.frame_post_draw
	_save("1280x720_menu_zoom015.png")
	await get_tree().create_timer(0.15).timeout
	await RenderingServer.frame_post_draw
	_save("1280x720_menu_zoom030.png")
	await get_tree().create_timer(0.4).timeout
	await RenderingServer.frame_post_draw
	_save("1280x720_menu_zoom070.png")
	ArtStyle.tv_zoom(&"main")
	await get_tree().create_timer(0.9).timeout
	await RenderingServer.frame_post_draw
	_save("1280x720_menu_main_back.png")
	menu.queue_free()
	get_tree().current_scene = null
	print("TVZOOM DONE")
	get_tree().quit()


func _save(name: String) -> void:
	get_tree().root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/tv/" + name))
