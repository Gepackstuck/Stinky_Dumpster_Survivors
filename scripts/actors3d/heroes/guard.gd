extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.93, 0.65, 0.49)
const UNIFORM: Color = Color(0.12, 0.14, 0.82)
const DARK: Color = Color(0.07, 0.07, 0.42)
const BOOT: Color = Color(0.1, 0.08, 0.1)
const BELT: Color = Color(0.2, 0.12, 0.08)
const GOLD: Color = Color(1.0, 0.8, 0.1)
const RUBBER: Color = Color(0.08, 0.07, 0.09)
const MOLD: Color = Color(0.45, 0.88, 0.2)
const PAPER: Color = Color(0.93, 0.91, 0.82)
const WEB: Color = Color(0.9, 0.92, 0.95)
const STEEL: Color = Color(0.72, 0.75, 0.8)
const ASPHALT: Color = Color(0.2, 0.19, 0.23)
const ROOT: Color = Color(0.52, 0.34, 0.16)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.6},
	{"id": "doze", "title": "ЗАДРЕМАЛ", "length": 3.6},
	{"id": "walk", "title": "ТАЩИТСЯ", "length": 1.2},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _belly: MeshInstance3D
var _slab: Node3D
var _cross: Node3D
var _club: Node3D
var _web: Node3D
var _mouth: Node3D
var _bubble: MeshInstance3D
var _snores: Array[Node3D] = []
var _rubble: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.03
	_hip = 0.34
	_spread = 0.15
	_shoulder = Vector2(0.28, 0.45)
	_arm_rest = [Vector3(-0.55, 0.0, 0.1), Vector3(-0.15, 0.0, 0.0)]
	_pool_color = Color(0.4, 0.03, 0.06)
	_slab = joint(self, Vector3.ZERO)
	tube(_slab, ASPHALT, Vector3(0.0, 0.035, 0.03), 0.37, 0.42, 0.08, {"dots": 20.0, "stripe": ASPHALT.lightened(0.35)}).scale = Vector3(1.0, 1.0, 0.82)
	box(_slab, ASPHALT, Vector3(-0.36, 0.035, 0.12), Vector3(0.17, 0.07, 0.14), Vector3(0.0, 28.0, 8.0))
	box(_slab, GOLD, Vector3(0.18, 0.079, 0.22), Vector3(0.19, 0.012, 0.055), Vector3(0.0, 36.0, 0.0), {}, 0)
	for i: int in 2:
		var side: float = side_of(i)
		var leg: Node3D = joint(_body, Vector3(_spread * side, _hip, 0.0))
		capsule(leg, DARK, Vector3(0.0, -0.1, 0.0), 0.088, 0.25)
		ball(leg, BOOT, Vector3(0.01 * side, -0.215, 0.07), Vector3(0.24, 0.13, 0.31))
		for root: int in 3:
			var angle: float = (root - 1.0) * 0.9 + side * 0.5
			capsule(leg, ROOT, Vector3(sin(angle) * 0.14, -0.262, 0.06 + cos(angle) * 0.14), 0.024, 0.18, {}, Vector3(78.0, rad_to_deg(angle), 0.0))
		_legs.append(leg)
	tube(_torso, UNIFORM, Vector3(0.0, 0.25, 0.0), 0.23, 0.31, 0.52)
	ball(_torso, UNIFORM, Vector3(0.0, 0.48, -0.01), Vector3(0.54, 0.24, 0.42))
	_belly = ball(_torso, UNIFORM, Vector3(0.0, 0.2, 0.08), Vector3(0.64, 0.44, 0.54))
	tube(_torso, BELT, Vector3(0.0, 0.08, 0.04), 0.33, 0.33, 0.075, {}, Vector3.ZERO, 1)
	box(_torso, GOLD, Vector3(0.0, 0.08, 0.38), Vector3(0.11, 0.09, 0.035), Vector3.ZERO, {}, 1)
	for i: int in 3:
		ball(_torso, GOLD, Vector3(0.0, 0.22 + i * 0.1, 0.345 - i * 0.045), Vector3.ONE * 0.045, {}, 1)
	ball(_torso, GOLD, Vector3(-0.17, 0.37, 0.24), Vector3(0.095, 0.11, 0.035), {}, 1)
	for side: float in [-1.0, 1.0]:
		box(_torso, DARK, Vector3(0.09 * side, 0.55, 0.19), Vector3(0.13, 0.05, 0.1), Vector3(20.0, 0.0, 26.0 * side), {}, 1)
		for i: int in 5:
			ball(_torso, MOLD, Vector3((0.19 + sin(i * 2.3) * 0.075) * side, 0.58 - fmod(i * 0.027, 0.07), cos(i * 1.7) * 0.11), Vector3.ONE * (0.07 + 0.012 * (i % 3)), {"dots": 40.0, "stripe": MOLD.darkened(0.45)}, 1)
	_club = joint(_torso, Vector3(0.35, 0.07, 0.1))
	capsule(_club, RUBBER, Vector3(0.0, -0.14, 0.0), 0.047, 0.34)
	tube(_club, BELT, Vector3(0.0, 0.05, 0.0), 0.03, 0.03, 0.09, {}, Vector3.ZERO, 1)
	make_arms(UNIFORM, SKIN, 0.088, 0.16)
	var sheet: Node3D = joint(_arms[0], Vector3(-0.15, -0.29, 0.14))
	sheet.rotation = Vector3(0.55, 0.15, -0.1)
	box(sheet, PAPER, Vector3.ZERO, Vector3(0.3, 0.34, 0.02))
	for i: int in 16:
		if i % 3 != 1:
			box(sheet, BLACK, Vector3(-0.075 + (i % 4) * 0.05, 0.07 - (i / 4) * 0.05, 0.014), Vector3(0.04, 0.04, 0.006), Vector3.ZERO, {}, 0)
	_web = joint(sheet, Vector3(0.14, 0.16, 0.015))
	for i: int in 5:
		var angle: float = 3.3 + i * 0.37
		box(_web, WEB, Vector3(cos(angle) * 0.095, sin(angle) * 0.095, 0.0), Vector3(0.2, 0.008, 0.006), Vector3(0.0, 0.0, rad_to_deg(angle)), {"glow": 0.3}, 0)
	for ring: int in 2:
		for i: int in 4:
			var angle: float = 3.485 + i * 0.37
			var reach: float = 0.08 + ring * 0.075
			box(_web, WEB, Vector3(cos(angle) * reach, sin(angle) * reach, 0.0), Vector3(reach * 0.38, 0.007, 0.006), Vector3(0.0, 0.0, rad_to_deg(angle) + 90.0), {"glow": 0.3}, 0)
	var thermos: Node3D = joint(_torso, Vector3(-0.35, 0.12, -0.08))
	tube(thermos, Color(0.1, 0.6, 0.45), Vector3.ZERO, 0.075, 0.075, 0.22)
	tube(thermos, STEEL, Vector3(0.0, 0.135, 0.0), 0.05, 0.06, 0.06)
	ball(_head, SKIN, Vector3(0.0, 0.23, 0.0), Vector3(0.53, 0.5, 0.49), {"dots": 26.0, "stripe": SKIN.darkened(0.15)})
	ball(_head, SKIN, Vector3(0.0, 0.06, 0.06), Vector3(0.45, 0.2, 0.38))
	_eyes = [eye(_head, Vector3(-0.115, 0.31, 0.215), 0.18)]
	_cross = joint(_head, Vector3(0.12, 0.3, 0.235))
	ball(_cross, SKIN.darkened(0.15), Vector3.ZERO, Vector3(0.13, 0.11, 0.06), {}, 1)
	box(_cross, BLACK, Vector3(0.0, -0.01, 0.032), Vector3(0.12, 0.022, 0.012), Vector3.ZERO, {}, 0)
	ball(_head, Color(0.95, 0.4, 0.42), Vector3(0.0, 0.2, 0.27), Vector3(0.14, 0.13, 0.13), {}, 1)
	_mouth = joint(_head, Vector3(0.0, 0.045, 0.245))
	ball(_mouth, BLACK, Vector3.ZERO, Vector3(0.13, 0.055, 0.05), {}, 0)
	for side: float in [-1.0, 1.0]:
		ball(_head, BLACK, Vector3(0.105 * side, 0.12, 0.26), Vector3(0.22, 0.095, 0.1), {"dots": 40.0, "stripe": BELT})
		ball(_head, BLACK, Vector3(0.215 * side, 0.075, 0.22), Vector3(0.095, 0.12, 0.08))
	_bubble = ball(_head, Color(0.7, 0.9, 1.0), Vector3(0.07, 0.15, 0.34), Vector3.ONE * 0.1, {"glow": 0.5}, 1)
	_hat = joint(_head, Vector3(0.0, 0.45, -0.02))
	_hat.rotation = Vector3(-0.06, 0.0, 0.07)
	tube(_hat, DARK, Vector3(0.0, 0.0, 0.0), 0.25, 0.25, 0.09)
	ball(_hat, UNIFORM, Vector3(0.0, 0.09, -0.02), Vector3(0.63, 0.2, 0.6))
	ball(_hat, BLACK, Vector3(0.0, -0.035, 0.255), Vector3(0.36, 0.045, 0.2))
	ball(_hat, GOLD, Vector3(0.0, 0.04, 0.26), Vector3(0.1, 0.12, 0.045), {"glow": 0.35}, 1)
	for i: int in 3:
		var letter: Node3D = joint(self, Vector3.ZERO)
		for part_entry: Array in [[Vector3(0.0, 0.05, 0.0), 0.0], [Vector3(0.0, -0.05, 0.0), 0.0], [Vector3.ZERO, 45.0]]:
			box(letter, WEB, part_entry[0], Vector3(0.12 if part_entry[1] == 0.0 else 0.14, 0.028, 0.025), Vector3(0.0, 0.0, part_entry[1]), {"glow": 0.7}, 1)
		_snores.append(letter)
	_rubble = swarm(8, ASPHALT.lightened(0.2), 0.07)


func _reset(_anim: String, t: float, _time: float) -> void:
	_slab.position = Vector3.ZERO
	_slab.rotation = Vector3.ZERO
	_belly.scale = Vector3(0.64, 0.44, 0.54) * (1.0 + 0.035 * sin(t * TAU))
	_cross.visible = true
	_mouth.scale = Vector3.ONE
	_bubble.visible = false
	for letter: Node3D in _snores:
		letter.visible = false
	hide_all(_rubble)


func _act(anim: String, t: float, time: float) -> void:
	_web.scale = Vector3.ONE * (1.0 + sin(t * TAU * 2.0) * 0.07)
	_web.rotation = Vector3(sin(t * TAU * 2.0) * 0.22, cos(t * TAU) * 0.2, 0.0)
	_club.rotation = Vector3(0.0, 0.0, sin(t * TAU) * 0.08 + 0.05)
	if anim == "idle":
		look(_eyes, 0.45 + 0.4 * swell(t, 0.55, 0.8), false, Vector2(sin(t * TAU) * 0.4, -0.3))
	elif anim == "doze":
		_doze(t)
	elif anim == "walk":
		var swing: float = sin(t * TAU)
		_body.position.y *= 0.4
		for i: int in _legs.size():
			_legs[i].rotation.x *= 0.45
		_slab.position = Vector3(0.0, 0.0, -0.07 * absf(cos(t * TAU)))
		_slab.rotation.y = swing * 0.12
		_club.rotation = Vector3(swing * 0.7, 0.0, 0.1)
		look(_eyes, 0.4, false)
		for i: int in 4:
			var life: float = fmod(t * 2.0 + i * 0.23, 1.0)
			_rubble[i].visible = true
			_rubble[i].position = Vector3((i - 1.5) * 0.2, 0.04 + sin(life * PI) * 0.08, -0.36 - life * 0.4)
			_rubble[i].scale = Vector3.ONE * 0.065 * (1.0 - life)
	elif anim == "dash":
		var fly: float = swell(t, 0.22, 0.77)
		_slab.position = _body.position * Vector3(1.0, 0.7, 1.0) + Vector3(0.0, 0.0, -fly * 0.12)
		_slab.rotation.x = fly * 0.45
		_club.rotation = Vector3(fly * 1.4, 0.0, 0.2)
		look(_eyes, 0.0, false)
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		_cross.visible = hit < 0.25
		_eyes_open(hit > 0.25)
		_club.rotation = Vector3(0.0, 0.0, 0.05 + hit * 1.6)
		_mouth.scale = Vector3.ONE * (1.0 + hit)
		spray(_rubble, Vector3(0.0, 0.2, 0.1), 0.9, t * 1.5, 0.075)
	elif anim == "death":
		_club.rotation = Vector3(0.0, 0.0, ease_out(time / 0.8) * 1.8)
		spray(_rubble, Vector3(0.0, 0.2, -0.4), 0.8, (time - 0.85) / 0.7, 0.085)
		_slab.rotation.x = -swell(time, 0.4, 1.0) * 0.35
		if time > 1.5:
			for i: int in _snores.size():
				_float_letter(i, fmod((time - 1.5) / 1.3 + i * 0.33, 1.0), Vector3(0.0, 0.5, -0.9))
	if anim != "hurt" or t > 0.75:
		_eyes_open(false)


func _eyes_open(both: bool) -> void:
	_cross.visible = not both


func _float_letter(index: int, life: float, from: Vector3) -> void:
	_snores[index].visible = true
	_snores[index].position = from + Vector3(life * 0.45 + sin(life * 9.0) * 0.05, life * 0.65, 0.0)
	_snores[index].scale = Vector3.ONE * (0.45 + life * 0.8) * (1.0 - pow(life, 5.0))


func _doze(t: float) -> void:
	var sink: float = ease_out(t / 0.5) * (1.0 - gate(0.7, t))
	var bob: float = sin(clampf((t - 0.3) / 0.4, 0.0, 1.0) * PI * 4.0) * gate(0.3, t) * (1.0 - gate(0.7, t))
	var jolt: float = swell(t, 0.7, 0.86)
	_head.rotation = Vector3(0.48 * sink + bob * 0.09 - jolt * 0.35, 0.0, 0.18 * sink)
	_torso.rotation = Vector3(_stoop + 0.16 * sink - jolt * 0.18, 0.0, 0.08 * sink)
	_body.position.y = jolt * 0.14
	_slab.position.y = jolt * 0.08
	look(_eyes, minf(0.45 + sink, 1.0) if jolt <= 0.0 else 0.0, false)
	if jolt > 0.05:
		for entry: Dictionary in _eyes:
			var open: Node3D = entry["open"]
			open.scale = Vector3.ONE * (1.0 + jolt * 0.4)
		_cross.visible = false
		_mouth.scale = Vector3.ONE * (1.0 + jolt * 1.4)
		for i: int in _arms.size():
			_arms[i].rotation = _arm_rest[i] + Vector3(-jolt * 0.7, 0.0, side_of(i) * jolt * 0.9)
	_bubble.visible = t > 0.28 and t < 0.7
	_bubble.scale = Vector3.ONE * (0.05 + 0.13 * absf(sin(t * TAU * 3.0)))
	if t > 0.34 and t < 0.72:
		for i: int in _snores.size():
			var life: float = (t - 0.34) * 4.0 - i * 0.35
			if life > 0.0 and life < 1.0:
				_float_letter(i, life, Vector3(0.28, 1.28, 0.2))
