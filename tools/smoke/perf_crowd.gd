extends Node
## Замер FPS под нагрузкой (как в бою: толпа, 6 стволов, предметы). PERF_OFF=post,lights,ysort,volume,shadows,impact,props,hud,border;
## ENEMIES=N - сколько врагов, PERF_SEC=N - сколько секунд мерить (по умолчанию 12), PERF_VSYNC=1 - не отключать вертикальную синхронизацию.
## По умолчанию синхронизация выключена: иначе FPS упирается в герцовку монитора и разница между настройками не видна.
## PERF_720=1 — окно 1280×720, PERF_SHOT — путь к PNG перед замером, PERF_SEED — начальное зерно.
## Результат в stdout строкой PERF: fps средний, p10, p1 (худшие), мс кадра. Оконный режим, нужен реальный экран.

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if OS.get_environment("PERF_VSYNC") != "1":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)   # без синхронизации кадры идут подряд: замер честнее
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.impact = 1
	if OS.get_environment("PERF_FX") != "":
		Settings.fx_quality = int(OS.get_environment("PERF_FX"))   # 0/1/2: сколько эффектов экрана считать
		Settings.changed.emit()
	_run.call_deferred()


func _run() -> void:
	if OS.get_environment("PERF_720") == "1":
		await get_tree().create_timer(1.0).timeout
		get_window().mode = Window.MODE_WINDOWED
		await get_tree().create_timer(1.0).timeout
		get_window().size = Vector2i(1280, 720)
	if OS.has_environment("PERF_SEED"):
		seed(int(OS.get_environment("PERF_SEED")))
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
	var player: Node2D = get_tree().get_first_node_in_group(&"player") as Node2D
	player.get_node(^"Hurtbox").grant_invulnerability(999.0)
	var count: int = int(OS.get_environment("ENEMIES")) if OS.get_environment("ENEMIES") != "" else 150
	var ids: Array[StringName] = [&"squid_gopnik", &"chaser", &"microbe", &"cockroach", &"spitter", &"charger", &"bruiser", &"npc_bot", &"healer", &"egg", &"mamka", &"glutton"]
	var off: PackedStringArray = OS.get_environment("PERF_OFF").split(",")
	if OS.has_environment("PERF_SEED"):
		seed(int(OS.get_environment("PERF_SEED")))
	var holder: Node = level.get_node(^"Enemies")
	for k: int in count:
		EnemyBase.spawn_enemy(holder, player, ids[k % ids.size()], player.global_position + Vector2.from_angle(k * 0.41) * randf_range(60.0, 260.0), 6.0)
	await get_tree().create_timer(2.0).timeout
	_apply_off(level, off)
	if OS.get_environment("PERF_VSYNC") != "1":
		Engine.max_fps = 0
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	print("SIZE ", get_window().size, " draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	if OS.get_environment("PERF_SHOT") != "":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("PERF_SHOT"))
	var sec: float = float(OS.get_environment("PERF_SEC")) if OS.get_environment("PERF_SEC") != "" else 12.0
	var rounds: int = int(OS.get_environment("PERF_ROUNDS")) if OS.get_environment("PERF_ROUNDS") != "" else 1
	var post_rect: ColorRect = _post_rect(level)
	# В одном процессе раунды идут подряд: машина в одном состоянии, пост включается и выключается по очереди,
	# разница между раундами - это и есть цена эффекта, без шума запусков.
	for round_i: int in rounds:
		var post_on: bool = rounds <= 1 or round_i % 2 == 0
		if rounds > 1 and post_rect != null:
			post_rect.visible = post_on
			await get_tree().process_frame
			await get_tree().process_frame
		var times: Array[float] = []
		var t_end: float = Time.get_ticks_msec() / 1000.0 + sec
		var last: float = Time.get_ticks_usec() / 1e6
		while Time.get_ticks_msec() / 1000.0 < t_end:
			await get_tree().process_frame
			var now: float = Time.get_ticks_usec() / 1e6
			times.append(now - last)
			last = now
			if holder.get_child_count() < count * 0.8:   # толпа не редеет: докидываем убитых
				for k: int in 10:
					EnemyBase.spawn_enemy(holder, player, ids[k % ids.size()], player.global_position + Vector2.from_angle(randf() * TAU) * randf_range(120.0, 260.0), 6.0)
		times.sort()
		var n: int = times.size()
		var sum: float = 0.0
		for x: float in times:
			sum += x
		var missed_60: int = n - times.bsearch(1.0 / 60.0, false)
		var missed_90: int = n - times.bsearch(1.0 / 90.0, false)
		print("FRAME_BUDGET frames=%d over_16.67ms=%.2f%% over_11.11ms=%.2f%%" % [n, 100.0 * missed_60 / n, 100.0 * missed_90 / n])
		var fps_avg: float = float(n) / sum
		var p1: float = 1.0 / times[int(n * 0.99)]
		var p10: float = 1.0 / times[int(n * 0.90)]
		print("PERF round=%d post=%d off=%s enemies=%d objects=%d fps_avg=%.1f p10=%.1f p1=%.1f worst_ms=%.1f tex_mb=%.1f vram_mb=%.1f" % [round_i, 1 if post_on else 0, ",".join(off), count, int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), fps_avg, p10, p1, times[n - 1] * 1000.0, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
	get_tree().quit()


## Экран постобработки мира (ColorRect с материалом в ветке уровня).
func _post_rect(level: Node) -> ColorRect:
	for n: Node in level.find_children("*", "ColorRect", true, false):
		var r: ColorRect = n as ColorRect
		if r.material != null:
			return r
	return null


func _apply_off(level: Node, off: PackedStringArray) -> void:
	if "impact" in off:
		Settings.impact = 0
	if "ysort" in off:
		level.y_sort_enabled = false
		level.get_node(^"Enemies").y_sort_enabled = false
	if "lights" in off:
		for n: Node in level.find_children("*", "Light2D", true, false):
			(n as Light2D).visible = false
	if "moon" in off:
		for n: Node in level.find_children("*", "DirectionalLight2D", true, false):
			n.visible = false
	if "propslights" in off:
		for n: Node in level.find_children("*", "PointLight2D", true, false):
			if n.get_parent() is Node2D and n.get_parent().get_parent() is ArenaProps:
				n.visible = false
	if "herolight" in off:
		for n: Node in level.find_children("*", "PointLight2D", true, false):
			if n.get_parent() is HdAtmosphere:
				n.visible = false
	if "q0" in off or "q1" in off:
		Settings.fx_quality = 0 if "q0" in off else 1
		Settings.changed.emit()
	if "post" in off:
		for n: Node in level.find_children("*", "ColorRect", true, false):
			if (n as ColorRect).material != null:
				(n as ColorRect).visible = false
	if "shadows" in off:
		for n: Node in level.find_children("HdShadow", "Sprite2D", true, false):
			n.visible = false
	if "volume" in off:
		for n: Node in level.find_children("*", "Sprite2D", true, false):
			var sp: Sprite2D = n as Sprite2D
			if sp.material is ShaderMaterial:
				(sp.material as ShaderMaterial).set_shader_parameter(&"volume", 0.0)
	if "props" in off:
		for n: Node in level.get_children():
			if n is ArenaProps:
				n.queue_free()
	if "border" in off:
		for n: Node in level.get_children():
			if n.get_script() != null and String(n.get_script().resource_path).ends_with("arena_border.gd"):
				n.queue_free()
	if "hud" in off:
		for n: Node in get_tree().root.find_children("*", "CanvasLayer", true, false):
			if n is Hud:
				(n as CanvasLayer).visible = false
