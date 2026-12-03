extends "res://scripts/actors3d/creature.gd"

const FUR: Color = Color(0.5, 0.32, 0.18)
const BELLY: Color = Color(0.72, 0.56, 0.38)
const SORE: Color = Color(0.72, 0.1, 0.12)
const NOSE: Color = Color(0.07, 0.04, 0.05)
const TOOTH: Color = Color(0.95, 0.88, 0.5)
const TONGUE: Color = Color(0.95, 0.3, 0.42)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СИДИТ", "length": 1.6},
	{"id": "walk", "title": "БЕЖИТ", "length": 0.45},
	{"id": "attack", "title": "КУСАЕТ", "length": 0.5},
]

var _head: Node3D
var _jaw: Node3D
var _tail: Node3D
var _legs: Array[Node3D] = []
var _eyes: Array[Dictionary] = []


func coat() -> Color:
	return FUR


func _dress() -> void:
	var fur: Color = coat()
	ball(_body, fur, Vector3(0.0, 0.62, -0.12), Vector3(0.62, 0.56, 0.98), {"dots": 14.0, "stripe": fur.darkened(0.45)})
	ball(_body, BELLY, Vector3(0.0, 0.48, -0.1), Vector3(0.48, 0.3, 0.74))
	ball(_body, SORE, Vector3(0.24, 0.72, -0.34), Vector3(0.18, 0.2, 0.24))
	for rib: int in 3:
		box(_body, fur.darkened(0.35), Vector3(-0.29, 0.62, 0.02 - rib * 0.13), Vector3(0.05, 0.26, 0.035), Vector3(12.0, 0.0, 0.0))
	for pair: float in [0.2, -0.46]:
		for side: float in [-1.0, 1.0]:
			var leg: Node3D = joint(_body, Vector3(0.21 * side, 0.5, pair))
			capsule(leg, fur.darkened(0.15), Vector3(0.0, -0.22, 0.0), 0.085, 0.46)
			ball(leg, BELLY, Vector3(0.0, -0.45, 0.06), Vector3(0.2, 0.11, 0.26))
			_legs.append(leg)
	_tail = joint(_body, Vector3(0.0, 0.76, -0.58))
	capsule(_tail, fur, Vector3(0.0, 0.14, -0.12), 0.055, 0.38, {}, Vector3(-40.0, 0.0, 0.0))
	_head = joint(_body, Vector3(0.0, 0.9, 0.34))
	ball(_head, fur, Vector3(0.0, 0.08, 0.02), Vector3(0.5, 0.45, 0.44))
	ball(_head, BELLY, Vector3(0.0, 0.02, 0.27), Vector3(0.3, 0.2, 0.3))
	ball(_head, NOSE, Vector3(0.0, 0.09, 0.42), Vector3(0.14, 0.11, 0.1))
	_jaw = joint(_head, Vector3(0.0, -0.08, 0.14))
	ball(_jaw, fur.darkened(0.3), Vector3(0.0, -0.02, 0.13), Vector3(0.24, 0.09, 0.28))
	ball(_jaw, TONGUE, Vector3(0.05, -0.04, 0.28), Vector3(0.11, 0.035, 0.17))
	for i: int in 3:
		tube(_jaw, TOOTH, Vector3((i - 1) * 0.07, 0.05, 0.24), 0.0, 0.026, 0.08, {}, Vector3.ZERO, 0)
	_eyes = [eye(_head, Vector3(-0.12, 0.18, 0.2), 0.13), eye(_head, Vector3(0.13, 0.17, 0.2), 0.1)]
	for side: float in [-1.0, 1.0]:
		ball(_head, fur.darkened(0.4), Vector3(0.24 * side, 0.2 if side > 0.0 else 0.31, -0.02), Vector3(0.13, 0.3, 0.19))
	extras()


func extras() -> void:
	pass


func _act(anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	for leg: Node3D in _legs:
		leg.rotation = Vector3.ZERO
	_head.rotation = Vector3(wave * 0.06, 0.0, 0.0)
	_jaw.rotation = Vector3(0.12 + maxf(wave, 0.0) * 0.18, 0.0, 0.0)
	_tail.rotation = Vector3(0.0, sin(t * TAU * 2.0) * 0.6, 0.0)
	look(_eyes, 0.0, false)
	if anim == "walk":
		_body.position = _rest + Vector3(0.0, absf(cos(t * TAU)) * 0.14, 0.0)
		_body.rotation.x = wave * 0.12
		for i: int in _legs.size():
			_legs[i].rotation.x = sin(t * TAU + (0.0 if i < 2 else PI) + (i % 2) * 0.4) * 0.95
	elif anim == "attack":
		var bite: Vector2 = lunge(t)
		_body.position = _rest + Vector3(0.0, bite.y * 0.24, bite.y * 0.55 - bite.x * 0.2)
		_body.rotation.x = bite.x * -0.2 + bite.y * 0.28
		_jaw.rotation.x = bite.x * 0.9 + bite.y * 0.2
		_head.rotation.x = -bite.x * 0.3 + bite.y * 0.2
		look(_eyes, 0.45, false)
