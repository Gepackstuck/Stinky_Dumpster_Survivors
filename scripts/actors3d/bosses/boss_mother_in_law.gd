extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.95, 0.68, 0.53)
const ROBE: Color = Color(1.0, 0.07, 0.83)
const FLOWER: Color = Color(1.0, 0.92, 0.1)
const CURLER: Color = Color(0.05, 0.92, 0.98)
const HAIR: Color = Color(0.58, 0.32, 0.12)
const SLIPPER: Color = Color(0.95, 0.15, 0.55)
const WOOD: Color = Color(0.75, 0.48, 0.2)
const MAW: Color = Color(0.1, 0.01, 0.05)
const TONGUE: Color = Color(1.0, 0.12, 0.72)
const VEIN: Color = Color(0.45, 0.25, 0.8)
const HUSBAND: Color = Color(0.35, 0.45, 0.85)
const LETTER: Color = Color(1.0, 0.95, 0.9)
const SPIT: Color = Color(0.75, 0.95, 1.0)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ИДЁТ", "length": 1.0},
	{"id": "shout", "title": "ОРЁТ СЛОВАМИ", "length": 1.2},
	{"id": "charge", "title": "НАПИРАЕТ СКАЛКОЙ", "length": 1.1, "turn": 32.0},
	{"id": "nag", "title": "ПИЛИТ ВО ВСЕ СТОРОНЫ", "length": 1.4},
	{"id": "rage", "title": "ЯРОСТЬ", "length": 0.8},
	{"id": "hurt", "title": "ПОЛУЧИЛА", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _mouth: Node3D
var _pin: Node3D
var _husband: Node3D
var _veins: Array[MeshInstance3D] = []
var _letters: Array[Node3D] = []
var _spit: Array[MeshInstance3D] = []
var _steam: Array[MeshInstance3D] = []
var _dust: Array[MeshInstance3D] = []
var _pocket: Vector3 = Vector3(0.28, 0.2, 0.34)


func _dress() -> void:
	_stoop = 0.06
	_hip = 0.28
	_spread = 0.19
	_shoulder = Vector2(0.34, 0.5)
	_neck = Vector3(0.0, 0.62, 0.02)
	_arm_rest = [Vector3(0.0, 0.0, -0.3), Vector3(-2.7, 0.0, 0.5)]
	make_legs(SKIN, SLIPPER, 0.1, Vector3(0.34, 0.17, 0.42))
	for leg: Node3D in _legs:
		ball(leg, WHITE, Vector3(0.0, -0.18, 0.25), Vector3(0.13, 0.11, 0.11), {}, 1)
	tube(_torso, ROBE, Vector3(0.0, 0.24, 0.0), 0.28, 0.54, 0.62)
	ball(_torso, ROBE, Vector3(0.0, 0.52, -0.01), Vector3(0.68, 0.32, 0.5))
	for i: int in 9:
		var angle: float = i * 2.15
		var height: float = 0.04 + fmod(i * 0.17, 0.4)
		var reach: float = 0.515 - height * 0.42
		var bloom: Node3D = joint(_torso, Vector3(sin(angle) * reach, height, cos(angle) * reach))
		bloom.rotation = Vector3(-0.4, angle, 0.0)
		for petal: int in 4:
			ball(bloom, FLOWER, Vector3(cos(petal * PI * 0.5) * 0.045, sin(petal * PI * 0.5) * 0.045, 0.0), Vector3(0.065, 0.065, 0.025), {}, 0)
		ball(bloom, SLIPPER.darkened(0.4), Vector3(0.0, 0.0, 0.012), Vector3.ONE * 0.038, {}, 0)
	box(_torso, ROBE.darkened(0.25), _pocket, Vector3(0.22, 0.15, 0.06), Vector3(-20.0, 40.0, 0.0), {}, 1)
	_husband = joint(_torso, _pocket + Vector3(0.0, 0.1, 0.03))
	ball(_husband, SKIN, Vector3.ZERO, Vector3(0.14, 0.14, 0.13))
	ball(_husband, HUSBAND, Vector3(0.0, 0.065, 0.0), Vector3(0.15, 0.07, 0.14), {}, 1)
	for side: float in [-1.0, 1.0]:
		ball(_husband, WHITE, Vector3(0.03 * side, 0.01, 0.06), Vector3.ONE * 0.048, {}, 0)
		ball(_husband, BLACK, Vector3(0.03 * side, 0.008, 0.086), Vector3.ONE * 0.017, {}, 0)
		ball(_husband, SKIN, Vector3(0.06 * side, -0.07, 0.055), Vector3.ONE * 0.04, {}, 1)
	make_arms(ROBE, SKIN, 0.1, 0.18)
	_pin = joint(_arms[1], Vector3(0.19, -0.33, 0.08))
	tube(_pin, WOOD, Vector3(0.0, -0.17, 0.0), 0.095, 0.095, 0.42)
	for end: float in [0.08, -0.42]:
		capsule(_pin, WOOD.darkened(0.35), Vector3(0.0, end, 0.0), 0.032, 0.14)
	ball(_head, SKIN, Vector3(0.0, 0.27, 0.0), Vector3(0.58, 0.58, 0.52))
	_eyes = [eye(_head, Vector3(-0.12, 0.39, 0.22), 0.17), eye(_head, Vector3(0.13, 0.38, 0.225), 0.13)]
	for side: float in [-1.0, 1.0]:
		box(_head, HAIR, Vector3(0.12 * side, 0.485, 0.24), Vector3(0.17, 0.038, 0.055), Vector3(0.0, 0.0, 26.0 * side), {}, 1)
		var vein: MeshInstance3D = capsule(_head, VEIN, Vector3(0.22 * side, 0.05, 0.13), 0.022, 0.17, {}, Vector3(0.0, 0.0, 24.0 * side))
		_veins.append(vein)
	ball(_head, SKIN.darkened(0.13), Vector3(0.0, 0.28, 0.28), Vector3(0.095, 0.1, 0.1), {}, 1)
	ball(_head, HAIR.darkened(0.4), Vector3(-0.2, 0.22, 0.2), Vector3.ONE * 0.055, {}, 1)
	_mouth = joint(_head, Vector3(0.0, 0.12, 0.24))
	ball(_mouth, MAW, Vector3.ZERO, Vector3(0.32, 0.18, 0.12))
	for i: int in 5:
		box(_mouth, WHITE, Vector3(-0.09 + i * 0.045, 0.062 - absf(i - 2.0) * 0.009, 0.052), Vector3(0.033, 0.038, 0.015), Vector3.ZERO, {}, 0)
	ball(_mouth, TONGUE, Vector3(0.0, -0.045, 0.055), Vector3(0.17, 0.07, 0.06), {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.5, -0.04))
	_hat_flies = false
	ball(_hat, HAIR, Vector3(0.0, 0.02, -0.02), Vector3(0.58, 0.27, 0.5))
	for i: int in 7:
		var angle: float = -1.5 + i * 0.5
		tube(_hat, CURLER, Vector3(sin(angle) * 0.25, 0.1 + cos(angle) * 0.08, 0.05), 0.065, 0.065, 0.17, {"stripes": 7.0, "stripe": CURLER.darkened(0.35)}, Vector3(90.0, rad_to_deg(angle) * 0.4, 0.0), 1)
	for i: int in 10:
		var word: Node3D = joint(self, Vector3.ZERO)
		box(word, LETTER, Vector3(-0.045, 0.0, 0.0), Vector3(0.032, 0.15, 0.03), Vector3.ZERO, {"glow": 0.8}, 1)
		box(word, LETTER, Vector3(0.045, 0.0, 0.0), Vector3(0.032, 0.15, 0.03), Vector3.ZERO if i % 2 == 0 else Vector3(0.0, 0.0, 28.0), {"glow": 0.8}, 1)
		box(word, LETTER, Vector3(0.0, 0.06 if i % 3 == 0 else 0.0, 0.0), Vector3(0.1, 0.03, 0.03), Vector3.ZERO, {"glow": 0.8}, 1)
		_letters.append(word)
	_spit = swarm(8, SPIT, 0.045, {"glow": 0.4})
	_steam = swarm(8, WHITE, 0.1)
	_dust = swarm(10, WOOD.lightened(0.3), 0.14)


func _reset(_anim: String, _t: float, _time: float) -> void:
	_mouth.scale = Vector3.ONE
	_husband.position = _pocket + Vector3(0.0, 0.1, 0.03)
	for word: Node3D in _letters:
		word.visible = false
	hide_all(_spit)
	hide_all(_steam)
	hide_all(_dust)


func _letter(index: int, at: Vector3, size: float) -> void:
	_letters[index].visible = true
	_letters[index].position = at
	_letters[index].scale = Vector3.ONE * size
	_letters[index].rotation.z = sin(at.x * 9.0 + index) * 0.25


func _act(anim: String, t: float, time: float) -> void:
	var hide: float = 0.0
	var rage: float = 0.0
	upright(_pin, 1, 0.0, 0.5)
	_mouth.scale.y = 0.65 + absf(sin(t * TAU * 3.0)) * 0.4
	if anim == "shout":
		var wind: float = ease_out(t / 0.38) * (1.0 - gate(0.42, t))
		var yell: float = window(t, 0.42, 0.84, 0.07)
		_head.rotation = Vector3(-wind * 0.3 + yell * 0.2, sin(t * 70.0) * 0.05 * yell, 0.0)
		_head.scale = Vector3.ONE * (1.0 + wind * 0.12 + yell * 0.08)
		_torso.rotation.x = -wind * 0.2 + yell * 0.25
		_mouth.scale = Vector3(1.0 + yell * 0.45, 0.4 + yell * 1.7, 1.0)
		_arms[0].rotation = _arm_rest[0].lerp(Vector3(-0.2, 0.0, -1.2), yell)
		hide = yell
		rage = yell
		var flight: float = (t - 0.43) / 0.5
		if flight > 0.0:
			for i: int in 7:
				var own: float = clampf(flight * 1.3 - i * 0.03, 0.0, 1.0)
				if own > 0.0 and own < 1.0:
					_letter(i, Vector3((i - 3) * (0.07 + own * 0.17), 0.95 + sin(i * 2.0 + own * 9.0) * 0.07, 0.5 + own * 1.3), 0.5 + own * 0.8)
		spray(_spit, Vector3(0.0, 1.0, 0.45), 0.8, (t - 0.43) / 0.35, 0.05)
	elif anim == "charge":
		var wind: float = ease_out(t / 0.4) * (1.0 - gate(0.45, t))
		var go: float = swell(t, 0.45, 1.0)
		_body.position = Vector3(0.0, absf(sin(t * TAU * 4.0)) * 0.08 * go, -wind * 0.25 + go * 0.35)
		_torso.rotation.x = -wind * 0.15 + go * 0.5
		_arms[1].rotation = Vector3(-3.0 + go * 1.1, 0.0, 0.5 - go * 0.5)
		_arms[0].rotation = Vector3(-go * 1.5, 0.0, -0.3)
		upright(_pin, 1, go * 1.2, 0.3)
		for i: int in _legs.size():
			_legs[i].rotation.x = sin(t * TAU * 4.0) * side_of(i) * go
		_mouth.scale = Vector3(1.2, 1.0 + go * 0.8, 1.0)
		flash(0.5 * wind * gate(0.0, sin(t * TAU * 8.0)))
		spray(_dust, Vector3(0.0, 0.12, -0.45), 0.8, fmod(maxf(t - 0.45, 0.0) * 3.0, 1.0) * gate(0.47, t), 0.15)
		hide = wind
		rage = go
	elif anim == "nag":
		var live: float = window(t, 0.1, 0.82, 0.16)
		_body.rotation.y = ease_out((t - 0.25) / 0.65) * TAU * 2.0 * (1.0 - gate(0.97, t))
		_arms[0].rotation = _arm_rest[0].lerp(Vector3(0.0, 0.0, -1.5), live)
		_head.rotation.z = sin(t * TAU * 6.0) * 0.2 * live
		_mouth.scale = Vector3(1.0 + live * 0.25, 0.7 + absf(sin(t * TAU * 8.0)) * 1.1, 1.0)
		hide = live
		rage = live
		var ring: float = (t - 0.38) / 0.56
		if ring > 0.0 and ring < 1.0:
			for i: int in _letters.size():
				var angle: float = TAU * i / _letters.size() + ring * 1.4
				_letter(i, Vector3(cos(angle) * (0.4 + ring * 1.25), 0.85 + sin(ring * PI) * 0.15, sin(angle) * (0.4 + ring * 1.1)), 0.8 + ring * 0.3)
	elif anim == "rage":
		_walk(t)
		_body.position.x += sin(t * TAU * 7.0) * 0.03
		_head.scale = Vector3.ONE * (1.08 + 0.05 * sin(t * TAU * 2.0))
		_mouth.scale = Vector3(1.25, 1.5 + sin(t * TAU * 4.0) * 0.3, 1.0)
		_arms[1].rotation = Vector3(-2.5 + sin(t * TAU * 3.0) * 0.7, 0.0, 0.4)
		_arms[0].rotation = Vector3(-1.5 - sin(t * TAU * 3.0) * 0.5, 0.0, -0.5)
		upright(_pin, 1, sin(t * TAU * 3.0) * 0.8, 0.4)
		fume(_steam, Vector3(0.0, 1.55, 0.1), 0.4, t)
		hide = 0.8
		rage = 1.0
	elif anim == "walk":
		_arms[1].rotation = Vector3(-2.6 + sin(t * TAU) * 0.25, 0.0, 0.5)
		upright(_pin, 1, sin(t * TAU) * 0.25, 0.5)
	elif anim == "hurt":
		_mouth.scale = Vector3.ONE * (1.0 + (1.0 - ease_out(t)) * 0.8)
		spray(_spit, Vector3(0.0, 1.0, 0.35), 0.9, t * 1.4, 0.06)
		hide = swell(t, 0.0, 0.8)
	elif anim == "death":
		var out: float = clampf((time - 1.1) / 1.1, 0.0, 1.0)
		upright(_pin, 1, ease_out(time / 0.8) * 1.6, 0.9)
		_mouth.scale = Vector3(1.0, 1.0 + ease_out(time / 0.8) * 0.5, 1.0)
		if out > 0.0:
			var flee: Vector3 = _torso.global_transform.affine_inverse() * (global_transform * Vector3(0.35 + out * 0.8, 0.1 + absf(sin(out * 20.0)) * 0.09, -0.1 + out * 0.5))
			_husband.position = _husband.position.lerp(flee, ease_out(out * 3.0))
		spray(_dust, Vector3(0.0, 0.15, -0.55), 1.0, (time - 0.85) / 0.7, 0.2)
	if anim != "death":
		_husband.position.y -= hide * 0.13
		_husband.rotation.y = sin(t * TAU * 5.0) * 0.5
	for i: int in _veins.size():
		_veins[i].scale = Vector3.ONE * (1.0 + maxf(sin(t * TAU * 4.0 + i), 0.0) * 0.3 + rage * 0.8)
