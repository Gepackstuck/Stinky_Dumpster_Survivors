extends "res://scripts/actors3d/rig.gd"

var _body: Node3D
var _torso: Node3D
var _head: Node3D
var _hat: Node3D
var _arms: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _eyes: Array[Dictionary] = []
var _pool: MeshInstance3D
var _hip: float = 0.32
var _spread: float = 0.14
var _shoulder: Vector2 = Vector2(0.24, 0.43)
var _neck: Vector3 = Vector3(0.0, 0.54, 0.02)
var _stoop: float = 0.05
var _arm_rest: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var _hat_home: Vector3 = Vector3.ZERO
var _hat_turn: Vector3 = Vector3.ZERO
var _hat_flies: bool = true
var _pool_color: Color = Color(0.42, 0.02, 0.06)
var _blink_every: float = 1.9


func build() -> void:
	prepare()
	_body = joint(self, Vector3.ZERO)
	_torso = joint(_body, Vector3(0.0, _hip, 0.0))
	_head = joint(_torso, _neck)
	_dress()
	if _hat != null:
		_hat_home = _hat.position
		_hat_turn = _hat.rotation
	_pool = tube(self, _pool_color, Vector3(0.0, 0.006, 0.0), 0.5, 0.52, 0.012, {}, Vector3.ZERO, 1)


func pose(anim: String, time: float, length: float) -> void:
	var t: float = time / length
	var wave: float = sin(t * TAU)
	_body.position = Vector3.ZERO
	_body.rotation = Vector3.ZERO
	_body.scale = Vector3.ONE
	_torso.position = Vector3(0.0, _hip + wave * 0.013, 0.0)
	_torso.rotation = Vector3(_stoop, 0.0, sin(t * TAU) * 0.035)
	_torso.scale = Vector3.ONE
	_head.position = _neck
	_head.rotation = Vector3(wave * 0.045, 0.0, sin(t * TAU + 1.3) * 0.05)
	_head.scale = Vector3.ONE
	for i: int in _arms.size():
		var side: float = side_of(i)
		_arms[i].rotation = _arm_rest[i] + Vector3(wave * 0.05, 0.0, side * wave * 0.04)
	for i: int in _legs.size():
		_legs[i].rotation = Vector3.ZERO
		_legs[i].position = Vector3(_spread * side_of(i), _hip, 0.0)
	if _hat != null:
		_hat.position = _hat_home
		_hat.rotation = _hat_turn
	_pool.visible = false
	flash(0.0)
	look(_eyes, blink(time, _blink_every), false, Vector2(sin(t * TAU) * 0.65, 0.0))
	_reset(anim, t, time)
	if anim == "walk":
		_walk(t)
	elif anim == "dash":
		_dash(t)
	elif anim == "hurt":
		_hurt(t)
	elif anim == "death":
		_death(time)
	_act(anim, t, time)


func _dress() -> void:
	pass


func _reset(_anim: String, _t: float, _time: float) -> void:
	pass


func _act(_anim: String, _t: float, _time: float) -> void:
	pass


func side_of(index: int) -> float:
	return -1.0 if index % 2 == 0 else 1.0


func make_legs(color: Color, foot: Color, radius: float = 0.08, shoe: Vector3 = Vector3(0.22, 0.12, 0.32), extra: Dictionary = {}) -> void:
	for i: int in 2:
		var side: float = side_of(i)
		var leg: Node3D = joint(_body, Vector3(_spread * side, _hip, 0.0))
		capsule(leg, color, Vector3(0.0, -_hip * 0.36, 0.0), radius, _hip * 0.92, extra)
		ball(leg, foot, Vector3(0.01 * side, -_hip + shoe.y * 0.44, 0.07), shoe)
		_legs.append(leg)


func make_arms(sleeve: Color, hand: Color, radius: float = 0.078, size: float = 0.15, extra: Dictionary = {}) -> void:
	for i: int in 2:
		var side: float = side_of(i)
		var arm: Node3D = joint(_torso, Vector3(_shoulder.x * side, _shoulder.y, 0.0))
		capsule(arm, sleeve, Vector3(0.07 * side, -0.13, 0.01), radius, 0.34, extra, Vector3(0.0, 0.0, 28.0 * side))
		ball(arm, hand, Vector3(0.15 * side, -0.29, 0.04), Vector3.ONE * size)
		_arms.append(arm)


func hand_at(index: int, offset: Vector3 = Vector3.ZERO) -> Node3D:
	return joint(_arms[index], Vector3(0.15 * side_of(index), -0.29, 0.05) + offset)


func make_pair(left: float, right: float, spread: float, height: float, depth: float) -> void:
	_eyes = [eye(_head, Vector3(-spread, height, depth), left), eye(_head, Vector3(spread * 1.1, height - 0.012, depth + 0.005), right)]


func raise_arm(index: int, lift: float, reach: float = 1.95, inward: float = 0.65) -> void:
	var side: float = side_of(index)
	_arms[index].rotation = _arm_rest[index].lerp(Vector3(-reach, -side * inward, -side * 0.28), lift)


func upright(prop: Node3D, index: int, tip: float = 0.0, roll: float = 0.0) -> void:
	prop.basis = _arms[index].basis.inverse() * Basis(Vector3.RIGHT, tip) * Basis(Vector3.FORWARD, roll)


static func window(t: float, rise: float, hold: float, fall: float, span: float = 0.18) -> float:
	return ease_out((t - rise) / span) * (1.0 - ease_out((t - fall) / span)) if hold >= 0.0 else 0.0


static func swell(t: float, from: float, to: float) -> float:
	return sin(clampf((t - from) / (to - from), 0.0, 1.0) * PI)


func _walk(t: float) -> void:
	var swing: float = sin(t * TAU)
	var hop: float = absf(cos(t * TAU))
	_body.position = Vector3(swing * 0.06, hop * 0.068, 0.0)
	_body.rotation.z = -swing * 0.09
	_torso.rotation = Vector3(_stoop + 0.12, swing * 0.17, swing * 0.085)
	_torso.scale = Vector3(1.0 + (1.0 - hop) * 0.05, 1.0 - (1.0 - hop) * 0.065, 1.0)
	for i: int in _legs.size():
		var side: float = side_of(i)
		_legs[i].rotation = Vector3(swing * side * 0.82, 0.0, 0.0)
		_legs[i].position.y = _hip + maxf(-swing * side, 0.0) * 0.07
	for i: int in _arms.size():
		var side: float = side_of(i)
		_arms[i].rotation = _arm_rest[i] + Vector3(-side * swing * 0.8, 0.0, side * 0.1)
	_head.rotation = Vector3(-0.08 + (1.0 - hop) * 0.13, -swing * 0.11, swing * 0.1)
	if _hat != null:
		_hat.position.y += (1.0 - hop) * 0.045


func _dash(t: float) -> void:
	var wind: float = ease_out(t / 0.22) * (1.0 - gate(0.22, t))
	var fly: float = swell(t, 0.22, 0.77)
	var land: float = swell(t, 0.77, 1.0)
	_body.position = Vector3(0.0, fly * 0.17, lerpf(-0.55, -0.08, ease_out((t - 0.22) / 0.55)) * gate(0.22, t) - 0.55 * (1.0 - gate(0.22, t)) * wind)
	_body.rotation.x = fly * 0.75 - wind * 0.2
	_body.scale = Vector3(1.0 + wind * 0.16 + land * 0.2 - fly * 0.14, 1.0 - wind * 0.22 - land * 0.24 + fly * 0.2, 1.0)
	for i: int in _arms.size():
		var side: float = side_of(i)
		_arms[i].rotation = Vector3(fly * 1.55, 0.0, side * fly * 0.52)
	for i: int in _legs.size():
		_legs[i].rotation = Vector3(fly * (0.9 + side_of(i) * 0.35), 0.0, 0.0)
	look(_eyes, 0.5 * fly, false, Vector2(0.0, -0.3))


func _hurt(t: float) -> void:
	var hit: float = 1.0 - ease_out(t)
	flash(1.0 if t < 0.1 or (t > 0.2 and t < 0.27) else 0.0)
	_body.position = Vector3(sin(t * 60.0) * 0.05 * hit, 0.0, -0.3 * hit)
	_torso.rotation = Vector3(-0.55 * hit, 0.0, sin(t * 30.0) * 0.18 * hit)
	_torso.scale = Vector3(1.0 + 0.18 * hit, 1.0 - 0.2 * hit, 1.0)
	_head.rotation = Vector3(-0.5 * hit, 0.0, 0.21 * hit)
	for i: int in _arms.size():
		var side: float = side_of(i)
		_arms[i].rotation = Vector3(-0.8 * hit, 0.0, side * 1.48 * hit)
	if _hat != null and _hat_flies:
		_hat.position = _hat_home + Vector3(0.0, 0.42 * sin(minf(t * 1.4, 1.0) * PI), 0.0)
		_hat.rotation = _hat_turn + Vector3(0.0, t * 6.5 * hit, -hit)
	look(_eyes, 0.85 * hit, false)


func _death(time: float) -> void:
	var jolt: float = clampf(time / 0.35, 0.0, 1.0)
	var fall: float = pow(clampf((time - 0.35) / 0.5, 0.0, 1.0), 2.0)
	var bounce: float = swell(time, 0.85, 1.15) * 0.12
	flash(1.0 if time < 0.09 else 0.0)
	_body.position = Vector3(0.0, sin(jolt * PI) * 0.22 + fall * 0.17 + bounce, -fall * 0.2)
	_body.rotation.x = -fall * 1.48
	for i: int in _arms.size():
		var side: float = side_of(i)
		_arms[i].rotation = Vector3(-0.4 * jolt, 0.0, side * (1.2 * jolt + 0.5 * fall))
	for i: int in _legs.size():
		var side: float = side_of(i)
		_legs[i].rotation = Vector3(-0.25 * fall + sin(time * 22.0) * 0.18 * fall * clampf(1.9 - time, 0.0, 1.0) * side, 0.0, side * 0.21 * fall)
	_head.rotation = Vector3(0.26 * fall, 0.35 * fall, 0.0)
	if _hat != null and _hat_flies:
		var flew: float = clampf((time - 0.2) / 0.9, 0.0, 1.0)
		_hat.position = _hat_home + Vector3(flew * 0.58, sin(flew * PI) * 0.5 + flew * (0.02 - _hat_home.y * 0.2), flew * 0.18)
		_hat.rotation = _hat_turn + Vector3(flew * 5.0, 0.0, -flew * 4.4)
	look(_eyes, 0.0, time > 0.3)
	var spill: float = ease_out((time - 0.9) / 1.2)
	_pool.visible = spill > 0.0
	_pool.scale = Vector3(spill * 1.2, 1.0, spill)
	_pool.position = Vector3(0.0, 0.006, -0.55)
