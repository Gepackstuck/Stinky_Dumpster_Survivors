extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.9, 0.08, 0.5)
const SKIN_DARK: Color = Color(0.6, 0.05, 0.42)
const TRACK: Color = Color(0.1, 0.14, 0.85)
const STRIPE: Color = Color(0.95, 0.95, 0.92)
const CAP: Color = Color(1.0, 0.03, 0.14)
const SHOE: Color = Color(0.1, 0.08, 0.1)
const KNUCKLE: Color = Color(1.0, 0.08, 0.85)
const MAW: Color = Color(0.2, 0.02, 0.06)
const TOOTH: Color = Color(0.95, 0.9, 0.66)
const PAPER: Color = Color(0.95, 0.93, 0.85)
const SEED: Color = Color(0.13, 0.1, 0.08)
const SLIME: Color = Color(0.55, 1.0, 0.2)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.0},
	{"id": "walk", "title": "ИДЁТ", "length": 0.8},
	{"id": "attack", "title": "ПЛЮЁТ СЕМЕЧКАМИ", "length": 1.2, "turn": 14.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.2},
]

var _mouth: Node3D
var _tentacles: Array[Array] = []
var _seeds: Array[MeshInstance3D] = []
var _drool: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.12
	_shoulder = Vector2(0.24, 0.43)
	_arm_rest = [Vector3(0.1, 0.0, -0.18), Vector3(0.1, 0.0, 0.18)]
	_pool_color = Color(0.3, 0.03, 0.2)
	make_legs(SHOE, STRIPE, 0.08, Vector3(0.22, 0.11, 0.34))
	tube(_torso, TRACK, Vector3(0.0, 0.25, 0.0), 0.2, 0.3, 0.52)
	ball(_torso, TRACK, Vector3(0.0, 0.47, -0.01), Vector3(0.52, 0.22, 0.38))
	box(_torso, STRIPE, Vector3(0.0, 0.27, 0.27), Vector3(0.03, 0.42, 0.02), Vector3(-11.0, 0.0, 0.0), {}, 0)
	make_arms(TRACK, SKIN, 0.082, 0.16)
	for i: int in _arms.size():
		var side: float = side_of(i)
		box(_arms[i], STRIPE, Vector3(0.14 * side, -0.12, 0.02), Vector3(0.025, 0.28, 0.06), Vector3(0.0, 0.0, 28.0 * side), {}, 0)
		for knuckle: int in 3:
			ball(_arms[i], KNUCKLE, Vector3(0.15 * side + (knuckle - 1) * 0.06, -0.31, 0.12), Vector3.ONE * 0.065, {}, 1)
	ball(_head, SKIN, Vector3(0.0, 0.24, 0.0), Vector3(0.6, 0.56, 0.52), {"dots": 14.0, "stripe": SKIN_DARK})
	_eyes = [eye(_head, Vector3(-0.115, 0.32, 0.23), 0.19), eye(_head, Vector3(0.13, 0.31, 0.235), 0.15)]
	_mouth = joint(_head, Vector3(0.0, 0.13, 0.245))
	ball(_mouth, MAW, Vector3.ZERO, Vector3(0.26, 0.09, 0.08), {}, 1)
	for i: int in 5:
		tube(_mouth, TOOTH, Vector3(-0.09 + i * 0.045, 0.024, 0.036), 0.022, 0.0, 0.055 + 0.015 * (i % 2), {}, Vector3.ZERO, 0)
	var butt: Node3D = joint(_mouth, Vector3(0.08, -0.01, 0.05))
	tube(butt, PAPER, Vector3(0.07, 0.0, 0.03), 0.017, 0.017, 0.16, {}, Vector3(0.0, -28.0, 90.0), 1)
	ball(butt, CAP, Vector3(0.14, 0.0, 0.068), Vector3.ONE * 0.042, {"glow": 1.0}, 0)
	for index: int in 6:
		var spread: float = float(index) / 5.0 - 0.5
		var at: Node3D = joint(_head, Vector3(spread * 0.46, 0.08 - absf(spread) * 0.02, 0.19 - spread * spread * 0.3))
		var chain: Array[Node3D] = []
		for segment: int in 3:
			capsule(at, SKIN if segment < 2 else SKIN_DARK, Vector3(0.0, -0.05, 0.0), (0.062 - absf(spread) * 0.02) * (1.0 - segment * 0.24), 0.13)
			chain.append(at)
			at = joint(at, Vector3(0.0, -0.09, 0.0))
		_tentacles.append(chain)
	_hat = joint(_head, Vector3(0.0, 0.46, -0.01))
	_hat.rotation = Vector3(0.0, 0.0, -0.18)
	ball(_hat, CAP, Vector3(0.0, 0.05, 0.0), Vector3(0.66, 0.24, 0.6))
	tube(_hat, CAP.darkened(0.35), Vector3(0.0, -0.025, 0.0), 0.27, 0.265, 0.065)
	ball(_hat, CAP.darkened(0.2), Vector3(0.06, -0.025, 0.29), Vector3(0.36, 0.045, 0.24))
	_seeds = swarm(8, SEED, 0.06)
	_drool = swarm(3, SLIME, 0.035, {"glow": 0.4})


func _reset(_anim: String, _t: float, _time: float) -> void:
	_mouth.scale = Vector3.ONE
	hide_all(_seeds)


func _act(anim: String, t: float, time: float) -> void:
	var power: float = 0.1
	var drag: float = 0.0
	if anim == "walk":
		power = 0.22
		drag = 0.3
	elif anim == "attack":
		var wind: float = ease_out(t / 0.4) * (1.0 - gate(0.45, t))
		var out: float = (1.0 - ease_out((t - 0.45) / 0.4)) * gate(0.45, t)
		_head.rotation = Vector3(-wind * 0.35 + out * 0.35, 0.0, 0.0)
		_head.scale = Vector3.ONE * (1.0 + wind * 0.14)
		_torso.rotation.x = _stoop - wind * 0.18 + out * 0.22
		_mouth.scale = Vector3(1.0 - wind * 0.35 + out * 0.2, 1.0 - wind * 0.4 + out * 1.6, 1.0)
		for i: int in _arms.size():
			_arms[i].rotation = _arm_rest[i] + Vector3(wind * 0.5, 0.0, side_of(i) * (wind * 0.5 + out * 0.3))
		var flight: float = (t - 0.45) / 0.45
		if flight > 0.0 and flight < 1.0:
			for i: int in _seeds.size():
				var own: float = clampf(flight * 1.4 - (i % 3) * 0.18, 0.0, 1.0)
				_seeds[i].visible = own > 0.0 and own < 1.0
				_seeds[i].position = Vector3(sin((i - 3.5) * 0.16) * own * 1.4, 0.98 - own * own * 0.45, 0.4 + own * 1.1)
				_seeds[i].scale = Vector3(0.05, 0.045, 0.1)
		power = 0.12 + out * 0.4
		drag = -out * 0.5
	elif anim == "hurt":
		power = 0.5 * (1.0 - t)
		drag = -0.4
		_mouth.scale = Vector3.ONE * (1.0 + (1.0 - ease_out(t)))
	elif anim == "death":
		power = 0.3 * clampf(2.0 - time, 0.0, 1.0)
		drag = -ease_out(time / 0.8) * 0.8
	for i: int in _tentacles.size():
		var chain: Array = _tentacles[i]
		var spread: float = float(i) / 5.0 - 0.5
		for s: int in chain.size():
			var segment: Node3D = chain[s]
			var phase: float = t * TAU * 2.0 + i * 0.9 + s * 1.1
			segment.rotation = Vector3(sin(phase) * power * (1.0 + s * 0.6) - drag * (0.5 + s * 0.4), 0.0, cos(phase) * power * 0.8 + spread * (0.5 if s == 0 else -0.12))
	if anim != "death":
		var chin: Vector3 = Vector3(0.0, 0.86, 0.34) + _body.position
		drips(_drool, [chin + Vector3(-0.1, 0.0, 0.0), chin + Vector3(0.12, 0.01, -0.02)], 0.4, t, 0.032)
	else:
		hide_all(_drool)
