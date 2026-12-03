extends Node

const OUT: String = "res://tools/_preview/mouse"
const MARK: Color = Color(1.0, 0.0, 1.0)
const MARK_ALT: Color = Color(0.0, 1.0, 0.0)
const PER_STATE: int = 10
const EDGE: float = 2.0
const WATCHDOG_SEC: float = 420.0
const MARK_NOISE: float = 4.0
const SIDES: Array[Vector2] = [Vector2(0.5, 0.5), Vector2(0.0, 0.5), Vector2(1.0, 0.5), Vector2(0.5, 0.0), Vector2(0.5, 1.0), Vector2(0.0, 0.0), Vector2(1.0, 1.0)]
const WINDOW: Vector2i = Vector2i(1433, 600)

var _bad: int = 0
var _total: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(WINDOW)
	Profile.sandbox = true
	Profile.danger_unlocked = 3
	Settings.art_style = "new"
	Settings.fx_quality = 2
	ArtStyle.dock_in_sandbox = true
	_run.call_deferred()


func _wait(sec: float) -> void:
	await get_tree().create_timer(sec, true, false, true).timeout


func _open(path: String) -> Node:
	if get_tree().current_scene != null and get_tree().current_scene != self:
		get_tree().current_scene.queue_free()
	await _wait(0.3)
	var packed: PackedScene = load(path)
	var scene: Node = packed.instantiate()
	get_tree().root.add_child(scene)
	get_tree().current_scene = scene
	await _wait(2.0)
	return scene


func _key(code: Key) -> void:
	for pressed: bool in [true, false]:
		var ev: InputEventKey = InputEventKey.new()
		ev.keycode = code
		ev.physical_keycode = code
		ev.pressed = pressed
		Input.parse_input_event(ev)
		await _wait(0.1)


func _buttons(node: Node, out: Array[BaseButton]) -> void:
	if node is BaseButton:
		var button: BaseButton = node
		var rect: Rect2 = button.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, button.size)
		if button.is_visible_in_tree() and not button.disabled and get_viewport().get_visible_rect().has_point(rect.get_center()):
			out.append(button)
	for child: Node in node.get_children():
		_buttons(child, out)


func _frame() -> Image:
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()


func _find_mark(first: Image, second: Image) -> Vector2:
	var sum: Vector2 = Vector2.ZERO
	var count: int = 0
	for y: int in range(0, first.get_height(), 2):
		for x: int in range(0, first.get_width(), 2):
			var c: Color = first.get_pixel(x, y)
			if c.r < 0.5 or c.b < 0.5 or c.g > 0.35:
				continue
			var o: Color = second.get_pixel(x, y)
			if o.g < 0.5 or o.r > 0.4 or o.b > 0.4:
				continue
			sum += Vector2(x, y)
			count += 1
	return sum / float(count) if count > 0 else Vector2(-1.0, -1.0)


func _motion(pos: Vector2) -> void:
	var ev: InputEventMouseMotion = InputEventMouseMotion.new()
	ev.position = pos
	ev.global_position = pos
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _mark(point: Vector2) -> Vector2:
	var layer: CanvasLayer = CanvasLayer.new()
	layer.layer = 119
	var dot: ColorRect = ColorRect.new()
	dot.color = MARK
	dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dot.size = Vector2(2.0, 2.0)
	dot.position = point - dot.size * 0.5
	layer.add_child(dot)
	get_tree().root.add_child(layer)
	await _frame()
	var first: Image = await _frame()
	dot.color = MARK_ALT
	await _frame()
	var second: Image = await _frame()
	layer.queue_free()
	return _find_mark(first, second)


func _rect_of(button: BaseButton) -> Rect2:
	return button.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, button.size)


func _probe(tag: String) -> void:
	await _wait(2.5)
	var found: Array[BaseButton] = []
	_buttons(get_tree().root, found)
	var step: int = maxi(ceili(float(found.size()) / float(PER_STATE)), 1)
	var shot: Image = await _frame()
	shot.save_png(ProjectSettings.globalize_path("%s/%s.png" % [OUT, tag]))
	var scale: Vector2 = Vector2(get_window().size) / Vector2(shot.get_size())
	print("PROBE %s buttons=%d docked=%s" % [tag, found.size(), ArtStyle.docked()])
	for i: int in range(0, found.size(), step):
		var button: BaseButton = found[i]
		if not is_instance_valid(button) or not button.is_visible_in_tree():
			continue
		for side: Vector2 in SIDES:
			if not is_instance_valid(button) or not button.is_visible_in_tree():
				break
			var rect: Rect2 = _rect_of(button)
			var inner: Rect2 = rect.grow(-EDGE)
			var point: Vector2 = inner.position + inner.size * side
			var at: Vector2 = await _mark(point)
			if at.x < 0.0 or ArtStyle.mouse_to_view(at * scale).distance_to(point) > MARK_NOISE:
				at = await _mark(point)
			if at.x < 0.0 or ArtStyle.mouse_to_view(at * scale).distance_to(point) > MARK_NOISE:
				print("PROBE %s nomark '%s' %s %s" % [tag, button.get("text"), side, point])
				continue
			_motion(Vector2(3.0, 3.0))
			await _wait(0.05)
			_motion(at * scale)
			await _wait(0.08)
			if not is_instance_valid(button):
				break
			var hovered: Control = get_viewport().gui_get_hovered_control()
			_total += 1
			if hovered == null or not (hovered == button or button.is_ancestor_of(hovered)):
				_bad += 1
				print("PROBE %s MISS '%s' side=%s point=%s window=%s calc=%s hovered=%s" % [tag, button.get("text"), side, point, at * scale, ArtStyle.mouse_to_view(at * scale), hovered])
	print("PROBE %s total=%d miss=%d" % [tag, _total, _bad])


func _probe_danger(select: Node) -> void:
	var icons: Array = select.get("_danger_nodes")
	for d: int in [2, 0, 3, 1]:
		if not is_instance_valid(select):
			break
		var icon: TextureRect = icons[d]
		for side: Vector2 in SIDES:
			var inner: Rect2 = icon.get_global_rect().grow(-EDGE)
			var at: Vector2 = await _mark(inner.position + inner.size * side)
			select.set("_danger", 1 if d != 1 else 0)
			var shot: Image = await _frame()
			_click(at * (Vector2(get_window().size) / Vector2(shot.get_size())))
			await _wait(0.1)
			_total += 1
			if select.get("_danger") != d:
				_bad += 1
				print("PROBE danger MISS %d side=%s got=%s" % [d, side, select.get("_danger")])
	print("PROBE danger total=%d miss=%d" % [_total, _bad])


func _click(pos: Vector2) -> void:
	for pressed: bool in [true, false]:
		var ev: InputEventMouseButton = InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.pressed = pressed
		ev.position = pos
		ev.global_position = pos
		Input.parse_input_event(ev)
		Input.flush_buffered_events()


func _death() -> Node:
	GameState.character = &"hobo"
	var level: Node = await _open("res://scenes/levels/main.tscn")
	await _key(KEY_1)
	await _wait(4.0)
	EventBus.player_died.emit()
	await _wait(7.0)
	await _probe("death")
	print("PROBE DEATH paused=%s docked=%s total=%d bad=%d" % [get_tree().paused, ArtStyle.docked(), _total, _bad])
	get_tree().paused = false
	return await _open("res://scenes/levels/main.tscn")


func _shop() -> void:
	GameState.character = &"hobo"
	var level: Node = await _open("res://scenes/levels/main.tscn")
	var screen: Node = level.find_child("LevelUpScreen", true, false)
	await _probe("start")
	screen.call("_on_card_pressed", 0)
	await _wait(4.0)
	GameState.coins = 300
	GameState.wave = 4
	EventBus.wave_ended.emit(4)
	await _wait(2.5)
	var event: Node = get_tree().get_first_node_in_group(&"wave_event")
	if event != null:
		await _probe("event")
		event.call("choose", 1)
	await _wait(2.0)
	await _probe("levelup")
	for n: int in 8:
		if screen.get("_shop_mode"):
			break
		screen.call("_on_card_pressed", 0)
		await _wait(1.0)
	await _probe("shop")
	screen.call("_open_menu", 0)
	await _probe("slot_menu")
	screen.call("_close_menu")
	screen.call("_open_stats")
	await _probe("shop_stats")


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	await _wait(1.5)
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	await _wait(1.5)
	DisplayServer.window_set_size(WINDOW)
	DisplayServer.window_set_position(DisplayServer.screen_get_position(DisplayServer.window_get_current_screen()) + Vector2i(30, 80))
	get_tree().create_timer(WATCHDOG_SEC, true, false, true).timeout.connect(get_tree().quit)
	await _wait(1.0)
	print("PROBE window=%s view=%s" % [get_window().size, get_viewport().get_visible_rect().size])
	if OS.get_environment("ONLY") == "shop":
		await _shop()
		print("PROBE DONE miss=%d of %d" % [_bad, _total])
		get_tree().quit()
		return
	if OS.get_environment("ONLY") == "death":
		await _death()
		get_tree().quit()
		return
	var menu: Node = await _open("res://scenes/ui/main_menu.tscn")
	await _probe("menu")
	menu.call("_open_settings")
	await _probe("settings")
	menu = await _open("res://scenes/ui/main_menu.tscn")
	menu.call("_open_modes")
	await _probe("modes")
	menu = await _open("res://scenes/ui/main_menu.tscn")
	menu.call("_open_bestiary")
	await _probe("bestiary")
	var select: Node = await _open("res://scenes/ui/cassette_select.tscn")
	await _probe("cassettes")
	await _probe_danger(select)
	select.call("_toggle_book")
	await _probe("book")
	select.call("_toggle_book")
	select.call("_toggle_shelf")
	await _probe("shelf")
	GameState.character = &"hobo"
	var level: Node = await _open("res://scenes/levels/main.tscn")
	level = await _death()
	var pause: Node = level.find_child("PauseMenu", true, false)
	await _key(KEY_1)
	pause.call("_open")
	await _probe("pause")
	pause.call("_open_inventory")
	await _probe("inventory")
	await _shop()
	print("PROBE DONE miss=%d of %d" % [_bad, _total])
	get_tree().quit()
