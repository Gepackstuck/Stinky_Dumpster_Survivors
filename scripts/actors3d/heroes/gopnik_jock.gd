extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.94, 0.66, 0.49)
const JACKET: Color = Color(0.11, 0.16, 0.93)
const STRIPE: Color = Color(0.94, 0.94, 0.92)
const CAP: Color = Color(0.57, 0.57, 0.63)
const PANTS: Color = Color(0.14, 0.14, 0.22)
const SHOE: Color = Color(0.1, 0.07, 0.07)
const GOLD: Color = Color(1.0, 0.8, 0.08)
const VEIN: Color = Color(0.45, 0.2, 0.75)
const INKED: Color = Color(0.1, 0.24, 0.5)
const IRON: Color = Color(0.13, 0.12, 0.17)
const SOCKET: Color = Color(0.9, 0.1, 0.12)
const SEED: Color = Color(0.17, 0.13, 0.1)
const SWEAT: Color = Color(0.6, 0.85, 1.0)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.2},
	{"id": "press", "title": "ЖИМ ГИРИ", "length": 3.0},
	{"id": "walk", "title": "ХОДЬБА", "length": 1.0},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _bell: Node3D
var _veins: Array[MeshInstance3D] = []
var _elbows: Array[Node3D] = []
var _mouth: Node3D
var _seeds: Array[MeshInstance3D] = []
var _sweat: Array[MeshInstance3D] = []
var _dust: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.1
	_hip = 0.27
	_spread = 0.12
	_shoulder = Vector2(0.38, 0.48)
	_neck = Vector3(0.0, 0.6, 0.07)
	_arm_rest = [Vector3(0.0, 0.0, -0.05), Vector3(-0.05, 0.0, 0.05)]
	make_legs(PANTS, SHOE, 0.06, Vector3(0.17, 0.1, 0.34))
	for i: int in _legs.size():
		tube(_legs[i], SHOE, Vector3(0.0, -0.23, 0.27), 0.0, 0.05, 0.12, {}, Vector3(90.0, 0.0, 0.0), 1)
		box(_legs[i], STRIPE, Vector3(0.062 * side_of(i), -0.09, 0.0), Vector3(0.012, 0.18, 0.035), Vector3.ZERO, {}, 0)
	tube(_torso, JACKET, Vector3(0.0, 0.27, 0.0), 0.35, 0.21, 0.5)
	ball(_torso, JACKET, Vector3(0.0, 0.48, -0.02), Vector3(0.84, 0.34, 0.52))
	box(_torso, STRIPE, Vector3(0.0, 0.3, 0.29), Vector3(0.022, 0.42, 0.02), Vector3(13.0, 0.0, 0.0), {}, 0)
	for i: int in 9:
		var angle: float = -1.35 + i * 0.34
		ball(_torso, GOLD, Vector3(sin(angle) * 0.18, 0.55 - cos(angle) * 0.14, cos(angle) * 0.07 + 0.26), Vector3.ONE * 0.05, {"glow": 0.2}, 1)
	box(_torso, PANTS.lightened(0.15), Vector3(0.22, 0.08, 0.19), Vector3(0.13, 0.11, 0.06), Vector3(0.0, 40.0, 0.0), {}, 1)
	for i: int in 2:
		var side: float = side_of(i)
		var arm: Node3D = joint(_torso, Vector3(_shoulder.x * side, _shoulder.y, 0.0))
		ball(arm, JACKET, Vector3(0.03 * side, 0.0, 0.0), Vector3(0.38, 0.35, 0.36))
		for line: int in 2:
			box(arm, STRIPE, Vector3(0.2 * side, 0.06 - line * 0.075, 0.0), Vector3(0.03, 0.03, 0.2), Vector3(0.0, 0.0, -25.0 * side), {}, 0)
		capsule(arm, SKIN, Vector3(0.11 * side, -0.15, 0.0), 0.115, 0.35, {}, Vector3(0.0, 0.0, 36.0 * side))
		var elbow: Node3D = joint(arm, Vector3(0.2 * side, -0.27, 0.0))
		ball(elbow, SKIN, Vector3(0.035 * side, -0.11, 0.035), Vector3(0.31, 0.37, 0.29))
		ball(elbow, SKIN, Vector3(0.06 * side, -0.31, 0.085), Vector3(0.27, 0.22, 0.25))
		for knuckle: int in 3:
			ball(elbow, SKIN.darkened(0.12), Vector3(0.06 * side + (knuckle - 1) * 0.07, -0.33, 0.205), Vector3.ONE * 0.065, {}, 1)
		for line: int in 3:
			_veins.append(capsule(elbow, VEIN, Vector3(0.035 * side + (line - 1) * 0.07, -0.08 - absf(line - 1.0) * 0.04, 0.178 - absf(line - 1.0) * 0.02), 0.014, 0.17, {}, Vector3(0.0, 0.0, (line - 1) * 32.0)))
		for mark: int in 3:
			box(elbow, INKED, Vector3(0.18 * side, -0.07 - mark * 0.05, 0.065), Vector3(0.014, 0.022, 0.095 - 0.025 * (mark % 2)), Vector3(0.0, 0.0, 0.0), {}, 0)
		_arms.append(arm)
		_elbows.append(elbow)
	_bell = joint(_elbows[1], Vector3(0.09, -0.5, 0.12))
	ball(_bell, IRON, Vector3.ZERO, Vector3(0.38, 0.36, 0.34))
	ball(_bell, IRON.lightened(0.12), Vector3(0.0, -0.14, 0.04), Vector3(0.22, 0.14, 0.2), {}, 1)
	var handle: TorusMesh = TorusMesh.new()
	handle.inner_radius = 0.08
	handle.outer_radius = 0.125
	part(_bell, handle, paint(IRON.lightened(0.2)), Vector3(0.0, 0.19, 0.0), Vector3.ONE, Vector3(90.0, 0.0, 0.0))
	for side: float in [-1.0, 1.0]:
		ball(_bell, BLACK, Vector3(0.068 * side, 0.025, 0.15), Vector3(0.1, 0.11, 0.05), {}, 0)
		ball(_bell, SOCKET, Vector3(0.068 * side, 0.022, 0.172), Vector3.ONE * 0.03, {"glow": 0.9}, 0)
	ball(_bell, BLACK, Vector3(0.0, -0.05, 0.168), Vector3(0.038, 0.048, 0.025), {}, 0)
	for i: int in 5:
		box(_bell, STRIPE, Vector3(-0.07 + i * 0.035, -0.115, 0.155 - absf(i - 2.0) * 0.01), Vector3(0.025, 0.045, 0.018), Vector3.ZERO, {}, 0)
	ball(_head, SKIN, Vector3(0.0, 0.16, 0.0), Vector3(0.38, 0.38, 0.36))
	_eyes = [eye(_head, Vector3(-0.08, 0.2, 0.16), 0.13), eye(_head, Vector3(0.09, 0.19, 0.165), 0.095)]
	for side: float in [-1.0, 1.0]:
		box(_head, BLACK, Vector3(0.085 * side, 0.275, 0.18), Vector3(0.12, 0.034, 0.045), Vector3(0.0, 0.0, 14.0 * side), {}, 0)
		ball(_head, SKIN.darkened(0.2), Vector3(0.19 * side, 0.15, -0.02), Vector3(0.08, 0.11, 0.08))
	ball(_head, SKIN.darkened(0.14), Vector3(0.0, 0.12, 0.19), Vector3(0.085, 0.075, 0.085), {}, 1)
	_mouth = joint(_head, Vector3(0.0, 0.045, 0.16))
	ball(_mouth, BLACK, Vector3.ZERO, Vector3(0.16, 0.06, 0.05), {}, 0)
	box(_mouth, GOLD, Vector3(0.025, 0.014, 0.025), Vector3(0.035, 0.036, 0.016), Vector3.ZERO, {"glow": 0.7}, 0)
	box(_mouth, WHITE, Vector3(-0.025, 0.014, 0.025), Vector3(0.033, 0.03, 0.016), Vector3.ZERO, {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.31, -0.01))
	_hat.rotation = Vector3(0.04, 0.0, -0.06)
	ball(_hat, CAP, Vector3(0.0, 0.045, -0.01), Vector3(0.46, 0.18, 0.44), {"stripes": 8.0, "stripe": CAP.darkened(0.28)})
	ball(_hat, CAP.darkened(0.2), Vector3(0.0, 0.0, 0.2), Vector3(0.32, 0.05, 0.18))
	ball(_hat, CAP.darkened(0.45), Vector3(0.0, 0.14, -0.01), Vector3.ONE * 0.065, {}, 1)
	_seeds = swarm(7, SEED, 0.04)
	_sweat = swarm(5, SWEAT, 0.05, {"glow": 0.3})
	_dust = swarm(10, CAP.lightened(0.15), 0.1)


func _reset(_anim: String, _t: float, _time: float) -> void:
	for i: int in _elbows.size():
		_elbows[i].rotation = Vector3.ZERO
	_bell.position = Vector3(0.09, -0.5, 0.12)
	_mouth.scale = Vector3.ONE
	hide_all(_sweat)
	hide_all(_dust)


func _act(anim: String, t: float, time: float) -> void:
	var pump: float = maxf(sin(t * TAU * 2.0), 0.0)
	var strain: float = 0.0
	upright(_bell, 1, 0.0, 0.0)
	_bell.basis = (_arms[1].basis * _elbows[1].basis).inverse()
	if anim == "press":
		strain = _press(t)
	elif anim == "walk":
		var swing: float = sin(t * TAU)
		_arms[0].rotation = _arm_rest[0] + Vector3(swing * 0.55, 0.0, -0.1)
		_arms[1].rotation = _arm_rest[1] + Vector3(-swing * 0.2, 0.0, 0.1)
		_body.position.x = swing * 0.1
	elif anim == "dash":
		strain = swell(t, 0.22, 0.77)
	elif anim == "hurt":
		_mouth.scale = Vector3.ONE * (1.0 + (1.0 - ease_out(t)) * 1.4)
		spray(_sweat, Vector3(0.0, 1.0, 0.2), 0.9, t * 1.5, 0.065)
	elif anim == "death":
		var drop: float = clampf((time - 0.2) / 0.6, 0.0, 1.0)
		var ground: Vector3 = _elbows[1].global_transform.affine_inverse() * (global_transform * Vector3(0.75, 0.2, 0.15 + drop * 0.2))
		_bell.position = _bell.position.lerp(ground, drop)
		spray(_dust, Vector3(0.75, 0.15, 0.3), 0.9, (time - 0.8) / 0.6, 0.14)
		spray(_sweat, Vector3(0.0, 0.8, -0.3), 0.7, (time - 0.9) / 0.7, 0.06)
	_bell.basis = (_arms[1].global_basis * _elbows[1].basis).inverse() * global_basis
	for i: int in _veins.size():
		var beat: float = maxf(sin(t * TAU * 4.0 + (0.0 if i < 3 else PI)), 0.0)
		_veins[i].scale = Vector3.ONE * (1.0 + beat * 0.35 + strain * 0.8)
	if anim != "death":
		for i: int in _seeds.size():
			var life: float = fmod(t * 2.0 + i * 0.143, 1.0)
			_seeds[i].visible = life < 0.8
			_seeds[i].position = _body.position + Vector3(0.28 + sin(i * 2.6) * 0.07 * life, 0.36 - life * 0.42, 0.28 + life * 0.08)
			_seeds[i].scale = Vector3(0.03, 0.045, 0.02)
	else:
		spray(_seeds, Vector3(0.2, 0.5, 0.3), 0.8, (time - 0.5) / 0.9, 0.045)
	if anim == "idle":
		_torso.scale = Vector3(1.0 + pump * 0.025, 1.0, 1.0 + pump * 0.03)


func _press(t: float) -> float:
	var live: float = window(t, 0.04, 0.84, 0.12)
	var reps: float = clampf((t - 0.2) / 0.58, 0.0, 1.0)
	var up: float = pow(absf(sin(reps * PI * 2.0)), 0.8)
	_arms[1].rotation = _arm_rest[1].lerp(Vector3(-0.35 - up * 0.3, 0.0, 0.85 + up * 1.45), live)
	_elbows[1].rotation = Vector3(0.0, 0.0, (1.7 - up * 1.55) * live)
	_arms[0].rotation = _arm_rest[0] + Vector3(-0.3 * live, 0.0, -0.45 * live)
	_torso.rotation = Vector3(_stoop - 0.06 * live, 0.0, 0.12 * up * live)
	_head.rotation = Vector3(0.0, 0.3 * live, -0.1 * up)
	_mouth.scale = Vector3(1.0 + up * 0.3, 1.0 + up * 0.9, 1.0)
	look(_eyes, 0.6 * up, false, Vector2(0.9 * live, up))
	if up > 0.4:
		_head.position.x = _neck.x + sin(t * 140.0) * 0.012 * up
		for i: int in _sweat.size():
			var life: float = fmod(t * 5.0 + i * 0.2, 1.0)
			_sweat[i].visible = true
			var angle: float = 0.3 + i * 0.63
			_sweat[i].position = Vector3(cos(angle) * (0.25 + life * 0.35), 1.05 + sin(angle) * (0.2 + life * 0.3), 0.2)
			_sweat[i].scale = Vector3(0.035, 0.06, 0.035) * (1.0 - life)
	if t > 0.82:
		spray(_dust, Vector3(0.62, 0.1, 0.2), 0.5, (t - 0.82) / 0.18, 0.1)
	return up * live
