extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DIR: String = "res://tools/_preview/companions"
const NEEDED: Array = [&"pets", &"dogs", &"pigeons", &"mines", &"lamps", &"mortars"]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	seed(4)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	var kept: float = Settings.tilt_zoom
	Settings.tilt_zoom = Balance.TILT_ZOOM_MAX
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
	await get_tree().create_timer(3.0).timeout
	get_tree().paused = false
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var hurt: HurtboxComponent = player.get_node(^"Hurtbox")
	hurt.grant_invulnerability(60.0)
	GameState.weapons.clear()
	EventBus.weapons_changed.emit()
	var classes: Array[GDScript] = [preload("res://scripts/weapons/pet_rat.gd"), preload("res://scripts/weapons/pet_dog.gd"), preload("res://scripts/weapons/pet_pigeon.gd"), preload("res://scripts/weapons/pet_ghost.gd"), preload("res://scripts/weapons/pet_ghost.gd"), preload("res://scripts/weapons/buddy_dog.gd"), preload("res://scripts/weapons/turret_structure.gd"), preload("res://scripts/weapons/mine_structure.gd"), preload("res://scripts/weapons/lamp_structure.gd"), preload("res://scripts/weapons/mortar_structure.gd")]
	Profile.dog_wear = "cloak"
	Profile.dog_name = "ШАРИК"
	var made: Array[Node2D] = []
	for index: int in classes.size():
		var one: Node2D = classes[index].new()
		if one is TurretStructure:
			one.set(&"weapon_id", &"turret")
		if index == 4:
			one.set(&"kind", &"granny")
		if index < 6:
			one.set(&"player", player)
		level.add_child(one)
		one.global_position = player.global_position + Vector2((index % 5 - 2) * 55.0, -60.0 if index < 5 else 55.0)
		made.append(one)
	await get_tree().create_timer(0.4).timeout
	await _shot("calm")
	for k: int in 14:
		EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, &"squid_gopnik", player.global_position + Vector2.from_angle(k * 0.5) * 170.0, 30.0)
	await get_tree().create_timer(1.6).timeout
	await _shot("fight")
	await get_tree().create_timer(0.35).timeout
	await _shot("fight_b")
	var panel: KennelPanel = KennelPanel.new()
	var cover: CanvasLayer = CanvasLayer.new()
	cover.layer = 30
	level.add_child(cover)
	cover.add_child(panel)
	await get_tree().create_timer(0.8).timeout
	await _shot("kennel")
	Settings.tilt_zoom = kept
	get_tree().quit()


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, name]))
	print("SHOT %s fps=%d" % [name, Engine.get_frames_per_second()])
