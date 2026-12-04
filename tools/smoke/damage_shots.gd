extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(60.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.damage_numbers = 2
	_run.call_deferred()


func _run() -> void:
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.0).timeout
	level.find_child("LevelUpScreen", true, false).get_node(^"Root").hide()
	get_tree().paused = false
	var player: Node2D = level.get_node(^"Player")
	await get_tree().create_timer(2.0).timeout
	for round_index: int in 3:
		var spots: Array[Vector2] = [Vector2(-90.0, -20.0), Vector2(-45.0, -40.0), Vector2(45.0, -30.0), Vector2(95.0, 5.0), Vector2(-60.0, 40.0), Vector2(50.0, 45.0)]
		for i: int in spots.size():
			DamageNumber.spawn(get_tree(), player.global_position + spots[i], [7.0, 24.0, 138.0, 12.0, 56.0, 9.0][i], i != 0 and i != 3)
		await get_tree().create_timer([0.05, 0.2, 0.4][round_index]).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/dmg_%d.png" % [OS.get_environment("OUT"), round_index])
		await get_tree().create_timer(1.0).timeout
	for k: int in 18:
		EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, [&"squid_gopnik", &"chaser", &"spitter", &"bruiser"][k % 4], player.global_position + Vector2.from_angle(k * 0.35) * randf_range(55.0, 90.0), 40.0)
	var hurtbox: HurtboxComponent = player.get_node(^"Hurtbox")
	hurtbox.grant_invulnerability(30.0)
	await get_tree().create_timer(1.2).timeout
	for k: int in 30:
		DamageNumber.spawn(get_tree(), player.global_position + Vector2(randf_range(20.0, 100.0), randf_range(-60.0, 10.0)), randf_range(200.0, 3500.0), true)
	await get_tree().create_timer(0.2).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/dmg_pile.png" % OS.get_environment("OUT"))
	get_tree().quit()
