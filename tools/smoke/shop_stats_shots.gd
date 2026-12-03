extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DIR: String = "res://tools/_preview/shop_stats"


func _ready() -> void:
	Profile.sandbox = true
	process_mode = Node.PROCESS_MODE_ALWAYS
	Settings.art_style = "new"
	_run.call_deferred()


func _shot(label: String) -> void:
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, label]))


func _key(code: Key) -> void:
	for down: bool in [true, false]:
		var event: InputEventKey = InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = down
		Input.parse_input_event(event)
		await get_tree().create_timer(0.15).timeout


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	GameState.character = &"guard"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.4).timeout
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	GameState.weapons.clear()
	for weapon: Array in [[&"mosin", 2], [&"pipe_gun", 1], [&"pipe_gun", 3], [&"mop", 2], [&"crossbow", 1], [&"lighter", 1]]:
		GameState.add_weapon(weapon[0], weapon[1])
	GameState.damage_this_wave = {&"mosin": 4210.0, &"pipe_gun": 12880.0, &"mop": 990.0, &"crossbow": 2400.0, &"turret": 640.0, &"dash": 120.0}
	GameState.coins = 60
	GameState.shop_offers.assign(ShopLibrary.fill_offers([], 2))
	var shop: LevelUpScreen = level.get_node(^"LevelUpScreen")
	shop._queue.clear()
	shop._show_choices()
	await get_tree().create_timer(1.6).timeout
	await _shot("1_shop")
	await _key(KEY_W)
	await _key(KEY_A)
	print("STATS focus on button=", shop._stats_button.has_focus())
	await _shot("2_focus")
	await _key(KEY_SPACE)
	await get_tree().create_timer(0.4).timeout
	print("STATS open=", shop._stats_panel != null)
	await _shot("3_panel")
	await _key(KEY_ESCAPE)
	await get_tree().create_timer(0.4).timeout
	var pause: CanvasItem = level.get_node(^"PauseMenu/Root")
	print("STATS closed=", shop._stats_panel == null, " pause_opened=", pause.visible, " shop_visible=", shop._root.visible)
	await _shot("4_back")
	get_tree().quit()
