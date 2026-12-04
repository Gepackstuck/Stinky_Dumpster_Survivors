class_name PickupSpawner
extends Node
## Роняет XP-пиксели на месте убитых врагов (слушает EventBus.enemy_died).

const XP_PICKUP_SCENE: PackedScene = preload("res://scenes/pickups/xp_pickup.tscn")

@export var pickups_root: Node

var _drop_remainder: float = 0.0
var _heap_left: float = 0.0


func _ready() -> void:
	EventBus.enemy_died.connect(_on_enemy_died)
	EventBus.xp_drop_requested.connect(func(at: Vector2, value: int) -> void: _spawn_xp.call_deferred(at, value))


func _process(delta: float) -> void:
	_heap_left -= delta
	if _heap_left > 0.0:
		return
	_heap_left = Balance.XP_HEAP_CHECK_SEC
	_gather_heaps()


func _gather_heaps() -> void:
	var lying: Array = pickups_root.get_children().reduce(func(found: Array, node: Node) -> Array:
		if node is XpPickup and not node.is_queued_for_deletion() and node.is_in_group(&"pickups"):
			var pickup: XpPickup = node
			if pickup.idle():
				found.append(pickup)
		return found
	, [])
	lying.sort_custom(func(a: XpPickup, b: XpPickup) -> bool: return a.pieces() > b.pieces())
	var taken: Dictionary = {}
	for seed: XpPickup in lying:
		if taken.has(seed):
			continue
		var near: Array = lying.reduce(func(found: Array, other: XpPickup) -> Array:
			if other != seed and not taken.has(other) and other.global_position.distance_to(seed.global_position) <= Balance.XP_HEAP_RADIUS:
				found.append(other)
			return found
		, [])
		var total: int = near.reduce(func(sum: int, other: XpPickup) -> int: return sum + other.pieces(), seed.pieces())
		if total <= Balance.XP_HEAP_OVER:
			continue
		taken[seed] = true
		for other: XpPickup in near:
			taken[other] = true
			seed.absorb(other)
			PoolManager.release(other)


func _on_enemy_died(enemy_id: StringName, death_position: Vector2) -> void:
	var stats: Dictionary = Balance.ENEMIES[enemy_id]
	var share: float = Balance.KILL_DROP_BY_WAVE[clampi(GameState.wave - 1, 0, Balance.KILL_DROP_BY_WAVE.size() - 1)]
	_drop_remainder += float(stats["xp"]) * share
	var value: int = floori(_drop_remainder)
	_drop_remainder -= float(value)
	# Отложенно: враг умирает внутри физического колбэка, а добавлять Area2D в дерево тогда нельзя.
	_spawn_xp.call_deferred(death_position, value)


func _spawn_xp(at: Vector2, value: int) -> void:
	if value <= 0:
		return
	var pickup: XpPickup = PoolManager.acquire(XP_PICKUP_SCENE) as XpPickup
	pickups_root.add_child(pickup)
	var scatter: Vector2 = Vector2(
		randf_range(-Balance.XP_DROP_SCATTER, Balance.XP_DROP_SCATTER),
		randf_range(-Balance.XP_DROP_SCATTER, Balance.XP_DROP_SCATTER))
	pickup.setup(at + scatter, value)
