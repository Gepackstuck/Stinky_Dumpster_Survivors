extends Node
## Кадры импакта: бой, огонь, крит, цепь, салют и лужа. tools/_preview/impact_*.png (полный экран).
## Запуск: Godot --windowed res://tools/smoke/impact_shots.tscn

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.impact = 2
	Settings.language = "ru"
	TranslationServer.set_locale("ru")
	_run.call_deferred()


func _run() -> void:
	GameState.character = &"guard"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(2.6).timeout
	get_tree().paused = false
	GameState.weapons.clear()
	GameState.add_weapon(&"mop", 4)
	GameState.add_weapon(&"mosin", 3)
	GameState.add_weapon(&"blowtorch", 3)
	var player: Node2D = get_tree().get_first_node_in_group(&"player") as Node2D
	var hb: HurtboxComponent = player.get_node(^"Hurtbox")
	hb.grant_invulnerability(120.0)
	for k: int in 16:
		EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, [&"squid_gopnik", &"chaser", &"spitter", &"bruiser"][k % 4],
				player.global_position + Vector2.from_angle(float(k) * 0.44) * randf_range(35.0, 82.0), 1.0)
	await get_tree().create_timer(1.5).timeout
	await _shot("impact_1")

	# Чистая сцена: убираем волну и оружие, чтобы разглядеть отдельные эффекты.
	(level.get_node(^"WaveManager") as Node).set_process(false)
	(level.get_node(^"Spawner") as Node).call(&"clear_all")
	GameState.weapons.clear()
	EventBus.weapons_changed.emit()
	await get_tree().create_timer(0.6).timeout
	var at: Vector2 = player.global_position

	# Огонь: один враг горит.
	var burner: EnemyBase = EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, &"microbe", at + Vector2(72.0, -4.0), 1.0)
	if burner != null:
		burner.ignite(5.0, 9.0)
	await get_tree().create_timer(0.45).timeout
	await _shot("impact_2")
	if burner != null:
		burner.hit_by_weapon(99999.0, Vector2.DOWN * 30.0, &"mosin")
	await get_tree().create_timer(0.5).timeout

	# Крит, мясные ошмётки, пыль и хвост рывка.
	HitFx.crit_ring(get_tree(), at + Vector2(26.0, -8.0))
	HitFx.meat(get_tree(), at + Vector2(-24.0, 8.0), Color(0.78, 0.08, 0.12), Vector2.LEFT, 10)
	HitFx.dust(get_tree(), at + Vector2(32.0, 14.0), 7, true)
	HitFx.dash_trail(get_tree(), at + Vector2(-90.0, 37.0), at + Vector2(14.0, 37.0))
	await get_tree().create_timer(0.06).timeout
	await _shot("impact_3")

	await get_tree().create_timer(0.35).timeout
	# Разные оружия - разные импакты: пуля мосинки и дуга швабры рядом.
	var bullet_target: EnemyBase = EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, &"bruiser", at + Vector2(-76.0, -24.0), 1.0)
	var slash_target: EnemyBase = EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, &"bruiser", at + Vector2(76.0, -24.0), 1.0)
	if bullet_target != null:
		bullet_target.hit_by_weapon(8.0, Vector2.LEFT * 140.0, &"mosin")
	if slash_target != null:
		slash_target.hit_by_weapon(8.0, Vector2.RIGHT * 140.0, &"mop")
	await get_tree().create_timer(0.03).timeout
	await _shot("impact_7")

	# Цепь пикапов и серия убийств в HUD.
	for i: int in 7:
		HitFx.chain(get_tree(), at + Vector2.from_angle(float(i) * 0.9) * randf_range(45.0, 110.0), at + Vector2(0.0, -4.0))
	EventBus.kill_chain.emit(12, at)
	await get_tree().create_timer(0.05).timeout
	await _shot("impact_4")

	# Салют за элиту/босса.
	HitFx.fireworks(get_tree(), at + Vector2(0.0, -52.0))
	await get_tree().create_timer(0.24).timeout
	await _shot("impact_5")

	# Трупы от мощного оружия: мосинка и взрыв выбивают тело.
	var heavy_target: EnemyBase = EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, &"microbe", at + Vector2(-96.0, 34.0), 1.0)
	var boom_target: EnemyBase = EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, &"microbe", at + Vector2(96.0, 34.0), 1.0)
	if heavy_target != null:
		heavy_target.hit_by_weapon(99999.0, Vector2.LEFT * 300.0, &"mosin")
	if boom_target != null:
		boom_target.hit_by_weapon(99999.0, Vector2.RIGHT * 360.0, &"tin_bomb")
	await get_tree().create_timer(0.16).timeout
	await _shot("impact_8")

	# Расползающаяся лужа: убиваем слизня рядом.
	var slime: EnemyBase = EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, &"microbe", at + Vector2(-78.0, 26.0), 1.0)
	if slime != null:
		slime.hit_by_weapon(99999.0, Vector2.RIGHT * 40.0, &"mop")
	await get_tree().create_timer(0.28).timeout
	await _shot("impact_6")
	print("IMPACT SHOTS DONE")
	get_tree().quit()


func _shot(label: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path("res://tools/_preview/%s.png" % label))
	print("SHOT ", label)
