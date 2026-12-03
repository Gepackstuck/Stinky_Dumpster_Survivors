extends "res://scripts/actors3d/creature.gd"

const PAIL: Color = Color(0.46, 0.5, 0.54)
const RUST: Color = Color(0.56, 0.26, 0.1)
const PIPE: Color = Color(0.2, 0.2, 0.24)
const WOOD: Color = Color(0.44, 0.28, 0.14)
const FLASH: Color = Color(1.0, 0.86, 0.2)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "ЖДЁТ", "length": 1.2},
	{"id": "windup", "title": "НАБУХАЕТ", "length": 0.5},
	{"id": "attack", "title": "ВЫСТРЕЛ", "length": 0.35},
]

var _top: Node3D
var _barrel: Node3D
var _muzzle: MeshInstance3D
var _eyes: Array[Dictionary] = []


func _dress() -> void:
	for i: int in 3:
		var angle: float = TAU * i / 3.0 + 0.5
		capsule(_body, WOOD, Vector3(sin(angle) * 0.28, 0.25, cos(angle) * 0.28), 0.06, 0.58, {}, Vector3(cos(angle) * -28.0, 0.0, sin(angle) * 28.0))
	_top = joint(_body, Vector3(0.0, 0.78, 0.0))
	tube(_top, PAIL, Vector3.ZERO, 0.4, 0.3, 0.52, {"dots": 12.0, "stripe": RUST})
	ring(_top, paint(RUST, {}, 1), Vector3(0.0, 0.27, 0.0), 0.34, 0.43)
	ball(_top, RUST, Vector3(0.0, 0.28, 0.0), Vector3(0.7, 0.28, 0.7))
	_barrel = joint(_top, Vector3(0.0, 0.04, 0.28))
	tube(_barrel, PIPE, Vector3(0.0, 0.0, 0.34), 0.12, 0.13, 0.68, {}, Vector3(90.0, 0.0, 0.0))
	tube(_barrel, RUST, Vector3(0.0, 0.0, 0.7), 0.17, 0.17, 0.12, {}, Vector3(90.0, 0.0, 0.0))
	_muzzle = ball(_barrel, FLASH, Vector3(0.0, 0.0, 0.9), Vector3(0.38, 0.34, 0.46), {"glow": 1.0}, 0)
	_eyes = [eye(_top, Vector3(-0.17, 0.4, 0.2), 0.18), eye(_top, Vector3(0.18, 0.39, 0.2), 0.13)]


func _act(anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	_top.rotation = Vector3(0.0, 0.0, wave * 0.04)
	_top.scale = Vector3.ONE
	_barrel.position = Vector3(0.0, 0.04, 0.28)
	_barrel.scale = Vector3.ONE
	_muzzle.visible = false
	look(_eyes, 0.0, false, Vector2(wave * 0.7, 0.0))
	if anim == "windup":
		_barrel.scale = Vector3(1.0 + t * 0.6, 1.0 + t * 0.6, 1.0 - t * 0.15)
		_top.rotation.z = sin(t * 60.0) * 0.07 * t
		look(_eyes, 0.5 * t, false)
	elif anim == "attack":
		var kick: float = 1.0 - ease_out(t)
		_barrel.position.z = 0.28 - kick * 0.26
		_top.scale = Vector3(1.0 + kick * 0.16, 1.0 - kick * 0.12, 1.0 + kick * 0.16)
		_muzzle.visible = t < 0.4
