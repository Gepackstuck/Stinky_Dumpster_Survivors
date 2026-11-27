extends Node

const PLAYER: PackedScene = preload("res://scenes/player/player.tscn")
const OUT: String = "res://tools/_preview/idle/"
const SHOTS: int = 80
const GAP: float = 0.04


func _ready() -> void:
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	GameState.reset_run()
	GameState.character = StringName(OS.get_environment("HERO") if OS.get_environment("HERO") != "" else "squid")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var bg: ColorRect = ColorRect.new()
	bg.color = Color(0.16, 0.14, 0.13)
	bg.size = Vector2(Balance.ARENA_SIZE, Balance.ARENA_SIZE)
	add_child(bg)
	var player: Node2D = PLAYER.instantiate()
	player.position = Vector2(Balance.ARENA_SIZE, Balance.ARENA_SIZE) * 0.5
	add_child(player)
	await get_tree().create_timer(0.5).timeout
	for i in SHOTS:
		if i in [6, 30, 54, 70]:
			var act: StringName = [&"move_right", &"move_left", &"move_down", &"move_up"][[6, 30, 54, 70].find(i)]
			Input.action_press(act)
			await get_tree().create_timer(0.5).timeout
			Input.action_release(act)
		await get_tree().create_timer(GAP).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		var r: Rect2i = Rect2i(img.get_width() / 2 - 160, img.get_height() / 2 - 200, 320, 320)
		img.get_region(r).save_png("%s%03d.png" % [OUT, i])
	print("IDLE SHOTS DONE")
	get_tree().quit()
