extends Node

const MENU: PackedScene = preload("res://scenes/ui/main_menu.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/logo"))
	await get_tree().create_timer(1.0).timeout
	var menu: Node = MENU.instantiate()
	get_tree().root.add_child(menu)
	get_tree().current_scene = menu
	await get_tree().create_timer(1.0).timeout
	for i: int in 8:
		await RenderingServer.frame_post_draw
		get_tree().root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/logo/f%d.png" % i))
		await get_tree().create_timer(0.35).timeout
	print("LOGO DONE")
	get_tree().quit()
