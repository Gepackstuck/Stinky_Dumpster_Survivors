extends "res://scripts/actors3d/creature.gd"

const GOO: Color = Color(0.62, 0.14, 0.88)
const GOO_DARK: Color = Color(0.42, 0.07, 0.62)
const MAW: Color = Color(0.16, 0.02, 0.1)
const TOOTH: Color = Color(0.96, 0.94, 0.9)
const TONGUE: Color = Color(1.0, 0.08, 0.86)
const SAUSAGE: Color = Color(0.85, 0.35, 0.3)
const MOLD: Color = Color(0.45, 0.9, 0.2)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ПОЛЗЁТ", "length": 1.0},
	{"id": "attack", "title": "КУСАЕТ", "length": 1.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.0},
]

var _blob: Node3D
var _jaw: Node3D
var _eyes: Array[Dictionary] = []
var _hairs: Array[Node3D] = []
var _splash: Array[MeshInstance3D] = []
var _drool: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = GOO_DARK
	_pool_width = 0.6
	_blob = joint(_body, Vector3(0.0, 0.38, 0.0))
	ball(_blob, GOO, Vector3.ZERO, Vector3(0.92, 0.66, 0.76), {"dots": 9.0, "stripe": GOO_DARK})
	for i: int in 9:
		var angle: float = TAU * i / 9.0 + 0.2
		var at: Node3D = joint(_blob, Vector3(sin(angle) * 0.38, -0.08 + cos(i * 2.3) * 0.12, cos(angle) * 0.31))
		var tip: Node3D = joint(at, Vector3.ZERO)
		tip.rotation = Vector3(cos(angle) * 1.35, 0.0, -sin(angle) * 1.35)
		tube(tip, GOO, Vector3(0.0, 0.11, 0.0), 0.0, 0.085, 0.27)
		_hairs.append(at)
	_eyes = [eye(_blob, Vector3(-0.15, 0.3, 0.24), 0.28), eye(_blob, Vector3(0.18, 0.31, 0.2), 0.21), eye(_blob, Vector3(-0.35, 0.12, 0.2), 0.1)]
	_jaw = joint(_blob, Vector3(0.01, -0.06, 0.35))
	ball(_jaw, MAW, Vector3.ZERO, Vector3(0.5, 0.24, 0.13))
	for i: int in 5:
		tube(_jaw, TOOTH, Vector3(-0.16 + i * 0.08, 0.065 - absf(i - 2.0) * 0.012, 0.055), 0.036, 0.0, 0.1, {}, Vector3.ZERO, 1)
	ball(_jaw, TONGUE, Vector3(0.02, -0.075, 0.05), Vector3(0.25, 0.1, 0.12))
	capsule(_blob, SAUSAGE, Vector3(0.36, 0.14, 0.0), 0.065, 0.26, {}, Vector3(20.0, 0.0, -52.0))
	box(_blob, MOLD, Vector3(-0.4, -0.06, -0.12), Vector3(0.13, 0.13, 0.06), Vector3(10.0, -62.0, 22.0), {"glow": 0.25}, 1)
	for entry: Array in [[Vector3(0.2, 0.16, -0.28), 0.17], [Vector3(-0.19, 0.22, -0.24), 0.11]]:
		ball(_blob, MOLD, entry[0], Vector3.ONE * entry[1], {"glow": 0.2}, 1)
	_splash = swarm(12, GOO, 0.11)
	_drool = swarm(2, MOLD, 0.045, {"glow": 0.4})


func _reset(_anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	_blob.position = Vector3(0.0, 0.38, 0.0)
	_blob.scale = Vector3(1.0 + wave * 0.05, 1.0 - wave * 0.06, 1.0 + wave * 0.05)
	_blob.visible = true
	_jaw.scale = Vector3(1.0, 1.0 + wave * 0.15, 1.0)
	for i: int in _hairs.size():
		_hairs[i].rotation = Vector3(sin(t * TAU * 2.0 + i * 1.6) * 0.3, 0.0, cos(t * TAU * 2.0 + i) * 0.3)
	look(_eyes, blink(t * 2.0, 1.4), false, Vector2(wave * 0.6, -wave * 0.3))
	hide_all(_splash)


func _act(anim: String, t: float, time: float) -> void:
	if anim == "walk":
		var stretch: float = sin(t * TAU)
		_blob.scale = Vector3(1.0 - stretch * 0.11, 1.0 - stretch * 0.1, 1.0 + stretch * 0.22)
		_body.position.z = -cos(t * TAU) * 0.08
		_blob.rotation.z = sin(t * TAU * 2.0) * 0.05
	elif anim == "attack":
		var phase: Vector2 = lunge(t)
		_body.position = Vector3(0.0, phase.y * 0.22, -phase.x * 0.2 + phase.y * 0.4)
		_blob.scale = Vector3(1.0 + phase.x * 0.18, 1.0 - phase.x * 0.2 + phase.y * 0.15, 1.0)
		_jaw.scale = Vector3(1.0 + phase.x * 0.25, 1.0 + phase.x * 1.3 - gate(0.72, t) * 0.8, 1.0)
		_blob.rotation.x = -phase.x * 0.3 + phase.y * 0.4
	elif anim == "hurt":
		var hit: float = knock(t)
		_blob.scale = Vector3(1.0 + sin(t * 32.0) * 0.25 * hit, 1.0 - sin(t * 32.0) * 0.28 * hit, 1.0)
		look(_eyes, 0.8 * hit, false)
		spray(_splash, Vector3(0.0, 0.5, 0.2), 0.9, t * 1.4, 0.09)
	elif anim == "death":
		var puff: float = ease_out(time / 0.5) * (1.0 - gate(0.55, time))
		flash(1.0 if time < 0.09 else 0.0)
		_blob.scale = Vector3.ONE * (1.0 + puff * 0.35)
		_body.position.x = sin(time * 50.0) * 0.06 * puff
		_blob.visible = time < 0.55
		look(_eyes, 0.0, time > 0.2)
		spray(_splash, Vector3(0.0, 0.55, 0.0), 1.2, (time - 0.55) / 0.8, 0.17)
		spill(time, 0.6)
		_pool.scale *= Vector3(1.15, 1.0, 1.15)
	if anim != "death":
		var lip: Vector3 = _body.position + Vector3(0.0, 0.24, 0.4)
		drips(_drool, [lip + Vector3(-0.17, 0.0, 0.0), lip + Vector3(0.2, 0.01, -0.02)], 0.22, t, 0.04)
	else:
		hide_all(_drool)
