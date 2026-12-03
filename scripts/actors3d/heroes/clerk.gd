extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.94, 0.68, 0.54)
const SHIRT: Color = Color(0.9, 0.9, 0.88)
const SWEAT: Color = Color(0.82, 0.78, 0.35)
const TIE: Color = Color(0.95, 0.04, 0.14)
const HAIR: Color = Color(0.27, 0.15, 0.08)
const PANTS: Color = Color(0.24, 0.24, 0.32)
const SHOE: Color = Color(0.1, 0.08, 0.08)
const BADGE: Color = Color(0.3, 0.98, 0.2)
const FRAME: Color = Color(0.06, 0.05, 0.07)
const BLOOD: Color = Color(0.85, 0.03, 0.08)
const MUG: Color = Color(0.15, 0.4, 0.9)
const COFFEE: Color = Color(0.25, 0.12, 0.05)
const MAGGOT: Color = Color(0.96, 0.92, 0.72)
const STEEL: Color = Color(0.72, 0.74, 0.8)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "sip", "title": "ИЗ КРУЖКИ", "length": 3.0},
	{"id": "staple", "title": "СТЕПЛЕР", "length": 2.4},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.9},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _tie: Node3D
var _mug: Node3D
var _stapler: Node3D
var _nerve: Node3D
var _maggots: Array[MeshInstance3D] = []
var _flies: Array[MeshInstance3D] = []
var _blood: Array[MeshInstance3D] = []
var _splash: Array[MeshInstance3D] = []


func _dress() -> void:
	_arm_rest = [Vector3(-0.08, 0.0, 0.0), Vector3(-0.5, 0.0, 0.0)]
	_stoop = 0.14
	_shoulder = Vector2(0.23, 0.43)
	make_legs(PANTS, SHOE, 0.07, Vector3(0.18, 0.11, 0.29))
	tube(_torso, SHIRT, Vector3(0.0, 0.25, 0.0), 0.19, 0.27, 0.52)
	ball(_torso, SHIRT, Vector3(0.0, 0.47, -0.01), Vector3(0.44, 0.2, 0.34))
	tube(_torso, PANTS, Vector3(0.0, 0.02, 0.0), 0.275, 0.27, 0.09)
	for side: float in [-1.0, 1.0]:
		ball(_torso, SWEAT, Vector3(0.2 * side, 0.34, 0.1), Vector3(0.11, 0.17, 0.1), {}, 0)
		box(_torso, SHIRT, Vector3(0.075 * side, 0.52, 0.17), Vector3(0.12, 0.05, 0.09), Vector3(18.0, 0.0, 28.0 * side), {}, 1)
	_tie = joint(_torso, Vector3(0.0, 0.52, 0.2))
	ball(_tie, TIE, Vector3.ZERO, Vector3(0.1, 0.08, 0.07))
	box(_tie, TIE, Vector3(0.0, -0.14, 0.04), Vector3(0.09, 0.24, 0.03), Vector3(-10.0, 0.0, 0.0))
	tube(_tie, TIE, Vector3(0.0, -0.3, 0.07), 0.065, 0.0, 0.1, {}, Vector3(-10.0, 0.0, 0.0), 1)
	box(_torso, BADGE, Vector3(-0.15, 0.29, 0.245), Vector3(0.11, 0.08, 0.025), Vector3(-8.0, -26.0, 9.0), {}, 1)
	box(_torso, BLACK, Vector3(-0.15, 0.3, 0.263), Vector3(0.07, 0.012, 0.01), Vector3(-8.0, -26.0, 9.0), {}, 0)
	make_arms(SHIRT, SKIN, 0.065, 0.13)
	_mug = joint(_arms[1], Vector3(0.17, -0.27, 0.13))
	tube(_mug, MUG, Vector3.ZERO, 0.085, 0.075, 0.16)
	tube(_mug, COFFEE, Vector3(0.0, 0.082, 0.0), 0.07, 0.07, 0.012, {}, Vector3.ZERO, 0)
	box(_mug, MUG, Vector3(0.11, 0.0, 0.0), Vector3(0.05, 0.09, 0.04))
	for i: int in 4:
		_maggots.append(capsule(_mug, MAGGOT, Vector3(cos(i * 1.9) * 0.04, 0.1, sin(i * 1.9) * 0.04), 0.017, 0.07))
	ball(_head, SKIN, Vector3(0.0, 0.24, 0.0), Vector3(0.52, 0.56, 0.48), {"dots": 30.0, "stripe": SKIN.darkened(0.14)})
	_eyes = [eye(_head, Vector3(-0.12, 0.3, 0.21), 0.17), eye(_head, Vector3(0.13, 0.29, 0.215), 0.14)]
	for entry: Array in [[-0.12, 0.3, 0.125], [0.13, 0.29, 0.11]]:
		var rim: TorusMesh = TorusMesh.new()
		rim.inner_radius = entry[2] - 0.022
		rim.outer_radius = entry[2]
		rim.rings = 20
		rim.ring_segments = 8
		part(_head, rim, paint(FRAME, {}, 0), Vector3(entry[0], entry[1], 0.3), Vector3.ONE, Vector3(90.0, 0.0, 0.0))
		ball(_head, SKIN.darkened(0.5), Vector3(entry[0], entry[1] - 0.11, 0.215), Vector3(0.16, 0.05, 0.06), {}, 0)
	box(_head, FRAME, Vector3(0.005, 0.31, 0.31), Vector3(0.05, 0.018, 0.015), Vector3.ZERO, {}, 0)
	box(_head, WHITE, Vector3(-0.15, 0.34, 0.36), Vector3(0.012, 0.13, 0.008), Vector3(0.0, 0.0, 40.0), {}, 0)
	_nerve = joint(_head, Vector3(0.21, 0.24, 0.24))
	capsule(_nerve, BLOOD, Vector3(0.025, -0.07, 0.02), 0.014, 0.16, {}, Vector3(-14.0, 0.0, 18.0))
	ball(_nerve, WHITE, Vector3(0.055, -0.16, 0.05), Vector3.ONE * 0.1)
	ball(_nerve, BLACK, Vector3(0.062, -0.165, 0.095), Vector3.ONE * 0.04, {}, 0)
	ball(_head, SKIN.darkened(0.16), Vector3(0.0, 0.2, 0.25), Vector3(0.09, 0.11, 0.09), {}, 1)
	box(_head, SKIN.darkened(0.55), Vector3(0.0, 0.09, 0.215), Vector3(0.2, 0.022, 0.03), Vector3(0.0, 0.0, -4.0), {}, 0)
	for i: int in 4:
		box(_head, STEEL, Vector3(-0.075 + i * 0.05, 0.09 - i * 0.002, 0.236), Vector3(0.012, 0.062, 0.012), Vector3(0.0, 0.0, 12.0), {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.42, -0.02))
	_hat_flies = false
	ball(_hat, HAIR, Vector3(0.0, 0.05, -0.03), Vector3(0.56, 0.24, 0.52), {"dots": 34.0, "stripe": HAIR.darkened(0.45)})
	ball(_hat, HAIR, Vector3(0.0, -0.1, -0.15), Vector3(0.52, 0.34, 0.28), {"dots": 34.0, "stripe": HAIR.darkened(0.45)}, 1)
	for i: int in 6:
		tube(_hat, HAIR, Vector3(-0.19 + i * 0.075, 0.1, 0.19 - absf(i - 2.5) * 0.015), 0.0, 0.04, 0.12, {}, Vector3(78.0, 0.0, (i - 2.5) * 14.0), 1)
	_stapler = joint(_head, Vector3(0.17, 0.49, -0.02))
	_stapler.rotation = Vector3(0.0, 0.3, -0.45)
	box(_stapler, TIE.darkened(0.15), Vector3(0.0, 0.1, 0.0), Vector3(0.27, 0.07, 0.1))
	box(_stapler, STEEL, Vector3(0.0, 0.025, 0.0), Vector3(0.25, 0.035, 0.085))
	ball(_stapler, BLOOD, Vector3(-0.02, -0.01, 0.01), Vector3(0.18, 0.06, 0.14), {}, 0)
	_blood = swarm(4, BLOOD, 0.032, {"glow": 0.25})
	_flies = swarm(3, BLACK, 0.055)
	for fly: MeshInstance3D in _flies:
		ball(fly, WHITE, Vector3(0.0, 0.45, -0.1), Vector3(0.9, 0.16, 0.45), {}, 0)
	_splash = swarm(7, COFFEE.lightened(0.2), 0.05)


func _reset(anim: String, t: float, _time: float) -> void:
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.0)
	_mug.position = Vector3(0.17, -0.27, 0.13)
	_mug.visible = true
	_stapler.position = Vector3(0.17, 0.49, -0.02)
	_tie.rotation = Vector3(0.0, 0.0, sin(t * TAU) * 0.1)
	hide_all(_splash)


func _act(anim: String, t: float, _time: float) -> void:
	if anim == "sip":
		_sip(t)
	elif anim == "staple":
		_staple(t)
	elif anim == "walk":
		_arms[1].rotation = Vector3(-0.7 + sin(t * TAU) * 0.12, 0.0, 0.1)
		_tie.rotation = Vector3(-absf(sin(t * TAU)) * 0.5, 0.0, sin(t * TAU) * 0.35)
		spray(_splash, Vector3(0.38, 0.72, 0.4), 0.2, fmod(t * 2.0, 1.0), 0.035)
	elif anim == "dash":
		_tie.rotation.x = -swell(t, 0.22, 0.77) * 1.3
		spray(_splash, Vector3(0.34, 0.75, 0.2), 0.6, clampf((t - 0.25) / 0.6, 0.0, 1.0), 0.05)
	elif anim == "hurt":
		_tie.rotation.x = -(1.0 - ease_out(t)) * 1.5
		spray(_splash, Vector3(0.3, 0.8, 0.3), 0.9, t * 1.4, 0.055)
	upright(_mug, 1, 0.0, 0.0)
	if anim == "sip":
		var tilt: float = window(t, 0.16, 0.72)
		upright(_mug, 1, -1.05 * tilt, 0.0)
	_mug.visible = anim != "death"
	var swing: float = sin(t * TAU * 2.0)
	_nerve.rotation = Vector3(swing * 0.16, 0.0, cos(t * TAU * 3.0) * 0.2)
	if anim == "hurt" or anim == "dash":
		_nerve.rotation = Vector3(-1.2 * swell(t, 0.0, 0.9), 0.0, sin(t * 30.0) * 0.7 * (1.0 - t))
	for i: int in _maggots.size():
		_maggots[i].rotation = Vector3(sin(t * TAU * 3.0 + i * 2.0) * 0.8, 0.0, cos(t * TAU * 2.0 + i) * 0.8)
	var mouth: Vector3 = Vector3(0.0, 0.93, 0.3) + _body.position
	drips(_blood, [mouth + Vector3(-0.07, 0.0, 0.0), mouth + Vector3(0.06, -0.01, 0.0)], 0.35, t, 0.028)
	flies(_flies, Vector3(0.42, 0.95, 0.3) + _body.position, 0.2, t)
	if anim == "death" or anim == "dash":
		hide_all(_blood)
		hide_all(_flies)


func _sip(t: float) -> void:
	var lift: float = window(t, 0.1, 0.74)
	var gulp: float = sin(clampf((t - 0.32) / 0.4, 0.0, 1.0) * PI * 5.0) * gate(0.32, t) * (1.0 - gate(0.72, t))
	_arms[1].rotation = Vector3(-0.5 - 1.5 * lift, -0.85 * lift, -0.2 * lift)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y + 0.1 * lift, 0.14 * lift)
	_head.rotation = Vector3(-0.28 * lift, 0.0, 0.05 * gulp)
	_torso.scale = Vector3(1.0 + 0.05 * gulp, 1.0, 1.0 + 0.06 * gulp)
	look(_eyes, 0.75 if lift > 0.8 else 0.0, false)
	if t > 0.8:
		var wipe: float = swell(t, 0.8, 1.0)
		_head.rotation = Vector3(0.12 * wipe, sin(t * 70.0) * 0.18 * wipe, 0.0)
		spray(_splash, Vector3(0.0, 0.95, 0.4), 0.6, (t - 0.8) / 0.2, 0.035)


func _staple(t: float) -> void:
	var lift: float = window(t, 0.06, 0.8)
	var press: float = swell(t, 0.3, 0.45) + swell(t, 0.52, 0.67)
	_arms[0].rotation = Vector3(-2.75 * lift, 0.0, 0.5 * lift - press * 0.12)
	_head.rotation = Vector3(0.1 * lift, 0.0, -0.18 * lift - press * 0.1)
	_head.scale = Vector3(1.0 + press * 0.06, 1.0 - press * 0.1, 1.0)
	_stapler.position = Vector3(0.17, 0.49 - press * 0.07, -0.02)
	look(_eyes, 0.7 * press, false, Vector2(0.0, 0.8 * lift))
	if press > 0.25:
		spray(_splash, Vector3(0.18, 1.35, 0.1), 0.7, 1.0 - press * 0.8, 0.045)
		for piece: MeshInstance3D in _splash:
			piece.material_override = paint(BLOOD, {"glow": 0.25}, 0)
	else:
		for piece: MeshInstance3D in _splash:
			piece.material_override = paint(COFFEE.lightened(0.2))
