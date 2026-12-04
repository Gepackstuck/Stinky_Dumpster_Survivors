class_name MeleeWeapon
extends Node2D
## Швабра: взмах дугой в сторону ближайшего врага, бьёт всех в секторе и отбрасывает.

signal fired(direction: Vector2)

@export var weapon_id: StringName = &"mop"

var _damage: float = 0.0
var _cooldown_sec: float = 1.0
var _cooldown_left: float = 0.0
var _knockback: float = 0.0
var _reach: float = 50.0
var _half_arc: float = 1.2
var _swing: float = -1.0
var _swing_dir: float = 0.0
var _lunge: float = 0.0


var tier: int = 1  # тир I-IV, ставится до add_child


func _ready() -> void:
	var stats: Dictionary = Balance.WEAPONS[weapon_id]
	_damage = stats["damage"] * Balance.WEAPON_TIER_DAMAGE[tier - 1]
	_cooldown_sec = stats["cooldown"] * Balance.WEAPON_TIER_COOLDOWN[tier - 1]
	_knockback = WeaponLibrary.stat(weapon_id, tier, "knockback")
	_reach = WeaponLibrary.stat(weapon_id, tier, "reach")
	_half_arc = deg_to_rad(WeaponLibrary.stat(weapon_id, tier, "arc_deg")) * 0.5
	EventBus.player_died.connect(set_physics_process.bind(false))


## 0 - только что ударил, 1 - готово (для полоски в HUD).
func cooldown_ratio() -> float:
	return 1.0 - clampf(_cooldown_left / maxf(GameState.cooldown_for(_cooldown_sec), 0.001), 0.0, 1.0)


func preview_target() -> Node2D:
	var target: Node2D = null
	var best_sq: float = _reach * _reach * Balance.MELEE_SIGHT * Balance.MELEE_SIGHT
	for node: Node in get_tree().get_nodes_in_group(&"enemies") + get_tree().get_nodes_in_group(&"neutrals"):
		var enemy: Node2D = node
		var d: float = global_position.distance_squared_to(enemy.global_position)
		if d < best_sq:
			best_sq = d
			target = enemy
	return target


func lunge() -> float:
	return _lunge


func _physics_process(delta: float) -> void:
	if _swing >= 0.0:
		_swing += delta * 6.0
		if _swing > 1.0:
			_swing = -1.0
		queue_redraw()
	_cooldown_left -= delta
	if _cooldown_left > 0.0:
		return
	var target: Node2D = preview_target()
	if target == null:
		return
	_cooldown_left = GameState.cooldown_for(_cooldown_sec)
	_swing_dir = global_position.direction_to(target.global_position).angle()
	_swing = 0.0
	_lunge = maxf(minf(global_position.distance_to(target.global_position), _reach) - Balance.HELD_RING_RADIUS, Balance.HELD_MODEL_LUNGE)
	fired.emit(Vector2.from_angle(_swing_dir))
	EventBus.weapon_fired.emit(&"swing", &"")   # на взмахе - свист; свой звук оружия - на попадании
	var hits: int = 0
	for node: Node in get_tree().get_nodes_in_group(&"enemies") + get_tree().get_nodes_in_group(&"neutrals"):
		var enemy: EnemyBase = node as EnemyBase
		if enemy == null:
			continue
		var to: Vector2 = enemy.global_position - global_position
		if to.length() <= _reach and absf(angle_difference(_swing_dir, to.angle())) <= _half_arc:
			enemy.hit_by_weapon(GameState.roll_damage(_damage), to.normalized() * _knockback, weapon_id)
			hits += 1
	if hits > 0:   # импакт ближнего боя: свой звук оружия, стоп-кадр, лёгкая тряска
		EventBus.melee_hit.emit(weapon_id, hits)
		HitFx.hitstop(get_tree(), Balance.HITSTOP_MELEE_SEC * float(Balance.IMPACT_FORCE.get(weapon_id, 1.0)))
		EventBus.shake_requested.emit(Balance.SHAKE_MELEE_HIT)


func _draw() -> void:
	if _swing < 0.0:
		return
	var a: float = 1.0 - _swing
	var start: float = _swing_dir - _half_arc
	var sweep: float = _half_arc * 2.0 * minf(_swing * 2.0, 1.0)
	draw_arc(Vector2.ZERO, _reach, start, start + sweep, 16, Color(0.9686, 1.0, 0.8, a * Balance.MELEE_ARC_ALPHA), 2.0)
