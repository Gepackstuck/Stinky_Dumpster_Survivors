extends Node

const DIR: String = "res://tools/_preview/menu3d"
const MENU: String = "res://scenes/ui/main_menu.tscn"
const VICTORY: GDScript = preload("res://scripts/ui/victory_cutscene.gd")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	seed(11)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	Profile.enemy_kills = {&"squid_gopnik": 5, &"chaser": 3, &"boss_uk": 1, &"mirror": 2, &"bruiser": 4}
	var menu: Control = load(MENU).instantiate()
	get_tree().root.add_child(menu)
	get_tree().current_scene = menu
	await get_tree().create_timer(2.0).timeout
	await _shot("menu")
	menu.queue_free()
	await get_tree().process_frame
	var select: CassetteSelect = CassetteSelect.new()
	add_child(select)
	await get_tree().create_timer(1.5).timeout
	await _shot("cassette")
	select.queue_free()
	await get_tree().process_frame
	var book: Bestiary = Bestiary.new()
	add_child(book)
	await get_tree().create_timer(1.0).timeout
	await _shot("bestiary")
	book._select(Balance.ENEMIES.keys().find(&"boss_uk"))
	await get_tree().create_timer(1.0).timeout
	await _shot("bestiary_boss")
	book.queue_free()
	await get_tree().process_frame
	var intro: BossIntro = BossIntro.new()
	add_child(intro)
	intro.show_bosses([&"boss_rat_queen"])
	await get_tree().create_timer(1.0, true, false, true).timeout
	await _shot("intro_early")
	await get_tree().create_timer(1.8, true, false, true).timeout
	await _shot("intro")
	await get_tree().create_timer(2.0, true, false, true).timeout
	GameState.character = &"plumber"
	var win: Control = VICTORY.new()
	add_child(win)
	await get_tree().create_timer(2.5).timeout
	await _shot("victory")
	get_tree().quit()


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, name]))
	print("SHOT ", name)
