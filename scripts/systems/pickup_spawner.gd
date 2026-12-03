class_name PickupSpawner
extends Node
## Роняет XP-пиксели на месте убитых врагов (слушает EventBus.enemy_died).

const XP_PICKUP_SCENE: PackedScene = preload("res://scenes/pickups/xp_pickup.tscn")

@export var pickups_root: Node

var _drop_remainder: float = 0.0


func _ready() -> void:
	EventBus.enemy_died.connect(_on_enemy_died)
	EventBus.xp_drop_requested.connect(func(at: Vector2, value: int) -> void: _spawn_xp.call_deferred(at, value))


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
