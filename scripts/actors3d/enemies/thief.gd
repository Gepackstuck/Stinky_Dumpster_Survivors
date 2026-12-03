extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.93, 0.68, 0.54)
const COAT: Color = Color(0.13, 0.15, 0.92)
const LINING: Color = Color(0.07, 0.06, 0.35)
const CAP: Color = Color(0.56, 0.56, 0.62)
const PANTS: Color = Color(0.34, 0.33, 0.4)
const SHOE: Color = Color(0.1, 0.08, 0.1)
const SACK: Color = Color(0.5, 0.27, 0.08)
const GOLD: Color = Color(1.0, 0.86, 0.06)
const POOP: Color = Color(0.45, 0.24, 0.06)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "КРАДЁТСЯ", "length": 1.0},
	{"id": "steal", "title": "ТЫРИТ", "length": 0.9},
	{"id": "flee", "title": "СВАЛИВАЕТ", "length": 0.6},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.2},
]

var _sack: Node3D
var _fingers: Array[Node3D] = []
var _loot: Array[MeshInstance3D] = []
var _find: MeshInstance3D


func _dress() -> void:
	_stoop = 0.42
	_hip = 0.34
	_spread = 0.11
	_shoulder = Vector2(0.22, 0.41)
	_neck = Vector3(0.0, 0.47, 0.08)
	_arm_rest = [Vector3(-1.1, 0.0, 0.1), Vector3(-1.1, 0.0, -0.1)]
	_pool_color = POOP
	make_legs(PANTS, SHOE, 0.055, Vector3(0.16, 0.09, 0.34))
	tube(_torso, COAT, Vector3(0.0, 0.18, 0.0), 0.17, 0.3, 0.62)
	ball(_torso, COAT, Vector3(0.0, 0.46, -0.02), Vector3(0.42, 0.22, 0.34))
	box(_torso, LINING, Vector3(0.0, 0.1, 0.25), Vector3(0.16, 0.42, 0.04), Vector3(-12.0, 0.0, 0.0), {}, 0)
	for i: int in 3:
		ball(_torso, GOLD, Vector3(-0.03 + (i % 2) * 0.07, 0.2 - i * 0.09, 0.275 + i * 0.015), Vector3.ONE * 0.055, {"glow": 0.4}, 1)
	for i: int in 2:
		var side: float = side_of(i)
		var arm: Node3D = joint(_torso, Vector3(_shoulder.x * side, _shoulder.y, 0.0))
		capsule(arm, COAT, Vector3(0.07 * side, -0.13, 0.01), 0.062, 0.34, {}, Vector3(0.0, 0.0, 28.0 * side))
		ball(arm, SKIN, Vector3(0.15 * side, -0.29, 0.04), Vector3.ONE * 0.1)
		for finger: int in 4:
			var at: Node3D = joint(arm, Vector3(0.15 * side + (finger - 1.5) * 0.032, -0.33, 0.05))
			capsule(at, SKIN, Vector3(0.0, -0.085, 0.0), 0.015, 0.19)
			_fingers.append(at)
		_arms.append(arm)
	_sack = joint(_torso, Vector3(0.16, 0.45, -0.34))
	ball(_sack, SACK, Vector3.ZERO, Vector3(0.58, 0.56, 0.48), {"dots": 11.0, "stripe": SACK.darkened(0.4)})
	tube(_sack, SACK, Vector3(-0.06, 0.3, 0.07), 0.085, 0.045, 0.12, {}, Vector3(15.0, 0.0, 24.0))
	for i: int in 3:
		var at: Vector3 = Vector3(0.12 - i * 0.1, 0.02 + (i % 2) * 0.13, -0.245 + absf(i - 1.0) * 0.03)
		ball(_sack, GOLD if i != 1 else POOP, at, Vector3(0.13, 0.1, 0.05), {"glow": 0.3}, 1)
		ball(_sack, GOLD if i != 1 else POOP, at + Vector3(0.0, 0.06, 0.0), Vector3(0.07, 0.07, 0.04), {"glow": 0.3}, 1)
	ball(_head, SKIN, Vector3(0.0, 0.2, 0.0), Vector3(0.44, 0.44, 0.4))
	_eyes = [eye(_head, Vector3(-0.095, 0.24, 0.175), 0.15), eye(_head, Vector3(0.105, 0.235, 0.18), 0.12)]
	ball(_head, SKIN.darkened(0.14), Vector3(0.0, 0.15, 0.23), Vector3(0.07, 0.09, 0.11), {}, 1)
	box(_head, SHOE, Vector3(0.0, 0.07, 0.19), Vector3(0.22, 0.045, 0.04), Vector3(0.0, 0.0, 6.0), {}, 0)
	for i: int in 4:
		box(_head, WHITE, Vector3(-0.072 + i * 0.048, 0.072 + (i - 1.5) * 0.006, 0.212), Vector3(0.032, 0.034, 0.012), Vector3.ZERO, {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.37, 0.0))
	_hat.rotation = Vector3(0.14, 0.0, 0.0)
	ball(_hat, CAP, Vector3(0.0, 0.05, -0.02), Vector3(0.52, 0.22, 0.48))
	ball(_hat, CAP.darkened(0.3), Vector3(0.0, -0.01, 0.25), Vector3(0.34, 0.05, 0.22))
	_loot = swarm(9, GOLD, 0.085, {"glow": 0.4})
	_find = ball(self, POOP, Vector3.ZERO, Vector3(0.2, 0.14, 0.2), {"glow": 0.2})


func _reset(_anim: String, _t: float, _time: float) -> void:
	_find.visible = false
	_sack.position = Vector3(0.16, 0.45, -0.34)
	_sack.scale = Vector3.ONE
	hide_all(_loot)


func _act(anim: String, t: float, time: float) -> void:
	var wiggle: float = 0.18
	if anim == "walk":
		var swing: float = sin(t * TAU)
		_body.position = Vector3(0.0, absf(swing) * 0.1, 0.0)
		_body.rotation.z = 0.0
		for i: int in _legs.size():
			var up: float = maxf(swing * side_of(i), 0.0)
			_legs[i].rotation.x = -up * 1.1
			_legs[i].position.y = _hip + up * 0.1
		for i: int in _arms.size():
			_arms[i].rotation = _arm_rest[i] + Vector3(sin(t * TAU * 2.0 + i * PI) * 0.12, 0.0, 0.0)
		_head.rotation = Vector3(-0.2, sin(t * TAU) * 0.4, 0.0)
		wiggle = 0.3
	elif anim == "steal":
		var grab: float = swell(t, 0.1, 0.7)
		_torso.rotation.x = _stoop + grab * 0.55
		_arms[1].rotation = _arm_rest[1] + Vector3(-grab * 0.35 + gate(0.45, t) * (1.0 - ease_out((t - 0.7) / 0.3)) * -0.9, -grab * 0.4, 0.0)
		_find.visible = t < 0.82
		_find.position = Vector3(0.12, 0.08, 0.75).lerp(Vector3(0.15, 0.85, -0.3), ease_out((t - 0.45) / 0.35))
		_head.rotation = Vector3(0.2 * grab, 0.0, 0.0)
		_sack.scale = Vector3.ONE * (1.0 + swell(t, 0.75, 1.0) * 0.2)
		wiggle = 0.6
	elif anim == "flee":
		_walk(t)
		_torso.rotation.x = _stoop + 0.3
		for i: int in _legs.size():
			_legs[i].rotation.x = sin(t * TAU) * side_of(i) * 1.2
		_sack.position.y = 0.45 + absf(sin(t * TAU)) * 0.1
		_head.rotation = Vector3(0.0, -0.75 * swell(t, 0.2, 0.9), 0.0)
	elif anim == "hurt":
		wiggle = 0.8 * (1.0 - t)
		spray(_loot, Vector3(0.1, 0.85, -0.2), 0.9, t * 1.4, 0.075)
	elif anim == "death":
		wiggle = 0.5 * clampf(1.9 - time, 0.0, 1.0)
		var burst: float = clampf((time - 0.85) / 1.0, 0.0, 1.0)
		_sack.scale = Vector3.ONE * (1.0 - gate(0.0, burst) * 0.45)
		for i: int in _loot.size():
			var angle: float = TAU * i / _loot.size()
			_loot[i].visible = burst > 0.0
			_loot[i].position = Vector3(cos(angle) * ease_out(burst) * (0.6 + 0.1 * (i % 3)), maxf(sin(burst * PI) * (0.6 + 0.1 * (i % 2)), 0.04), -0.55 + sin(angle) * ease_out(burst) * 0.55)
			_loot[i].material_override = paint(GOLD, {"glow": 0.4}) if i % 3 != 0 else paint(POOP)
	for i: int in _fingers.size():
		_fingers[i].rotation = Vector3(-0.35 + sin(t * TAU * 3.0 + i * 0.9) * wiggle, 0.0, (i % 4 - 1.5) * 0.16)
