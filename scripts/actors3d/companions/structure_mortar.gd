extends "res://scripts/actors3d/creature.gd"

const WIRE: Color = Color(0.56, 0.6, 0.66)
const RUST: Color = Color(0.52, 0.25, 0.09)
const TUBE: Color = Color(0.28, 0.36, 0.2)
const WHEEL: Color = Color(0.1, 0.08, 0.09)
const CAN: Color = Color(0.86, 0.14, 0.1)
const FLASH: Color = Color(1.0, 0.76, 0.2)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 1.4},
	{"id": "attack", "title": "ЗАЛП", "length": 0.6},
]

var _cart: Node3D
var _gun: Node3D
var _flash: MeshInstance3D


func _dress() -> void:
	_cart = joint(_body, Vector3.ZERO)
	box(_cart, RUST, Vector3(0.0, 0.34, 0.0), Vector3(0.76, 0.09, 0.96))
	for side: float in [-1.0, 1.0]:
		for rail: float in [0.55, 0.76]:
			box(_cart, WIRE, Vector3(0.38 * side, rail, 0.0), Vector3(0.05, 0.05, 0.96))
			box(_cart, WIRE, Vector3(0.0, rail, 0.48 * side), Vector3(0.76, 0.05, 0.05))
		for post: float in [-0.46, 0.0, 0.46]:
			box(_cart, WIRE, Vector3(0.38 * side, 0.55, post), Vector3(0.045, 0.45, 0.045))
		for axle: float in [-0.34, 0.34]:
			tube(_cart, WHEEL, Vector3(0.36 * side, 0.15, axle), 0.15, 0.15, 0.1, {}, Vector3(0.0, 0.0, 90.0))
	_gun = joint(_cart, Vector3(0.0, 0.5, -0.12))
	tube(_gun, TUBE, Vector3(0.0, 0.36, 0.16), 0.24, 0.19, 0.86, {"dots": 12.0, "stripe": RUST}, Vector3(28.0, 0.0, 0.0))
	ring(_gun, paint(RUST, {}, 1), Vector3(0.0, 0.73, 0.36), 0.2, 0.3, Vector3(28.0, 0.0, 0.0))
	_flash = ball(_gun, FLASH, Vector3(0.0, 0.94, 0.47), Vector3(0.52, 0.46, 0.52), {"glow": 1.0}, 0)
	for i: int in 3:
		tube(_cart, CAN, Vector3(-0.18 + i * 0.18, 0.5, -0.32 + (i % 2) * 0.08), 0.085, 0.085, 0.22, {"dots": 20.0, "stripe": WIRE})


func _act(anim: String, t: float, _time: float) -> void:
	_cart.position = Vector3(0.0, absf(sin(t * TAU)) * 0.015, 0.0)
	_cart.rotation = Vector3.ZERO
	_gun.scale = Vector3.ONE
	_flash.visible = false
	if anim == "attack":
		var kick: float = 1.0 - ease_out(t)
		_cart.position = Vector3(0.0, kick * 0.12, -kick * 0.24)
		_cart.rotation.x = -kick * 0.2
		_gun.scale = Vector3(1.0 + kick * 0.22, 1.0 - kick * 0.24, 1.0 + kick * 0.22)
		_flash.visible = t < 0.35
