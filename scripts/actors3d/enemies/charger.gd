extends "res://scripts/actors3d/creature.gd"

const METAL: Color = Color(0.46, 0.55, 0.72)
const METAL_DARK: Color = Color(0.24, 0.3, 0.46)
const RUST: Color = Color(0.7, 0.36, 0.09)
const WHEEL: Color = Color(0.08, 0.07, 0.09)
const MAW: Color = Color(0.2, 0.02, 0.07)
const TOOTH: Color = Color(0.95, 0.93, 0.88)
const TONGUE: Color = Color(1.0, 0.1, 0.8)
const SAUSAGE: Color = Color(0.8, 0.28, 0.28)
const BLOOD: Color = Color(0.75, 0.02, 0.07)
const FLESH: Color = Color(0.9, 0.62, 0.48)
const GREEN: Color = Color(0.4, 0.75, 0.2)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "КАТИТСЯ", "length": 0.8},
	{"id": "windup", "title": "ЦЕЛИТСЯ", "length": 1.0},
	{"id": "dash", "title": "ТАРАН", "length": 0.8, "turn": 30.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.4},
]

var _cart: Node3D
var _lower: Node3D
var _wheels: Array[Node3D] = []
var _eyes: Array[Dictionary] = []
var _stalks: Array[Node3D] = []
var _tongue: Array[Node3D] = []
var _junk: Array[Node3D] = []
var _homes: Array[Vector3] = []
var _smoke: Array[MeshInstance3D] = []
var _tracks: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = BLOOD.darkened(0.4)
	_pool_width = 0.6
	_cart = joint(_body, Vector3(0.0, 0.3, 0.0))
	box(_cart, METAL_DARK, Vector3(0.0, 0.0, -0.02), Vector3(0.62, 0.09, 0.82))
	box(_cart, MAW, Vector3(0.0, 0.16, -0.04), Vector3(0.6, 0.22, 0.74), Vector3.ZERO, {}, 1)
	for side: float in [-1.0, 1.0]:
		box(_cart, METAL, Vector3(0.34 * side, 0.22, -0.02), Vector3(0.07, 0.38, 0.86), Vector3(0.0, 0.0, -9.0 * side))
		for bar: int in 4:
			box(_cart, METAL_DARK, Vector3(0.385 * side, 0.2, -0.3 + bar * 0.19), Vector3(0.02, 0.32, 0.035), Vector3(0.0, 0.0, -9.0 * side), {}, 0)
		box(_cart, RUST, Vector3(0.39 * side, 0.1, 0.12 * side), Vector3(0.025, 0.12, 0.18), Vector3(0.0, 0.0, -9.0 * side), {}, 0)
		box(_cart, METAL_DARK, Vector3(0.3 * side, 0.48, -0.5), Vector3(0.05, 0.2, 0.05), Vector3(-30.0, 0.0, 0.0), {}, 1)
		for end: float in [-1.0, 1.0]:
			var wheel: Node3D = joint(_body, Vector3(0.3 * side, 0.13, 0.3 * end))
			tube(wheel, WHEEL, Vector3.ZERO, 0.13, 0.13, 0.1, {}, Vector3(0.0, 0.0, 90.0))
			box(wheel, METAL, Vector3(0.055 * side, 0.0, 0.0), Vector3(0.01, 0.18, 0.045), Vector3.ZERO, {}, 0)
			_wheels.append(wheel)
	box(_cart, METAL, Vector3(0.0, 0.22, -0.46), Vector3(0.66, 0.4, 0.07))
	capsule(_cart, TONGUE.darkened(0.1), Vector3(0.0, 0.59, -0.56), 0.045, 0.76, {}, Vector3(0.0, 0.0, 90.0))
	box(_cart, METAL, Vector3(0.0, 0.36, 0.41), Vector3(0.72, 0.1, 0.1))
	for i: int in 7:
		tube(_cart, TOOTH, Vector3(-0.27 + i * 0.09, 0.27 - 0.015 * (i % 2), 0.44), 0.035, 0.0, 0.1 + 0.03 * (i % 2), {}, Vector3.ZERO, 1)
	_lower = joint(_cart, Vector3(0.0, 0.06, 0.4))
	box(_lower, METAL, Vector3(0.0, -0.02, 0.03), Vector3(0.66, 0.1, 0.12))
	for i: int in 6:
		tube(_lower, TOOTH, Vector3(-0.22 + i * 0.09, 0.075, 0.05), 0.0, 0.034, 0.09 + 0.025 * (i % 2), {}, Vector3.ZERO, 1)
	var link: Node3D = joint(_lower, Vector3(0.05, 0.04, 0.06))
	for i: int in 4:
		capsule(link, TONGUE if i < 2 else SAUSAGE, Vector3(0.0, -0.02, 0.055), 0.055 - i * 0.005, 0.14, {}, Vector3(90.0, 0.0, 0.0))
		_tongue.append(link)
		link = joint(link, Vector3(0.0, -0.03, 0.1))
	for side: float in [-1.0, 1.0]:
		var stalk: Node3D = joint(_cart, Vector3(0.18 * side, 0.4, 0.34))
		capsule(stalk, METAL_DARK, Vector3(0.0, 0.07, 0.0), 0.035, 0.17)
		_eyes.append(eye(stalk, Vector3(0.0, 0.2, 0.02), 0.25 if side < 0.0 else 0.2))
		_stalks.append(stalk)
	var hand: Node3D = _item(Vector3(-0.2, 0.42, -0.1))
	capsule(hand, FLESH, Vector3.ZERO, 0.05, 0.24, {}, Vector3(0.0, 0.0, 22.0))
	for finger: int in 3:
		capsule(hand, FLESH, Vector3(-0.1 + finger * 0.04, 0.16, 0.0), 0.018, 0.11, {}, Vector3(0.0, 0.0, 30.0 - finger * 22.0))
	var bag: Node3D = _item(Vector3(0.12, 0.36, -0.22))
	ball(bag, GREEN, Vector3.ZERO, Vector3(0.28, 0.24, 0.28))
	var meat: Node3D = _item(Vector3(0.16, 0.38, 0.12))
	ball(meat, SAUSAGE, Vector3.ZERO, Vector3(0.22, 0.17, 0.2))
	var tin: Node3D = _item(Vector3(-0.1, 0.34, 0.17))
	tube(tin, RUST, Vector3.ZERO, 0.075, 0.075, 0.17, {}, Vector3(30.0, 0.0, 50.0))
	_smoke = swarm(8, Color(0.75, 0.72, 0.8), 0.14)
	for i: int in 4:
		_tracks.append(box(self, BLOOD, Vector3.ZERO, Vector3(0.09, 0.006, 0.24), Vector3.ZERO, {}, 0))


func _item(at: Vector3) -> Node3D:
	var made: Node3D = joint(_cart, at)
	_junk.append(made)
	_homes.append(at)
	return made


func _reset(_anim: String, t: float, _time: float) -> void:
	_cart.position = Vector3(0.0, 0.3, 0.0)
	_cart.rotation = Vector3.ZERO
	_lower.rotation = Vector3(0.12 + sin(t * TAU * 2.0) * 0.1, 0.0, 0.0)
	for i: int in _stalks.size():
		var side: float = -1.0 if i == 0 else 1.0
		_stalks[i].rotation = Vector3(sin(t * TAU * 2.0 + i * 2.0) * 0.14, 0.0, -side * 0.3 + cos(t * TAU + i) * 0.1)
		_stalks[i].scale = Vector3.ONE
	for i: int in _junk.size():
		_junk[i].position = _homes[i]
		_junk[i].rotation = Vector3.ZERO
	look(_eyes, 0.0, false)
	hide_all(_smoke)
	hide_all(_tracks)


func _roll(t: float, loll: float, turns: float) -> void:
	for wheel: Node3D in _wheels:
		wheel.rotation = Vector3(t * TAU * turns, 0.0, 0.0)
	for i: int in _tongue.size():
		_tongue[i].rotation = Vector3(0.12 + sin(t * TAU * 2.0 - i) * 0.15 - loll * 0.2, cos(t * TAU * 2.0 - i * 1.2) * 0.3, 0.0)


func _act(anim: String, t: float, time: float) -> void:
	if anim == "walk":
		_roll(t, 0.0, 1.0)
		_cart.rotation = Vector3(0.0, 0.0, sin(t * TAU * 2.0) * 0.05)
		_cart.position.y = 0.3 + absf(sin(t * TAU * 3.0)) * 0.035
		for i: int in _junk.size():
			_junk[i].position.y = _homes[i].y + absf(sin(t * TAU * 3.0 + i * 1.7)) * 0.05
		_marks(t)
	elif anim == "windup":
		var load: float = ease_out(t / 0.4)
		_roll(t, -load, -2.0)
		_body.position.z = -load * 0.25 + sin(t * 90.0) * 0.02 * load
		_cart.rotation.x = -load * 0.22
		_lower.rotation.x = 0.2 + load * 0.5 + sin(t * 40.0) * 0.1
		flash(0.7 * gate(0.0, sin(t * TAU * 6.0)) * load)
		for i: int in _stalks.size():
			_stalks[i].scale = Vector3.ONE * (1.0 + load * 0.2)
		for i: int in _smoke.size():
			var life: float = fmod(t * 4.0 + i * 0.125, 1.0)
			_smoke[i].visible = t > 0.2
			_smoke[i].position = Vector3(-0.3 if i % 2 == 0 else 0.3, 0.1 + life * 0.25, -0.45 - life * 0.4)
			_smoke[i].scale = Vector3.ONE * 0.18 * (1.0 - life)
	elif anim == "dash":
		_roll(t, 1.0, 4.0)
		_body.position.y = absf(sin(t * TAU * 2.0)) * 0.1
		_cart.rotation = Vector3(0.28, 0.0, sin(t * TAU * 3.0) * 0.1)
		_lower.rotation.x = 0.75 + sin(t * TAU * 4.0) * 0.2
		for i: int in _stalks.size():
			_stalks[i].rotation.x = -0.8
		for i: int in _junk.size():
			_junk[i].position = _homes[i] + Vector3(0.0, absf(sin(t * TAU * 2.0 + i)) * 0.16, -0.05)
			_junk[i].rotation.x = t * TAU
		for i: int in _smoke.size():
			var life: float = fmod(t * 5.0 + i * 0.125, 1.0)
			_smoke[i].visible = true
			_smoke[i].position = Vector3(sin(i * 2.4) * 0.35, 0.12 + life * 0.2, -0.55 - life * 0.9)
			_smoke[i].scale = Vector3.ONE * 0.2 * (1.0 - life)
		_marks(t)
	elif anim == "hurt":
		var hit: float = knock(t)
		_roll(t, hit, -1.0)
		_lower.rotation.x = 0.2 + hit * 0.7
		for i: int in _junk.size():
			_junk[i].position = _homes[i] + Vector3(sin(i * 2.4) * 0.15, 0.35, 0.0) * sin(t * PI)
		look(_eyes, 0.8 * hit, false)
	elif anim == "death":
		var tip: float = ease_out((time - 0.1) / 0.55)
		flash(1.0 if time < 0.09 else 0.0)
		_roll(time * 0.5, 1.0, 3.0 * (1.0 - tip))
		_body.rotation.z = -tip * 1.5
		_body.position = Vector3(-tip * 0.25, tip * 0.28 + swell(time, 0.65, 0.95) * 0.12, 0.0)
		_lower.rotation.x = 0.12 + tip * 0.8
		look(_eyes, 0.0, time > 0.2)
		var out: float = clampf((time - 0.35) / 0.9, 0.0, 1.0)
		for i: int in _junk.size():
			var angle: float = -1.0 + i * 0.75
			var landing: Vector3 = Vector3(0.75 + cos(angle) * 0.25 * (i % 2 + 1), 0.09, sin(angle) * 0.8)
			var local: Vector3 = _cart.global_transform.affine_inverse() * (global_transform * (landing + Vector3(0.0, sin(out * PI) * 0.55, 0.0)))
			_junk[i].position = _homes[i].lerp(local, ease_out(out))
			_junk[i].rotation = Vector3(out * 7.0, i, out * 5.0)
		spill(time, 0.8, Vector3(0.3, 0.0, 0.0))


func _marks(t: float) -> void:
	for i: int in _tracks.size():
		var life: float = fmod(t + i * 0.25, 1.0)
		_tracks[i].visible = true
		_tracks[i].position = Vector3(-0.3 if i % 2 == 0 else 0.3, 0.004, -0.45 - life * 0.75)
		_tracks[i].scale = Vector3(1.0 - life, 1.0, 1.0)
