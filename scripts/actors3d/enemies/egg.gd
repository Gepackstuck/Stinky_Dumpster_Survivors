extends "res://scripts/actors3d/creature.gd"

const SHELL: Color = Color(0.95, 0.88, 0.7)
const SPOT: Color = Color(0.78, 0.34, 0.6)
const RIM: Color = Color(1.0, 0.08, 0.85)
const HAIR: Color = Color(0.2, 0.14, 0.1)
const BAG: Color = Color(0.22, 0.2, 0.28)
const GOO: Color = Color(0.45, 1.0, 0.15)
const CRACK: Color = Color(0.14, 0.04, 0.08)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "ЛЕЖИТ", "length": 2.0},
	{"id": "hatch", "title": "ВОТ-ВОТ ВЫЛУПИТСЯ", "length": 1.5},
	{"id": "hurt", "title": "ПОЛУЧИЛО", "length": 0.7},
	{"id": "death", "title": "РАЗБИЛОСЬ", "length": 2.0},
]

var _egg: Node3D
var _window: Node3D
var _eyes: Array[Dictionary] = []
var _cracks: Array[MeshInstance3D] = []
var _pieces: Array[MeshInstance3D] = []
var _splash: Array[MeshInstance3D] = []
var _bubbles: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = GOO.darkened(0.4)
	_pool_width = 0.6
	for i: int in 7:
		var angle: float = TAU * i / 7.0
		ball(self, BAG if i % 3 != 0 else BAG.lightened(0.2), Vector3(cos(angle) * 0.36, 0.08, sin(angle) * 0.3), Vector3(0.28, 0.17, 0.25))
	for i: int in 14:
		var angle: float = i * 2.4
		capsule(self, HAIR, Vector3(cos(angle) * 0.34, 0.17, sin(angle) * 0.29), 0.012, 0.3, {}, Vector3(78.0 + sin(i * 3.0) * 12.0, rad_to_deg(angle), 0.0))
	_egg = joint(_body, Vector3(0.0, 0.12, 0.0))
	ball(_egg, SHELL, Vector3(0.0, 0.34, 0.0), Vector3(0.62, 0.82, 0.6), {"dots": 8.0, "stripe": SPOT})
	for entry: Array in [[Vector3(-0.2, 0.22, 0.19), 0.17], [Vector3(0.23, 0.5, 0.14), 0.11], [Vector3(-0.24, 0.5, -0.1), 0.15], [Vector3(0.12, 0.25, -0.27), 0.13]]:
		ball(_egg, SPOT, entry[0], Vector3(entry[1], entry[1] * 0.85, 0.07), {}, 0)
	_window = joint(_egg, Vector3(0.05, 0.43, 0.25))
	ball(_window, RIM, Vector3.ZERO, Vector3(0.36, 0.34, 0.1))
	ball(_window, CRACK, Vector3(0.0, 0.0, 0.025), Vector3(0.29, 0.27, 0.08), {}, 0)
	_eyes = [eye(_window, Vector3(0.0, 0.0, 0.07), 0.2)]
	for i: int in 3:
		capsule(_window, RIM.darkened(0.4), Vector3(-0.1 + i * 0.045, -0.12 + i * 0.01, 0.065), 0.014, 0.1, {}, Vector3(0.0, 0.0, 28.0 - i * 22.0))
	for entry: Array in [[Vector3(-0.16, 0.66, 0.17), 40.0], [Vector3(-0.12, 0.58, 0.23), -34.0], [Vector3(-0.17, 0.5, 0.235), 28.0], [Vector3(0.24, 0.3, 0.2), -55.0], [Vector3(0.27, 0.22, 0.17), 30.0], [Vector3(0.0, 0.18, 0.29), 66.0]]:
		_cracks.append(box(_egg, CRACK, entry[0], Vector3(0.022, 0.13, 0.016), Vector3(0.0, 0.0, entry[1]), {}, 0))
	_pieces = swarm(8, SHELL, 0.18, {"dots": 8.0, "stripe": SPOT})
	_splash = swarm(10, GOO, 0.09, {"glow": 0.4})
	_bubbles = swarm(3, GOO, 0.06, {"glow": 0.5})


func _reset(_anim: String, t: float, _time: float) -> void:
	var beat: float = pow(maxf(sin(t * TAU * 2.0), 0.0), 4.0)
	_egg.position = Vector3(0.0, 0.12, 0.0)
	_egg.rotation = Vector3.ZERO
	_egg.scale = Vector3(1.0 + beat * 0.05, 1.0 - beat * 0.035, 1.0 + beat * 0.05)
	_egg.visible = true
	_window.scale = Vector3.ONE
	for i: int in _cracks.size():
		_cracks[i].visible = i < 3
		_cracks[i].scale = Vector3.ONE
	look(_eyes, blink(t * 2.0, 1.3), false, Vector2(sin(t * TAU) * 0.8, 0.0))
	hide_all(_pieces)
	hide_all(_splash)


func _act(anim: String, t: float, time: float) -> void:
	if anim == "hatch":
		var urge: float = t
		_egg.rotation = Vector3(sin(t * TAU * 7.0) * 0.12 * urge, 0.0, sin(t * TAU * 9.0) * 0.22 * urge)
		_egg.position.y = 0.12 + absf(sin(t * TAU * 5.0)) * 0.07 * urge
		_egg.scale = Vector3.ONE * (1.0 + urge * 0.14)
		_window.scale = Vector3.ONE * (1.0 + swell(fmod(t * 3.0, 1.0), 0.2, 0.9) * 0.35 * urge)
		flash(0.5 * gate(0.0, sin(t * TAU * 6.0)))
		for i: int in _cracks.size():
			_cracks[i].visible = float(i) < 2.0 + t * 5.0
			_cracks[i].scale = Vector3(1.0 + urge, 1.0 + urge * 0.7, 1.0)
		look(_eyes, 0.0, false, Vector2(sin(t * 60.0), cos(t * 47.0)))
	elif anim == "hurt":
		var hit: float = knock(t)
		_body.position *= 0.4
		_egg.rotation.z = sin(t * 30.0) * 0.3 * hit
		look(_eyes, 0.8 * hit, false)
		spray(_splash, Vector3(0.0, 0.6, 0.3), 0.7, t * 1.5, 0.07)
	elif anim == "death":
		flash(1.0 if time < 0.12 else 0.0)
		_egg.visible = time < 0.15
		var out: float = clampf((time - 0.15) / 0.8, 0.0, 1.0)
		for i: int in _pieces.size():
			var angle: float = TAU * i / _pieces.size()
			_pieces[i].visible = time >= 0.15
			_pieces[i].position = Vector3(cos(angle) * ease_out(out) * (0.7 + 0.12 * (i % 2)), maxf(0.45 + sin(out * PI) * 0.55 - out * 0.42, 0.05), sin(angle) * ease_out(out) * 0.6)
			_pieces[i].scale = Vector3(0.2, 0.2, 0.06)
			_pieces[i].rotation = Vector3(PI * 0.5 + (1.0 - out) * 4.0, angle, 0.0)
		spray(_splash, Vector3(0.0, 0.5, 0.0), 1.1, (time - 0.15) / 0.7, 0.14)
		spill(time, 0.2)
	if anim != "death":
		for i: int in _bubbles.size():
			var life: float = fmod(t * 2.0 + i * 0.33, 1.0)
			_bubbles[i].visible = life < 0.8
			var angle: float = i * 2.2 - 0.5
			_bubbles[i].position = Vector3(sin(angle) * 0.38, 0.17 + life * 0.1, cos(angle) * 0.33)
			_bubbles[i].scale = Vector3.ONE * (0.03 + life * 0.08)
	else:
		hide_all(_bubbles)
