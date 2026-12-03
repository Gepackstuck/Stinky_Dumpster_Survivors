extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.95, 0.68, 0.52)
const SHIRT: Color = Color(1.0, 0.88, 0.05)
const CAP: Color = Color(1.0, 0.05, 0.15)
const PHONES: Color = Color(1.0, 0.08, 0.8)
const SHORTS: Color = Color(0.2, 0.3, 0.7)
const SHOE: Color = Color(0.9, 0.9, 0.88)
const GREEN: Color = Color(0.08, 0.95, 0.5)
const BONE: Color = Color(0.94, 0.92, 0.78)
const GORE: Color = Color(0.7, 0.02, 0.07)
const PLASTER: Color = Color(0.95, 0.76, 0.5)
const DECK: Color = Color(0.5, 0.28, 0.1)
const GRIP: Color = Color(0.16, 0.13, 0.18)
const WHEEL: Color = Color(0.1, 0.9, 0.95)
const TONGUE: Color = Color(1.0, 0.3, 0.45)
const HAIR: Color = Color(0.35, 0.18, 0.06)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.0},
	{"id": "toss", "title": "ПОДКИДЫВАЕТ СКЕЙТ", "length": 2.6},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.8},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _board: Node3D
var _tongue: Array[Node3D] = []
var _maw: Node3D
var _spin: Array[Node3D] = []
var _shine: Array[MeshInstance3D] = []
var _blood: Array[MeshInstance3D] = []
var _sparks: Array[MeshInstance3D] = []
var _board_home: Vector3 = Vector3(-0.4, 0.2, 0.06)


func _dress() -> void:
	_hip = 0.4
	_spread = 0.13
	_shoulder = Vector2(0.23, 0.4)
	_neck = Vector3(0.0, 0.5, 0.02)
	_arm_rest = [Vector3(0.0, 0.0, -0.22), Vector3.ZERO]
	for i: int in 2:
		var side: float = side_of(i)
		var leg: Node3D = joint(_body, Vector3(_spread * side, _hip, 0.0))
		capsule(leg, SHORTS, Vector3(0.0, -0.08, 0.0), 0.078, 0.19)
		capsule(leg, SKIN, Vector3(0.0, -0.25, 0.0), 0.05, 0.24)
		_shine.append(ball(leg, GREEN, Vector3(0.0, -0.18, 0.025), Vector3(0.13, 0.12, 0.11), {"glow": 0.55}, 1))
		ball(leg, SHOE, Vector3(0.01 * side, -0.35, 0.07), Vector3(0.2, 0.12, 0.32))
		ball(leg, CAP, Vector3(0.01 * side, -0.35, 0.18), Vector3(0.15, 0.08, 0.1), {}, 1)
		_legs.append(leg)
	ball(_legs[1], GORE, Vector3(0.03, -0.27, 0.035), Vector3(0.075, 0.07, 0.06), {}, 0)
	capsule(_legs[1], BONE, Vector3(0.075, -0.25, 0.075), 0.019, 0.13, {}, Vector3(48.0, 0.0, -44.0))
	ball(_legs[1], BONE, Vector3(0.118, -0.215, 0.11), Vector3.ONE * 0.048, {}, 1)
	tube(_torso, SHIRT, Vector3(0.0, 0.23, 0.0), 0.18, 0.26, 0.48)
	ball(_torso, SHIRT, Vector3(0.0, 0.44, -0.01), Vector3(0.42, 0.2, 0.32))
	ball(_torso, PHONES, Vector3(0.0, 0.28, 0.215), Vector3(0.15, 0.13, 0.04), {}, 1)
	make_arms(SKIN, SKIN, 0.047, 0.13)
	for i: int in _arms.size():
		var side: float = side_of(i)
		ball(_arms[i], SHIRT, Vector3(0.015 * side, -0.035, 0.0), Vector3(0.18, 0.19, 0.18))
		box(_arms[i], PLASTER, Vector3(0.095 * side, -0.17, 0.062), Vector3(0.095, 0.036, 0.018), Vector3(0.0, 0.0, 40.0 * side), {}, 1)
	_board = joint(_torso, _board_home)
	box(_board, DECK, Vector3.ZERO, Vector3(0.2, 0.62, 0.045))
	for end: float in [-1.0, 1.0]:
		tube(_board, DECK, Vector3(0.0, 0.31 * end, 0.0), 0.1, 0.1, 0.045, {}, Vector3(90.0, 0.0, 0.0))
		box(_board, GRIP, Vector3(0.0, 0.215 * end, -0.045), Vector3(0.24, 0.04, 0.04), Vector3.ZERO, {}, 1)
		for side: float in [-1.0, 1.0]:
			var wheel: Node3D = joint(_board, Vector3(0.135 * side, 0.215 * end, -0.058))
			tube(wheel, WHEEL, Vector3.ZERO, 0.052, 0.052, 0.058, {"stripes": 6.0, "stripe": WHEEL.darkened(0.4)}, Vector3(0.0, 0.0, 90.0))
			_spin.append(wheel)
	_maw = joint(_board, Vector3(0.0, -0.05, 0.028))
	ball(_maw, GORE.darkened(0.45), Vector3.ZERO, Vector3(0.19, 0.17, 0.035), {}, 0)
	for i: int in 5:
		tube(_maw, BONE, Vector3(-0.066 + i * 0.033, 0.06 - absf(i - 2.0) * 0.009, 0.017), 0.019, 0.0, 0.055, {}, Vector3.ZERO, 0)
		tube(_maw, BONE, Vector3(-0.066 + i * 0.033, -0.06 + absf(i - 2.0) * 0.009, 0.017), 0.0, 0.019, 0.05, {}, Vector3.ZERO, 0)
	var link: Node3D = joint(_maw, Vector3(0.0, -0.035, 0.032))
	for i: int in 4:
		capsule(link, TONGUE, Vector3(0.0, -0.035, 0.0), 0.036 - i * 0.004, 0.095)
		_tongue.append(link)
		link = joint(link, Vector3(0.0, -0.062, 0.0))
	for side: float in [-1.0, 1.0]:
		ball(_board, WHITE, Vector3(0.05 * side, 0.12 + 0.012 * side, 0.03), Vector3(0.07 - 0.012 * side, 0.075 - 0.012 * side, 0.03), {}, 1)
		ball(_board, BLACK, Vector3(0.048 * side, 0.115 + 0.012 * side, 0.047), Vector3.ONE * 0.027, {}, 0)
	ball(_head, SKIN, Vector3(0.0, 0.23, 0.0), Vector3(0.5, 0.49, 0.46))
	_eyes = [eye(_head, Vector3(-0.11, 0.29, 0.2), 0.19)]
	ball(_head, Color(0.55, 0.16, 0.6), Vector3(0.12, 0.285, 0.19), Vector3(0.17, 0.15, 0.09), {}, 1)
	box(_head, BLACK, Vector3(0.12, 0.28, 0.238), Vector3(0.12, 0.022, 0.012), Vector3(0.0, 0.0, -9.0), {}, 0)
	box(_head, PLASTER, Vector3(0.175, 0.15, 0.19), Vector3(0.1, 0.037, 0.02), Vector3(0.0, 35.0, 32.0), {}, 1)
	ball(_head, SKIN.darkened(0.12), Vector3(0.0, 0.2, 0.24), Vector3(0.07, 0.07, 0.075), {}, 1)
	ball(_head, GORE.darkened(0.45), Vector3(0.0, 0.085, 0.2), Vector3(0.28, 0.13, 0.09), {}, 1)
	for entry: Array in [[-0.075, 0.12], [-0.035, 0.125], [0.05, 0.123], [-0.05, 0.048], [0.025, 0.045], [0.065, 0.053]]:
		box(_head, WHITE, Vector3(entry[0], entry[1], 0.243 - absf(entry[0]) * 0.15), Vector3(0.034, 0.033, 0.014), Vector3.ZERO, {}, 0)
	for side: float in [-1.0, 1.0]:
		ball(_head, PHONES, Vector3(0.28 * side, 0.23, -0.02), Vector3(0.16, 0.27, 0.24))
		ball(_head, GRIP, Vector3(0.355 * side, 0.23, -0.02), Vector3(0.05, 0.16, 0.14), {}, 1)
		capsule(_head, PHONES, Vector3(0.2 * side, 0.48, -0.05), 0.032, 0.24, {}, Vector3(0.0, 0.0, 48.0 * side))
		ball(_head, HAIR, Vector3(0.18 * side, 0.34, -0.1), Vector3(0.19, 0.2, 0.25), {}, 1)
	capsule(_head, PHONES, Vector3(0.0, 0.55, -0.05), 0.032, 0.25, {}, Vector3(0.0, 0.0, 90.0))
	_hat = joint(_head, Vector3(0.0, 0.43, 0.0))
	var band: TorusMesh = TorusMesh.new()
	band.inner_radius = 0.19
	band.outer_radius = 0.255
	part(_hat, band, paint(CAP), Vector3(0.0, -0.01, -0.01), Vector3(1.0, 1.2, 0.97))
	ball(_hat, CAP, Vector3(0.0, -0.015, 0.3), Vector3(0.38, 0.045, 0.26))
	for i: int in 9:
		tube(_hat, HAIR, Vector3(sin(i * 2.4) * 0.13, 0.07, cos(i * 2.4) * 0.1 - 0.03), 0.0, 0.055, 0.15, {}, Vector3(cos(i * 2.4) * 32.0, 0.0, -sin(i * 2.4) * 32.0), 1)
	_blood = swarm(2, GORE, 0.035, {"glow": 0.2})
	_sparks = swarm(8, SHIRT, 0.04, {"glow": 0.9})


func _reset(_anim: String, _t: float, _time: float) -> void:
	_board.position = _board_home
	_board.rotation = Vector3(0.0, -0.35, 0.1)
	hide_all(_sparks)


func _act(anim: String, t: float, time: float) -> void:
	var gape: float = 0.5 + 0.35 * swell(fmod(t * 2.0, 1.0), 0.2, 0.7)
	var loll: float = 0.2
	var roll: float = 0.0
	if anim == "toss":
		var found: Vector2 = _toss(t)
		gape = found.x
		roll = found.y
		loll = 0.5
	elif anim == "walk":
		_board.rotation.x = sin(t * TAU) * 0.25
		_board.position = _board_home + Vector3(0.0, 0.0, sin(t * TAU) * 0.1)
		_arms[0].rotation = Vector3(sin(t * TAU) * 0.3, 0.0, -0.3)
		roll = t * TAU * 2.0
	elif anim == "dash":
		var fly: float = swell(t, 0.18, 0.84)
		_board.position = _board_home.lerp(Vector3(0.0, -0.42, 0.0), fly)
		_board.rotation = Vector3(-PI * 0.5 * fly - _body.rotation.x * fly, -0.35 * (1.0 - fly), 0.0)
		_arms[0].rotation = Vector3(0.4 * fly, 0.0, -0.22 - fly * 1.1)
		_arms[1].rotation = Vector3(0.4 * fly, 0.0, fly * 1.35)
		_legs[0].rotation = Vector3(-0.5 * fly, 0.0, -0.18 * fly)
		_legs[1].rotation = Vector3(0.5 * fly, 0.0, 0.18 * fly)
		gape = 1.0
		loll = fly * 1.4
		roll = t * 40.0
		for i: int in _sparks.size():
			_sparks[i].visible = fly > 0.3
			var life: float = fmod(t * 5.0 + i * 0.13, 1.0)
			_sparks[i].position = _body.position + Vector3(sin(i * 2.3) * 0.2, 0.05 + life * 0.15, -0.35 - life * 0.6)
			_sparks[i].scale = Vector3(0.025, 0.025, 0.12) * (1.0 - life)
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		_board.position = _board_home + Vector3(-hit * 0.25, sin(t * PI) * 0.3, 0.1)
		_board.rotation.z = 0.1 + t * 7.0 * hit
		gape = hit * 1.2
		loll = hit * 1.3
		spray(_sparks, Vector3(0.1, 0.4, 0.2), 0.9, t * 1.4, 0.05)
	elif anim == "death":
		var fly: float = clampf((time - 0.15) / 0.9, 0.0, 1.0)
		var home: Vector3 = _torso.global_transform.affine_inverse() * (global_transform * Vector3(-0.7 * fly - 0.35, maxf(0.55 + sin(fly * PI) * 0.7 - fly * 0.5, 0.07), 0.2 * fly))
		_board.position = _board_home.lerp(home, ease_out(time / 0.3))
		_board.basis = _torso.global_basis.inverse() * global_basis * Basis(Vector3.RIGHT, -PI * 0.5 * fly) * Basis(Vector3.BACK, fly * 4.0)
		gape = 0.4 + 0.5 * absf(sin(time * 7.0)) * clampf(2.2 - time, 0.0, 1.0)
		loll = 1.0
		roll = time * 14.0 * clampf(2.0 - time, 0.0, 1.0)
	_maw.scale = Vector3(1.0, 0.35 + gape * 0.75, 1.0)
	for i: int in _tongue.size():
		var phase: float = t * TAU * 3.0 - i * 1.1
		_tongue[i].rotation = Vector3(-loll * (0.65 if i == 0 else 0.15) + sin(phase) * 0.12, 0.0, cos(phase) * 0.28)
		_tongue[i].scale = Vector3(1.0, 0.6 + loll * 0.5, 1.0)
	for wheel: Node3D in _spin:
		wheel.rotation.x = roll
	for i: int in _shine.size():
		var glint: float = swell(fmod(t * 2.0 + i * 0.5, 1.0), 0.3, 0.7)
		_shine[i].material_override = paint(GREEN.lightened(0.5) if glint > 0.7 else GREEN, {"glow": 0.55}, 1)
	if anim != "death" and anim != "dash":
		drips(_blood, [_body.position + Vector3(0.25, 0.14, 0.12)], 0.12, t, 0.032)
	else:
		hide_all(_blood)


func _toss(t: float) -> Vector2:
	var live: float = window(t, 0.05, 0.84, 0.12)
	var crouch: float = swell(t, 0.08, 0.26)
	var air: float = clampf((t - 0.22) / 0.52, 0.0, 1.0)
	var height: float = sin(air * PI)
	_arms[0].rotation = _arm_rest[0].lerp(Vector3(-1.35 - crouch * -0.55 - height * 0.6, 0.35, -0.15), live)
	_torso.position.y = _hip - crouch * 0.06
	_torso.scale = Vector3(1.0 + crouch * 0.06, 1.0 - crouch * 0.09, 1.0)
	var held: Vector3 = Vector3(-0.34, 0.2, 0.36)
	_board.position = _board_home.lerp(held, live) + Vector3(height * 0.12, height * 1.0, height * 0.05)
	_board.rotation = Vector3(air * TAU * 2.0 - 0.6 * live * (1.0 - height), -0.35 + air * TAU, 0.1 + live * 0.9 * (1.0 - height))
	_head.rotation = Vector3(-0.4 * height, 0.2 * live, 0.0)
	look(_eyes, 0.0, false, Vector2(-0.5 * live, height))
	var catch: float = swell(t, 0.74, 0.86)
	if catch > 0.0:
		_torso.scale = Vector3(1.0 + catch * 0.1, 1.0 - catch * 0.12, 1.0)
		spray(_sparks, Vector3(-0.35, 0.65, 0.45), 0.6, (t - 0.74) / 0.12, 0.045)
	return Vector2(0.5 + height * 0.7, air * 30.0)
