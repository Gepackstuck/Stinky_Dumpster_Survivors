extends "res://scripts/actors3d/humanoid.gd"

const YELLOW: Color = Color(1.0, 0.92, 0.04)
const DENIM: Color = Color(0.13, 0.17, 0.9)
const STEEL: Color = Color(0.57, 0.6, 0.7)
const GLOVE: Color = Color(0.08, 0.07, 0.09)
const IRIS: Color = Color(1.0, 0.03, 0.1)
const MAW: Color = Color(0.18, 0.01, 0.08)
const TOOTH: Color = Color(0.96, 0.93, 0.85)
const TONGUE: Color = Color(1.0, 0.1, 0.8)
const FOAM: Color = Color(0.95, 0.98, 1.0)
const BUCKLE: Color = Color(0.85, 0.82, 0.7)
const POOP: Color = Color(0.45, 0.24, 0.06)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "БЕГАЕТ", "length": 0.6},
	{"id": "wrench", "title": "КИДАЕТ КЛЮЧИ", "length": 1.0, "turn": 14.0},
	{"id": "poop", "title": "ШВЫРЯЕТ ГОВНО", "length": 1.1, "turn": 14.0},
	{"id": "rage", "title": "ПСИХУЕТ", "length": 0.6},
	{"id": "whirl", "title": "ВЕРТУШКА", "length": 1.2},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _eye_holder: Node3D
var _mouth: Node3D
var _wrench: Node3D
var _lump: MeshInstance3D
var _straps: Array[Node3D] = []
var _shots: Array[Node3D] = []
var _foam: Array[MeshInstance3D] = []
var _steam: Array[MeshInstance3D] = []
var _splash: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.04
	_hip = 0.28
	_spread = 0.16
	_shoulder = Vector2(0.38, 0.4)
	_neck = Vector3(0.0, 0.56, 0.0)
	_arm_rest = [Vector3(0.0, 0.0, -0.25), Vector3(-0.3, 0.0, 0.7)]
	_pool_color = POOP
	_hat_flies = false
	make_legs(DENIM, GLOVE, 0.095, Vector3(0.28, 0.14, 0.38))
	tube(_torso, DENIM, Vector3(0.0, 0.22, 0.0), 0.4, 0.37, 0.42)
	ball(_torso, DENIM, Vector3(0.0, 0.03, 0.0), Vector3(0.74, 0.2, 0.72))
	tube(_torso, YELLOW, Vector3(0.0, 0.52, 0.0), 0.39, 0.4, 0.2, {}, Vector3.ZERO, 1)
	box(_torso, DENIM, Vector3(0.0, 0.48, 0.38), Vector3(0.4, 0.17, 0.05), Vector3.ZERO, {}, 1)
	box(_torso, DENIM.darkened(0.35), Vector3(0.0, 0.24, 0.395), Vector3(0.22, 0.15, 0.025), Vector3.ZERO, {}, 1)
	for side: float in [-1.0, 1.0]:
		box(_torso, DENIM, Vector3(0.27 * side, 0.56, 0.3), Vector3(0.08, 0.22, 0.05), Vector3(0.0, 38.0 * side, 28.0 * side), {}, 1)
		ball(_torso, STEEL, Vector3(0.19 * side, 0.52, 0.41), Vector3.ONE * 0.07, {}, 1)
		var link: Node3D = joint(_torso, Vector3(0.38 * side, 0.3, 0.0))
		for i: int in 4:
			box(link, BUCKLE.darkened(0.1 * i), Vector3(0.06 * side, -0.02, 0.0), Vector3(0.14, 0.06, 0.1), Vector3.ZERO, {}, 1)
			_straps.append(link)
			link = joint(link, Vector3(0.12 * side, -0.045, 0.0))
		box(link, STEEL, Vector3(0.03 * side, 0.0, 0.0), Vector3(0.08, 0.1, 0.12))
	make_arms(YELLOW, GLOVE, 0.072, 0.2)
	_wrench = _tool(_arms[1], Vector3(0.18, -0.31, 0.12))
	tube(_head, YELLOW, Vector3(0.0, 0.14, 0.0), 0.39, 0.39, 0.4)
	ball(_head, YELLOW, Vector3(0.0, 0.33, 0.0), Vector3(0.78, 0.56, 0.76))
	tube(_head, GLOVE, Vector3(0.0, 0.28, 0.0), 0.398, 0.398, 0.09, {}, Vector3.ZERO, 0)
	_eye_holder = joint(_head, Vector3(0.0, 0.28, 0.37))
	var rim: TorusMesh = TorusMesh.new()
	rim.inner_radius = 0.17
	rim.outer_radius = 0.25
	part(_eye_holder, rim, paint(STEEL), Vector3(0.0, 0.0, 0.04), Vector3.ONE, Vector3(90.0, 0.0, 0.0))
	_eyes = [eye(_eye_holder, Vector3.ZERO, 0.34)]
	var pupil: MeshInstance3D = _eyes[0]["pupil"]
	pupil.material_override = paint(IRIS, {"glow": 0.7}, 1)
	_mouth = joint(_head, Vector3(0.0, -0.01, 0.36))
	ball(_mouth, MAW, Vector3.ZERO, Vector3(0.38, 0.15, 0.1), {}, 1)
	for i: int in 6:
		tube(_mouth, TOOTH, Vector3(-0.13 + i * 0.052, 0.038 - absf(i - 2.5) * 0.004, 0.045), 0.027, 0.0, 0.07, {}, Vector3.ZERO, 0)
	ball(_mouth, TONGUE, Vector3(0.03, -0.045, 0.045), Vector3(0.18, 0.06, 0.07), {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.6, 0.0))
	for i: int in 5:
		tube(_hat, GLOVE, Vector3((i - 2) * 0.05, 0.07, 0.0), 0.006, 0.012, 0.19, {}, Vector3(sin(i * 2.0) * 22.0, 0.0, (i - 2) * -20.0), 0)
	_lump = ball(self, POOP, Vector3.ZERO, Vector3.ONE * 0.28, {"dots": 14.0, "stripe": POOP.darkened(0.4)})
	for i: int in 8:
		var shot: Node3D = joint(self, Vector3.ZERO)
		_tool(shot, Vector3.ZERO)
		_shots.append(shot)
	_foam = swarm(4, FOAM, 0.05)
	_steam = swarm(8, WHITE, 0.1)
	_splash = swarm(10, POOP, 0.1)


func _tool(at: Node3D, where: Vector3) -> Node3D:
	var holder: Node3D = joint(at, where)
	tube(holder, STEEL, Vector3(0.0, 0.12, 0.0), 0.035, 0.035, 0.34)
	for end: float in [-0.06, 0.31]:
		var claw: TorusMesh = TorusMesh.new()
		claw.inner_radius = 0.032
		claw.outer_radius = 0.085
		claw.rings = 12
		claw.ring_segments = 6
		part(holder, claw, paint(STEEL), Vector3(0.0, end, 0.0), Vector3.ONE, Vector3(90.0, 0.0, 0.0))
	return holder


func _reset(_anim: String, _t: float, _time: float) -> void:
	_wrench.visible = true
	_lump.visible = false
	_mouth.scale = Vector3.ONE
	_eye_holder.scale = Vector3.ONE
	for shot: Node3D in _shots:
		shot.visible = false
	hide_all(_steam)
	hide_all(_splash)


func _act(anim: String, t: float, time: float) -> void:
	var whip: float = 0.18
	var twitch: float = gate(0.75, fmod(t * 3.0, 1.0))
	_eye_holder.scale = Vector3.ONE * (1.0 + twitch * 0.09)
	look(_eyes, blink(time, 1.3), false, Vector2(sin(floor(t * 11.0) * 4.7), cos(floor(t * 9.0) * 3.1)) * 0.6)
	upright(_wrench, 1, 0.2, -0.25)
	if anim == "walk":
		whip = 0.4
		_arms[1].rotation = Vector3(-2.4 + sin(t * TAU) * 0.4, 0.0, 0.5)
	elif anim == "wrench":
		var wind: float = ease_out(t / 0.42) * (1.0 - gate(0.45, t))
		var out: float = (1.0 - ease_out((t - 0.65) / 0.3)) * gate(0.45, t)
		_arms[1].rotation = _arm_rest[1].lerp(Vector3(-3.1, 0.0, 0.5), wind).lerp(Vector3(-1.2, -0.5, -0.2), out)
		_torso.rotation = Vector3(-wind * 0.2 + out * 0.3, wind * 0.6 - out * 0.4, 0.0)
		_wrench.visible = t < 0.47 or t > 0.85
		var flight: float = (t - 0.47) / 0.4
		for i: int in 3:
			_shots[i].visible = flight > 0.0 and flight < 1.0
			var angle: float = (i - 1) * 0.5
			_shots[i].position = Vector3(sin(angle) * flight * 1.6, 0.8, 0.4 + cos(angle) * flight * 1.4)
			_shots[i].rotation = Vector3(PI * 0.5, 0.0, flight * 17.0 + i)
	elif anim == "poop":
		var dig: float = window(t, 0.02, 0.28, 0.14)
		var wind: float = ease_out((t - 0.3) / 0.18) * (1.0 - gate(0.55, t))
		var out: float = (1.0 - ease_out((t - 0.7) / 0.28)) * gate(0.55, t)
		_arms[0].rotation = _arm_rest[0].lerp(Vector3(1.1, 0.0, 0.2), dig).lerp(Vector3(-3.0, 0.0, -0.45), wind).lerp(Vector3(-1.2, 0.5, 0.2), out)
		_torso.rotation = Vector3(dig * 0.3 - wind * 0.2 + out * 0.3, -dig * 0.5 - wind * 0.5 + out * 0.4, 0.0)
		var flight: float = (t - 0.57) / 0.38
		_lump.visible = t > 0.28 and flight < 1.0
		var hand: Vector3 = global_transform.affine_inverse() * (_arms[0].global_transform * Vector3(-0.15, -0.34, 0.1))
		_lump.position = hand if flight <= 0.0 else Vector3(-0.3 + flight * 0.3, 1.15 + sin(flight * PI) * 0.65 - flight * 0.9, 0.2 + flight * 1.5)
		spray(_splash, Vector3(0.0, 0.2, 1.7), 0.6, (t - 0.94) / 0.06, 0.11)
		_mouth.scale = Vector3(1.0 + out * 0.2, 1.0 + out * 0.6, 1.0)
	elif anim == "rage":
		_walk(t)
		whip = 0.8
		_body.position.x += sin(t * TAU * 8.0) * 0.045
		_head.rotation.z = sin(t * TAU * 5.0) * 0.18
		_mouth.scale = Vector3(1.15, 1.7, 1.0)
		_eye_holder.scale = Vector3.ONE * (1.15 + 0.1 * sin(t * TAU * 6.0))
		for i: int in _arms.size():
			_arms[i].rotation = Vector3(-2.6 + sin(t * TAU * 3.0 + i * PI) * 0.8, 0.0, side_of(i) * 0.8)
		fume(_steam, Vector3(0.0, 1.35, 0.0), 0.4, t)
	elif anim == "whirl":
		var live: float = window(t, 0.06, 0.82, 0.14)
		var spin: float = ease_out((t - 0.1) / 0.8) * TAU * 4.0
		_body.rotation.y = spin * (1.0 - gate(0.97, t))
		_body.position.y = live * 0.1
		for i: int in _arms.size():
			_arms[i].rotation = _arm_rest[i].lerp(Vector3(0.0, 0.0, side_of(i) * 1.6), live)
		whip = 0.2
		for i: int in _straps.size():
			_straps[i].rotation.z = (-1.0 if i < 4 else 1.0) * -live * 0.25
		var burst: float = (t - 0.5) / 0.42
		for i: int in _shots.size():
			var angle: float = TAU * i / _shots.size()
			_shots[i].visible = burst > 0.0 and burst < 1.0
			_shots[i].position = Vector3(cos(angle) * (0.4 + burst * 1.5), 0.7, sin(angle) * (0.4 + burst * 1.3))
			_shots[i].rotation = Vector3(PI * 0.5, 0.0, burst * 15.0 + i)
		_mouth.scale = Vector3.ONE * (1.0 + live * 0.6)
	elif anim == "hurt":
		whip = 0.9 * (1.0 - t)
		_eye_holder.scale = Vector3.ONE * (1.0 + (1.0 - ease_out(t)) * 0.45)
		_mouth.scale = Vector3.ONE * (1.0 + (1.0 - ease_out(t)))
	elif anim == "death":
		whip = 0.5 * clampf(2.0 - time, 0.0, 1.0)
		var pop: float = clampf((time - 1.1) / 0.9, 0.0, 1.0)
		_eye_holder.scale = Vector3.ONE * (1.0 + swell(time, 0.8, 1.15) * 0.6)
		_wrench.basis = Basis(Vector3.BACK, ease_out(time / 0.8) * 1.7)
		spray(_splash, Vector3(0.0, 0.4, -0.7), 1.0, pop, 0.15)
		for entry: Dictionary in _eyes:
			var pupil_dead: Node3D = entry["dead"]
			pupil_dead.visible = time > 0.3
	for i: int in _straps.size():
		if anim != "whirl":
			_straps[i].rotation = Vector3(sin(t * TAU * 2.0 + i) * whip, 0.0, cos(t * TAU * 3.0 + i * 1.3) * whip)
	if anim != "death":
		var lip: Vector3 = _body.position + Vector3(0.0, 0.78, 0.45)
		drips(_foam, [lip + Vector3(-0.15, 0.0, 0.0), lip + Vector3(0.16, 0.01, 0.0)], 0.4, t * 2.0, 0.055)
	else:
		hide_all(_foam)
