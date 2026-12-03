extends "res://scripts/actors3d/creature.gd"

const FUR: Color = Color(0.42, 0.4, 0.44)
const SKIN: Color = Color(0.92, 0.5, 0.52)
const SORE: Color = Color(0.7, 0.08, 0.1)
const TOOTH: Color = Color(0.96, 0.84, 0.3)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "НЮХАЕТ", "length": 1.0},
	{"id": "walk", "title": "БЕЖИТ", "length": 0.35},
	{"id": "attack", "title": "ГРЫЗЁТ", "length": 0.45},
]

var _head: Node3D
var _tail: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _eyes: Array[Dictionary] = []


func _dress() -> void:
	ball(_body, FUR, Vector3(0.0, 0.42, -0.14), Vector3(0.62, 0.55, 0.94), {"dots": 16.0, "stripe": FUR.darkened(0.45)})
	ball(_body, SORE, Vector3(-0.22, 0.56, -0.3), Vector3(0.17, 0.18, 0.2))
	for pair: float in [0.14, -0.4]:
		for side: float in [-1.0, 1.0]:
			var leg: Node3D = joint(_body, Vector3(0.23 * side, 0.26, pair))
			capsule(leg, SKIN, Vector3(0.0, -0.12, 0.0), 0.055, 0.26)
			ball(leg, SKIN, Vector3(0.02 * side, -0.23, 0.07), Vector3(0.15, 0.07, 0.22))
			_legs.append(leg)
	var link: Node3D = joint(_body, Vector3(0.0, 0.4, -0.56))
	for i: int in 5:
		capsule(link, SKIN, Vector3(0.0, 0.0, -0.09), 0.062 - i * 0.009, 0.22, {}, Vector3(90.0, 0.0, 0.0))
		_tail.append(link)
		link = joint(link, Vector3(0.0, 0.0, -0.17))
	_head = joint(_body, Vector3(0.0, 0.52, 0.3))
	ball(_head, FUR, Vector3(0.0, 0.03, 0.02), Vector3(0.44, 0.4, 0.4))
	tube(_head, FUR.lightened(0.1), Vector3(0.0, -0.02, 0.28), 0.04, 0.16, 0.32, {}, Vector3(90.0, 0.0, 0.0))
	ball(_head, SKIN, Vector3(0.0, -0.01, 0.46), Vector3.ONE * 0.11)
	box(_head, TOOTH, Vector3(0.0, -0.14, 0.34), Vector3(0.1, 0.12, 0.04))
	_eyes = [eye(_head, Vector3(-0.13, 0.13, 0.17), 0.12), eye(_head, Vector3(0.13, 0.12, 0.18), 0.095)]
	for side: float in [-1.0, 1.0]:
		ball(_head, SKIN, Vector3(0.23 * side, 0.3, -0.06), Vector3(0.27, 0.3, 0.07))
		for whisker: int in 2:
			box(_head, BLACK, Vector3(0.2 * side, -0.01 - whisker * 0.05, 0.35), Vector3(0.28, 0.012, 0.012), Vector3(0.0, -20.0 * side, 12.0 * (whisker - 0.5) * side), {}, 0)


func _act(anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	for leg: Node3D in _legs:
		leg.rotation = Vector3.ZERO
	for i: int in _tail.size():
		_tail[i].rotation = Vector3(0.07, sin(t * TAU + i * 0.9) * 0.34, 0.0)
	_head.rotation = Vector3(sin(t * TAU * 3.0) * 0.05, wave * 0.18, 0.0)
	look(_eyes, 0.0, false)
	if anim == "walk":
		_body.position = _rest + Vector3(0.0, absf(wave) * 0.09, 0.0)
		for i: int in _legs.size():
			_legs[i].rotation.x = sin(t * TAU + (0.0 if i % 3 == 0 else PI)) * 1.0
		_head.rotation.y = 0.0
	elif anim == "attack":
		var bite: Vector2 = lunge(t)
		_body.position = _rest + Vector3(0.0, bite.y * 0.3, bite.y * 0.5 - bite.x * 0.16)
		_body.rotation.x = -bite.y * 0.35
		_head.rotation = Vector3(-bite.x * 0.35 + bite.y * 0.4, 0.0, 0.0)
		look(_eyes, 0.4, false)
