extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.93, 0.68, 0.54)
const COAT: Color = Color(0.6, 0.12, 0.88)
const GLITCH: Color = Color(0.08, 0.95, 0.98)
const PINK: Color = Color(1.0, 0.06, 0.92)
const HAT: Color = Color(0.57, 0.57, 0.63)
const PANTS: Color = Color(0.36, 0.1, 0.6)
const SHOE: Color = Color(0.2, 0.08, 0.32)
const VOID: Color = Color(0.1, 0.0, 0.2)
const GLASS: Color = Color(0.75, 0.95, 1.0)
const BEARD: Color = Color(0.45, 0.3, 0.22)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ИДЁТ", "length": 0.9},
	{"id": "idle", "title": "СТОИТ", "length": 1.8},
	{"id": "warp", "title": "ТЕЛЕПОРТ", "length": 1.2},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.2},
]

var _slices: Array[MeshInstance3D] = []
var _swirl: Array[MeshInstance3D] = []
var _pixels: Array[MeshInstance3D] = []


func _dress() -> void:
	_shoulder = Vector2(0.23, 0.43)
	_neck = Vector3(0.09, 0.56, 0.02)
	_arm_rest = [Vector3(0.0, 0.0, -0.1), Vector3(-0.5, 0.0, 0.1)]
	_pool_color = COAT.darkened(0.5)
	make_legs(PANTS, SHOE, 0.075, Vector3(0.2, 0.11, 0.3))
	tube(_torso, COAT, Vector3(0.0, 0.25, 0.0), 0.21, 0.33, 0.52)
	ball(_torso, COAT, Vector3(0.0, 0.47, -0.01), Vector3(0.46, 0.22, 0.36))
	for i: int in 3:
		_slices.append(tube(_torso, GLITCH, Vector3(0.0, 0.12 + i * 0.14, 0.0), 0.325 - i * 0.04, 0.34 - i * 0.04, 0.04, {"glow": 0.7}, Vector3.ZERO, 0))
	ball(_torso, VOID, Vector3(0.0, 0.2, 0.28), Vector3(0.26, 0.26, 0.09), {}, 1)
	for i: int in 8:
		_swirl.append(ball(_torso, PINK, Vector3.ZERO, Vector3.ONE * 0.04, {"glow": 0.9}, 0))
	make_arms(COAT, SKIN, 0.075, 0.14)
	var vial: Node3D = joint(_arms[1], Vector3(0.17, -0.29, 0.09))
	tube(vial, GLASS, Vector3(0.0, 0.05, 0.0), 0.035, 0.045, 0.16)
	tube(vial, PINK, Vector3(0.0, 0.0, 0.0), 0.047, 0.048, 0.04, {"glow": 0.7}, Vector3.ZERO, 0)
	ball(_head, SKIN, Vector3(0.0, 0.22, 0.0), Vector3(0.48, 0.48, 0.44))
	_eyes = [eye(_head, Vector3(-0.11, 0.27, 0.19), 0.18), eye(_head, Vector3(0.12, 0.265, 0.195), 0.14)]
	ball(_head, BEARD, Vector3(0.0, 0.07, 0.1), Vector3(0.36, 0.2, 0.28))
	ball(_head, VOID, Vector3(0.0, 0.1, 0.235), Vector3(0.1, 0.07, 0.04), {}, 0)
	box(_head, PINK, Vector3(-0.29, 0.22, 0.0), Vector3(0.08, 0.08, 0.08), Vector3.ZERO, {"glow": 0.8}, 1)
	_hat = joint(_head, Vector3(0.0, 0.41, -0.01))
	ball(_hat, HAT, Vector3(0.0, 0.05, -0.01), Vector3(0.52, 0.24, 0.48))
	tube(_hat, HAT.darkened(0.3), Vector3(0.0, -0.01, 0.0), 0.25, 0.25, 0.05)
	_pixels = swarm(12, GLITCH, 0.07, {"glow": 0.8})
	for i: int in _pixels.size():
		var cube: BoxMesh = BoxMesh.new()
		cube.size = Vector3.ONE
		_pixels[i].mesh = cube
		if i % 2 == 0:
			_pixels[i].material_override = paint(PINK, {"glow": 0.8}, 1)


func _reset(_anim: String, _t: float, _time: float) -> void:
	hide_all(_pixels)


func _act(anim: String, t: float, time: float) -> void:
	var tick: float = floor(t * 12.0)
	var jitter: float = sin(tick * 12.9) * 0.5 + sin(tick * 4.7) * 0.5
	var chaos: float = 0.3
	_head.position.x = _neck.x + (jitter * 0.07 if fmod(tick, 4.0) < 1.0 else 0.0)
	if anim == "warp":
		var gone: float = window(t, 0.05, 0.62, 0.3)
		chaos = gone * 2.0
		flash(gone if fmod(t * 20.0, 1.0) < 0.35 else 0.0)
		var squeeze: float = ease_out((t - 0.38) / 0.18) * (1.0 - ease_out((t - 0.64) / 0.14))
		_body.scale = Vector3(1.0 - squeeze * 0.96, 1.0 + squeeze * 0.7, 1.0 - squeeze * 0.96)
		_body.position.x = jitter * 0.12 * gone
		for i: int in _arms.size():
			_arms[i].rotation = _arm_rest[i] + Vector3(-gone, 0.0, side_of(i) * gone)
	elif anim == "hurt":
		chaos = 1.8 * (1.0 - t)
		_head.position.x = _neck.x + sin(t * 45.0) * 0.25 * (1.0 - t)
	elif anim == "death":
		chaos = 1.0 + ease_out(time / 1.0)
		var shred: float = ease_out((time - 0.9) / 0.9)
		_body.scale = Vector3(1.0 + shred * 0.5, 1.0 - shred * 0.85, 1.0 + shred * 0.5)
		_body.visible = time < 1.85
	if anim != "death":
		_body.visible = true
	for i: int in _slices.size():
		var on: bool = sin(tick * (2.3 + i) + i * 4.0) > -0.2
		_slices[i].visible = on
		_slices[i].position.x = jitter * 0.07 * chaos * (1.0 if i % 2 == 0 else -1.0)
	for i: int in _swirl.size():
		var angle: float = -t * TAU * 2.0 + i * 0.85
		var reach: float = 0.025 + i * 0.013
		_swirl[i].position = Vector3(cos(angle) * reach, 0.2 + sin(angle) * reach, 0.335)
		_swirl[i].scale = Vector3.ONE * (0.025 + i * 0.004)
	for i: int in _pixels.size():
		var seed: float = i * 7.3 + tick * 1.9
		_pixels[i].visible = sin(seed * 3.1) < -0.6 + chaos * 0.75
		_pixels[i].position = Vector3(sin(seed) * (0.3 + chaos * 0.18), 0.65 + cos(seed * 1.7) * (0.45 + chaos * 0.15), cos(seed * 0.9) * 0.25)
		_pixels[i].scale = Vector3.ONE * (0.04 + 0.04 * absf(sin(seed * 2.2)))
