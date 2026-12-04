extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const AT: Array[float] = [0.2, 1.0, 2.2, 3.3, 4.2, 5.0, 6.4]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(60.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Settings.art_style = "new"
	OS.set_environment("INTRO", "1")
	if OS.get_environment("SEED") != "":
		seed(int(OS.get_environment("SEED")))
		GameState.seed_word = OS.get_environment("SEED")
	_run.call_deferred()


func _run() -> void:
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.0).timeout
	await _shot("0_choice")
	var screen: LevelUpScreen = level.find_child("LevelUpScreen", true, false)
	screen.call(&"_on_card_pressed", 0)
	while TiltIntro.active != null and not get_tree().paused:
		await get_tree().process_frame
	await get_tree().create_timer(0.05, true, false, true).timeout
	while TiltIntro.active != null and float(TiltIntro.active.get(&"_time")) == 0.0:
		await get_tree().process_frame
	var began: int = Time.get_ticks_msec()
	if OS.get_environment("SKIP") != "":
		await get_tree().create_timer(1.0, true, false, true).timeout
		var press: InputEventKey = InputEventKey.new()
		press.keycode = KEY_SPACE
		press.physical_keycode = KEY_SPACE
		press.pressed = true
		Input.parse_input_event(press)
		await get_tree().create_timer(1.0, true, false, true).timeout
		var hud: CanvasLayer = level.find_child("Hud", true, false)
		print("SKIP paused=%s intro=%s hud=%s sec=%.1f" % [get_tree().paused, TiltIntro.active != null, hud.visible, (Time.get_ticks_msec() - began) / 1000.0])
		get_tree().quit()
		return
	for index: int in AT.size():
		while (Time.get_ticks_msec() - began) / 1000.0 < AT[index]:
			await get_tree().process_frame
		await _shot("%d_%.1f" % [index + 1, AT[index]])
		print("T=%.1f paused=%s intro=%s left=%.1f" % [AT[index], get_tree().paused, TiltIntro.active != null, GameState.wave_time_left])
	get_tree().quit()


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("OUT"), name])
