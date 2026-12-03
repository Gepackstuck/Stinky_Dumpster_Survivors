extends "res://scripts/actors3d/creature.gd"

const SHELL: Color = Color(1.0, 0.47, 0.02)
const SHELL_DARK: Color = Color(0.5, 0.2, 0.03)
const LEG: Color = Color(0.09, 0.05, 0.05)
const FACE: Color = Color(0.75, 0.42, 0.18)
const STACHE: Color = Color(0.1, 0.06, 0.05)
const TONGUE: Color = Color(1.0, 0.1, 0.16)
const GOO: Color = Color(0.95, 1.0, 0.15)
const CRUMB: Color = Color(1.0, 0.86, 0.45)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "БЕЖИТ", "length": 0.4},
	{"id": "attack", "title": "КУСАЕТ", "length": 0.8},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.6},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.0},
]

var _bug: Node3D
var _head: Node3D
var _legs: Array[Node3D] = []
var _feelers: Array[Node3D] = []
var _wings: Array[Node3D] = []
var _eyes: Array[Dictionary] = []
var _splash: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = GOO.darkened(0.35)
	_pool_width = 0.45
	_bug = joint(_body, Vector3(0.0, 0.32, 0.0))
	ball(_bug, SHELL_DARK, Vector3(0.0, -0.04, -0.08), Vector3(0.52, 0.28, 0.82))
	for side: float in [-1.0, 1.0]:
		var wing: Node3D = joint(_bug, Vector3(0.035 * side, 0.08, 0.14))
		ball(wing, SHELL, Vector3(0.12 * side, 0.0, -0.31), Vector3(0.32, 0.22, 0.72))
		_wings.append(wing)
		for pair: int in 3:
			var hip: Node3D = joint(_bug, Vector3(0.2 * side, -0.08, 0.17 - pair * 0.24))
			capsule(hip, LEG, Vector3(0.12 * side, 0.02, 0.0), 0.03, 0.28, {}, Vector3(0.0, 0.0, 72.0 * side))
			capsule(hip, LEG, Vector3(0.28 * side, -0.1, 0.0), 0.026, 0.28, {}, Vector3(0.0, 0.0, 26.0 * side))
			_legs.append(hip)
	ball(_bug, SHELL, Vector3(0.0, 0.08, 0.19), Vector3(0.42, 0.28, 0.28))
	_head = joint(_bug, Vector3(0.0, 0.07, 0.38))
	ball(_head, FACE, Vector3.ZERO, Vector3(0.36, 0.3, 0.28))
	_eyes = [eye(_head, Vector3(-0.09, 0.09, 0.1), 0.15), eye(_head, Vector3(0.1, 0.085, 0.105), 0.12)]
	for side: float in [-1.0, 1.0]:
		ball(_head, STACHE, Vector3(0.075 * side, -0.045, 0.13), Vector3(0.17, 0.065, 0.07), {}, 1)
		var link: Node3D = joint(_head, Vector3(0.07 * side, 0.14, 0.04))
		link.rotation = Vector3(0.2, 0.0, -0.5 * side)
		var chain: Node3D = link
		for i: int in 3:
			capsule(link, LEG, Vector3(0.0, 0.08, 0.0), 0.014, 0.18)
			var next: Node3D = joint(link, Vector3(0.0, 0.155, 0.0))
			next.rotation = Vector3(0.28, 0.0, -0.14 * side)
			link = next
		_feelers.append(chain)
	ball(_head, TONGUE, Vector3(0.02, -0.11, 0.11), Vector3(0.09, 0.04, 0.08), {}, 1)
	box(_bug, CRUMB, Vector3(0.3, -0.06, 0.4), Vector3(0.15, 0.12, 0.13), Vector3(20.0, 30.0, 15.0))
	_splash = swarm(10, GOO, 0.08, {"glow": 0.3})


func _reset(_anim: String, t: float, _time: float) -> void:
	_bug.position = Vector3(0.0, 0.32, 0.0)
	_bug.rotation = Vector3(-0.12, 0.0, 0.0)
	_bug.scale = Vector3.ONE
	_head.rotation = Vector3(sin(t * TAU) * 0.08, 0.0, 0.0)
	for i: int in _feelers.size():
		var side: float = -1.0 if i == 0 else 1.0
		_feelers[i].rotation = Vector3(0.2 + sin(t * TAU + i * 2.0) * 0.3, 0.0, -0.5 * side + cos(t * TAU * 2.0 + i) * 0.2)
	for i: int in _wings.size():
		_wings[i].rotation = Vector3.ZERO
	look(_eyes, 0.0, false)
	hide_all(_splash)


func _skitter(t: float, power: float) -> void:
	for i: int in _legs.size():
		var phase: float = t * TAU + (PI if (i % 3 + i / 3) % 2 == 0 else 0.0)
		var side: float = -1.0 if i < 3 else 1.0
		_legs[i].rotation = Vector3(0.0, sin(phase) * 0.55 * power * side, maxf(cos(phase), 0.0) * 0.4 * power * side)


func _act(anim: String, t: float, time: float) -> void:
	if anim == "walk":
		_skitter(t, 1.0)
		_bug.position.y = 0.32 + absf(sin(t * TAU * 2.0)) * 0.04
		_bug.rotation.y = sin(t * TAU) * 0.09
	elif anim == "attack":
		var phase: Vector2 = lunge(t)
		_body.position = Vector3(0.0, phase.y * 0.16, -phase.x * 0.2 + phase.y * 0.4)
		_bug.rotation.x = -0.12 - phase.x * 0.5 + phase.y * 0.35
		_head.rotation.x = -phase.x * 0.4 + phase.y * 0.5
		for i: int in _wings.size():
			_wings[i].rotation = Vector3(phase.x * 0.7, (-1.0 if i == 0 else 1.0) * -phase.x * 0.6, 0.0)
		_skitter(t, 0.4)
	elif anim == "hurt":
		var hit: float = knock(t)
		_bug.rotation.z = sin(t * 30.0) * 0.4 * hit
		_skitter(t * 3.0, hit)
		spray(_splash, Vector3(0.0, 0.45, 0.0), 0.8, t * 1.4, 0.08)
	elif anim == "death":
		var flip: float = clampf(time / 0.55, 0.0, 1.0)
		flash(1.0 if time < 0.09 else 0.0)
		_bug.position.y = 0.32 + sin(flip * PI) * 0.5 - flip * 0.1
		_bug.rotation = Vector3(-0.12, flip * 1.6, flip * PI)
		var twitch: float = clampf(1.8 - time, 0.0, 1.0)
		for i: int in _legs.size():
			var side: float = -1.0 if i < 3 else 1.0
			_legs[i].rotation = Vector3(sin(time * 24.0 + i * 1.7) * 0.4 * twitch, 0.0, side * flip * (0.7 + sin(time * 29.0 + i) * 0.35 * twitch))
		look(_eyes, 0.0, time > 0.2)
		spray(_splash, Vector3(0.0, 0.4, 0.0), 0.85, (time - 0.55) / 0.6, 0.1)
		spill(time, 0.6)
