extends "res://scripts/actors3d/creature.gd"

const CAP: Color = Color(0.66, 0.66, 0.72)
const RUST: Color = Color(0.5, 0.24, 0.08)
const LAMP: Color = Color(1.0, 0.1, 0.08)
const WIRE: Color = Color(0.1, 0.55, 0.9)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "МИГАЕТ", "length": 1.0},
]

var _bulb: MeshInstance3D
var _dull: MeshInstance3D


func _dress() -> void:
	tube(_body, RUST, Vector3(0.0, 0.1, 0.0), 0.62, 0.7, 0.18, {"dots": 11.0, "stripe": CAP.darkened(0.4)})
	for i: int in 9:
		var angle: float = TAU * i / 9.0
		tube(_body, CAP if i % 3 != 0 else RUST, Vector3(sin(angle) * 0.47, 0.22 + (i % 2) * 0.05, cos(angle) * 0.47), 0.17, 0.19, 0.08, {}, Vector3(cos(angle) * 9.0, 0.0, -sin(angle) * 9.0))
	tube(_body, CAP, Vector3(0.0, 0.26, 0.0), 0.28, 0.34, 0.16)
	_bulb = ball(_body, LAMP, Vector3(0.0, 0.44, 0.0), Vector3.ONE * 0.28, {"glow": 1.0})
	_dull = ball(_body, LAMP.darkened(0.65), Vector3(0.0, 0.44, 0.0), Vector3.ONE * 0.24)
	ring(_body, paint(WIRE, {}, 0), Vector3(0.0, 0.3, 0.0), 0.34, 0.37, Vector3(11.0, 0.0, 7.0))


func _act(_anim: String, t: float, _time: float) -> void:
	var lit: bool = fmod(t * 2.0, 1.0) < 0.45
	_bulb.visible = lit
	_dull.visible = not lit
