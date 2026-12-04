extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const SHOT: PackedScene = preload("res://scenes/weapons/enemy_projectile.tscn")
const SPIT: Texture2D = preload("res://assets/sprites/proj_spit.png")

var _hurt: HurtboxComponent = null


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _process(_delta: float) -> void:
	if _hurt != null:
		_hurt.grant_invulnerability(1.0)


func _run() -> void:
	GameState.character = &"guard"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(1.0).timeout
	get_tree().paused = false
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	_hurt = player.get_node(^"Hurtbox")
	var shot: EnemyProjectile = PoolManager.acquire(SHOT)
	level.add_child(shot)
	shot.launch(Vector2(1390.0, 100.0), Vector2.RIGHT, 1.0, 1400.0, 0.1, SPIT)
	var turns: int = 0
	var was: float = 1.0
	var frames: int = 0
	while shot.is_inside_tree() and frames < 600:
		await get_tree().physics_frame
		frames += 1
		var now: float = signf(shot.get("_direction").x)
		if now != was:
			turns += 1
			was = now
	print("RICOCHET turns=%d gone=%s sec=%.1f" % [turns, not shot.is_inside_tree(), frames / 60.0])
	for i: int in 200:
		var extra: EnemyProjectile = PoolManager.acquire(SHOT)
		level.add_child(extra)
		extra.launch(Vector2(700.0, 100.0), Vector2.from_angle(i * 0.1), 1.0, 10.0, 3.0, SPIT)
	await get_tree().create_timer(0.3).timeout
	print("RICOCHET alive=%d cap=%d" % [get_tree().get_nodes_in_group(EnemyProjectile.GROUP).size(), Balance.ENEMY_SHOT_MAX])
	GameState.wave = 11
	var enemies: Node = level.get_node(^"Enemies")
	for i: int in 8:
		EnemyBase.spawn_enemy(enemies, player, &"spitter", player.global_position + Vector2.from_angle(i * 0.8) * 130.0, 20.0)
	for step: int in 3:
		await get_tree().create_timer(0.55 + step * 0.4).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("res://tools/_preview/ricochet_%d.png" % step)
		print("RICOCHET shots=%d" % get_tree().get_nodes_in_group(EnemyProjectile.GROUP).size())
	get_tree().quit()
