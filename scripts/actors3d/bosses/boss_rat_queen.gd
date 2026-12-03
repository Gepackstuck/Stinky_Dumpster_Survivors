extends "res://scripts/actors3d/creature.gd"

const FUR: Color = Color(0.56, 0.56, 0.63)
const BELLY: Color = Color(0.8, 0.76, 0.78)
const PINK: Color = Color(1.0, 0.07, 0.83)
const MANTLE: Color = Color(0.14, 0.12, 0.17)
const THRONE: Color = Color(0.47, 0.26, 0.08)
const GOLD: Color = Color(1.0, 0.88, 0.05)
const RED: Color = Color(1.0, 0.04, 0.12)
const BONE: Color = Color(0.94, 0.9, 0.76)
const TIN: Color = Color(0.55, 0.62, 0.78)
const TOOTH: Color = Color(1.0, 0.85, 0.25)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ПОЛЗЁТ НА ТРОНЕ", "length": 1.2},
	{"id": "summon", "title": "ЗОВЁТ СВИТУ", "length": 1.4},
	{"id": "charge", "title": "ТАРАН", "length": 1.2, "turn": 30.0},
	{"id": "tail", "title": "УДАР ХВОСТОМ", "length": 1.2},
	{"id": "rage", "title": "ЯРОСТЬ", "length": 0.9},
	{"id": "hurt", "title": "ПОЛУЧИЛА", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _queen: Node3D
var _head: Node3D
var _jaw: Node3D
var _crown: Node3D
var _scepter: Node3D
var _arms: Array[Node3D] = []
var _tail: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _brood: Array[Node3D] = []
var _homes: Array[Vector3] = []
var _eyes: Array[Dictionary] = []
var _ring: MeshInstance3D
var _dust: Array[MeshInstance3D] = []
var _steam: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = Color(0.45, 0.02, 0.08)
	_pool_width = 0.85
	box(_body, THRONE, Vector3(0.0, 0.14, 0.0), Vector3(1.25, 0.14, 0.9))
	box(_body, THRONE.darkened(0.3), Vector3(-0.04, 0.55, -0.45), Vector3(0.95, 0.78, 0.1), Vector3(-8.0, 0.0, 4.0))
	for entry: Array in [[Vector3(-0.55, 0.28, 0.2), MANTLE, 0.28], [Vector3(0.56, 0.25, -0.2), TIN, 0.24], [Vector3(0.5, 0.78, -0.45), RED, 0.17], [Vector3(-0.5, 0.88, -0.45), GOLD, 0.14]]:
		ball(_body, entry[1], entry[0], Vector3.ONE * entry[2])
	for side: float in [-1.0, 1.0]:
		var leg: Node3D = joint(_body, Vector3(0.45 * side, 0.1, 0.3))
		capsule(leg, PINK, Vector3(0.06 * side, -0.02, 0.1), 0.05, 0.26, {}, Vector3(90.0, 32.0 * side, 0.0))
		_legs.append(leg)
	_queen = joint(_body, Vector3(0.0, 0.22, 0.0))
	ball(_queen, MANTLE, Vector3(0.0, 0.36, -0.1), Vector3(1.04, 0.84, 0.72))
	ball(_queen, FUR, Vector3(0.0, 0.34, 0.07), Vector3(0.82, 0.76, 0.66), {"dots": 11.0, "stripe": FUR.darkened(0.3)})
	ball(_queen, BELLY, Vector3(0.0, 0.29, 0.28), Vector3(0.54, 0.54, 0.32), {}, 1)
	for side: float in [-1.0, 1.0]:
		ball(_queen, MANTLE.lightened(0.14), Vector3(0.39 * side, 0.6, 0.1), Vector3(0.3, 0.24, 0.34), {}, 1)
		var arm: Node3D = joint(_queen, Vector3(0.38 * side, 0.52, 0.16))
		capsule(arm, FUR, Vector3(0.08 * side, -0.1, 0.1), 0.085, 0.32, {}, Vector3(-38.0, 0.0, 34.0 * side))
		ball(arm, PINK, Vector3(0.15 * side, -0.2, 0.22), Vector3.ONE * 0.16)
		_arms.append(arm)
	_scepter = joint(_arms[1], Vector3(0.18, -0.2, 0.25))
	capsule(_scepter, BONE, Vector3(0.0, 0.12, 0.0), 0.037, 0.7)
	for end: float in [-0.23, 0.47]:
		for side: float in [-1.0, 1.0]:
			ball(_scepter, BONE, Vector3(0.042 * side, end, 0.0), Vector3.ONE * 0.09, {}, 1)
	tube(_scepter, TIN, Vector3(0.0, 0.62, 0.0), 0.11, 0.11, 0.2, {"stripes": 5.0, "stripe": RED})
	_head = joint(_queen, Vector3(0.0, 0.72, 0.2))
	ball(_head, FUR, Vector3(0.0, 0.16, 0.0), Vector3(0.54, 0.46, 0.44), {"dots": 13.0, "stripe": FUR.darkened(0.3)})
	_eyes = [eye(_head, Vector3(-0.12, 0.25, 0.18), 0.17), eye(_head, Vector3(0.135, 0.245, 0.185), 0.14)]
	for entry: Dictionary in _eyes:
		var pupil: MeshInstance3D = entry["pupil"]
		pupil.material_override = paint(RED, {"glow": 0.7}, 0)
	tube(_head, FUR, Vector3(0.02, 0.07, 0.28), 0.065, 0.15, 0.25, {}, Vector3(90.0, 0.0, 0.0))
	ball(_head, PINK, Vector3(0.03, 0.09, 0.42), Vector3(0.14, 0.11, 0.1))
	for side: float in [-1.0, 1.0]:
		ball(_head, PINK, Vector3(0.3 * side, 0.4, -0.05), Vector3(0.34, 0.35, 0.09))
		ball(_head, PINK.darkened(0.42), Vector3(0.3 * side, 0.39, -0.005), Vector3(0.19, 0.2, 0.035), {}, 0)
		box(_head, MANTLE, Vector3(0.12 * side, 0.355, 0.2), Vector3(0.16, 0.038, 0.045), Vector3(0.0, 0.0, 22.0 * side), {}, 0)
		for hair: int in 2:
			tube(_head, WHITE, Vector3(0.22 * side, 0.07 - hair * 0.05, 0.31), 0.004, 0.007, 0.3, {}, Vector3(0.0, 0.0, (80.0 + hair * 17.0) * side), 0)
	_jaw = joint(_head, Vector3(0.02, -0.01, 0.25))
	ball(_jaw, MANTLE, Vector3.ZERO, Vector3(0.2, 0.1, 0.12), {}, 1)
	for side: float in [-1.0, 1.0]:
		box(_jaw, TOOTH, Vector3(0.032 * side, 0.0, 0.065), Vector3(0.05, 0.105, 0.025), Vector3(-5.0, 0.0, 4.0 * side), {}, 1)
	_crown = joint(_head, Vector3(0.0, 0.41, 0.0))
	_crown.rotation.z = -0.1
	for i: int in 6:
		var angle: float = TAU * i / 6.0 + 0.2
		var at: Vector3 = Vector3(cos(angle) * 0.16, 0.03, sin(angle) * 0.15)
		tube(_crown, GOLD, at, 0.07, 0.07, 0.05, {"stripes": 16.0, "stripe": GOLD.darkened(0.35), "glow": 0.2}, Vector3(sin(angle) * 40.0 + 55.0, 0.0, -cos(angle) * 40.0), 1)
		tube(_crown, GOLD, at + Vector3(0.0, 0.1, 0.0), 0.0, 0.04, 0.12, {"glow": 0.25}, Vector3.ZERO, 1)
	ball(_crown, RED, Vector3(0.0, 0.04, 0.17), Vector3.ONE * 0.065, {"glow": 0.8}, 1)
	var link: Node3D = joint(_queen, Vector3(0.0, 0.12, -0.4))
	for i: int in 9:
		capsule(link, PINK, Vector3(0.0, 0.0, -0.075), 0.085 - i * 0.007, 0.2, {}, Vector3(90.0, 0.0, 0.0))
		_tail.append(link)
		link = joint(link, Vector3(0.0, 0.0, -0.145))
	for entry: Vector3 in [Vector3(-0.38, 0.28, 0.44), Vector3(0.42, 0.24, 0.4), Vector3(-0.5, 0.2, -0.12)]:
		var pup: Node3D = joint(_body, entry)
		ball(pup, FUR.lightened(0.12), Vector3.ZERO, Vector3(0.19, 0.17, 0.2))
		ball(pup, PINK, Vector3(0.0, -0.015, 0.11), Vector3.ONE * 0.05, {}, 0)
		for side: float in [-1.0, 1.0]:
			ball(pup, PINK, Vector3(0.08 * side, 0.095, 0.0), Vector3(0.095, 0.11, 0.035), {}, 1)
			ball(pup, RED, Vector3(0.045 * side, 0.027, 0.088), Vector3.ONE * 0.038, {"glow": 0.5}, 0)
		_brood.append(pup)
		_homes.append(entry)
	var torus: TorusMesh = TorusMesh.new()
	torus.inner_radius = 0.9
	torus.outer_radius = 1.0
	_ring = part(self, torus, paint(PINK, {"glow": 1.0}, 0), Vector3(0.0, 0.04, 0.0))
	_dust = swarm(14, THRONE.lightened(0.4), 0.16)
	_steam = swarm(8, WHITE, 0.1)


func _reset(_anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	_queen.position = Vector3(0.0, 0.22, 0.0)
	_queen.rotation = Vector3.ZERO
	_queen.scale = Vector3(1.0 + wave * 0.02, 1.0 - wave * 0.02, 1.0)
	_head.rotation = Vector3(wave * 0.04, sin(t * TAU + 1.0) * 0.12, 0.0)
	_jaw.scale = Vector3(1.0, 1.0 + wave * 0.15, 1.0)
	_crown.position = Vector3(0.0, 0.41, 0.0)
	_crown.rotation = Vector3(0.0, 0.0, -0.1)
	for arm: Node3D in _arms:
		arm.rotation = Vector3.ZERO
	for i: int in _legs.size():
		_legs[i].rotation = Vector3.ZERO
	for i: int in _brood.size():
		var peek: float = window(fmod(t + i * 0.33, 1.0), 0.15, 0.7, 0.15)
		_brood[i].position = _homes[i] + Vector3(0.0, peek * 0.06, 0.0)
		_brood[i].rotation = Vector3(0.0, sin(t * TAU * 2.0 + i * 2.0) * 0.6, 0.0)
		_brood[i].scale = Vector3.ONE
	_ring.visible = false
	look(_eyes, blink(t * 2.0, 1.4), false, Vector2(sin(t * TAU) * 0.6, -0.2))
	hide_all(_dust)
	hide_all(_steam)


func _lash(t: float, power: float, curl: float) -> void:
	for i: int in _tail.size():
		_tail[i].rotation = Vector3(0.0 if i > 1 else -0.12, sin(t * TAU + i * 0.7) * power + curl, 0.0)


func _act(anim: String, t: float, time: float) -> void:
	_lash(t, 0.22, 0.14)
	_scepter.basis = _arms[1].basis.inverse()
	if anim == "walk":
		_body.position = Vector3(sin(t * TAU) * 0.05, absf(sin(t * TAU * 2.0)) * 0.05, 0.0)
		_body.rotation.z = sin(t * TAU) * 0.06
		for i: int in _legs.size():
			_legs[i].rotation.y = sin(t * TAU * 2.0 + i * PI) * 0.6
	elif anim == "summon":
		var live: float = window(t, 0.08, 0.8, 0.2)
		_arms[1].rotation = Vector3(-1.9 * live, 0.0, 0.25 * live)
		_arms[0].rotation = Vector3(-1.2 * live, 0.0, -0.9 * live)
		_scepter.basis = _arms[1].basis.inverse() * Basis(Vector3.BACK, sin(t * TAU * 4.0) * 0.3 * live)
		_head.rotation = Vector3(-0.4 * live, 0.0, sin(t * 55.0) * 0.07 * live)
		_jaw.scale = Vector3(1.0 + live * 0.35, 1.0 + live * 1.8, 1.0)
		_queen.position.y = 0.22 + live * 0.12
		for i: int in _brood.size():
			var out: float = clampf((t - 0.3 - i * 0.1) / 0.4, 0.0, 1.0)
			var angle: float = -1.5 + i * 1.5
			_brood[i].position = _homes[i].lerp(Vector3(sin(angle) * 1.2, 0.1, 0.55 + cos(angle) * 0.35), out) + Vector3(0.0, sin(out * PI) * 0.55, 0.0)
			_brood[i].scale = Vector3.ONE * (1.0 + out * 0.35)
		_ring.visible = t > 0.35 and t < 0.75
		_ring.scale = Vector3(1.0, 0.2, 1.0) * (0.6 + clampf((t - 0.35) / 0.4, 0.0, 1.0) * 0.9)
	elif anim == "charge":
		var wind: float = ease_out(t / 0.4) * (1.0 - gate(0.45, t))
		var go: float = swell(t, 0.45, 1.0)
		_body.position = Vector3(sin(t * 80.0) * 0.02 * wind, absf(sin(t * TAU * 6.0)) * 0.08 * go, -wind * 0.3 + go * 0.4)
		_body.rotation.x = -wind * 0.12 + go * 0.2
		_queen.rotation.x = go * 0.35
		_arms[1].rotation = Vector3(-go * 1.3, 0.0, 0.0)
		_scepter.basis = _arms[1].basis.inverse() * Basis(Vector3.RIGHT, go * 1.35)
		_jaw.scale = Vector3.ONE * (1.0 + go * 0.8)
		for i: int in _legs.size():
			_legs[i].rotation.y = sin(t * TAU * 8.0 + i * PI) * go
		_lash(t * 3.0, 0.15, 0.0)
		flash(0.5 * wind * gate(0.0, sin(t * TAU * 8.0)))
		for i: int in _dust.size():
			var life: float = fmod(t * 5.0 + i * 0.071, 1.0)
			_dust[i].visible = go > 0.2
			_dust[i].position = Vector3(sin(i * 2.4) * 0.65, 0.07 + life * 0.25, -0.65 - life * 0.9 + _body.position.z)
			_dust[i].scale = Vector3.ONE * 0.22 * (1.0 - life)
	elif anim == "tail":
		var wind: float = ease_out(t / 0.45) * (1.0 - gate(0.5, t))
		var spin: float = ease_out((t - 0.5) / 0.35) * gate(0.5, t)
		_body.rotation.y = -wind * 0.6 + spin * (TAU + 0.0) * (1.0 - gate(0.99, t))
		_body.position.y = swell(t, 0.5, 0.75) * 0.14
		_queen.rotation.z = wind * 0.14
		_lash(t, 0.06, wind * 0.3 - swell(t, 0.5, 0.95) * 0.06)
		var burst: float = (t - 0.55) / 0.4
		if burst > 0.0 and burst < 1.0:
			_ring.visible = burst < 0.75
			_ring.scale = Vector3(1.0, 0.25 * (1.0 - burst), 1.0) * (0.7 + ease_out(burst) * 1.2)
			for i: int in _dust.size():
				var angle: float = TAU * i / _dust.size()
				_dust[i].visible = true
				_dust[i].position = Vector3(cos(angle) * (0.9 + ease_out(burst) * 0.8), 0.07 + sin(burst * PI) * 0.25, sin(angle) * (0.8 + ease_out(burst) * 0.7))
				_dust[i].scale = Vector3.ONE * 0.22 * (1.0 - burst)
	elif anim == "rage":
		_body.position.x = sin(t * TAU * 8.0) * 0.035
		_body.position.y = absf(sin(t * TAU * 2.0)) * 0.08
		_queen.scale = Vector3.ONE * 1.06
		_jaw.scale = Vector3(1.3, 2.0 + sin(t * TAU * 4.0) * 0.3, 1.0)
		_arms[1].rotation = Vector3(-1.6 + sin(t * TAU * 2.0) * 0.8, 0.0, 0.2)
		_arms[0].rotation = Vector3(-1.0 - sin(t * TAU * 2.0) * 0.5, 0.0, -0.5)
		_scepter.basis = _arms[1].basis.inverse() * Basis(Vector3.BACK, sin(t * TAU * 2.0) * 0.5)
		for entry: Dictionary in _eyes:
			var open: Node3D = entry["open"]
			open.scale = Vector3.ONE * 1.18
		_lash(t, 0.5, 0.1)
		fume(_steam, Vector3(0.0, 1.45, 0.25), 0.45, t)
	elif anim == "hurt":
		var hit: float = knock(t)
		_queen.scale = Vector3(1.0 + sin(t * 30.0) * 0.12 * hit, 1.0 - sin(t * 30.0) * 0.12 * hit, 1.0)
		_crown.position.y = 0.41 + swell(t, 0.0, 0.8) * 0.35
		_crown.rotation.y = t * 8.0 * hit
		_jaw.scale = Vector3.ONE * (1.0 + hit)
		look(_eyes, 0.85 * hit, false)
		_lash(t * 4.0, 0.45 * hit, 0.14)
	elif anim == "death":
		var slump: float = ease_out((time - 0.35) / 0.7)
		flash(1.0 if time < 0.09 else 0.0)
		_body.position.x = sin(time * 40.0) * 0.05 * (1.0 - gate(0.4, time))
		_queen.rotation = Vector3(slump * 0.5, 0.0, slump * 0.3)
		_queen.scale = Vector3(1.0 + slump * 0.22, 1.0 - slump * 0.3, 1.0)
		_head.rotation = Vector3(slump * 0.5, 0.0, slump * 0.4)
		_jaw.scale = Vector3(1.0, 1.0 + slump, 1.0)
		look(_eyes, 0.0, time > 0.3)
		for i: int in _arms.size():
			_arms[i].rotation = Vector3(0.0, 0.0, (-1.0 if i == 0 else 1.0) * slump * 0.7)
		_scepter.basis = _arms[1].basis.inverse() * Basis(Vector3.BACK, -slump * 1.5)
		var roll: float = clampf((time - 0.5) / 1.0, 0.0, 1.0)
		var landing: Vector3 = _head.global_transform.affine_inverse() * (global_transform * Vector3(0.35 + roll * 0.75, 0.1 + sin(roll * PI) * 0.7 + (1.0 - roll) * 1.3, 0.55 + roll * 0.4))
		if roll > 0.0:
			_crown.position = landing
			_crown.rotation = Vector3(roll * 9.0, 0.0, roll * 4.0)
		for i: int in _brood.size():
			var run: float = clampf((time - 1.0 - i * 0.15) / 1.3, 0.0, 1.0)
			var angle: float = -1.3 + i * 1.7
			_brood[i].position = _homes[i] + Vector3(sin(angle) * run * 1.3, -_homes[i].y * minf(run * 3.0, 1.0) + 0.1 + absf(sin(run * 22.0)) * 0.07, cos(angle) * run * 0.8)
		_lash(time * 0.4, 0.25 * clampf(2.2 - time, 0.0, 1.0), 0.14)
		spill(time, 1.0, Vector3(0.0, 0.0, 0.55))
