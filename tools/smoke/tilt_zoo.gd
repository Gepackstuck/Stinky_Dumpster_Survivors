extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const PUDDLE: PackedScene = preload("res://scenes/hazards/poop_puddle.tscn")
const CLOUD: PackedScene = preload("res://scenes/hazards/stink_cloud.tscn")
const TRUCK: PackedScene = preload("res://scenes/hazards/garbage_truck.tscn")
const XP: PackedScene = preload("res://scenes/pickups/xp_pickup.tscn")
const LAMP: GDScript = preload("res://scripts/weapons/lamp_structure.gd")
const MORTAR: GDScript = preload("res://scripts/weapons/mortar_structure.gd")
const DIR: String = "res://tools/_preview/tilt_zoo"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	GameState.character = &"guard"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.4).timeout
	get_tree().paused = false
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var hurt: HurtboxComponent = player.get_node(^"Hurtbox")
	var here: Vector2 = player.global_position
	GameState.weapons.clear()
	for w: Array in [[&"laser_pointer", 3], [&"extension_cord", 3], [&"slipper", 3]]:
		GameState.add_weapon(w[0], w[1])
	GameState.turret_count = 1
	GameState.pet_count = 2
	GameState.ghost_drunk_count = 1
	GameState.comp_counts[&"dogs"] = 1
	EventBus.items_changed.emit()
	var lamp: Node2D = LAMP.new()
	lamp.set(&"weapon_id", &"stink_lamp")
	level.add_child(lamp)
	lamp.global_position = here + Vector2(80.0, -70.0)
	var mortar: Node2D = MORTAR.new()
	mortar.set(&"weapon_id", &"cart_mortar")
	level.add_child(mortar)
	mortar.global_position = here + Vector2(-80.0, -70.0)
	EventBus.wave_started.emit(1)
	for i: int in 24:
		var gem: XpPickup = PoolManager.acquire(XP)
		level.get_node(^"Pickups").add_child(gem)
		gem.setup(here + Vector2.from_angle(i * 0.9) * (90.0 + i * 3.0), 1)
	var puddle: TimedHazard = PUDDLE.instantiate()
	level.add_child(puddle)
	puddle.setup(here + Vector2(-150.0, 60.0), 26.0, 0.0, 30.0)
	var cloud: TimedHazard = CLOUD.instantiate()
	level.add_child(cloud)
	cloud.setup(here + Vector2(150.0, 80.0), 30.0, 0.0, 30.0)
	var pile: ModPile = ModPile.new()
	level.add_child(pile)
	pile.global_position = here + Vector2(-170.0, -80.0)
	var stash: StashDumpster = StashDumpster.new()
	level.add_child(stash)
	stash.global_position = here + Vector2(180.0, -90.0)
	var ids: Array[StringName] = [&"boss_mega_hamster", &"boss_zakhar", &"boss_trash_golem"]
	for k: int in ids.size():
		EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, ids[k], here + Vector2(-190.0 + k * 190.0, -170.0), 30.0)
	level.get_node(^"Spawner").spawn_group(&"chaser", 10, 1.0)
	level.get_node(^"Spawner").spawn_group_near(&"chaser", 6, 1.0, here)
	for offset: Vector2 in [Vector2(-70.0, 50.0), Vector2(75.0, 40.0)]:
		EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, &"trash_bin", here + offset, 400.0)
	var truck: Node2D = TRUCK.instantiate()
	level.add_child(truck)
	truck.global_position = here + Vector2(-260.0, 130.0)
	for i: int in 40:
		hurt.grant_invulnerability(1.0)
		GameState.xp = 0
		if i == 18:
			GameState.wave_kind = &"boss"
			EventBus.wave_started.emit(1)
		if i == 6:
			HitFx.explosion(get_tree(), here + Vector2(110.0, 30.0), 45.0)
		await get_tree().create_timer(0.15).timeout
		if i in [2, 5, 14, 26, 39]:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/zoo_%d.png" % [DIR, i]))
	for enemy: Node in level.get_node(^"Enemies").get_children():
		var health: HealthComponent = enemy.get_node_or_null(^"HealthComponent")
		if health == null:
			health = enemy.get_node_or_null(^"Health")
		if health != null:
			health.take_damage(99999.0)
	player.global_position = Vector2(100.0, 100.0)
	for i: int in 6:
		hurt.grant_invulnerability(1.0)
		GameState.xp = 0
		await get_tree().create_timer(0.2).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(DIR + "/far.png"))
	print("ZOO DONE")
	get_tree().quit()
