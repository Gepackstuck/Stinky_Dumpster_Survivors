extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.94, 0.67, 0.52)
const GOWN: Color = Color(1.0, 0.08, 0.84)
const BELLY: Color = Color(0.93, 0.9, 0.9)
const HAIR: Color = Color(1.0, 0.9, 0.08)
const ROLLER: Color = Color(1.0, 0.05, 0.15)
const SLIPPER: Color = Color(0.7, 0.05, 0.6)
const WOOD: Color = Color(0.72, 0.5, 0.22)
const BABY: Color = Color(1.0, 0.92, 0.06)
const MAW: Color = Color(0.16, 0.03, 0.08)
const VEIN: Color = Color(0.6, 0.35, 0.8)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ПЕРЕВАЛИВАЕТСЯ", "length": 1.2},
	{"id": "idle", "title": "СТОИТ", "length": 2.0},
	{"id": "attack", "title": "СКАЛКОЙ", "length": 1.3},
	{"id": "hurt", "title": "ПОЛУЧИЛА", "length": 0.7},
	{"id": "death", "title": "РОЖАЕТ И ПОМИРАЕТ", "length": 2.6},
]

var _belly: Node3D
var _pin: Node3D
var _bulges: Array[MeshInstance3D] = []
var _babies: Array[Node3D] = []
var _homes: Array[Vector3] = []


func _dress() -> void:
	_stoop = -0.04
	_hip = 0.28
	_spread = 0.2
	_shoulder = Vector2(0.34, 0.5)
	_neck = Vector3(0.0, 0.6, 0.0)
	_arm_rest = [Vector3(-0.2, 0.0, -0.1), Vector3(-0.5, 0.0, 0.15)]
	make_legs(SKIN, SLIPPER, 0.1, Vector3(0.28, 0.13, 0.36))
	tube(_torso, GOWN, Vector3(0.0, 0.26, -0.04), 0.27, 0.45, 0.58)
	ball(_torso, GOWN, Vector3(0.0, 0.5, -0.03), Vector3(0.68, 0.3, 0.48))
	_belly = joint(_torso, Vector3(0.0, 0.22, 0.24))
	ball(_belly, BELLY, Vector3.ZERO, Vector3(0.66, 0.54, 0.5), {"dots": 11.0, "stripe": VEIN})
	ball(_belly, MAW, Vector3(0.0, -0.05, 0.25), Vector3(0.05, 0.07, 0.03), {}, 0)
	box(_torso, HAIR, Vector3(0.0, 0.47, 0.25), Vector3(0.4, 0.04, 0.05), Vector3(-30.0, 0.0, 0.0), {}, 1)
	for entry: Vector3 in [Vector3(-0.2, 0.08, 0.19), Vector3(0.19, -0.1, 0.19), Vector3(0.12, 0.16, 0.19)]:
		_bulges.append(ball(_belly, BELLY.darkened(0.08), entry, Vector3(0.14, 0.13, 0.1), {}, 1))
	make_arms(GOWN, SKIN, 0.095, 0.17)
	_pin = joint(_arms[1], Vector3(0.17, -0.3, 0.1))
	tube(_pin, WOOD, Vector3(0.0, 0.2, 0.0), 0.08, 0.08, 0.34)
	for end: float in [0.0, 0.4]:
		capsule(_pin, WOOD.darkened(0.3), Vector3(0.0, end, 0.0), 0.028, 0.12)
	ball(_head, SKIN, Vector3(0.0, 0.2, 0.0), Vector3(0.46, 0.44, 0.42))
	_eyes = [eye(_head, Vector3(-0.1, 0.24, 0.18), 0.14), eye(_head, Vector3(0.11, 0.235, 0.185), 0.11)]
	for side: float in [-1.0, 1.0]:
		box(_head, MAW, Vector3(0.095 * side, 0.32, 0.19), Vector3(0.13, 0.032, 0.04), Vector3(0.0, 0.0, 20.0 * side), {}, 0)
	ball(_head, SKIN.darkened(0.12), Vector3(0.0, 0.16, 0.22), Vector3(0.08, 0.08, 0.08), {}, 1)
	ball(_head, MAW, Vector3(0.0, 0.065, 0.19), Vector3(0.19, 0.08, 0.07), {}, 1)
	for i: int in 3:
		box(_head, WHITE, Vector3(-0.045 + i * 0.045, 0.087, 0.222), Vector3(0.03, 0.026, 0.01), Vector3.ZERO, {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.37, -0.03))
	ball(_hat, HAIR, Vector3(0.0, 0.05, -0.02), Vector3(0.54, 0.28, 0.5))
	for i: int in 5:
		var angle: float = -1.3 + i * 0.65
		tube(_hat, ROLLER, Vector3(sin(angle) * 0.2, 0.16 + cos(angle) * 0.04, cos(angle) * 0.12 - 0.03), 0.055, 0.055, 0.15, {}, Vector3(90.0, rad_to_deg(angle) * 0.6, 0.0), 1)
	for entry: Array in [[Vector3(-0.4, 0.5, 0.08), 0.2], [Vector3(0.28, 0.1, 0.46), 0.16], [Vector3(-0.2, -0.02, 0.45), 0.15], [Vector3(0.24, 0.62, -0.24), 0.17], [Vector3(-0.12, 0.3, -0.45), 0.18]]:
		var baby: Node3D = joint(_torso, entry[0])
		var size: float = entry[1]
		ball(baby, BABY, Vector3.ZERO, Vector3(size, size * 0.9, size))
		for side: float in [-1.0, 1.0]:
			ball(baby, WHITE, Vector3(size * 0.2 * side, size * 0.12, size * 0.43), Vector3.ONE * size * 0.34, {}, 0)
			ball(baby, BLACK, Vector3(size * 0.2 * side, size * 0.12, size * 0.6), Vector3.ONE * size * 0.14, {}, 0)
		ball(baby, MAW, Vector3(0.0, -size * 0.2, size * 0.44), Vector3(size * 0.4, size * 0.17, size * 0.12), {}, 0)
		_babies.append(baby)
		_homes.append(entry[0])


func _reset(_anim: String, _t: float, _time: float) -> void:
	_belly.scale = Vector3.ONE
	for i: int in _babies.size():
		_babies[i].position = _homes[i]
		_babies[i].scale = Vector3.ONE
		_babies[i].rotation = Vector3.ZERO


func _act(anim: String, t: float, time: float) -> void:
	upright(_pin, 1, 0.9, -0.3)
	var squirm: float = 1.0
	if anim == "walk":
		var swing: float = sin(t * TAU)
		_body.position.x = swing * 0.1
		_body.rotation.z = -swing * 0.14
		_arms[1].rotation = _arm_rest[1] + Vector3(swing * 0.25, 0.0, 0.0)
		_belly.scale = Vector3(1.0 + absf(cos(t * TAU)) * 0.04, 1.0 - absf(cos(t * TAU)) * 0.06, 1.0)
	elif anim == "idle":
		_head.rotation = Vector3(0.15, sin(t * TAU) * 0.2, 0.0)
		look(_eyes, 0.45, false)
	elif anim == "attack":
		var wind: float = ease_out(t / 0.45) * (1.0 - gate(0.45, t))
		var hit: float = ease_out((t - 0.45) / 0.1) * (1.0 - ease_out((t - 0.72) / 0.28))
		_arms[1].rotation = _arm_rest[1].lerp(Vector3(-3.1, 0.0, 0.4), wind).lerp(Vector3(-0.8, -0.6, -0.3), hit)
		upright(_pin, 1, 0.9 - wind * 1.7 + hit * 1.0, -0.3)
		_torso.rotation = Vector3(_stoop - wind * 0.25 + hit * 0.35, wind * 0.4 - hit * 0.3, 0.0)
		_body.position.z = hit * 0.25
		squirm = 1.0 + hit * 2.0
	elif anim == "hurt":
		_belly.scale = Vector3.ONE * (1.0 + sin(t * 30.0) * 0.16 * (1.0 - t))
		squirm = 3.0
	elif anim == "death":
		var bulge: float = ease_out(time / 0.9) * (1.0 - gate(1.0, time))
		var burst: float = clampf((time - 1.0) / 0.9, 0.0, 1.0)
		_belly.scale = Vector3.ONE * (1.0 + bulge * 0.4 - gate(0.0, burst) * 0.45)
		squirm = 1.0 + bulge * 3.0
		for i: int in _babies.size():
			if burst > 0.0:
				var angle: float = TAU * i / _babies.size() + 0.4
				var landing: Vector3 = Vector3(cos(angle) * (0.85 + 0.1 * (i % 2)), 0.1 + absf(sin(burst * PI * 2.5)) * 0.45 * (1.0 - burst), -0.2 + sin(angle) * 0.75)
				var local: Vector3 = _torso.global_transform.affine_inverse() * (global_transform * landing)
				_babies[i].position = _homes[i].lerp(local, ease_out(burst * 1.6))
				_babies[i].basis = _torso.global_basis.inverse() * global_basis
				_babies[i].scale = Vector3.ONE * (1.0 + burst * 0.25)
	for i: int in _bulges.size():
		var push: float = maxf(sin(t * TAU * 2.0 * squirm + i * 2.1), 0.0)
		_bulges[i].scale = Vector3(0.14, 0.13, 0.1) * (0.6 + push * 0.75)
	if anim != "death" or time < 1.0:
		for i: int in _babies.size():
			_babies[i].position = _homes[i] + Vector3(sin(t * TAU * 2.0 + i * 1.7) * 0.018, absf(sin(t * TAU * 3.0 + i * 2.2)) * 0.025 * squirm, 0.0)
			_babies[i].rotation.z = sin(t * TAU * 2.0 + i) * 0.22
