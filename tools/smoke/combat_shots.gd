extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const SHOT: PackedScene = preload("res://scenes/weapons/enemy_projectile.tscn")
const SPIT: Texture2D = preload("res://assets/sprites/proj_spit.png")
const WRENCH: Texture2D = preload("res://assets/sprites/proj_wrench.png")
const LETTER: Texture2D = preload("res://assets/sprites/proj_letter_1040.png")
const CROWD: Array[StringName] = [&"squid_gopnik", &"chaser", &"microbe", &"cockroach", &"spitter", &"charger", &"bruiser", &"looter"]
const ARMS: Array[StringName] = [&"slingshot", &"pipe_gun", &"mosin", &"crossbow", &"lighter", &"bottle"]
const MOMENTS: int = 6
const MOMENT_SEC: float = 0.45

var _level: Node
var _hurt: HurtboxComponent
var _player: Node2D


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	Settings.damage_numbers = 2
	_run.call_deferred()


func _process(_delta: float) -> void:
	if is_instance_valid(_hurt):
		_hurt.grant_invulnerability(1.0)
		GameState.xp = 0


func _run() -> void:
	seed(11)
	DirAccess.make_dir_recursive_absolute(OS.get_environment("OUT"))
	GameState.character = &"guard"
	_level = MAIN.instantiate()
	get_tree().root.add_child(_level)
	get_tree().current_scene = _level
	_level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.4).timeout
	var level_up: Node = _level.find_child("LevelUpScreen", true, false)
	level_up.get_node(^"Root").hide()
	get_tree().paused = false
	GameState.weapons.clear()
	for id: StringName in ARMS:
		GameState.add_weapon(id, 2)
	_player = get_tree().get_first_node_in_group(&"player")
	_hurt = _player.get_node(^"Hurtbox")
	await get_tree().create_timer(1.0).timeout
	var targets: Array[EnemyBase] = []
	for k: int in 8:
		var target: EnemyBase = EnemyBase.spawn_enemy(_level.get_node(^"Enemies"), _player, CROWD[k], _player.global_position + Vector2.from_angle(k * TAU / 8.0 + 0.2) * 150.0, 400.0)
		target.set_physics_process(false)
		targets.append(target)
	_volley()
	for moment: int in 5:
		await get_tree().create_timer(0.23).timeout
		await _shot("range_%d" % moment)
	for target: EnemyBase in targets:
		target.queue_free()
	_crowd(80, 55.0, 230.0, 6.0)
	for moment: int in MOMENTS:
		_volley()
		await get_tree().create_timer(MOMENT_SEC).timeout
		await _shot("crowd_%d" % moment)
		if moment % 2 == 1:
			_crowd(25, 90.0, 230.0, 6.0)
	_crowd(45, 35.0, 120.0, 400.0)
	await get_tree().create_timer(0.5).timeout
	await _shot("tough")
	GameState.weapons.clear()
	EventBus.weapons_changed.emit()
	await get_tree().create_timer(1.5).timeout
	Settings.damage_numbers = 0
	var victims: Array[Node] = get_tree().get_nodes_in_group(&"enemies")
	for i: int in victims.size():
		var enemy: EnemyBase = victims[i]
		if i % 2 == 0 and enemy.global_position.distance_to(_player.global_position) < 200.0:
			enemy.hit_by_weapon(100000.0)
	for step: int in 4:
		await get_tree().create_timer([0.03, 0.07, 0.12, 0.4][step]).timeout
		await _shot("death_%d" % step)
	_player.get_tree().call_group(&"enemies", &"queue_free")
	await get_tree().create_timer(0.8).timeout
	var ring: Array[EnemyBase] = []
	for k: int in 7:
		var enemy: EnemyBase = EnemyBase.spawn_enemy(_level.get_node(^"Enemies"), _player, CROWD[k], _player.global_position + Vector2.from_angle(k * TAU / 7.0) * 75.0, 400.0)
		enemy.set_physics_process(false)
		ring.append(enemy)
	await get_tree().create_timer(0.8).timeout
	await _shot("ring_alive")
	for enemy: EnemyBase in ring:
		enemy.hit_by_weapon(100000.0)
	for step: int in 3:
		await get_tree().create_timer(0.07).timeout
		await _shot("ring_%d" % step)
	await get_tree().create_timer(1.0).timeout
	var boss: EnemyBase = EnemyBase.spawn_enemy(_level.get_node(^"Enemies"), _player, Balance.ELITE_POOL[0], _player.global_position + Vector2(110.0, -30.0), 1.0)
	await get_tree().create_timer(1.0).timeout
	boss.hit_by_weapon(5.0)
	await get_tree().create_timer(0.03).timeout
	await _shot("elite_hit")
	boss.hit_by_weapon(1000000.0)
	await get_tree().create_timer(0.1).timeout
	await _shot("elite_death")
	get_tree().quit()


func _crowd(count: int, near: float, far: float, hp_mult: float) -> void:
	for k: int in count:
		var at: Vector2 = _player.global_position + Vector2.from_angle(randf() * TAU) * randf_range(near, far)
		EnemyBase.spawn_enemy(_level.get_node(^"Enemies"), _player, CROWD[k % CROWD.size()], at, hp_mult)


func _volley() -> void:
	var textures: Array[Texture2D] = [SPIT, WRENCH, LETTER]
	for k: int in 12:
		var from: Vector2 = _player.global_position + Vector2.from_angle(k * TAU / 12.0 + randf()) * randf_range(120.0, 190.0)
		var shot: EnemyProjectile = PoolManager.acquire(SHOT) as EnemyProjectile
		_level.add_child(shot)
		shot.launch(from, from.direction_to(_player.global_position), 1.0, 70.0, 3.0, textures[k % textures.size()])


func _shot(label: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("OUT"), label])
