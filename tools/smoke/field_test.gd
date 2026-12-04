extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const SPEED: float = 4.0
const WAVE: int = 9

var _longest: float = 0.0
var _empty: float = 0.0
var _paid: int = 0
var _bare: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(90.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	await get_tree().create_timer(3.2).timeout
	level.find_child("LevelUpScreen", true, false).get_node(^"Root").hide()
	get_tree().paused = false
	var waves: WaveManager = level.get_node(^"WaveManager")
	var spawner: Spawner = level.get_node(^"Spawner")
	var hurtbox: HurtboxComponent = level.get_node(^"Player/Hurtbox")
	hurtbox.grant_invulnerability(600.0)
	GameState.weapons.clear()
	EventBus.weapons_changed.emit()
	EventBus.bare_kill.connect(func() -> void: _bare += 1)
	EventBus.enemy_died.connect(func(_id: StringName, _at: Vector2) -> void: _paid += 1)
	Engine.time_scale = SPEED
	waves._start_wave(WAVE)
	var duration: float = WaveRules.duration_sec(WAVE)
	var since_kill: float = 0.0
	while GameState.wave_time_left > 0.1:
		await get_tree().process_frame
		var delta: float = get_process_delta_time()
		since_kill += delta
		var alive: Array[Node] = get_tree().get_nodes_in_group(&"enemies")
		_empty = _empty + delta if alive.is_empty() else 0.0
		if GameState.wave_time_left < duration - 3.0:
			_longest = maxf(_longest, _empty)
		if since_kill >= 0.5:
			since_kill = 0.0
			for node: Node in alive:
				var enemy: EnemyBase = node as EnemyBase
				if enemy != null:
					enemy.hit_by_weapon(999999.0, Vector2.ZERO, &"mosin")
	print("FIELD longest_empty=%.2f kills=%d bare=%d pickups=%d pressure=%d" % [_longest, _paid, _bare, get_tree().get_nodes_in_group(&"pickups").size(), spawner.pressure()])
	get_tree().quit()
