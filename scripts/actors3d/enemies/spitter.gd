extends "res://scripts/actors3d/creature.gd"

const SKIN: Color = Color(1.0, 0.9, 0.05)
const SKIN_DARK: Color = Color(0.95, 0.55, 0.02)
const SORE: Color = Color(1.0, 0.04, 0.15)
const SAC: Color = Color(1.0, 0.1, 0.85)
const LEG: Color = Color(0.6, 0.24, 0.03)
const BILE: Color = Color(0.4, 1.0, 0.1)
const MAW: Color = Color(0.2, 0.02, 0.1)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "КОВЫЛЯЕТ", "length": 0.9},
	{"id": "idle", "title": "СТОИТ", "length": 1.8},
	{"id": "attack", "title": "ХАРКАЕТ", "length": 1.4, "turn": 14.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "ЛОПАЕТСЯ", "length": 2.2},
]

var _bag: Node3D
var _lips: Node3D
var _sacs: Array[MeshInstance3D] = []
var _legs: Array[Node3D] = []
var _eyes: Array[Dictionary] = []
var _spit: Array[MeshInstance3D] = []
var _drool: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = BILE.darkened(0.35)
	_pool_width = 0.6
	for side: float in [-1.0, 1.0]:
		var leg: Node3D = joint(_body, Vector3(0.24 * side, 0.32, 0.0))
		capsule(leg, LEG, Vector3(0.03 * side, -0.13, 0.0), 0.065, 0.32, {}, Vector3(0.0, 0.0, 14.0 * side))
		ball(leg, LEG, Vector3(0.07 * side, -0.27, 0.09), Vector3(0.26, 0.11, 0.34))
		_legs.append(leg)
	_bag = joint(_body, Vector3(0.0, 0.6, 0.0))
	ball(_bag, SKIN, Vector3.ZERO, Vector3(0.78, 0.7, 0.68), {"dots": 10.0, "stripe": SKIN_DARK})
	for entry: Array in [[Vector3(-0.25, 0.04, 0.28), 0.12], [Vector3(-0.13, -0.2, 0.27), 0.15], [Vector3(0.17, -0.24, 0.24), 0.1], [Vector3(-0.35, 0.12, -0.1), 0.13], [Vector3(0.2, 0.18, -0.28), 0.15], [Vector3(-0.1, -0.12, -0.33), 0.1]]:
		ball(_bag, SORE, entry[0], Vector3.ONE * entry[1], {}, 1)
	for side: float in [-1.0, 1.0]:
		_sacs.append(ball(_bag, SAC, Vector3(0.29 * side, -0.05, 0.22), Vector3(0.34, 0.3, 0.3), {"dots": 12.0, "stripe": BILE}))
	_lips = joint(_bag, Vector3(0.0, -0.02, 0.36))
	ball(_lips, SAC.darkened(0.25), Vector3.ZERO, Vector3(0.26, 0.2, 0.14))
	ball(_lips, MAW, Vector3(0.0, 0.0, 0.055), Vector3(0.13, 0.09, 0.06), {}, 0)
	ball(_lips, BILE, Vector3(0.0, -0.025, 0.07), Vector3(0.08, 0.035, 0.03), {"glow": 0.7}, 0)
	_eyes = [eye(_bag, Vector3(-0.15, 0.36, 0.2), 0.29), eye(_bag, Vector3(0.18, 0.34, 0.18), 0.21)]
	_spit = swarm(12, BILE, 0.11, {"glow": 0.5})
	_drool = swarm(3, BILE, 0.045, {"glow": 0.5})


func _reset(_anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	_bag.position = Vector3(0.0, 0.6, 0.0)
	_bag.rotation = Vector3.ZERO
	_bag.scale = Vector3(1.0 + wave * 0.025, 1.0 - wave * 0.025, 1.0)
	_bag.visible = true
	_lips.scale = Vector3.ONE
	for i: int in _sacs.size():
		_sacs[i].scale = Vector3(0.34, 0.3, 0.3) * (1.0 + sin(t * TAU * 2.0 + i * 2.0) * 0.08)
	for i: int in _legs.size():
		_legs[i].position = Vector3((-0.24 if i == 0 else 0.24), 0.32, 0.0)
		_legs[i].rotation = Vector3.ZERO
	look(_eyes, 0.0, false, Vector2(sin(t * TAU * 2.0) * 0.7, 0.2))
	hide_all(_spit)


func _act(anim: String, t: float, time: float) -> void:
	if anim == "walk":
		var swing: float = sin(t * TAU)
		_bag.position.y = 0.6 + absf(cos(t * TAU)) * 0.08
		_bag.rotation = Vector3(0.06, swing * 0.1, swing * 0.14)
		for i: int in _legs.size():
			var side: float = -1.0 if i == 0 else 1.0
			_legs[i].rotation.x = swing * side * 0.75
			_legs[i].position.y = 0.32 + maxf(-swing * side, 0.0) * 0.08
	elif anim == "idle":
		_body.position.x = sin(t * TAU * 14.0) * 0.012
		look(_eyes, 0.0, false, Vector2(signf(sin(t * TAU * 3.0)) * 0.8, 0.0))
	elif anim == "attack":
		var puff: float = ease_out(t / 0.5) * (1.0 - gate(0.55, t))
		var out: float = (1.0 - ease_out((t - 0.55) / 0.4)) * gate(0.55, t)
		for i: int in _sacs.size():
			_sacs[i].scale = Vector3(0.34, 0.3, 0.3) * (1.0 + puff * 0.8 - out * 0.3)
		_bag.scale = Vector3.ONE * (1.0 + puff * 0.17) * Vector3(1.0, 1.0 - out * 0.18, 1.0)
		_bag.rotation.x = -puff * 0.3 + out * 0.4
		_lips.scale = Vector3.ONE * (1.0 - puff * 0.45 + out * 0.8)
		_body.position = Vector3(sin(t * 80.0) * 0.015 * puff, 0.0, -out * 0.2)
		flash(0.35 * puff * gate(0.0, sin(t * TAU * 7.0)))
		look(_eyes, 0.5 * puff, false)
		var flight: float = (t - 0.55) / 0.4
		if flight > 0.0 and flight < 1.0:
			for i: int in 9:
				var own: float = clampf(flight * 1.35 - i * 0.045, 0.0, 1.0)
				_spit[i].visible = own > 0.0 and own < 1.0
				_spit[i].position = Vector3(sin(i * 2.3) * 0.05 * own, 0.6 + own * 0.35 - own * own * 0.6, 0.5 + own * 1.15)
				_spit[i].scale = Vector3.ONE * (0.17 - i * 0.012)
	elif anim == "hurt":
		var hit: float = knock(t)
		_bag.scale = Vector3(1.0 + sin(t * 30.0) * 0.17 * hit, 1.0 - sin(t * 30.0) * 0.17 * hit, 1.0)
		look(_eyes, 0.85 * hit, false)
		spray(_spit, Vector3(0.0, 0.65, 0.35), 0.9, t * 1.4, 0.09)
	elif anim == "death":
		var puff: float = ease_out(time / 0.75) * (1.0 - gate(0.8, time))
		flash(1.0 if time < 0.09 or (time > 0.72 and time < 0.84) else 0.0)
		_body.position.x = sin(time * 48.0) * 0.07 * puff
		_bag.scale = Vector3.ONE * (1.0 + puff * 0.5)
		_bag.visible = time < 0.8
		look(_eyes, 0.0, time > 0.2)
		spray(_spit, Vector3(0.0, 0.7, 0.0), 1.3, (time - 0.8) / 0.75, 0.2)
		for i: int in _legs.size():
			var side: float = -1.0 if i == 0 else 1.0
			_legs[i].rotation.z = side * ease_out((time - 0.9) / 0.4) * 1.45
			_legs[i].position.y = 0.32 - ease_out((time - 0.9) / 0.4) * 0.24
		spill(time, 0.85)
		_pool.scale *= Vector3(1.2, 1.0, 1.2)
	if anim != "death":
		var chin: Vector3 = _body.position + Vector3(0.0, 0.48, 0.42)
		drips(_drool, [chin, chin + Vector3(-0.28, 0.02, -0.08), chin + Vector3(0.3, 0.0, -0.1)], 0.4, t, 0.04)
	else:
		hide_all(_drool)
