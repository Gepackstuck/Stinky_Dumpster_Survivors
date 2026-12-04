extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DIR: String = "res://tools/_preview/wave_end"

var _ended: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.4).timeout
	var press: InputEventKey = InputEventKey.new()
	press.physical_keycode = KEY_1
	press.keycode = KEY_1
	press.pressed = true
	Input.parse_input_event(press)
	await get_tree().create_timer(1.0).timeout
	get_tree().paused = false
	var waves: WaveManager = level.get_node(^"WaveManager")
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var hurt: HurtboxComponent = player.get_node(^"Hurtbox")
	hurt.grant_invulnerability(60.0)
	waves.set_process(false)
	var charger: EnemyBase = EnemyBase.spawn_enemy(level.get_node(^"Enemies"), player, &"charger", player.global_position + Vector2(-160.0, -40.0), 100.0)
	GameState.weapons.clear()
	EventBus.weapons_changed.emit()
	var tries: int = 0
	while charger.actor_action() != "windup" and tries < 300:
		tries += 1
		await get_tree().create_timer(0.02).timeout
	await get_tree().create_timer(0.3).timeout
	await _shot("1_dash_path")
	await get_tree().create_timer(1.5).timeout
	var stash: StashDumpster = StashDumpster.new()
	level.add_child(stash)
	stash.global_position = player.global_position
	var held: int = GameState.items.values().reduce(func(sum: int, n: int) -> int: return sum + n, 0)
	await get_tree().create_timer(2.0).timeout
	await _shot("2_prize_badge")
	print("PRIZE pending=%d paused=%s" % [GameState.pending_prizes.size(), get_tree().paused])
	for k: int in 60:
		EventBus.xp_drop_requested.emit(player.global_position + Vector2.from_angle(k * 0.7) * randf_range(120.0, 420.0), 1)
	Telegraph.circle(get_tree(), player.global_position + Vector2(60.0, 0.0), 30.0, 20.0)
	await get_tree().create_timer(0.2).timeout
	EventBus.wave_ended.connect(func(_w: int) -> void:
		_ended = true
		print("END pickups=%d scoped=%d enemies=%d" % [get_tree().get_nodes_in_group(&"pickups").size(), get_tree().get_nodes_in_group(&"wave_scoped").size(), get_tree().get_nodes_in_group(&"enemies").size()]))
	var began: int = Time.get_ticks_msec()
	await waves._end_wave()
	print("END done=%s sec=%.2f level=%d" % [_ended, (Time.get_ticks_msec() - began) / 1000.0, GameState.level])
	await get_tree().create_timer(1.0).timeout
	var pick: PrizePick = get_tree().get_first_node_in_group(&"prize_pick")
	var screen: LevelUpScreen = level.find_child("LevelUpScreen", true, false)
	var cards: Control = screen.get_node(^"Root")
	await _shot("3_prize")
	print("PRIZE open=%s level_screen=%s paused=%s" % [pick != null, cards.visible, get_tree().paused])
	pick.choose(1)
	await get_tree().create_timer(2.0).timeout
	var now: int = GameState.items.values().reduce(func(sum: int, n: int) -> int: return sum + n, 0)
	await _shot("4_after")
	print("PRIZE items %d -> %d level_screen=%s paused=%s" % [held, now, cards.visible, get_tree().paused])
	cards.hide()
	get_tree().paused = false
	await get_tree().create_timer(2.0).timeout
	GameState.run_active = true
	waves._start_wave(7)
	GameState.wave_kind = &"elite"
	EventBus.wave_started.emit(7)
	await get_tree().create_timer(0.5, true, false, true).timeout
	print("ELITE paused=%s" % get_tree().paused)
	get_tree().paused = false
	Profile.sandbox = false
	var menu: PauseMenu = level.find_child("PauseMenu", true, false)
	menu.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	AudioManager.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	await get_tree().create_timer(0.3, true, false, true).timeout
	Profile.sandbox = true
	await _shot("5_focus")
	print("FOCUS out paused=%s muted=%s" % [get_tree().paused, AudioServer.is_bus_mute(0)])
	menu.notification(NOTIFICATION_APPLICATION_FOCUS_IN)
	AudioManager.notification(NOTIFICATION_APPLICATION_FOCUS_IN)
	print("FOCUS in paused=%s muted=%s" % [get_tree().paused, AudioServer.is_bus_mute(0)])
	get_tree().quit()


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [DIR, name]))
	print("SHOT %s" % name)
