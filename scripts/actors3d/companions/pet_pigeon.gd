extends "res://scripts/actors3d/creature.gd"

const FEATHER: Color = Color(0.46, 0.5, 0.62)
const WING: Color = Color(0.3, 0.33, 0.44)
const NECK: Color = Color(0.2, 0.62, 0.42)
const BEAK: Color = Color(0.94, 0.7, 0.14)
const FOOT: Color = Color(0.9, 0.36, 0.34)
const BOMB: Color = Color(0.4, 0.24, 0.07)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "ПАРИТ", "length": 0.5},
	{"id": "walk", "title": "ЛЕТИТ", "length": 0.4},
	{"id": "attack", "title": "БОМБИТ", "length": 0.6},
]

var _head: Node3D
var _wings: Array[Node3D] = []
var _load: Node3D
var _eyes: Array[Dictionary] = []


func _dress() -> void:
	ball(_body, FEATHER, Vector3(0.0, 0.62, -0.06), Vector3(0.58, 0.52, 0.82), {"dots": 20.0, "stripe": WING})
	ball(_body, NECK, Vector3(0.0, 0.8, 0.26), Vector3(0.34, 0.38, 0.32))
	box(_body, WING, Vector3(0.0, 0.62, -0.56), Vector3(0.38, 0.07, 0.36), Vector3(14.0, 0.0, 0.0))
	_head = joint(_body, Vector3(0.0, 1.02, 0.34))
	ball(_head, FEATHER, Vector3.ZERO, Vector3(0.36, 0.34, 0.34))
	tube(_head, BEAK, Vector3(0.0, -0.04, 0.23), 0.0, 0.08, 0.2, {}, Vector3(90.0, 0.0, 0.0))
	_eyes = [eye(_head, Vector3(-0.1, 0.05, 0.13), 0.14), eye(_head, Vector3(0.11, 0.04, 0.13), 0.09)]
	for side: float in [-1.0, 1.0]:
		var wing: Node3D = joint(_body, Vector3(0.24 * side, 0.74, -0.04))
		ball(wing, WING, Vector3(0.34 * side, 0.0, -0.02), Vector3(0.7, 0.09, 0.48), {"dots": 14.0, "stripe": FEATHER})
		for tip: int in 3:
			box(wing, WING.darkened(0.2), Vector3((0.66 + tip * 0.04) * side, 0.0, -0.12 + tip * 0.12), Vector3(0.24, 0.035, 0.08), Vector3(0.0, (tip - 1) * -14.0 * side, 0.0))
		_wings.append(wing)
		capsule(_body, FOOT, Vector3(0.13 * side, 0.28, 0.04), 0.035, 0.22)
		ball(_body, FOOT, Vector3(0.13 * side, 0.17, 0.1), Vector3(0.14, 0.06, 0.2))
	_load = joint(_body, Vector3(0.0, 0.26, -0.16))
	ball(_load, BOMB, Vector3.ZERO, Vector3(0.26, 0.24, 0.26), {"dots": 30.0, "stripe": BOMB.darkened(0.4)})


func _act(anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	_body.position = _rest + Vector3(0.0, -wave * 0.06, 0.0)
	_head.rotation = Vector3(wave * 0.1, 0.0, 0.0)
	_load.visible = true
	_load.position = Vector3(0.0, 0.26, -0.16)
	for i: int in _wings.size():
		_wings[i].rotation = Vector3(0.0, 0.0, wave * 0.85 * (1.0 if i == 1 else -1.0))
	look(_eyes, 0.0, false)
	if anim == "walk":
		_body.rotation.x = 0.22
	elif anim == "attack":
		var push: float = swell(t, 0.1, 0.55)
		_body.rotation.x = push * 0.55
		_body.scale = Vector3(1.0 + push * 0.14, 1.0 - push * 0.1, 1.0)
		_load.position.y = 0.26 - ease_out((t - 0.35) / 0.4) * 0.3
		_load.visible = t < 0.75
		look(_eyes, push * 0.7, false)
