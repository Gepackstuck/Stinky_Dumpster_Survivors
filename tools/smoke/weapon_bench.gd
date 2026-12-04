extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const ENEMY: PackedScene = preload("res://scenes/enemies/enemy_base.tscn")
const ENEMY_ID: StringName = &"squid_gopnik"
const CROWD: int = 16
const BENCH_HERO: StringName = &"guard"
const IMMORTAL: float = 10000.0
const SECONDS: float = 12.0
const FLOW_EVERY: float = 0.2
const FLOW_HP: float = 1.1
const FLOW_RANGE: Vector2 = Vector2(130.0, 210.0)

var _hurt: HurtboxComponent = null
var _sources: Dictionary = {}


func _ready() -> void:
	Profile.sandbox = true
	Settings.art_style = "new"
	process_mode = Node.PROCESS_MODE_ALWAYS
	_run.call_deferred()


func _physics_process(_delta: float) -> void:
	if is_instance_valid(_hurt):
		_hurt.grant_invulnerability(1.0)


func _run() -> void:
	var weapons: PackedStringArray = OS.get_environment("WEAPONS").split(",", false)
	var tiers: PackedStringArray = OS.get_environment("TIERS").split(",", false)
	for id: String in weapons:
		for tier: String in tiers:
			var crowd: float = await _measure(StringName(id), int(tier), &"crowd")
			var single: float = await _measure(StringName(id), int(tier), &"single")
			var flow: float = await _measure(StringName(id), int(tier), &"flow")
			print("WB %s %s %.2f %.2f %.2f %s" % [id, tier, crowd, single, flow, " ".join(PackedStringArray(_sources.keys()))])
	get_tree().quit()


func _measure(id: StringName, tier: int, scene: StringName) -> float:
	if scene == &"crowd":
		_sources = {}
	seed(7)
	GameState.character = BENCH_HERO
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(0.5).timeout
	level.find_child("LevelUpScreen", true, false).get_node(^"Root").hide()
	get_tree().paused = false
	GameState.weapons.clear()
	GameState.run_active = true
	GameState.wave = 5
	GameState.wave_time_left = 600.0
	GameState.add_weapon(id, tier)
	var player: Node2D = level.get_node(^"Player")
	_hurt = player.get_node(^"Hurtbox")
	var root: Node = level.get_node(^"Enemies")
	await get_tree().create_timer(1.0, false).timeout
	if scene == &"crowd":
		for i: int in CROWD:
			_spawn(root, player, Vector2.from_angle(TAU * i / CROWD) * (40.0 if i % 2 == 0 else 90.0), IMMORTAL)
	elif scene == &"single":
		_spawn(root, player, Vector2(70.0, 0.0), IMMORTAL)
	for companion: Node in get_tree().get_nodes_in_group(ActorBody.COMPANIONS):
		companion.queue_free()
	GameState.damage_by_source = {}
	var kills: int = GameState.kills
	var frames: int = int(SECONDS * 60.0)
	for frame: int in frames:
		if scene == &"flow" and frame % int(FLOW_EVERY * 60.0) == 0:
			_spawn(root, player, Vector2.from_angle(frame * 0.317) * randf_range(FLOW_RANGE.x, FLOW_RANGE.y), FLOW_HP)
		GameState.hp = GameState.max_hp
		await get_tree().physics_frame
		if get_tree().paused:
			get_tree().paused = false
	_sources.merge(GameState.damage_by_source)
	var total: float = GameState.damage_by_source.values().reduce(func(acc: float, v: float) -> float: return acc + v, 0.0)
	var result: float = float(GameState.kills - kills) if scene == &"flow" else total / SECONDS
	_hurt = null
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		if node is EnemyBase:
			node.call(&"vanish")
	level.queue_free()
	await get_tree().create_timer(0.3, false).timeout
	return result


func _spawn(root: Node, player: Node2D, offset: Vector2, hp_mult: float) -> void:
	var enemy: EnemyBase = PoolManager.acquire(ENEMY)
	root.add_child(enemy)
	enemy.setup(player, player.global_position + offset, ENEMY_ID, hp_mult)
