extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const MENU: String = "res://scenes/ui/main_menu.tscn"
var DIR: String = "res://tools/_preview/tilt_battle" + ("_flat" if OS.get_environment("FLAT") != "" else "")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	GameState.character = &"guard"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.4).timeout
	get_tree().paused = false
	GameState.weapons.clear()
	for w: Array in [[&"mosin", 2], [&"pipe_gun", 2], [&"mop", 3], [&"crossbow", 2], [&"lighter", 2]]:
		GameState.add_weapon(w[0], w[1])
	GameState.items[&"dead_rat"] = 3
	EventBus.items_changed.emit()
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var hurt: HurtboxComponent = player.get_node(^"Hurtbox")
	var ids: Array[StringName] = [&"squid_gopnik", &"chaser", &"microbe", &"cockroach", &"spitter", &"charger", &"bruiser", &"npc_bot", &"wifi_ghost", &"looter", &"healer", &"blinker", &"thief", &"shield_bearer", &"mirror", &"egg", &"mamka", &"glutton", &"trash_bin"]
	for k: int in 40:
		EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, ids[k % ids.size()], player.global_position + Vector2.from_angle(k * 0.37) * randf_range(70.0, 200.0), 6.0)
	Telegraph.circle(get_tree(), player.global_position + Vector2(-90.0, 30.0), 40.0, 4.0)
	Telegraph.line(get_tree(), player.global_position + Vector2(40.0, -60.0), Vector2(1.0, -0.2), 160.0, 8.0, 4.0)
	for i: int in 30:
		hurt.grant_invulnerability(1.0)
		GameState.xp = 0
		await get_tree().create_timer(0.15).timeout
		if i == 6:
			HitFx.explosion(get_tree(), player.global_position + Vector2(100.0, 20.0), 40.0)
			HitFx.popup(get_tree(), player.global_position + Vector2(0.0, -40.0), "123", Color(1.0, 0.9, 0.1), 14.0, 1.5, true)
		if i in [2, 7, 12, 20, 29]:
			await _shot("fight_%d" % i)
	for k: int in 90:
		EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, ids[k % ids.size()], player.global_position + Vector2.from_angle(k * 0.71) * randf_range(60.0, 260.0), 8.0)
	for i: int in 6:
		hurt.grant_invulnerability(1.0)
		GameState.xp = 0
		await get_tree().create_timer(0.25).timeout
	await _bench(level, hurt)
	await _shot("crowd")
	if OS.get_environment("FLAT") != "":
		get_tree().quit()
		return
	for down: bool in [true, false]:
		var scope: InputEventKey = InputEventKey.new()
		scope.physical_keycode = KEY_Y
		scope.pressed = down
		Input.parse_input_event(scope)
		await get_tree().create_timer(0.1).timeout
	await get_tree().create_timer(0.5).timeout
	await _shot("scope_run")
	var keys: TiltZoomKeys = null
	for child: Node in level.get_children():
		if child is TiltZoomKeys:
			keys = child
	var press: InputEventKey = InputEventKey.new()
	press.physical_keycode = KEY_MINUS
	press.pressed = true
	if keys != null:
		keys._unhandled_key_input(press)
	await get_tree().create_timer(0.4).timeout
	await _shot("zoom_keys")
	get_tree().paused = true
	var pause_root: Control = level.get_node(^"PauseMenu/Root")
	pause_root.show()
	var settings: SettingsPanel = SettingsPanel.new()
	pause_root.add_child(settings)
	await get_tree().create_timer(0.4).timeout
	await _shot("settings")
	settings._open_zoom()
	await get_tree().create_timer(0.8).timeout
	await _shot("zoom_pause")
	get_tree().paused = false
	level.queue_free()
	await get_tree().process_frame
	var menu: Control = load(MENU).instantiate()
	get_tree().root.add_child(menu)
	get_tree().current_scene = menu
	await get_tree().create_timer(1.2).timeout
	menu._open_settings()
	await get_tree().create_timer(0.4).timeout
	menu._settings._open_zoom()
	await get_tree().create_timer(2.2).timeout
	await _shot("zoom_menu")
	Settings.tilt_zoom = Balance.TILT_ZOOM_DEFAULT
	Settings.save()
	get_tree().quit()


func _bench(level: Node, hurt: HurtboxComponent) -> void:
	var frames: int = Engine.get_frames_drawn()
	var began: int = Time.get_ticks_msec()
	var process: float = 0.0
	for i: int in 16:
		hurt.grant_invulnerability(1.0)
		GameState.xp = 0
		await get_tree().create_timer(0.25).timeout
		process += Performance.get_monitor(Performance.TIME_PROCESS)
	var seconds: float = float(Time.get_ticks_msec() - began) / 1000.0
	print("BENCH fps=%.1f process_ms=%.1f draws=%d enemies=%d" % [float(Engine.get_frames_drawn() - frames) / seconds, process / 16.0 * 1000.0, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)), level.get_node(^"Enemies").get_child_count()])


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, name]))
	print("SHOT %s fps=%d" % [name, Engine.get_frames_per_second()])
