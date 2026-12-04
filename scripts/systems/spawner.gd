class_name Spawner
extends Node
## Спавнит врагов по командам WaveManager: группами, с красным крестом за секунду до появления.
## Враги живут на всей арене (не с краёв экрана) — как в Brotato.

const ENEMY_SCENE: PackedScene = preload("res://scenes/enemies/enemy_base.tscn")

@export var player: Node2D
@export var enemies_root: Node

var _arena_max: Vector2 = Vector2.ZERO
var _markers: Array[SpawnMarker] = []
var _queue: Array[Dictionary] = []   # враги, чей крест уже сгорел: появляются по SPAWN_PER_FRAME за кадр, а не пачкой
var _warm_left: int = Balance.SPAWN_POOL_WARM


func _ready() -> void:
	_arena_max = Vector2(Balance.ARENA_SIZE, Balance.ARENA_SIZE)


func _process(_delta: float) -> void:
	if not _queue.is_empty():
		for i: int in mini(Balance.SPAWN_PER_FRAME, _queue.size()):
			var entry: Dictionary = _queue.pop_front()
			var enemy: EnemyBase = PoolManager.acquire(ENEMY_SCENE) as EnemyBase
			enemies_root.add_child(enemy)
			enemy.setup(player, entry["at"], entry["id"], entry["hp"])
			enemy.bare = entry["bare"]
	elif _warm_left > 0:
		PoolManager.stock(ENEMY_SCENE)
		_warm_left -= 1


## Группа из count врагов одного типа в случайной точке арены.
func spawn_group(enemy_id: StringName, count: int, hp_mult: float, bare: bool = false) -> void:
	var room: int = Balance.MAX_ALIVE_ENEMIES - pressure()
	count = mini(count, room)
	if count <= 0:
		return
	var center: Vector2 = _random_arena_point()
	for i: int in count:
		var offset: Vector2 = Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * Balance.SPAWN_GROUP_SPREAD
		_add_marker((center + offset).clamp(Vector2.ZERO, _arena_max), enemy_id, hp_mult, bare)


## Облава: группа появляется вокруг игрока, а не в случайной точке арены.
func spawn_group_near(enemy_id: StringName, count: int, hp_mult: float, around: Vector2) -> void:
	var room: int = Balance.MAX_ALIVE_ENEMIES - pressure()
	count = mini(count, room)
	if count <= 0:
		return
	var center: Vector2 = (around + Vector2.from_angle(randf() * TAU) * Balance.CAMP_RAID_DISTANCE).clamp(Vector2(30.0, 30.0), _arena_max - Vector2(30.0, 30.0))
	for i: int in count:
		var offset: Vector2 = Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * Balance.SPAWN_GROUP_SPREAD
		_add_marker((center + offset).clamp(Vector2.ZERO, _arena_max), enemy_id, hp_mult)


func pressure() -> int:
	return get_tree().get_nodes_in_group(&"enemies").size() + _markers.size() + _queue.size()


func count_of(enemy_id: StringName) -> int:
	var alive: int = get_tree().get_nodes_in_group(&"enemies").reduce(func(total: int, node: Node) -> int:
		return total + (1 if node is EnemyBase and node.get(&"enemy_id") == enemy_id else 0)
	, 0)
	var marked: int = _markers.reduce(func(total: int, marker: SpawnMarker) -> int:
		return total + (1 if is_instance_valid(marker) and marker.enemy_id == enemy_id else 0)
	, alive)
	return _queue.reduce(func(total: int, entry: Dictionary) -> int:
		return total + (1 if entry["id"] == enemy_id else 0)
	, marked)


## Одиночный спавн (элита/босс) в случайной точке.
func spawn_single(enemy_id: StringName, hp_mult: float) -> void:
	_add_marker(_random_arena_point(), enemy_id, hp_mult)


## Конец волны: убрать всех врагов (без дропа и убийств) и отменить ещё не появившихся.
func clear_all() -> void:
	for marker: SpawnMarker in _markers:
		if is_instance_valid(marker):
			marker.queue_free()
	_markers.clear()
	_queue.clear()
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var enemy: EnemyBase = node as EnemyBase
		if enemy != null:
			enemy.vanish()
	for node: Node in get_tree().get_nodes_in_group(&"neutrals"):
		var bin: EnemyBase = node as EnemyBase
		if bin != null:
			bin.vanish()


func _add_marker(at: Vector2, enemy_id: StringName, hp_mult: float, bare: bool = false) -> void:
	var marker: SpawnMarker = SpawnMarker.new()
	marker.bare = bare
	marker.enemy_id = enemy_id
	marker.hp_mult = hp_mult
	marker.position = at
	marker.expired.connect(_on_marker_expired)
	_markers.append(marker)
	enemies_root.get_parent().add_child(marker)


func _on_marker_expired(marker: SpawnMarker) -> void:
	_markers.erase(marker)
	_queue.append({"at": marker.position, "id": marker.enemy_id, "hp": marker.hp_mult, "bare": marker.bare})


func _random_arena_point() -> Vector2:
	var margin: float = Balance.SPAWN_ARENA_MARGIN
	var point: Vector2 = Vector2.ZERO
	for attempt: int in 20:
		point = Vector2(randf_range(margin, _arena_max.x - margin), randf_range(margin, _arena_max.y - margin))
		if Graffiti.keeps(point):
			continue
		if not is_instance_valid(player) or point.distance_to(player.global_position) >= (Balance.SPAWN_MIN_DISTANCE_FROM_PLAYER * WaveRules.mod_f("spawn_near", 1.0)):
			return point
	return point
