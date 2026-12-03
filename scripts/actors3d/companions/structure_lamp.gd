extends "res://scripts/actors3d/creature.gd"

const IRON: Color = Color(0.2, 0.18, 0.18)
const RUST: Color = Color(0.5, 0.25, 0.09)
const GAS: Color = Color(0.46, 1.0, 0.12)
const GOO: Color = Color(0.26, 0.6, 0.06)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "КОПТИТ", "length": 1.2},
]

var _flame: MeshInstance3D
var _fumes: Array[MeshInstance3D] = []
var _flies: Array[MeshInstance3D] = []


func _dress() -> void:
	tube(_body, RUST, Vector3(0.0, 0.1, 0.0), 0.28, 0.36, 0.2, {"dots": 13.0, "stripe": IRON})
	capsule(_body, IRON, Vector3(0.0, 0.62, 0.0), 0.07, 1.0)
	tube(_body, RUST, Vector3(0.0, 1.1, 0.0), 0.27, 0.2, 0.1)
	_flame = ball(_body, GAS, Vector3(0.0, 1.32, 0.0), Vector3(0.38, 0.42, 0.38), {"glow": 0.85, "dots": 24.0, "stripe": GOO})
	for i: int in 4:
		var angle: float = TAU * i / 4.0 + 0.4
		capsule(_body, IRON, Vector3(sin(angle) * 0.22, 1.34, cos(angle) * 0.22), 0.025, 0.44)
	tube(_body, IRON, Vector3(0.0, 1.62, 0.0), 0.06, 0.34, 0.18)
	for side: float in [-1.0, 1.0]:
		capsule(_body, GOO, Vector3(0.15 * side, 0.94 - side * 0.07, 0.12), 0.035, 0.22, {"glow": 0.3})
	_fumes = swarm(5, GAS, 0.18, {"glow": 0.6})
	_flies = swarm(3, BLACK, 0.06)


func _act(_anim: String, t: float, _time: float) -> void:
	_flame.scale = Vector3(0.38, 0.42, 0.38) * (1.0 + sin(t * TAU * 3.0) * 0.09)
	puffs(_fumes, Vector3(0.0, 1.7, 0.0), 0.5, 0.2, t)
	flies(_flies, Vector3(0.0, 1.4, 0.0), 0.5, t)
