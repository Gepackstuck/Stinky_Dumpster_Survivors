extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const OUT: String = "res://tools/_preview/y13_8"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_current_screen(0)
	DisplayServer.window_set_size(Vector2i(1500, 640))
	Profile.sandbox = true
	Settings.art_style = "new"
	ArtStyle.dock_in_sandbox = true
	_run.call_deferred()


func _snap(tag: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [OUT, tag]))


func _wait(sec: float) -> void:
	await get_tree().create_timer(sec, true, false, true).timeout


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	await _wait(1.0)
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await _wait(1.0)
	var down: InputEventKey = InputEventKey.new()
	down.keycode = KEY_1
	down.physical_keycode = KEY_1
	down.pressed = true
	Input.parse_input_event(down)
	await _wait(3.0)
	var ui: Node = level.find_child("LevelUpScreen", true, false)
	GameState.coins = 300
	GameState.wave = 4
	GameState.special_waves[5] = &"normal"
	EventBus.wave_ended.emit(4)
	await _wait(2.0)
	var ev: Node = get_tree().get_first_node_in_group(&"wave_event")
	if ev != null:
		ev.call("choose", 1)
		await _wait(1.0)
	await _wait(6.0)
	print("SHOP docked=%s busy=%s paused=%s" % [ArtStyle.docked(), ArtStyle.dock_busy(), get_tree().paused])
	await _snap("flow_shop_docked")
	var entry: Dictionary = GameState.weapons[0].duplicate()
	GameState.weapons.append(entry)
	var can: bool = GameState.find_merge_partner(0) >= 0
	print("MERGE possible=%s weapons_before=%d" % [can, GameState.weapons.size()])
	if can:
		GameState.merge_weapons(0)
	ui.call("_refresh_shop")
	print("MERGE weapons_after=%d" % GameState.weapons.size())
	ui.call("_on_next_pressed")
	for i: int in 6:
		await _wait(0.5)
		print("NEXT t=%.1f busy=%s paused=%s" % [(i + 1) * 0.5, ArtStyle.dock_busy(), get_tree().paused])
	await _wait(8.0)
	print("NEXT_END busy=%s paused=%s wave=%d" % [ArtStyle.dock_busy(), get_tree().paused, GameState.wave])
	await _snap("flow_after_next")
	for node: Node in level.find_children("*", "CanvasLayer", true, false):
		var shown: bool = node.visible
		for child: Node in node.get_children():
			if child is Control and child.visible:
				print("VIS layer=%s child=%s" % [node.name, child.name])
	print("PAUSED %s wave=%d lvl=%d queue=%s" % [get_tree().paused, GameState.wave, GameState.level, ui.get("_queue")])
	EventBus.roulette_requested.emit()
	for tag: String in ["rl_a", "rl_b", "rl_c"]:
		await _wait(0.6)
		await _snap(tag)
		print("RL %s paused=%s view=%s" % [tag, get_tree().paused, ArtStyle.tv_view_rect()])
	print("FLOW DONE")
	get_tree().quit()
