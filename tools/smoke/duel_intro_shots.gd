extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(60.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.0).timeout
	level.find_child("LevelUpScreen", true, false).get_node(^"Root").hide()
	get_tree().paused = false
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	var banner: WaveBanner = level.find_child("WaveBanner", true, false)
	banner._show(0, "ВОЛНА 1", "СНАЧАЛА ОНИ ПРОСТО СМОТРЯТ. ПОТОМ ПОДХОДЯТ БЛИЖЕ И ПРИНЮХИВАЮТСЯ.", Color.YELLOW)
	await get_tree().create_timer(0.8).timeout
	await _shot("banner_long")
	await get_tree().create_timer(2.5).timeout
	for pair: Array in [[&"boss_blue_whale", &"boss_trash_golem"], [&"boss_zakhar", &"boss_uk"]]:
		EventBus.boss_spawned.emit(pair[0])
		EventBus.boss_spawned.emit(pair[1])
		await get_tree().create_timer(2.0, true, false, true).timeout
		await _shot("duel_%s" % pair[0])
		await get_tree().create_timer(0.9, true, false, true).timeout
		await get_tree().create_timer(1.2, true, false, true).timeout
		await _shot("duel_banner_%s" % pair[0])
		await get_tree().create_timer(3.0, true, false, true).timeout
	get_tree().quit()


func _shot(label: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("OUT"), label])
