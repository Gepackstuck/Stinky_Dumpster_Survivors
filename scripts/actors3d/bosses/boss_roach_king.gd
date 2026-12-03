extends "res://scripts/actors3d/humanoid.gd"

const SHELL: Color = Color(1.0, 0.47, 0.02)
const SHELL_DARK: Color = Color(0.55, 0.22, 0.03)
const LIMB: Color = Color(0.8, 0.46, 0.2)
const BOOT: Color = Color(0.3, 0.14, 0.05)
const GOLD: Color = Color(1.0, 0.9, 0.05)
const RUBY: Color = Color(1.0, 0.03, 0.14)
const FEELER: Color = Color(0.1, 0.05, 0.05)
const MAW: Color = Color(0.17, 0.02, 0.07)
const TONGUE: Color = Color(1.0, 0.1, 0.75)
const EGG: Color = Color(0.95, 0.88, 0.7)
const TUB: Color = Color(0.12, 0.8, 0.95)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ИДЁТ", "length": 0.8},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "eggs", "title": "ОТКЛАДЫВАЕТ ЯЙЦА", "length": 1.4},
	{"id": "stomp", "title": "ТОПАЕТ", "length": 1.3},
	{"id": "rage", "title": "ИГРАЕТ МЫШЦАМИ", "length": 1.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _elbows: Array[Node3D] = []
var _biceps: Array[MeshInstance3D] = []
var _feelers: Array[Node3D] = []
var _sac: Node3D
var _mouth: Node3D
var _tub: Node3D
var _laid: Array[MeshInstance3D] = []
var _ring: MeshInstance3D
var _dust: Array[MeshInstance3D] = []
var _steam: Array[MeshInstance3D] = []


func _dress() -> void:
	_hip = 0.36
	_spread = 0.18
	_shoulder = Vector2(0.38, 0.52)
	_neck = Vector3(0.0, 0.64, 0.05)
	_arm_rest = [Vector3(0.0, 0.0, -0.25), Vector3(0.0, 0.0, 0.25)]
	_pool_color = Color(0.7, 0.75, 0.08)
	make_legs(BOOT, BOOT, 0.09, Vector3(0.26, 0.15, 0.38))
	ball(_torso, SHELL, Vector3(0.0, 0.33, 0.0), Vector3(0.74, 0.7, 0.54))
	for row: int in 3:
		for side: float in [-1.0, 1.0]:
			ball(_torso, SHELL.lightened(0.18), Vector3(0.09 * side, 0.4 - row * 0.12, 0.25 - row * 0.012), Vector3(0.17, 0.1, 0.08), {}, 1)
	ball(_torso, SHELL_DARK, Vector3(0.0, 0.34, -0.17), Vector3(0.68, 0.66, 0.36))
	tube(_torso, GOLD, Vector3(0.0, 0.08, 0.0), 0.31, 0.29, 0.12, {"glow": 0.25})
	ball(_torso, GOLD, Vector3(0.0, 0.08, 0.31), Vector3(0.28, 0.2, 0.07), {"glow": 0.3})
	ball(_torso, RUBY, Vector3(0.0, 0.08, 0.35), Vector3(0.1, 0.1, 0.04), {"glow": 0.6}, 1)
	_sac = joint(_torso, Vector3(0.0, 0.26, -0.37))
	for entry: Array in [[Vector3(0.0, 0.0, 0.0), 0.26], [Vector3(-0.14, 0.13, 0.03), 0.18], [Vector3(0.13, 0.14, 0.04), 0.17], [Vector3(0.05, -0.15, 0.04), 0.19]]:
		ball(_sac, EGG, entry[0], Vector3(entry[1], entry[1] * 1.18, entry[1]), {"dots": 14.0, "stripe": TONGUE.darkened(0.2)})
	for i: int in 2:
		var side: float = side_of(i)
		var arm: Node3D = joint(_torso, Vector3(_shoulder.x * side, _shoulder.y, 0.0))
		ball(arm, SHELL_DARK, Vector3.ZERO, Vector3.ONE * 0.27)
		capsule(arm, LIMB, Vector3(0.12 * side, -0.11, 0.0), 0.085, 0.3, {}, Vector3(0.0, 0.0, 48.0 * side))
		_biceps.append(ball(arm, LIMB, Vector3(0.13 * side, -0.07, 0.015), Vector3(0.22, 0.2, 0.21)))
		var elbow: Node3D = joint(arm, Vector3(0.24 * side, -0.21, 0.0))
		capsule(elbow, LIMB, Vector3(0.015 * side, -0.12, 0.02), 0.095, 0.3, {}, Vector3(-8.0, 0.0, 6.0 * side))
		ball(elbow, LIMB, Vector3(0.025 * side, -0.29, 0.06), Vector3(0.23, 0.2, 0.22))
		_arms.append(arm)
		_elbows.append(elbow)
		var extra: Node3D = joint(_torso, Vector3(0.33 * side, 0.2, 0.06))
		capsule(extra, FEELER, Vector3(0.1 * side, -0.04, 0.03), 0.032, 0.25, {}, Vector3(-14.0, 0.0, 66.0 * side))
		capsule(extra, FEELER, Vector3(0.21 * side, -0.13, 0.08), 0.026, 0.18, {}, Vector3(-30.0, 0.0, 12.0 * side))
	_tub = joint(_elbows[0], Vector3(-0.04, -0.36, 0.1))
	tube(_tub, TUB, Vector3.ZERO, 0.13, 0.12, 0.25)
	tube(_tub, FEELER, Vector3(0.0, 0.135, 0.0), 0.14, 0.14, 0.035, {}, Vector3.ZERO, 1)
	box(_tub, WHITE, Vector3(0.0, -0.01, 0.12), Vector3(0.15, 0.11, 0.02), Vector3.ZERO, {}, 0)
	ball(_head, LIMB, Vector3(0.0, 0.17, 0.0), Vector3(0.46, 0.4, 0.4))
	_eyes = [eye(_head, Vector3(-0.1, 0.22, 0.17), 0.16), eye(_head, Vector3(0.11, 0.215, 0.175), 0.13)]
	for side: float in [-1.0, 1.0]:
		box(_head, FEELER, Vector3(0.1 * side, 0.315, 0.18), Vector3(0.14, 0.038, 0.045), Vector3(0.0, 0.0, 20.0 * side), {}, 0)
		var link: Node3D = joint(_head, Vector3(0.12 * side, 0.33, 0.02))
		link.rotation = Vector3(0.0, 0.0, -0.6 * side)
		var root: Node3D = link
		for i: int in 4:
			capsule(link, FEELER, Vector3(0.0, 0.085, 0.0), 0.019, 0.19)
			var next: Node3D = joint(link, Vector3(0.0, 0.165, 0.0))
			next.rotation = Vector3(0.2, 0.0, -0.2 * side)
			link = next
		_feelers.append(root)
	_mouth = joint(_head, Vector3(0.0, 0.065, 0.18))
	ball(_mouth, MAW, Vector3.ZERO, Vector3(0.24, 0.1, 0.07), {}, 1)
	for i: int in 4:
		tube(_mouth, WHITE, Vector3(-0.07 + i * 0.047, 0.028, 0.032), 0.024, 0.0, 0.058, {}, Vector3.ZERO, 0)
	ball(_mouth, TONGUE, Vector3(0.015, -0.028, 0.032), Vector3(0.12, 0.04, 0.05), {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.37, 0.0))
	_hat.rotation = Vector3(-0.1, 0.0, -0.1)
	tube(_hat, GOLD, Vector3(0.0, 0.025, 0.0), 0.16, 0.15, 0.08, {"glow": 0.3})
	for i: int in 6:
		var angle: float = TAU * i / 6.0 + 0.3
		tube(_hat, GOLD, Vector3(cos(angle) * 0.135, 0.12, sin(angle) * 0.135), 0.0, 0.042, 0.13, {"glow": 0.3}, Vector3.ZERO, 1)
	ball(_hat, RUBY, Vector3(0.0, 0.025, 0.165), Vector3.ONE * 0.055, {"glow": 0.8}, 0)
	_laid = swarm(5, EGG, 0.22, {"dots": 14.0, "stripe": TONGUE.darkened(0.2)})
	var torus: TorusMesh = TorusMesh.new()
	torus.inner_radius = 0.9
	torus.outer_radius = 1.0
	_ring = part(self, torus, paint(GOLD, {"glow": 1.0}, 0), Vector3(0.0, 0.03, 0.0))
	_dust = swarm(14, SHELL_DARK.lightened(0.4), 0.15)
	_steam = swarm(8, WHITE, 0.1)


func _reset(_anim: String, _t: float, _time: float) -> void:
	for i: int in _elbows.size():
		_elbows[i].rotation = Vector3.ZERO
		_biceps[i].scale = Vector3(0.22, 0.2, 0.21)
	_sac.scale = Vector3.ONE
	_mouth.scale = Vector3.ONE
	_ring.visible = false
	_tub.visible = true
	hide_all(_laid)
	hide_all(_dust)
	hide_all(_steam)


func _flex(amount: float, high: float) -> void:
	for i: int in _arms.size():
		var side: float = side_of(i)
		_arms[i].rotation = _arm_rest[i].lerp(Vector3(-0.1, 0.0, side * (0.75 + high * 0.45)), amount)
		_elbows[i].rotation = Vector3(0.0, 0.0, side * amount * 2.2)
		_biceps[i].scale = Vector3(0.22, 0.2, 0.21) * (1.0 + amount * 0.55)


func _act(anim: String, t: float, time: float) -> void:
	var whip: float = 0.14
	_sac.scale = Vector3.ONE * (1.0 + 0.05 * sin(t * TAU * 2.0))
	if anim == "walk":
		for i: int in _arms.size():
			_elbows[i].rotation.x = -0.4
		whip = 0.28
	elif anim == "dash":
		whip = 0.1
		for feeler: Node3D in _feelers:
			feeler.rotation.x = -swell(t, 0.1, 0.9) * 1.2
		spray(_dust, Vector3(0.0, 0.15, -0.5), 0.9, (t - 0.25) / 0.7, 0.16)
	elif anim == "eggs":
		var strain: float = window(t, 0.05, 0.75, 0.2)
		_torso.rotation.x = 0.35 * strain
		_body.position.y = -0.1 * strain
		_body.position.x = sin(t * 75.0) * 0.022 * strain
		_sac.scale = Vector3.ONE * (1.0 + strain * 0.4 - gate(0.5, t) * strain * 0.3)
		look(_eyes, 0.75 * strain, false)
		_mouth.scale = Vector3.ONE * (1.0 + strain * 0.6)
		for i: int in _laid.size():
			var own: float = clampf((t - 0.35 - i * 0.07) / 0.3, 0.0, 1.0)
			_laid[i].visible = own > 0.0
			var angle: float = PI + (i - 2) * 0.75
			_laid[i].position = Vector3(sin(angle) * (0.35 + own * 0.75), maxf(0.6 + sin(own * PI) * 0.3 - own * 0.48, 0.12), -0.4 + cos(angle) * own * 0.6)
			_laid[i].scale = Vector3(0.2, 0.25, 0.2) * minf(own * 3.0, 1.0)
	elif anim == "stomp":
		var raise: float = ease_out(t / 0.45) * (1.0 - gate(0.52, t))
		var hit: float = (1.0 - ease_out((t - 0.52) / 0.35)) * gate(0.52, t)
		_legs[1].rotation.x = -raise * 1.5
		_legs[1].position.y = _hip + raise * 0.2
		_body.position.y = raise * 0.12 - hit * 0.08
		_torso.rotation = Vector3(-raise * 0.3 + hit * 0.25, 0.0, -raise * 0.14)
		_torso.scale = Vector3(1.0 + hit * 0.15, 1.0 - hit * 0.17, 1.0)
		_flex(raise, 1.0)
		var burst: float = (t - 0.52) / 0.42
		if burst > 0.0 and burst < 1.0:
			_ring.visible = burst < 0.75
			_ring.scale = Vector3(1.0, 0.25 * (1.0 - burst), 1.0) * (0.4 + ease_out(burst) * 1.3)
			for i: int in _dust.size():
				var angle: float = TAU * i / _dust.size()
				_dust[i].visible = true
				_dust[i].position = Vector3(cos(angle) * (0.5 + ease_out(burst) * 1.0), 0.07 + sin(burst * PI) * 0.3, sin(angle) * (0.4 + ease_out(burst) * 0.9))
				_dust[i].scale = Vector3.ONE * 0.23 * (1.0 - burst)
	elif anim == "rage":
		var pose_a: float = window(t, 0.04, 0.42, 0.12)
		var pose_b: float = window(t, 0.52, 0.9, 0.12)
		_flex(pose_a + pose_b, pose_b)
		_torso.rotation.y = pose_a * 0.4 - pose_b * 0.4
		_body.position.x = sin(t * TAU * 11.0) * 0.015 * (pose_a + pose_b)
		_mouth.scale = Vector3(1.3, 1.8, 1.0)
		_tub.visible = false
		fume(_steam, Vector3(0.0, 1.45, 0.2), 0.45, t)
		whip = 0.45
	elif anim == "hurt":
		whip = 0.7 * (1.0 - t)
		_mouth.scale = Vector3.ONE * (1.0 + (1.0 - ease_out(t)))
		spray(_dust, Vector3(0.0, 0.9, 0.35), 0.8, t * 1.4, 0.1)
	elif anim == "death":
		whip = 0.5 * clampf(2.2 - time, 0.0, 1.0)
		var burst: float = clampf((time - 1.15) / 0.9, 0.0, 1.0)
		_sac.scale = Vector3.ONE * (1.0 + swell(time, 0.85, 1.2) * 0.5)
		_tub.visible = time < 0.4
		for i: int in _laid.size():
			var angle: float = TAU * i / _laid.size() + 0.5
			_laid[i].visible = burst > 0.0
			_laid[i].position = Vector3(cos(angle) * ease_out(burst) * 1.1, maxf(sin(burst * PI) * 0.7, 0.12), -0.6 + sin(angle) * ease_out(burst) * 0.7)
			_laid[i].scale = Vector3(0.2, 0.25, 0.2)
		for i: int in _elbows.size():
			_elbows[i].rotation.x = -0.8 * ease_out(time / 0.8) + sin(time * 20.0 + i) * 0.3 * clampf(2.0 - time, 0.0, 1.0)
		spray(_dust, Vector3(0.0, 0.2, -0.6), 1.0, (time - 0.85) / 0.7, 0.2)
	for i: int in _feelers.size():
		if anim != "dash":
			_feelers[i].rotation = Vector3(sin(t * TAU * 2.0 + i * 2.0) * whip, 0.0, (0.6 if i == 0 else -0.6) + cos(t * TAU + i) * whip)
