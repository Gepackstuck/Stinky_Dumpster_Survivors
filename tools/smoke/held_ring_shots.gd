extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DIR: String = "res://tools/_preview/held"
const SETS: Array[Array] = [[&"lighter"], [&"mosin", &"mop", &"sock"], [&"mosin", &"pipe_gun", &"mop", &"crossbow", &"lighter", &"slingshot"], [&"blowtorch", &"bottle", &"condensed_milk", &"extension_cord", &"frying_pan", &"laser_pointer"], [&"plunger", &"rolling_pin", &"rotten_cheese", &"shiv", &"shovel", &"slipper"], [&"spray_can", &"syringe", &"tin_bomb", &"sock", &"mosin", &"mop"]]

var _hurt: HurtboxComponent


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _process(_delta: float) -> void:
	if is_instance_valid(_hurt):
		_hurt.grant_invulnerability(1.0)
		GameState.xp = 0


func _run() -> void:
	seed(5)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	var kept: float = Settings.tilt_zoom
	Settings.tilt_zoom = Balance.TILT_ZOOM_MAX
	GameState.character = &"guard"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.4).timeout
	get_tree().paused = false
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	_hurt = player.get_node(^"Hurtbox")
	await get_tree().create_timer(2.0).timeout
	for index: int in SETS.size():
		GameState.weapons.clear()
		for weapon: StringName in SETS[index]:
			GameState.add_weapon(weapon, 1 + index % 4)
		var group: Array[EnemyBase] = []
		for k: int in 4:
			var enemy: EnemyBase = EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, &"bruiser", player.global_position + Vector2.from_angle(index * 1.3 + k * 0.35) * (85.0 + k * 12.0), 4000.0)
			enemy.set_physics_process(false)
			group.append(enemy)
		await get_tree().create_timer(1.2).timeout
		await _shot("set_%d" % index)
		await get_tree().create_timer(0.45).timeout
		await _shot("set_%d_b" % index)
		for enemy: EnemyBase in group:
			enemy.vanish()
	Settings.tilt_zoom = kept
	Settings.save()
	get_tree().quit()


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var image: Image = get_viewport().get_texture().get_image()
	var middle: Vector2i = Vector2i(TiltView.to_screen(get_viewport(), get_tree().get_first_node_in_group(&"player").global_position) * Vector2(image.get_size()) / get_viewport().get_visible_rect().size)
	image.get_region(Rect2i(middle - Vector2i(285, 130), Vector2i(300, 220))).save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, name]))
	print("SHOT ", name)
