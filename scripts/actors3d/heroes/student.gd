extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.93, 0.7, 0.56)
const HOODIE: Color = Color(0.57, 0.12, 0.85)
const STRING: Color = Color(1.0, 0.08, 0.2)
const HAIR: Color = Color(0.44, 0.23, 0.08)
const PANTS: Color = Color(0.2, 0.22, 0.45)
const SNEAKER: Color = Color(0.92, 0.12, 0.15)
const SOCK: Color = Color(0.85, 0.85, 0.8)
const DARK: Color = Color(0.36, 0.16, 0.38)
const RED: Color = Color(1.0, 0.06, 0.08)
const CAN: Color = Color(0.05, 0.9, 0.95)
const LABEL: Color = Color(1.0, 0.06, 0.18)
const STEEL: Color = Color(0.78, 0.8, 0.86)
const VEIN: Color = Color(0.4, 0.1, 0.6)
const NOODLE: Color = Color(1.0, 0.86, 0.35)
const PAPER: Color = Color(0.95, 0.93, 0.83)
const PACK: Color = Color(0.2, 0.2, 0.26)
const ENERGY: Color = Color(0.4, 1.0, 0.3)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "ТРЯСЁТСЯ", "length": 2.0},
	{"id": "gulp", "title": "ЭНЕРГЕТИК", "length": 3.0},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.75},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _can: Node3D
var _receipt: Node3D
var _lids: Array[MeshInstance3D] = []
var _noodles: Array[Array] = []
var _spill: Array[MeshInstance3D] = []
var _bolts: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.17
	_hip = 0.34
	_shoulder = Vector2(0.21, 0.43)
	_arm_rest = [Vector3.ZERO, Vector3(-0.55, 0.0, 0.08)]
	_blink_every = 3.1
	make_legs(PANTS, SNEAKER, 0.056, Vector3(0.18, 0.12, 0.3))
	var bare: MeshInstance3D = _legs[0].get_child(1)
	bare.material_override = paint(SOCK)
	bare.scale = Vector3(0.15, 0.1, 0.24)
	ball(_legs[0], SKIN, Vector3(-0.01, -0.28, 0.2), Vector3(0.065, 0.055, 0.075), {}, 1)
	box(_legs[1], WHITE, Vector3(0.01, -0.3, 0.07), Vector3(0.19, 0.03, 0.31), Vector3.ZERO, {}, 0)
	tube(_torso, HOODIE, Vector3(0.0, 0.25, 0.0), 0.18, 0.27, 0.52)
	ball(_torso, HOODIE, Vector3(0.0, 0.47, -0.01), Vector3(0.42, 0.2, 0.33))
	ball(_torso, HOODIE.darkened(0.22), Vector3(0.0, 0.5, -0.19), Vector3(0.38, 0.26, 0.22))
	box(_torso, HOODIE.darkened(0.25), Vector3(0.0, 0.14, 0.245), Vector3(0.27, 0.13, 0.035), Vector3(-10.0, 0.0, 0.0), {}, 1)
	for side: float in [-1.0, 1.0]:
		capsule(_torso, STRING, Vector3(0.06 * side, 0.37, 0.235), 0.014, 0.2, {}, Vector3(-13.0, 0.0, 5.0 * side))
		box(_torso, PACK.lightened(0.15), Vector3(0.14 * side, 0.39, 0.19), Vector3(0.05, 0.28, 0.035), Vector3(-26.0, 0.0, 6.0 * side), {}, 1)
	var pack: Node3D = joint(_torso, Vector3(0.0, 0.29, -0.3))
	ball(pack, PACK, Vector3.ZERO, Vector3(0.44, 0.46, 0.27))
	ball(pack, PAPER, Vector3(0.0, 0.05, -0.13), Vector3(0.2, 0.18, 0.045), {}, 1)
	box(pack, PAPER, Vector3(0.0, -0.06, -0.135), Vector3(0.1, 0.075, 0.03), Vector3.ZERO, {}, 1)
	for side: float in [-1.0, 1.0]:
		ball(pack, BLACK, Vector3(0.045 * side, 0.06, -0.155), Vector3(0.055, 0.065, 0.02), {}, 0)
	make_arms(HOODIE, SKIN, 0.062, 0.12)
	_can = joint(_arms[1], Vector3(0.17, -0.28, 0.1))
	tube(_can, CAN, Vector3.ZERO, 0.085, 0.085, 0.23)
	tube(_can, LABEL, Vector3(0.0, 0.0, 0.0), 0.089, 0.089, 0.07, {}, Vector3.ZERO, 0)
	tube(_can, STEEL, Vector3(0.0, 0.122, 0.0), 0.066, 0.08, 0.025)
	for i: int in 4:
		var angle: float = i * 1.7
		capsule(_can, VEIN, Vector3(cos(angle) * 0.087, -0.055 + 0.015 * (i % 2), sin(angle) * 0.087), 0.013, 0.13, {}, Vector3(sin(angle) * 14.0, 0.0, 24.0 - i * 15.0))
	ball(_head, SKIN, Vector3(0.0, 0.25, 0.0), Vector3(0.49, 0.52, 0.46))
	for entry: Array in [[-0.115, 0.28, 0.23], [0.125, 0.27, 0.19]]:
		ball(_head, DARK, Vector3(entry[0], entry[1], 0.19), Vector3(entry[2], entry[2], 0.09), {}, 0)
	_eyes = [eye(_head, Vector3(-0.115, 0.31, 0.215), 0.17), eye(_head, Vector3(0.125, 0.3, 0.22), 0.14)]
	for entry: Dictionary in _eyes:
		var pupil: MeshInstance3D = entry["pupil"]
		pupil.material_override = paint(RED, {"glow": 0.6}, 0)
		var open: Node3D = entry["open"]
		var size: float = entry["size"]
		var lid: MeshInstance3D = ball(open.get_parent_node_3d(), SKIN.darkened(0.2), Vector3(0.0, size * 0.42, size * 0.2), Vector3(size * 1.08, size * 0.4, size * 0.62), {}, 1)
		_lids.append(lid)
	ball(_head, SKIN.darkened(0.12), Vector3(0.0, 0.18, 0.25), Vector3(0.075, 0.095, 0.085), {}, 1)
	ball(_head, BLACK, Vector3(0.0, 0.07, 0.205), Vector3(0.16, 0.065, 0.07), {}, 1)
	for i: int in 5:
		var at: Node3D = joint(_head, Vector3(-0.068 + i * 0.034, 0.065, 0.24))
		var chain: Array[Node3D] = []
		for segment: int in 3:
			capsule(at, NOODLE, Vector3(0.0, -0.033, 0.0), 0.013, 0.085)
			chain.append(at)
			at = joint(at, Vector3(0.0, -0.062, 0.0))
		_noodles.append(chain)
	_receipt = joint(_head, Vector3(0.04, 0.485, 0.19))
	box(_receipt, PAPER, Vector3(0.0, -0.065, 0.035), Vector3(0.17, 0.2, 0.012), Vector3(-26.0, 0.0, 5.0))
	for i: int in 4:
		box(_receipt, BLACK if i < 3 else RED, Vector3(0.0, -0.01 - i * 0.04, 0.019 + i * 0.018), Vector3(0.12 - 0.02 * (i % 2), 0.012, 0.008), Vector3(-26.0, 0.0, 5.0), {}, 0)
	ball(_receipt, STEEL, Vector3(0.0, 0.012, 0.015), Vector3.ONE * 0.045, {}, 1)
	_hat = joint(_head, Vector3(0.0, 0.44, -0.02))
	_hat_flies = false
	ball(_hat, HAIR, Vector3(0.0, 0.05, -0.03), Vector3(0.54, 0.28, 0.5))
	ball(_hat, HAIR, Vector3(0.0, -0.1, -0.16), Vector3(0.5, 0.36, 0.26), {}, 1)
	for i: int in 11:
		var angle: float = i * 2.4
		var reach: float = 0.07 + fmod(i * 0.037, 0.15)
		tube(_hat, HAIR if i % 3 != 0 else HAIR.darkened(0.25), Vector3(cos(angle) * reach, 0.17, sin(angle) * reach - 0.03), 0.0, 0.06, 0.19, {}, Vector3(sin(angle) * 48.0, 0.0, -cos(angle) * 48.0), 1)
	_spill = swarm(8, ENERGY, 0.04, {"glow": 0.5})
	_bolts = swarm(6, ENERGY, 0.05, {"glow": 0.9})


func _reset(_anim: String, _t: float, _time: float) -> void:
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.0)
	_can.scale = Vector3.ONE
	_can.visible = true
	hide_all(_spill)
	hide_all(_bolts)


func _act(anim: String, t: float, time: float) -> void:
	var shake: float = 1.0
	var pour: float = 0.0
	upright(_can, 1, 0.0, -0.15)
	if anim == "idle":
		shake = 1.0 + 1.6 * swell(t, 0.5, 0.75)
	elif anim == "gulp":
		pour = _gulp(t)
		shake = 0.3 + 3.5 * window(t, 0.68, 0.9, 0.05)
	elif anim == "walk":
		_arms[1].rotation = Vector3(-0.7 + sin(t * TAU) * 0.3, 0.0, 0.12)
		upright(_can, 1, sin(t * TAU) * 0.2, -0.2)
		shake = 0.7
		drips(_spill.slice(0, 3), [Vector3(0.4, 0.62, 0.28) + _body.position], 0.45, t * 2.0, 0.035)
	elif anim == "dash":
		upright(_can, 1, swell(t, 0.22, 0.77) * 1.3, -0.2)
		for i: int in _bolts.size():
			_bolts[i].visible = swell(t, 0.22, 0.85) > 0.2
			_bolts[i].position = _body.position + Vector3(sin(i * 2.2) * 0.3, 0.45 + cos(i * 1.6) * 0.3, -0.4 - i * 0.11)
			_bolts[i].scale = Vector3(0.025, 0.025, 0.19)
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		upright(_can, 1, 0.0, -0.15 - hit * 1.8)
		_can.scale = Vector3(1.0 - hit * 0.25, 1.0, 1.0)
		shake = 3.0 * hit
		spray(_spill, Vector3(0.4, 0.75, 0.3), 1.0, t * 1.4, 0.06)
	elif anim == "death":
		upright(_can, 1, ease_out(time / 0.8) * 1.5, -0.5)
		shake = 3.0 * clampf(2.0 - time, 0.0, 1.0)
		for i: int in _spill.size():
			var life: float = fmod(time * 1.8 + i * 0.125, 1.0)
			_spill[i].visible = time > 0.9 and time < 2.3
			_spill[i].position = Vector3(0.45 + sin(i * 2.4) * life * 0.25, 0.3 + sin(life * PI) * 0.5, -0.45 + cos(i * 1.9) * life * 0.25)
			_spill[i].scale = Vector3.ONE * 0.055 * (1.0 - life)
	_torso.position.x = sin(t * TAU * 17.0) * 0.007 * shake
	_head.position.x = sin(t * TAU * 21.0 + 1.0) * 0.008 * shake
	var tic: float = gate(0.55, fmod(t * 3.0, 1.0)) * gate(0.0, sin(t * TAU * 14.0))
	if anim != "death" and anim != "hurt":
		var left: Node3D = _eyes[0]["open"]
		left.scale.y *= 1.0 - tic * 0.55
	_lids[0].position.y = float(_eyes[0]["size"]) * (0.42 - tic * 0.24)
	for lid: MeshInstance3D in _lids:
		lid.visible = anim != "death" or time < 0.3
	_receipt.rotation = Vector3(-maxf(sin(t * TAU * 2.0), 0.0) * 0.3 - (shake - 1.0) * 0.06, 0.0, sin(t * TAU * 3.0) * 0.09)
	if anim == "dash" or anim == "hurt":
		_receipt.rotation.x = -swell(t, 0.0, 0.95) * 1.3
	for i: int in _noodles.size():
		var chain: Array = _noodles[i]
		for s: int in chain.size():
			var segment: Node3D = chain[s]
			var phase: float = t * TAU * (2.0 + pour * 4.0) + i * 1.3 + s * 1.2
			segment.rotation = Vector3(sin(phase) * (0.12 + pour * 0.5) - (0.35 * pour if s == 0 else 0.0), 0.0, cos(phase) * (0.14 + pour * 0.5) + (i - 2.0) * 0.07 * (1.0 + pour * 2.0))
			segment.scale = Vector3(1.0, 1.0 + pour * 0.45, 1.0)


func _gulp(t: float) -> float:
	var lift: float = window(t, 0.06, 0.52, 0.16)
	_arms[1].rotation = _arm_rest[1].lerp(Vector3(-2.0, -0.85, -0.3), lift)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y + 0.1 * lift, 0.18 * lift)
	upright(_can, 1, -0.4 * lift, -0.15 - 1.55 * lift)
	_head.rotation = Vector3(-0.36 * lift, 0.0, sin(t * 80.0) * 0.04 * gate(0.22, t) * (1.0 - gate(0.5, t)))
	look(_eyes, 0.9 if lift > 0.8 else 0.0, false)
	if t > 0.22 and t < 0.56:
		for i: int in 5:
			var life: float = fmod(t * 8.0 + i * 0.2, 1.0)
			_spill[i].visible = true
			_spill[i].position = Vector3(0.05 + sin(i * 2.0) * 0.11, 0.87 - life * 0.62, 0.47)
			_spill[i].scale = Vector3(0.03, 0.07, 0.03) * (1.0 - life * 0.5)
	var rush: float = window(t, 0.66, 0.9, 0.05)
	if rush > 0.0:
		for entry: Dictionary in _eyes:
			var open: Node3D = entry["open"]
			open.scale = Vector3.ONE * (1.0 + 0.45 * rush)
		_head.scale = Vector3.ONE * (1.0 + 0.06 * rush * maxf(sin(t * TAU * 12.0), 0.0))
		for i: int in _bolts.size():
			var angle: float = TAU * i / _bolts.size() + floor(t * 30.0) * 1.3
			_bolts[i].visible = fmod(t * 24.0 + i, 2.0) < 1.3
			_bolts[i].position = Vector3(cos(angle) * 0.48, 0.98 + sin(angle) * 0.42, 0.1)
			_bolts[i].scale = Vector3(0.15, 0.028, 0.028)
			_bolts[i].rotation = Vector3(0.0, 0.0, angle)
	return window(t, 0.62, 0.88, 0.08)
