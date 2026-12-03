extends "res://scripts/actors3d/humanoid.gd"

const CARROT: Color = Color(1.0, 0.46, 0.02)
const TOPS: Color = Color(0.22, 0.98, 0.08)
const JACKET: Color = Color(0.13, 0.17, 0.88)
const SEAM: Color = Color(0.07, 0.08, 0.5)
const BEARD: Color = Color(0.48, 0.28, 0.12)
const PANTS: Color = Color(0.37, 0.36, 0.43)
const FELT: Color = Color(0.4, 0.22, 0.09)
const SKIN: Color = Color(0.94, 0.68, 0.54)
const STRAP: Color = Color(0.45, 0.25, 0.07)
const GAS: Color = Color(0.35, 1.0, 0.1)
const MAW: Color = Color(0.18, 0.02, 0.07)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ИДЁТ", "length": 0.9},
	{"id": "throw", "title": "КИДАЕТ МОРКОВЬ", "length": 1.1, "turn": 14.0},
	{"id": "fart", "title": "ПУСКАЕТ ГАЗЫ", "length": 1.5},
	{"id": "kick", "title": "ПИНОК С РАЗБЕГА", "length": 1.1, "turn": 40.0},
	{"id": "rage", "title": "ЯРОСТЬ", "length": 0.7},
	{"id": "fan", "title": "ВЕЕР МОРКОВИ", "length": 1.2},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _beard: Node3D
var _mouth: Node3D
var _held: Node3D
var _leaves: Array[Node3D] = []
var _gas: Array[MeshInstance3D] = []
var _shots: Array[Node3D] = []
var _steam: Array[MeshInstance3D] = []
var _dust: Array[MeshInstance3D] = []


func _dress() -> void:
	_hip = 0.36
	_spread = 0.18
	_shoulder = Vector2(0.34, 0.5)
	_neck = Vector3(0.0, 0.6, 0.02)
	_arm_rest = [Vector3(0.0, 0.0, -0.12), Vector3(0.0, 0.0, 0.12)]
	_pool_color = CARROT.darkened(0.45)
	make_legs(PANTS, FELT, 0.11, Vector3(0.3, 0.19, 0.4))
	for leg: Node3D in _legs:
		tube(leg, FELT, Vector3(0.0, -0.22, 0.0), 0.13, 0.135, 0.16, {}, Vector3.ZERO, 1)
	tube(_torso, JACKET, Vector3(0.0, 0.28, 0.0), 0.33, 0.43, 0.58)
	ball(_torso, JACKET, Vector3(0.0, 0.54, -0.02), Vector3(0.72, 0.3, 0.52))
	for ring: int in 3:
		tube(_torso, SEAM, Vector3(0.0, 0.1 + ring * 0.15, 0.0), 0.412 - ring * 0.03, 0.418 - ring * 0.03, 0.018, {}, Vector3.ZERO, 0)
	for i: int in 7:
		var along: float = float(i) / 6.0
		var at: Vector3 = Vector3(lerpf(-0.28, 0.27, along), lerpf(0.55, 0.1, along), 0.34 + sin(along * PI) * 0.09)
		box(_torso, STRAP, at, Vector3(0.13, 0.07, 0.045), Vector3(-8.0, (along - 0.5) * 75.0, -40.0), {}, 1)
		tube(_torso, CARROT, at + Vector3(0.015, -0.015, 0.055), 0.036, 0.0, 0.17, {}, Vector3(-6.0, 0.0, -20.0), 1)
		ball(_torso, TOPS, at + Vector3(-0.015, 0.07, 0.052), Vector3.ONE * 0.05, {}, 0)
	make_arms(JACKET, SKIN, 0.11, 0.2)
	_held = _carrot(_arms[1], Vector3(0.18, -0.31, 0.16), 1.2)
	tube(_head, CARROT, Vector3(0.0, 0.27, 0.0), 0.37, 0.19, 0.55, {"stripes": 5.0, "stripe": CARROT.darkened(0.12)})
	ball(_head, CARROT, Vector3(0.0, 0.05, 0.0), Vector3(0.39, 0.2, 0.39))
	_eyes = [eye(_head, Vector3(-0.12, 0.33, 0.25), 0.19), eye(_head, Vector3(0.13, 0.32, 0.255), 0.15)]
	for side: float in [-1.0, 1.0]:
		box(_head, BEARD, Vector3(0.12 * side, 0.45, 0.31), Vector3(0.17, 0.045, 0.06), Vector3(0.0, 0.0, 17.0 * side), {}, 1)
	ball(_head, CARROT.darkened(0.2), Vector3(0.0, 0.22, 0.33), Vector3(0.09, 0.14, 0.14), {}, 1)
	_mouth = joint(_head, Vector3(0.0, 0.09, 0.25))
	ball(_mouth, MAW, Vector3.ZERO, Vector3(0.27, 0.11, 0.09), {}, 1)
	for x: float in [-0.07, 0.015, 0.075]:
		box(_mouth, WHITE, Vector3(x, 0.027, 0.043), Vector3(0.04, 0.045, 0.015), Vector3.ZERO, {}, 0)
	_beard = joint(_head, Vector3(0.0, 0.0, 0.2))
	for tuft: Array in [[Vector3(0.0, -0.08, 0.02), 0.32], [Vector3(-0.15, -0.01, -0.02), 0.2], [Vector3(0.15, -0.01, -0.02), 0.2], [Vector3(-0.04, -0.23, 0.03), 0.22], [Vector3(0.06, -0.35, 0.02), 0.13]]:
		ball(_beard, BEARD, tuft[0], Vector3(tuft[1], tuft[1] * 0.85, tuft[1] * 0.6), {"dots": 22.0, "stripe": BEARD.darkened(0.3)})
	_hat = joint(_head, Vector3(0.0, 0.55, 0.0))
	_hat_flies = false
	for i: int in 9:
		var angle: float = i * 2.4
		var reach: float = 0.06 + (i % 3) * 0.07
		var leaf: Node3D = joint(_hat, Vector3(cos(angle) * reach, 0.0, sin(angle) * reach))
		leaf.rotation = Vector3(sin(angle) * reach * 3.4, 0.0, -cos(angle) * reach * 3.4)
		tube(leaf, TOPS, Vector3(0.0, 0.17, 0.0), 0.0, 0.075, 0.37 - (i % 3) * 0.05)
		_leaves.append(leaf)
	_gas = swarm(14, GAS, 0.2, {"glow": 0.2})
	for i: int in 3:
		var shot: Node3D = joint(self, Vector3.ZERO)
		_carrot(shot, Vector3.ZERO, 1.4)
		_shots.append(shot)
	_steam = swarm(8, WHITE, 0.1)
	_dust = swarm(10, FELT.lightened(0.35), 0.15)


func _carrot(at: Node3D, where: Vector3, size: float) -> Node3D:
	var holder: Node3D = joint(at, where)
	tube(holder, CARROT, Vector3.ZERO, 0.06 * size, 0.0, 0.3 * size)
	for side: float in [-1.0, 0.0, 1.0]:
		capsule(holder, TOPS, Vector3(side * 0.035 * size, 0.2 * size, 0.0), 0.014 * size, 0.12 * size, {}, Vector3(0.0, 0.0, -side * 28.0))
	return holder


func _reset(_anim: String, _t: float, _time: float) -> void:
	_held.visible = true
	_held.basis = Basis.IDENTITY
	_mouth.scale = Vector3.ONE
	for shot: Node3D in _shots:
		shot.visible = false
	hide_all(_gas)
	hide_all(_steam)
	hide_all(_dust)


func _fly(count: int, flight: float, spread: float) -> void:
	for i: int in count:
		var shot: Node3D = _shots[i]
		shot.visible = flight > 0.0 and flight < 1.0
		var angle: float = (i - (count - 1) * 0.5) * spread
		shot.position = Vector3(sin(angle) * flight * 1.7, 0.85 + sin(flight * PI) * 0.25, 0.35 + cos(angle) * flight * 1.5)
		shot.basis = Basis(Vector3.UP, angle) * Basis(Vector3.RIGHT, flight * 14.0)


func _act(anim: String, t: float, time: float) -> void:
	var sway: float = 0.12
	if anim == "throw" or anim == "fan":
		var wind: float = ease_out(t / 0.42) * (1.0 - gate(0.45, t))
		var out: float = (1.0 - ease_out((t - 0.6) / 0.35)) * gate(0.45, t)
		var snap: float = ease_out((t - 0.45) / 0.1)
		_arms[1].rotation = _arm_rest[1].lerp(Vector3(-3.1, 0.0, 0.45), wind).lerp(Vector3(-1.3, -0.4, -0.1), out * snap)
		_torso.rotation = Vector3(-wind * 0.25 + out * 0.3, wind * 0.55 - out * 0.35, 0.0)
		_held.visible = t < 0.47 or t > 0.88
		if anim == "fan":
			_arms[0].rotation = _arm_rest[0].lerp(Vector3(-3.1, 0.0, -0.45), wind).lerp(Vector3(-1.3, 0.4, 0.1), out * snap)
			_torso.rotation.y = 0.0
			_fly(3, (t - 0.47) / 0.42, 0.55)
		else:
			_fly(1, (t - 0.47) / 0.42, 0.0)
	elif anim == "fart":
		var strain: float = ease_out(t / 0.35) * (1.0 - gate(0.45, t))
		var relief: float = window(t, 0.45, 0.82, 0.1)
		_torso.rotation.x = strain * 0.3 - relief * 0.08
		_body.position.y = -strain * 0.08 + swell(t, 0.45, 0.65) * 0.18
		_head.scale = Vector3.ONE * (1.0 + strain * 0.12)
		_body.position.x = sin(t * 80.0) * 0.025 * strain
		flash(0.3 * strain * gate(0.0, sin(t * TAU * 8.0)))
		look(_eyes, 0.7 * strain, false)
		_mouth.scale = Vector3.ONE * (1.0 + relief * 0.7)
		var out: float = clampf((t - 0.45) / 0.55, 0.0, 1.0)
		for i: int in _gas.size():
			var angle: float = TAU * i / _gas.size()
			var own: float = clampf(out * 1.25 - (i % 3) * 0.1, 0.0, 1.0)
			_gas[i].visible = own > 0.0 and own < 1.0
			_gas[i].position = Vector3(cos(angle) * own * (0.8 + 0.2 * (i % 2)), 0.22 + sin(own * PI) * 0.18 * (i % 3), -0.25 + sin(angle) * own * 0.75)
			_gas[i].scale = Vector3.ONE * (0.15 + own * 0.32) * (1.0 - pow(own, 4.0))
	elif anim == "kick":
		var wind: float = ease_out(t / 0.4) * (1.0 - gate(0.45, t))
		var go: float = swell(t, 0.45, 0.95)
		_body.position = Vector3(0.0, go * 0.22, -wind * 0.3 + go * 0.4)
		_body.rotation.x = -go * 0.55 + wind * 0.2
		_legs[1].rotation.x = wind * 0.8 - go * 1.75
		_legs[1].position.y = _hip + go * 0.1
		_legs[0].rotation.x = go * 0.35
		for i: int in _arms.size():
			_arms[i].rotation = _arm_rest[i] + Vector3(go * 0.9 - wind * 0.4, 0.0, side_of(i) * go * 0.7)
		_mouth.scale = Vector3.ONE * (1.0 + go * 0.8)
		flash(0.5 * wind * gate(0.0, sin(t * TAU * 8.0)))
		spray(_dust, Vector3(0.0, 0.12, -0.35), 0.9, (t - 0.45) / 0.5, 0.15)
	elif anim == "rage":
		_walk(t)
		_body.position.x += sin(t * TAU * 7.0) * 0.025
		_head.scale = Vector3.ONE * (1.06 + 0.05 * sin(t * TAU * 2.0))
		_mouth.scale = Vector3(1.2, 1.9, 1.0)
		for entry: Dictionary in _eyes:
			var open: Node3D = entry["open"]
			open.scale = Vector3.ONE * 1.18
		for i: int in _arms.size():
			_arms[i].rotation = Vector3(-2.4 + sin(t * TAU * 2.0 + i * PI) * 0.45, 0.0, side_of(i) * 0.55)
		fume(_steam, Vector3(0.0, 1.45, 0.2), 0.35, t)
		sway = 0.35
	elif anim == "hurt":
		sway = 0.55 * (1.0 - t)
		_mouth.scale = Vector3.ONE * (1.0 + (1.0 - ease_out(t)))
		spray(_dust, Vector3(0.0, 1.0, 0.3), 0.8, t * 1.5, 0.1)
	elif anim == "death":
		sway = 0.3 * clampf(2.2 - time, 0.0, 1.0)
		_held.basis = Basis(Vector3.BACK, ease_out(time / 0.8) * 1.6)
		var cloud: float = clampf((time - 1.1) / 1.6, 0.0, 1.0)
		for i: int in _gas.size():
			var life: float = fmod(cloud * 2.0 + i * 0.071, 1.0)
			_gas[i].visible = cloud > 0.0 and cloud < 1.0
			_gas[i].position = Vector3(sin(i * 2.4) * (0.2 + life * 0.5), 0.15 + life * 0.8, -0.65 + cos(i * 1.9) * 0.4)
			_gas[i].scale = Vector3.ONE * 0.3 * sin(life * PI)
		spray(_dust, Vector3(0.0, 0.15, -0.5), 0.9, (time - 0.85) / 0.7, 0.2)
	for i: int in _leaves.size():
		_leaves[i].scale = Vector3(1.0, 1.0 + sin(t * TAU * 2.0 + i * 1.7) * sway, 1.0)
	_beard.rotation = Vector3(sin(t * TAU * 2.0) * sway, 0.0, cos(t * TAU) * sway)
