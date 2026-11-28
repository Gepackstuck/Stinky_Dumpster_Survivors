extends Node

const SCREENS: Array[String] = ["res://scenes/ui/main_menu.tscn", "res://scenes/ui/cassette_select.tscn"]


func _ready() -> void:
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/"))
	for i in SCREENS.size():
		var scene: Node = (load(SCREENS[i]) as PackedScene).instantiate()
		get_tree().root.add_child(scene)
		get_tree().current_scene = scene
		await get_tree().create_timer(1.5).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/menu_%d.png" % i))
		scene.queue_free()
		await get_tree().process_frame
	print("MENU SHOTS DONE")
	get_tree().quit()
