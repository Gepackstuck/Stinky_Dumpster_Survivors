extends BossBrain
## Мусорный бак (нейтрал, как «дерево» в Brotato): стоит, не кусается. Разбей — получишь XP, иногда объедки (+ХП).

var _bar: WorldBar = null


func setup(owner_enemy: EnemyBase, player: Node2D) -> void:
	super.setup(owner_enemy, player)
	_bar = WorldBar.attach(owner_enemy, Balance.BIN_BAR_LIFT, Balance.BIN_BAR_COLOR)
	_show_health()


func physics_tick(_delta: float) -> void:
	_show_health()


func _exit_tree() -> void:
	if is_instance_valid(_bar):
		_bar.queue_free()


func _show_health() -> void:
	var pair: Vector2 = boss.health_pair()
	_bar.put(pair.x / maxf(pair.y, 1.0), "%d/%d" % [ceili(pair.x), ceili(pair.y)])


func on_death() -> void:
	EventBus.bin_destroyed.emit(boss.global_position)
	if randf() < Balance.BIN_LEVEL_CHANCE:
		GameState.grant_level()
		for i: int in Balance.BIN_LEVEL_DROPS:
			EventBus.xp_drop_requested.emit(boss.global_position + Vector2.from_angle(randf() * TAU) * randf_range(6.0, Balance.BIN_LEVEL_SCATTER), Balance.BIN_LEVEL_DROP_VALUE)
		HitFx.popup(boss.get_tree(), boss.global_position + Vector2(0.0, -26.0), "НА ДНЕ КЛАД: УРОВЕНЬ И ГОВНО", Color(0.97, 1.0, 0.0), 16.0, 1.6, true)
	if randf() < Balance.BIN_HEAL_CHANCE and is_instance_valid(target) and target.has_method(&"heal"):
		target.call(&"heal", Balance.BIN_HEAL_HP)
		HitFx.chatter(boss.get_tree(), boss.global_position + Vector2(0.0, -12.0), "+%d ХП: ПОЖРАЛ ОБЪЕДКИ" % int(Balance.BIN_HEAL_HP), Color(0.2235, 1.0, 0.0784), 14.0, 1.0)
