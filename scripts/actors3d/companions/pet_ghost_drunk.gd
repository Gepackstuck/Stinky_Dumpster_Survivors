extends "res://scripts/actors3d/creature.gd"

const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "ШАТАЕТСЯ", "length": 1.6},
	{"id": "walk", "title": "ПЛЫВЁТ", "length": 1.2},
	{"id": "attack", "title": "ШВЫРЯЕТ", "length": 0.7},
]

var _head: Node3D
var _arms: Array[Node3D] = []
var _tails: Array[Node3D] = []
var _prop: Node3D
var _eyes: Array[Dictionary] = []


func skin() -> Color:
	return Color(0.46, 0.9, 0.78)


func nose() -> Color:
	return Color(0.95, 0.2, 0.24)


func _dress() -> void:
	var body: Color = skin()
	ball(_body, body, Vector3(0.0, 0.72, 0.0), Vector3(0.66, 0.72, 0.54), {"dots": 15.0, "stripe": body.darkened(0.35), "glow": 0.22})
	for i: int in 4:
		var tail: Node3D = joint(_body, Vector3((i - 1.5) * 0.16, 0.5, 0.0))
		tube(tail, body.darkened(0.12 * (i % 2)), Vector3(0.0, -0.18, -0.03), 0.12, 0.0, 0.38 + (i % 2) * 0.1, {"glow": 0.2})
		_tails.append(tail)
	_head = joint(_body, Vector3(0.0, 1.2, 0.03))
	ball(_head, body.lightened(0.15), Vector3.ZERO, Vector3(0.56, 0.52, 0.48), {"glow": 0.25})
	ball(_head, nose(), Vector3(0.0, -0.04, 0.27), Vector3.ONE * 0.14)
	ball(_head, BLACK, Vector3(0.02, -0.19, 0.2), Vector3(0.22, 0.1, 0.09))
	_eyes = [eye(_head, Vector3(-0.13, 0.08, 0.2), 0.14), eye(_head, Vector3(0.14, 0.07, 0.2), 0.1)]
	for side: float in [-1.0, 1.0]:
		var arm: Node3D = joint(_body, Vector3(0.32 * side, 0.9, 0.04))
		capsule(arm, body, Vector3(0.13 * side, -0.11, 0.04), 0.09, 0.4, {"glow": 0.22}, Vector3(0.0, 0.0, 52.0 * side))
		ball(arm, body.lightened(0.2), Vector3(0.28 * side, -0.23, 0.08), Vector3.ONE * 0.17, {"glow": 0.25})
		_arms.append(arm)
	_prop = joint(_arms[1], Vector3(0.3, -0.2, 0.12))
	gear(_prop)


func gear(hand: Node3D) -> void:
	bottle(hand, Vector3(0.0, 0.08, 0.0), Color(0.16, 0.5, 0.2))
	ball(_head, Color(0.4, 0.36, 0.3), Vector3(0.0, 0.25, -0.02), Vector3(0.52, 0.2, 0.46))


func _act(anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	_body.position = _rest + Vector3(wave * 0.07, 0.1 + sin(t * TAU * 2.0) * 0.05, 0.0)
	_body.rotation.z = wave * 0.13
	_head.rotation = Vector3(sin(t * TAU * 2.0) * 0.08, 0.0, -wave * 0.2)
	for i: int in _tails.size():
		_tails[i].rotation = Vector3(0.0, 0.0, sin(t * TAU + i) * 0.32)
	for i: int in _arms.size():
		_arms[i].rotation = Vector3(0.0, 0.0, sin(t * TAU + i * 2.0) * 0.22)
	look(_eyes, 0.3, false)
	if anim == "walk":
		_body.rotation.x = 0.2
	elif anim == "attack":
		var hit: Vector2 = lunge(t)
		_arms[1].rotation = Vector3(hit.x * 1.6 - hit.y * 2.1, 0.0, hit.x * 0.5)
		_body.rotation.x = -hit.x * 0.2 + hit.y * 0.35
		look(_eyes, 0.0, false)
