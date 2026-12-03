extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DIR: String = "res://tools/_preview/light"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	seed(9)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.4).timeout
	var press: InputEventKey = InputEventKey.new()
	press.physical_keycode = KEY_1
	press.keycode = KEY_1
	press.pressed = true
	Input.parse_input_event(press)
	await get_tree().create_timer(3.5).timeout
	get_tree().paused = false
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var hurt: HurtboxComponent = player.get_node(^"Hurtbox")
	hurt.grant_invulnerability(60.0)
	var kinds: Array[StringName] = [&"squid_gopnik", &"microbe", &"npc_bot", &"charger", &"spitter", &"bruiser", &"chaser"]
	for k: int in 40:
		EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, kinds[k % kinds.size()], player.global_position + Vector2.from_angle(k * 0.9) * randf_range(60.0, 240.0), 50.0)
	await get_tree().create_timer(1.2).timeout
	await _shot("%s" % OS.get_environment("LIGHT"))
	get_tree().quit()


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, name]))
	print("SHOT %s fps=%d" % [name, Engine.get_frames_per_second()])
