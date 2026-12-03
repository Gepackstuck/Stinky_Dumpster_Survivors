extends "res://scripts/actors3d/humanoid.gd"

const BODY: Color = Color(0.58, 0.58, 0.66)
const WING: Color = Color(0.36, 0.36, 0.45)
const BAR: Color = Color(0.93, 0.93, 0.9)
const NECK: Color = Color(0.1, 0.78, 0.42)
const SHEEN: Color = Color(0.6, 0.14, 0.85)
const BEAK: Color = Color(1.0, 0.86, 0.05)
const LEG: Color = Color(1.0, 0.3, 0.7)
const RED: Color = Color(1.0, 0.03, 0.08)
const SCAB: Color = Color(0.88, 0.52, 0.48)
const FINGER: Color = Color(0.94, 0.7, 0.55)
const GORE: Color = Color(0.7, 0.02, 0.06)
const CAP: Color = Color(0.9, 0.72, 0.15)
const CRUMB: Color = Color(0.98, 0.82, 0.38)
const DROPPING: Color = Color(0.95, 0.96, 0.9)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.0},
	{"id": "peck", "title": "КЛЮЁТ", "length": 3.0},
	{"id": "walk", "title": "СЕМЕНИТ", "length": 0.7},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _third: MeshInstance3D
var _beak: Node3D
var _finger: Node3D
var _tail: Node3D
var _collar: Array[MeshInstance3D] = []
var _crumbs: Array[MeshInstance3D] = []
var _feathers: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.0
	_hip = 0.3
	_spread = 0.13
	_shoulder = Vector2(0.28, 0.38)
	_neck = Vector3(0.0, 0.5, 0.1)
	_pool_color = GORE.darkened(0.35)
	for i: int in 2:
		var side: float = side_of(i)
		var leg: Node3D = joint(_body, Vector3(_spread * side, _hip, 0.0))
		capsule(leg, LEG, Vector3(0.0, -0.13, 0.0), 0.035, 0.28)
		for toe: int in 4:
			var angle: float = (toe - 1.5) * 0.48
			capsule(leg, LEG, Vector3(sin(angle) * 0.085, -0.275, cos(angle) * 0.085), 0.026, 0.19, {}, Vector3(90.0, rad_to_deg(angle), 0.0))
		capsule(leg, LEG, Vector3(0.0, -0.275, -0.075), 0.022, 0.12, {}, Vector3(90.0, 0.0, 0.0))
		_legs.append(leg)
	ball(_torso, BODY, Vector3(0.0, 0.25, -0.02), Vector3(0.6, 0.56, 0.64), {"dots": 18.0, "stripe": WING})
	ball(_torso, SCAB, Vector3(0.17, 0.12, 0.23), Vector3(0.14, 0.15, 0.1), {}, 0)
	ball(_torso, SCAB, Vector3(-0.2, 0.3, 0.2), Vector3(0.1, 0.09, 0.08), {}, 0)
	ball(_torso, DROPPING, Vector3(-0.07, 0.14, 0.29), Vector3(0.13, 0.15, 0.05), {}, 0)
	for i: int in 4:
		ball(_torso, CRUMB, Vector3(sin(i * 2.4) * 0.13, 0.26 + cos(i * 1.8) * 0.09, 0.3), Vector3.ONE * 0.035, {}, 0)
	_tail = joint(_torso, Vector3(0.0, 0.2, -0.3))
	for i: int in 5:
		var spread: float = (i - 2.0) * 0.28
		capsule(_tail, WING if i % 2 == 0 else BODY, Vector3(sin(spread) * 0.16, -0.015 * absf(i - 2.0), -cos(spread) * 0.15), 0.05, 0.34, {}, Vector3(90.0, -rad_to_deg(spread), 0.0))
	for i: int in 2:
		var side: float = side_of(i)
		var wing: Node3D = joint(_torso, Vector3(_shoulder.x * side, _shoulder.y, -0.01))
		ball(wing, WING, Vector3(0.06 * side, -0.14, -0.05), Vector3(0.15, 0.4, 0.46))
		for stripe: int in 2:
			ball(wing, BAR, Vector3(0.112 * side, -0.14 - stripe * 0.1, -0.08 - stripe * 0.05), Vector3(0.055, 0.052, 0.34), {}, 1)
		for tip: int in 3:
			capsule(wing, WING.darkened(0.25), Vector3(0.05 * side, -0.31 + tip * 0.045, -0.26 - tip * 0.045), 0.026, 0.17, {}, Vector3(58.0, 0.0, 0.0))
		_arms.append(wing)
	for i: int in 3:
		_collar.append(ball(_torso, NECK if i != 1 else SHEEN, Vector3(0.0, 0.46 + i * 0.055, 0.07 + i * 0.012), Vector3(0.39 - i * 0.035, 0.12, 0.37 - i * 0.03), {"dots": 22.0, "stripe": SHEEN if i != 1 else NECK}, 1))
	ball(_head, BODY, Vector3(0.0, 0.2, 0.01), Vector3(0.43, 0.43, 0.41), {"dots": 20.0, "stripe": WING})
	_eyes = [eye(_head, Vector3(-0.12, 0.2, 0.16), 0.17), eye(_head, Vector3(0.125, 0.195, 0.165), 0.14)]
	ball(_head, BLACK, Vector3(0.015, 0.335, 0.165), Vector3(0.13, 0.115, 0.06), {}, 1)
	_third = ball(_head, RED, Vector3(0.015, 0.335, 0.2), Vector3.ONE * 0.08, {"glow": 0.8}, 0)
	_beak = joint(_head, Vector3(0.0, 0.11, 0.2))
	tube(_beak, BEAK, Vector3(0.0, 0.015, 0.09), 0.0, 0.075, 0.2, {}, Vector3(96.0, 0.0, 0.0))
	tube(_beak, BEAK.darkened(0.3), Vector3(0.0, -0.045, 0.065), 0.0, 0.05, 0.14, {}, Vector3(88.0, 0.0, 0.0))
	ball(_beak, SCAB.lightened(0.2), Vector3(0.0, 0.055, 0.025), Vector3(0.11, 0.055, 0.07), {}, 1)
	_finger = joint(_beak, Vector3(0.02, -0.018, 0.14))
	capsule(_finger, FINGER, Vector3.ZERO, 0.031, 0.24, {}, Vector3(0.0, 0.0, 82.0))
	ball(_finger, GORE, Vector3(-0.115, -0.016, 0.0), Vector3(0.05, 0.065, 0.065), {}, 1)
	box(_finger, BAR.darkened(0.3), Vector3(0.095, 0.034, 0.012), Vector3(0.045, 0.012, 0.03), Vector3(0.0, 0.0, -8.0), {}, 0)
	_hat = joint(_head, Vector3(-0.1, 0.4, -0.04))
	_hat.rotation = Vector3(-0.15, 0.0, 0.38)
	tube(_hat, CAP, Vector3(0.0, 0.025, 0.0), 0.1, 0.1, 0.055, {"stripes": 18.0, "stripe": CAP.darkened(0.35)})
	for i: int in 5:
		var angle: float = TAU * i / 5.0
		tube(_hat, CAP, Vector3(cos(angle) * 0.085, 0.095, sin(angle) * 0.085), 0.0, 0.028, 0.085, {}, Vector3.ZERO, 1)
	_crumbs = swarm(6, CRUMB, 0.05)
	_feathers = swarm(9, BODY, 0.1)


func _reset(_anim: String, _t: float, _time: float) -> void:
	_beak.rotation = Vector3.ZERO
	_finger.visible = true
	_finger.position = Vector3(0.02, -0.018, 0.14)
	_tail.rotation = Vector3(0.25, 0.0, 0.0)
	hide_all(_crumbs)
	hide_all(_feathers)


func _act(anim: String, t: float, time: float) -> void:
	_third.scale = Vector3.ONE * (0.075 + 0.025 * pow(absf(sin(t * TAU * 2.0)), 3.0))
	for i: int in _collar.size():
		var shine: float = fmod(t * 3.0 + i * 0.33, 1.0)
		_collar[i].material_override = paint(NECK if shine < 0.5 else SHEEN, {"dots": 22.0, "stripe": SHEEN if shine < 0.5 else NECK}, 1)
	if anim == "idle":
		_head.rotation = Vector3(0.0, 0.3 * (gate(0.25, t) - gate(0.5, t)) - 0.35 * (gate(0.7, t) - gate(0.95, t)), 0.0)
		_tail.rotation.y = sin(t * TAU * 2.0) * 0.12
	elif anim == "peck":
		_peck(t)
	elif anim == "walk":
		var jerk: float = fmod(t * 2.0, 1.0)
		_head.position.z = _neck.z + 0.14 * (1.0 - ease_out(jerk * 2.2)) * 0.9
		_head.rotation = Vector3.ZERO
		_torso.rotation = Vector3(-0.05, sin(t * TAU) * 0.14, sin(t * TAU) * 0.13)
		for i: int in _arms.size():
			_arms[i].rotation = Vector3(0.0, 0.0, side_of(i) * absf(sin(t * TAU)) * 0.18)
		_tail.rotation.y = -sin(t * TAU) * 0.3
	elif anim == "dash":
		var fly: float = swell(t, 0.22, 0.77)
		for i: int in _arms.size():
			_arms[i].rotation = Vector3(fly * 0.5, 0.0, side_of(i) * (fly * 1.2 + sin(t * TAU * 6.0) * 0.55 * fly))
		_tail.rotation.x = 0.25 - fly * 0.5
		spray(_feathers, Vector3(0.0, 0.7, -0.5), 0.5, clampf((t - 0.3) / 0.7, 0.0, 1.0), 0.07)
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		_beak.rotation.x = -hit * 0.35
		_finger.position += Vector3(hit * 0.35, sin(t * PI) * 0.25, 0.1 * hit)
		for i: int in _arms.size():
			_arms[i].rotation = Vector3(0.0, 0.0, side_of(i) * (1.9 * hit + sin(t * TAU * 5.0) * 0.4 * hit))
		spray(_feathers, Vector3(0.0, 0.75, 0.0), 1.1, t * 1.25, 0.09)
	elif anim == "death":
		var drop: float = ease_out((time - 0.3) / 0.9)
		_finger.position += Vector3(drop * 0.45, -drop * 0.1, drop * 0.2)
		_finger.visible = time < 0.4
		for i: int in _legs.size():
			_legs[i].rotation.x = -ease_out(time / 0.9) * 0.5 + sin(time * 28.0) * 0.2 * clampf(1.8 - time, 0.0, 1.0)
		for i: int in _feathers.size():
			var own: float = clampf((time - 0.15) / 2.1, 0.0, 1.0)
			_feathers[i].visible = own > 0.0
			var angle: float = TAU * i / _feathers.size()
			_feathers[i].position = Vector3(cos(angle) * ease_out(own * 2.0) * 0.75 + sin(own * 12.0 + i) * 0.07, maxf(0.75 + sin(minf(own * 2.5, 1.0) * PI) * 0.5 - own * own * 0.95, 0.03), -0.2 + sin(angle) * ease_out(own * 2.0) * 0.6)
			_feathers[i].rotation = Vector3(0.0, angle + own * 5.0, 0.5 * (1.0 - own))
	if anim != "death":
		for i: int in _feathers.size():
			_feathers[i].scale = Vector3(0.05, 0.025, 0.14)
	else:
		for i: int in _feathers.size():
			_feathers[i].scale = Vector3(0.06, 0.025, 0.16)


func _peck(t: float) -> void:
	var live: float = window(t, 0.02, 0.76, 0.08)
	var beat: float = fmod(t * 4.0, 1.0)
	var down: float = pow(swell(beat, 0.1, 0.75), 0.7) * live
	_torso.rotation = Vector3(down * 0.75, 0.0, 0.0)
	_torso.position.y = _hip - down * 0.06
	_head.rotation = Vector3(down * 0.55, 0.0, 0.0)
	_head.position = _neck + Vector3(0.0, -down * 0.06, down * 0.08)
	_tail.rotation.x = 0.25 + down * 0.35
	look(_eyes, 0.0, false, Vector2(0.0, -down))
	var hit: float = swell(beat, 0.4, 0.95) * live
	for i: int in _crumbs.size():
		_crumbs[i].visible = t < 0.82
		var side: float = -0.25 + i * 0.1
		_crumbs[i].position = Vector3(side + sin(i * 2.7) * hit * 0.1, 0.035 + hit * (0.1 + 0.03 * (i % 3)), 0.72 + cos(i * 1.9) * 0.12)
	if t > 0.78:
		var turn: float = sin(clampf((t - 0.78) / 0.22, 0.0, 1.0) * TAU * 2.0)
		_head.rotation = Vector3(-0.1, turn * 0.8, turn * 0.35)
		look(_eyes, 0.0, false, Vector2(turn, 0.0))
