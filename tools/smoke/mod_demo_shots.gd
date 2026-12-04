extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const OUT: String = "res://tools/_preview/roulette"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _snap(tag: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OUT, tag])


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	GameState.character = &"hobo"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(1.0).timeout
	var screen: RouletteScreen = level.get_node(^"RouletteScreen")
	EventBus.roulette_requested.emit()
	await get_tree().create_timer(1.0, true).timeout
	await _snap("0_channels")
	await EventBus.roulette_done
	print("MOD roulette done")
	screen._root.visible = true
	screen._title.text = ""
	get_tree().paused = true
	var wanted: PackedStringArray = OS.get_environment("MODS").split(",", false)
	for mod: StringName in Balance.WAVE_MODS:
		if not wanted.is_empty() and not String(mod) in wanted:
			continue
		if screen._demo != null:
			screen._demo.queue_free()
		screen._reveal(mod)
		await get_tree().create_timer(1.55, true).timeout
		await _snap(mod)
		print("MOD ", mod)
	get_tree().quit()
