extends BossBrain
## Плюющийся: держит дистанцию и плюёт слюной (как Spitter в Brotato).

const SPIT: Texture2D = preload("res://assets/sprites/proj_spit.png")
const NEAR: float = 70.0
const FAR: float = 110.0

var _spit_left: float = 1.0
var _windup_left: float = 0.0
var _aim: Vector2 = Vector2.RIGHT
var _strafe_sign: float = 1.0
var _strafe_left: float = 0.0


func setup(owner_enemy: EnemyBase, player: Node2D) -> void:
	super.setup(owner_enemy, player)
	_spit_left = randf_range(0.5, Balance.SPITTER_INTERVAL_SEC)
	_strafe_sign = 1.0 if randf() < 0.5 else -1.0
	_strafe_left = randf_range(0.8, 1.6)


func physics_tick(delta: float) -> void:
	if _windup_left > 0.0:   # надувается: стоит, мигает, линия плевка уже видна
		_windup_left -= delta
		boss.speed_mult = 0.0
		boss.extra_velocity = Vector2.ZERO
		boss.flash(Color(0.2235, 1.0, 0.0784))
		if _windup_left <= 0.0:
			_spit()
		return
	var dist: float = distance_to_target()
	_strafe_left -= delta
	if _strafe_left <= 0.0:
		_strafe_left = randf_range(1.0, 2.2)
		_strafe_sign = -_strafe_sign
	var side: Vector2 = direction_to_target().orthogonal() * _strafe_sign
	if dist > FAR:
		boss.speed_mult = 1.0
		boss.extra_velocity = Vector2.ZERO
	elif dist < NEAR:
		boss.speed_mult = 0.0
		boss.extra_velocity = -direction_to_target() * 85.0 + side * Balance.SPITTER_STRAFE_SPEED
	else:
		boss.speed_mult = 0.0
		boss.extra_velocity = side * Balance.SPITTER_STRAFE_SPEED
	_spit_left -= delta
	if _spit_left <= 0.0 and dist < FAR * 1.6:
		_spit_left = Balance.SPITTER_INTERVAL_SEC + Balance.SPITTER_WINDUP_SEC
		_aim = _lead_aim().rotated(EnemyDirector.aim_turn())
		_windup_left = Balance.SPITTER_WINDUP_SEC
		boss.play_hd(&"attack")   # детальный стиль: надул горло и харкнул
		_warn()


func _lead_aim() -> Vector2:
	var lead: Vector2 = Vector2.ZERO
	if target is CharacterBody2D:
		lead = (target as CharacterBody2D).velocity * Balance.SPITTER_LEAD_SEC
	var aim: Vector2 = target.global_position + lead - boss.global_position
	return aim.normalized() if aim.length_squared() > 0.01 else direction_to_target()


static func fan_size(wave: int) -> int:
	for step: Vector2i in Balance.SPITTER_FAN:
		if wave >= step.x:
			return step.y
	return 1


func _warn() -> void:
	var count: int = fan_size(GameState.wave)
	if count == 1:
		Telegraph.line(boss.get_tree(), boss.global_position, _aim, Balance.SPITTER_AIM_LENGTH, 3.5, Balance.SPITTER_WINDUP_SEC, boss)
		return
	Telegraph.cone(boss.get_tree(), boss.global_position, _aim, Balance.SPITTER_FAN_STEP_DEG * (count - 1) * 0.5, Balance.SPITTER_AIM_LENGTH, Balance.SPITTER_WINDUP_SEC, boss)


func _spit() -> void:
	var count: int = fan_size(GameState.wave)
	for i: int in count:
		var turn: float = deg_to_rad(Balance.SPITTER_FAN_STEP_DEG * (i - (count - 1) * 0.5))
		shoot(SPIT, _aim.rotated(turn), Balance.SPITTER_DAMAGE * WaveRules.damage_mult(GameState.wave), Balance.SPITTER_SHOT_SPEED, 3.0, 4.0)
