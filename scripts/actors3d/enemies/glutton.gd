extends "res://scripts/actors3d/creature.gd"

const SKIN: Color = Color(0.63, 0.13, 0.88)
const SKIN_DARK: Color = Color(0.4, 0.07, 0.62)
const MAW: Color = Color(0.14, 0.01, 0.08)
const TOOTH: Color = Color(0.96, 0.94, 0.9)
const TONGUE: Color = Color(1.0, 0.08, 0.86)
const GUT: Color = Color(0.75, 0.05, 0.2)
const VOMIT: Color = Color(0.45, 1.0, 0.1)
const XP: Color = Color(0.45, 0.24, 0.06)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ТОПАЕТ", "length": 0.9},
	{"id": "eat", "title": "ЖРЁТ", "length": 1.2},
	{"id": "attack", "title": "КУСАЕТ", "length": 1.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "БЛЮЁТ И ПОМИРАЕТ", "length": 2.4},
]

var _gut: Node3D
var _top: Node3D
var _jaw: Node3D
var _legs: Array[Node3D] = []
var _arms: Array[Node3D] = []
var _tongue: Array[Node3D] = []
var _eyes: Array[Dictionary] = []
var _food: Array[MeshInstance3D] = []
var _vomit: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = VOMIT.darkened(0.4)
	_pool_width = 0.65
	for side: float in [-1.0, 1.0]:
		var leg: Node3D = joint(_body, Vector3(0.22 * side, 0.22, -0.04))
		capsule(leg, SKIN_DARK, Vector3(0.0, -0.07, 0.0), 0.09, 0.24)
		ball(leg, SKIN_DARK, Vector3(0.02 * side, -0.16, 0.07), Vector3(0.26, 0.12, 0.34))
		_legs.append(leg)
	_gut = joint(_body, Vector3(0.0, 0.24, 0.0))
	ball(_gut, SKIN, Vector3(0.0, 0.2, 0.0), Vector3(0.9, 0.52, 0.78), {"dots": 9.0, "stripe": SKIN_DARK})
	box(_gut, GUT, Vector3(0.32, 0.18, 0.2), Vector3(0.035, 0.26, 0.2), Vector3(0.0, 33.0, 18.0), {}, 1)
	ball(_gut, MAW, Vector3(0.0, 0.34, 0.1), Vector3(0.76, 0.3, 0.62), {}, 0)
	for i: int in 6:
		var x: float = -0.27 + i * 0.108
		tube(_gut, TOOTH, Vector3(x, 0.42 + 0.01 * (i % 2), 0.39 - x * x * 0.9), 0.0, 0.052, 0.14 + 0.03 * (i % 2), {}, Vector3.ZERO, 1)
	var link: Node3D = joint(_gut, Vector3(0.03, 0.38, 0.32))
	for i: int in 5:
		ball(link, TONGUE, Vector3(0.0, 0.0, 0.055), Vector3(0.23 - i * 0.022, 0.075, 0.16))
		_tongue.append(link)
		link = joint(link, Vector3(0.0, 0.0, 0.105))
	_top = joint(_gut, Vector3(0.0, 0.4, -0.28))
	_jaw = _top
	ball(_top, SKIN, Vector3(0.0, 0.21, 0.28), Vector3(0.86, 0.46, 0.74), {"dots": 9.0, "stripe": SKIN_DARK})
	for i: int in 6:
		var x: float = -0.27 + i * 0.108
		tube(_top, TOOTH, Vector3(x, 0.035 - 0.01 * (i % 2), 0.62 - x * x * 0.9), 0.052, 0.0, 0.14 + 0.03 * ((i + 1) % 2), {}, Vector3.ZERO, 1)
	_eyes = [eye(_top, Vector3(-0.19, 0.44, 0.44), 0.23), eye(_top, Vector3(0.21, 0.42, 0.45), 0.17)]
	for side: float in [-1.0, 1.0]:
		var arm: Node3D = joint(_gut, Vector3(0.4 * side, 0.3, 0.0))
		capsule(arm, SKIN, Vector3(0.1 * side, -0.07, 0.05), 0.075, 0.28, {}, Vector3(-20.0, 0.0, 52.0 * side))
		ball(arm, SKIN, Vector3(0.21 * side, -0.16, 0.1), Vector3.ONE * 0.16)
		for claw: int in 3:
			tube(arm, TOOTH, Vector3(0.21 * side + (claw - 1) * 0.05, -0.24, 0.14), 0.022, 0.0, 0.08, {}, Vector3.ZERO, 0)
		_arms.append(arm)
	_food = swarm(5, XP, 0.1, {"glow": 0.25})
	_vomit = swarm(16, VOMIT, 0.09, {"glow": 0.4})


func _reset(_anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	_gut.position = Vector3(0.0, 0.24, 0.0)
	_gut.rotation = Vector3.ZERO
	_gut.scale = Vector3(1.0 + wave * 0.02, 1.0 - wave * 0.02, 1.0)
	_jaw.rotation = Vector3(-0.3 - sin(t * TAU * 2.0) * 0.08, 0.0, 0.0)
	for i: int in _legs.size():
		_legs[i].position = Vector3(-0.22 if i == 0 else 0.22, 0.22, -0.04)
		_legs[i].rotation = Vector3.ZERO
	for arm: Node3D in _arms:
		arm.rotation = Vector3.ZERO
	look(_eyes, blink(t * 2.0, 1.4), false, Vector2(wave * 0.4, -0.5))
	hide_all(_food)
	hide_all(_vomit)


func _loll(t: float, droop: float, power: float) -> void:
	for i: int in _tongue.size():
		var phase: float = t * TAU * 2.0 - i * 1.0
		_tongue[i].rotation = Vector3((0.0 if i == 0 else droop) + sin(phase) * power, cos(phase) * power, 0.0)


func _act(anim: String, t: float, time: float) -> void:
	_loll(t, 0.28, 0.12)
	if anim == "walk":
		var swing: float = sin(t * TAU)
		var hop: float = absf(cos(t * TAU))
		_gut.position = Vector3(swing * 0.07, 0.24 + hop * 0.09, 0.0)
		_gut.rotation = Vector3(0.05, swing * 0.12, -swing * 0.12)
		_jaw.rotation.x = -0.2 - hop * 0.35
		for i: int in _legs.size():
			var side: float = -1.0 if i == 0 else 1.0
			_legs[i].rotation.x = swing * side * 0.9
			_legs[i].position.y = 0.22 + maxf(-swing * side, 0.0) * 0.1
			_arms[i].rotation = Vector3(-swing * side * 0.6, 0.0, side * hop * 0.3)
	elif anim == "eat":
		var live: float = window(t, 0.04, 0.8, 0.14)
		var chew: float = absf(sin(t * TAU * 4.0)) * gate(0.35, t) * (1.0 - gate(0.86, t))
		_gut.rotation.x = 0.35 * window(t, 0.04, 0.3, 0.12)
		_jaw.rotation.x = -0.3 - 0.55 * window(t, 0.04, 0.3, 0.12) - chew * 0.4 + gate(0.35, t) * 0.2
		_gut.scale = Vector3.ONE * (1.0 + gate(0.35, t) * 0.12 * (1.0 - ease_out((t - 0.8) / 0.2)))
		for i: int in _food.size():
			var own: float = clampf((t - 0.08) / 0.3 - i * 0.08, 0.0, 1.0)
			_food[i].visible = own > 0.0 and own < 1.0
			var from: Vector3 = Vector3(sin(i * 2.3) * 0.8, 0.07, 1.1 + cos(i * 1.7) * 0.25)
			_food[i].position = from.lerp(Vector3(0.0, 0.65, 0.3), own * own)
		look(_eyes, 0.7 * chew * live, false)
		_loll(t * 2.0, 0.28, 0.12 + live * 0.35)
	elif anim == "attack":
		var phase: Vector2 = lunge(t)
		_body.position = Vector3(0.0, phase.y * 0.18, -phase.x * 0.2 + phase.y * 0.4)
		_jaw.rotation.x = -0.3 - phase.x * 0.8 + gate(0.62, t) * (1.0 - ease_out((t - 0.62) / 0.35)) * 0.3
		_gut.rotation.x = -phase.x * 0.2 + phase.y * 0.35
		for i: int in _arms.size():
			_arms[i].rotation = Vector3(-phase.x, 0.0, (-1.0 if i == 0 else 1.0) * phase.x * 0.7)
	elif anim == "hurt":
		var hit: float = knock(t)
		_gut.scale = Vector3(1.0 + sin(t * 30.0) * 0.15 * hit, 1.0 - sin(t * 30.0) * 0.15 * hit, 1.0)
		_jaw.rotation.x = -0.3 - hit * 0.7
		look(_eyes, 0.85 * hit, false)
		spray(_vomit, Vector3(0.0, 0.7, 0.4), 0.9, t * 1.4, 0.08)
	elif anim == "death":
		var heave: float = ease_out(time / 0.4) * (1.0 - gate(1.6, time))
		var slump: float = ease_out((time - 1.55) / 0.5)
		flash(1.0 if time < 0.09 else 0.0)
		_gut.rotation.x = -heave * 0.25 + slump * 0.1
		_gut.scale = Vector3(1.0 + slump * 0.3, 1.0 - slump * 0.4, 1.0 + slump * 0.15)
		_gut.position.y = 0.24 - slump * 0.2
		_jaw.rotation.x = -0.3 - heave * 0.75 - slump * 0.25
		_loll(time, 0.28 + slump * 0.15, 0.4 * heave)
		look(_eyes, 0.0, time > 0.2)
		if time > 0.3 and time < 1.75:
			for i: int in _vomit.size():
				var life: float = fmod(time * 2.2 + i * 0.0625, 1.0)
				_vomit[i].visible = true
				_vomit[i].position = Vector3(sin(i * 2.4) * life * 0.35, maxf(0.75 + sin(life * PI) * 0.4 - life * life * 0.7, 0.05), 0.4 + life * 0.85)
				_vomit[i].scale = Vector3.ONE * (0.16 - life * 0.06)
		for i: int in _legs.size():
			_legs[i].rotation.z = (-1.0 if i == 0 else 1.0) * slump * 1.2
			_arms[i].rotation = Vector3(0.0, 0.0, (-1.0 if i == 0 else 1.0) * -slump * 0.5)
		spill(time, 0.7, Vector3(0.0, 0.0, 0.8))
