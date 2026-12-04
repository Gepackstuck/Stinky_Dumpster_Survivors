extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(60.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.jelly = true
	_run.call_deferred()


func _run() -> void:
	if OS.get_environment("SIZE") != "":
		var parts: PackedStringArray = OS.get_environment("SIZE").split("x")
		await get_tree().create_timer(0.5).timeout
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_size(Vector2i(int(parts[0]), int(parts[1])))
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.0).timeout
	level.find_child("LevelUpScreen", true, false).get_node(^"Root").hide()
	get_tree().paused = false
	await get_tree().create_timer(2.5).timeout
	await _shot("0_still")
	var hud: CanvasLayer = level.get_node(^"Hud")
	Input.action_press(&"move_right")
	await get_tree().create_timer(0.25).timeout
	await _shot("1_right")
	print("RIGHT hud=%s" % hud.offset)
	await get_tree().create_timer(1.2).timeout
	await _shot("2_running")
	print("RUN hud=%s" % hud.offset)
	Input.action_release(&"move_right")
	Input.action_press(&"move_down")
	await get_tree().create_timer(1.0).timeout
	await _shot("3_down")
	print("DOWN hud=%s" % hud.offset)
	Input.action_release(&"move_down")
	await get_tree().create_timer(1.5).timeout
	print("STOP hud=%s" % hud.offset)
	var panel: SettingsPanel = SettingsPanel.new()
	level.get_node(^"PauseMenu").add_child(panel)
	get_tree().paused = true
	await get_tree().create_timer(1.0, true, false, true).timeout
	await _shot("4_settings")
	get_tree().quit()


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("OUT"), name])
