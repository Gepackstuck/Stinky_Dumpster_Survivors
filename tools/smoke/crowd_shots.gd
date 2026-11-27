extends Node
## Кадр всего экрана в толпе (40 врагов, 5 стволов, крысы): проверка читаемости. tools/_preview/crowd_N.png. Оконный режим.

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = OS.get_environment("ART") if OS.get_environment("ART") != "" else "new"
	_run.call_deferred()


func _run() -> void:
	GameState.character = StringName(OS.get_environment("HERO") if OS.get_environment("HERO") != "" else "guard")
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.2).timeout
	if GameState.character == &"hobo":
		var ev: InputEventKey = InputEventKey.new()
		ev.keycode = KEY_1
		ev.physical_keycode = KEY_1
		ev.pressed = true
		Input.parse_input_event(ev)
		await get_tree().create_timer(0.6).timeout
	get_tree().paused = false
	GameState.weapons.clear()
	for w: Array in [[&"mosin", 2], [&"pipe_gun", 2], [&"mop", 3], [&"crossbow", 2], [&"lighter", 2]]:
		GameState.add_weapon(w[0], w[1])
	GameState.items[&"dead_rat"] = 3
	EventBus.items_changed.emit()
	var player: Node2D = get_tree().get_first_node_in_group(&"player") as Node2D
	var hb: HurtboxComponent = player.get_node(^"Hurtbox")
	var ids: Array[StringName] = [&"squid_gopnik", &"chaser", &"microbe", &"cockroach", &"spitter", &"charger", &"bruiser", &"npc_bot", &"wifi_ghost", &"looter", &"healer", &"blinker", &"thief", &"shield_bearer", &"mirror", &"egg", &"mamka", &"glutton", &"trash_bin"]
	for k: int in (0 if OS.get_environment("NOENEMY") != "" else 40):
		EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, ids[k % ids.size()], player.global_position + Vector2.from_angle(k * 0.37) * randf_range(60.0, 170.0), 4.0)
	for i: int in 24:
		hb.grant_invulnerability(1.0)
		GameState.xp = 0
		await get_tree().create_timer(0.15).timeout
		if i in [2, 4, 6, 14, 22]:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/crowd_%d.png" % i))
	print("CROWD DONE")
	get_tree().quit()
