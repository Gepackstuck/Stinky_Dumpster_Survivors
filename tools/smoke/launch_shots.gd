extends Node

const AT: Array[float] = [0.35, 1.0, 1.9, 2.6, 3.2, 3.8, 4.35, 4.75, 5.8]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(60.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Settings.art_style = "new"
	OS.set_environment("LAUNCH", "1")
	_run.call_deferred()


func _run() -> void:
	var menu: Node = load("res://scenes/ui/main_menu.tscn").instantiate()
	await get_tree().create_timer(0.5).timeout
	get_tree().root.add_child(menu)
	get_tree().current_scene = menu
	var launch: LaunchScene = null
	while launch == null:
		await get_tree().process_frame
		for node: Node in get_tree().root.get_children():
			if node is LaunchScene:
				launch = node
	var began: int = Time.get_ticks_msec()
	for index: int in AT.size():
		while (Time.get_ticks_msec() - began) / 1000.0 < AT[index]:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%d_%.2f.png" % [OS.get_environment("OUT"), index, AT[index]])
		print("T=%.2f alive=%s fps=%.0f" % [AT[index], is_instance_valid(launch), Engine.get_frames_per_second()])
	get_tree().quit()
