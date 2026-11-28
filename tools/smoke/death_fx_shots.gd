extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DELAYS: Array[float] = [0.1, 0.3, 0.5, 0.7, 0.9, 1.2]
const OUT_DIR: String = "res://tools/_preview/death_fx"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_current_screen(0)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.fx_quality = 2
	Settings.changed.emit()
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	await get_tree().create_timer(1.0).timeout
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(2.0).timeout
	for chew: bool in [false, true]:
		Profile.sandbox = false
		ArtStyle.play_death_fx(chew)
		Profile.sandbox = true
		var start: int = Time.get_ticks_msec()
		for delay: float in DELAYS:
			while float(Time.get_ticks_msec() - start) / 1000.0 < delay:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s_%d.png" % [OUT_DIR, "chew" if chew else "off", int(delay * 10.0)]))
		await get_tree().create_timer(1.0).timeout
		ArtStyle.play_power_on()
		await get_tree().create_timer(1.5).timeout
	print("DEATHFX DONE")
	get_tree().quit()
