extends "res://scripts/actors3d/humanoid.gd"

const FUR: Color = Color(0.56, 0.56, 0.62)
const BELLY: Color = Color(0.82, 0.78, 0.76)
const PINK: Color = Color(1.0, 0.08, 0.82)
const MASK: Color = Color(0.07, 0.06, 0.09)
const SACK: Color = Color(0.5, 0.27, 0.08)
const GOLD: Color = Color(1.0, 0.86, 0.06)
const TOOTH: Color = Color(1.0, 0.88, 0.3)
const PANTS: Color = Color(0.36, 0.35, 0.42)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "УДИРАЕТ", "length": 0.6},
	{"id": "idle", "title": "СТОИТ", "length": 1.8},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.2},
]

var _sack: Node3D
var _tail: Array[Node3D] = []
var _coins: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.3
	_hip = 0.3
	_shoulder = Vector2(0.22, 0.4)
	_neck = Vector3(0.0, 0.46, 0.1)
	_arm_rest = [Vector3(-2.3, 0.0, 0.3), Vector3(-0.5, 0.0, 0.1)]
	make_legs(PANTS, PINK, 0.062, Vector3(0.18, 0.1, 0.32))
	ball(_torso, FUR, Vector3(0.0, 0.24, 0.0), Vector3(0.48, 0.58, 0.42))
	ball(_torso, BELLY, Vector3(0.0, 0.2, 0.13), Vector3(0.28, 0.4, 0.22), {}, 1)
	make_arms(FUR, PINK, 0.06, 0.12)
	_sack = joint(_torso, Vector3(-0.14, 0.52, -0.3))
	ball(_sack, SACK, Vector3.ZERO, Vector3(0.64, 0.6, 0.54), {"dots": 11.0, "stripe": SACK.darkened(0.4)})
	tube(_sack, SACK, Vector3(0.05, 0.33, 0.05), 0.09, 0.05, 0.13, {}, Vector3(0.0, 0.0, -20.0))
	box(_sack, SACK.lightened(0.25), Vector3(-0.2, -0.05, 0.22), Vector3(0.15, 0.14, 0.05), Vector3(0.0, -40.0, 14.0), {}, 1)
	tube(_sack, GOLD, Vector3(0.0, 0.02, -0.27), 0.11, 0.11, 0.04, {"glow": 0.35}, Vector3(90.0, 0.0, 0.0), 1)
	for i: int in 3:
		tube(_sack, GOLD, Vector3(0.06 + (i - 1) * 0.08, 0.4 + 0.02 * (i % 2), 0.05), 0.05, 0.05, 0.02, {"glow": 0.4}, Vector3(60.0, i * 40.0, 0.0), 1)
	ball(_head, FUR, Vector3(0.0, 0.2, 0.0), Vector3(0.44, 0.42, 0.4))
	box(_head, MASK, Vector3(0.0, 0.25, 0.14), Vector3(0.42, 0.15, 0.13), Vector3.ZERO, {}, 1)
	_eyes = [eye(_head, Vector3(-0.1, 0.26, 0.2), 0.14), eye(_head, Vector3(0.11, 0.255, 0.2), 0.11)]
	tube(_head, FUR, Vector3(0.0, 0.12, 0.25), 0.05, 0.12, 0.22, {}, Vector3(90.0, 0.0, 0.0))
	ball(_head, PINK, Vector3(0.0, 0.13, 0.37), Vector3(0.11, 0.09, 0.08))
	for side: float in [-1.0, 1.0]:
		box(_head, TOOTH, Vector3(0.025 * side, 0.025, 0.32), Vector3(0.04, 0.08, 0.02), Vector3(-6.0, 0.0, 0.0), {}, 1)
		ball(_head, PINK, Vector3(0.22 * side, 0.43, -0.03), Vector3(0.24, 0.27, 0.07))
		ball(_head, PINK.darkened(0.4), Vector3(0.22 * side, 0.43, 0.005), Vector3(0.13, 0.15, 0.03), {}, 0)
	var link: Node3D = joint(_torso, Vector3(0.1, 0.05, -0.2))
	for i: int in 6:
		capsule(link, PINK, Vector3(0.0, 0.0, -0.05), 0.04 - i * 0.004, 0.13, {}, Vector3(90.0, 0.0, 0.0))
		_tail.append(link)
		link = joint(link, Vector3(0.0, 0.0, -0.095))
	_coins = swarm(9, GOLD, 0.09, {"glow": 0.45})
	for coin: MeshInstance3D in _coins:
		var disc: CylinderMesh = CylinderMesh.new()
		disc.top_radius = 0.5
		disc.bottom_radius = 0.5
		disc.height = 0.3
		disc.radial_segments = 8
		coin.mesh = disc


func _reset(_anim: String, _t: float, _time: float) -> void:
	_sack.position = Vector3(-0.14, 0.52, -0.3)
	_sack.rotation = Vector3.ZERO
	_sack.scale = Vector3.ONE
	hide_all(_coins)


func _act(anim: String, t: float, time: float) -> void:
	for i: int in _tail.size():
		_tail[i].rotation = Vector3(0.45 if i == 0 else 0.1, sin(t * TAU + i * 0.9) * 0.3, 0.0)
	if anim == "walk":
		_torso.rotation.x = _stoop + 0.2
		_arms[0].rotation = _arm_rest[0]
		for i: int in _legs.size():
			_legs[i].rotation.x = sin(t * TAU) * side_of(i) * 1.1
		_sack.position.y += absf(sin(t * TAU)) * 0.08
		_sack.rotation.z = sin(t * TAU) * 0.18
		_head.rotation.y = sin(t * TAU) * 0.35
		for i: int in 4:
			var life: float = fmod(t + i * 0.25, 1.0)
			_coins[i].visible = true
			_coins[i].position = Vector3(-0.2 + sin(i * 2.4) * 0.15, maxf(1.05 - life * life * 1.4, 0.05), -0.45 - life * 0.6)
			_coins[i].rotation = Vector3(life * 9.0, i, 0.0)
	elif anim == "idle":
		_head.rotation.y = 0.5 * (gate(0.2, t) - gate(0.5, t)) - 0.5 * (gate(0.6, t) - gate(0.9, t))
		look(_eyes, 0.35, false, Vector2(sin(t * TAU * 2.0), 0.0))
		_arms[0].rotation = _arm_rest[0] + Vector3(sin(t * TAU * 3.0) * 0.05, 0.0, 0.0)
	elif anim == "hurt":
		_sack.scale = Vector3.ONE * (1.0 + sin(t * 30.0) * 0.12 * (1.0 - t))
		for i: int in _coins.size():
			var angle: float = TAU * i / _coins.size()
			_coins[i].visible = t < 0.8
			_coins[i].position = Vector3(cos(angle) * t * 0.9, maxf(0.9 + sin(t * PI) * 0.35 - t * t, 0.05), -0.2 + sin(angle) * t * 0.6)
			_coins[i].rotation = Vector3(t * 10.0, angle, 0.0)
	elif anim == "death":
		var drop: float = ease_out((time - 0.2) / 0.7)
		var target: Vector3 = _torso.global_transform.affine_inverse() * (global_transform * Vector3(-0.55, 0.28, 0.1))
		_sack.position = _sack.position.lerp(target, drop)
		_sack.scale = Vector3(1.0 + drop * 0.15, 1.0 - drop * 0.3, 1.0 + drop * 0.1)
		var burst: float = clampf((time - 0.85) / 1.0, 0.0, 1.0)
		for i: int in _coins.size():
			var angle: float = TAU * i / _coins.size() + 0.3
			_coins[i].visible = burst > 0.0
			_coins[i].position = Vector3(-0.55 + cos(angle) * ease_out(burst) * (0.45 + 0.1 * (i % 3)), maxf(sin(burst * PI) * (0.55 + 0.1 * (i % 2)), 0.03), 0.1 + sin(angle) * ease_out(burst) * 0.5)
			_coins[i].rotation = Vector3(burst * 11.0 * (1.0 - burst), angle, 0.0)
