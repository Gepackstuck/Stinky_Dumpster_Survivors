extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.94, 0.68, 0.53)
const DRESS: Color = Color(1.0, 0.08, 0.8)
const APRON: Color = Color(0.93, 0.92, 0.88)
const STRAW: Color = Color(1.0, 0.9, 0.08)
const BAND: Color = Color(0.95, 0.06, 0.16)
const BLUSH: Color = Color(1.0, 0.36, 0.42)
const HAIR: Color = Color(0.6, 0.32, 0.1)
const BOOT: Color = Color(0.35, 0.18, 0.1)
const BUCKET: Color = Color(0.62, 0.65, 0.72)
const MANURE: Color = Color(0.4, 0.23, 0.05)
const WORM: Color = Color(1.0, 0.45, 0.55)
const LEAF: Color = Color(0.25, 0.9, 0.15)
const TOOTH: Color = Color(0.9, 0.84, 0.45)
const BLOOD: Color = Color(0.8, 0.02, 0.07)
const STEEL: Color = Color(0.74, 0.76, 0.82)
const WATER: Color = Color(0.55, 0.4, 0.1)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "water", "title": "ПОЛИВАЕТ РАССАДУ", "length": 3.2},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.95},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛА", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _bucket: Node3D
var _trowel: Node3D
var _flowers: Array[Node3D] = []
var _maws: Array[Node3D] = []
var _sprouts: Array[Node3D] = []
var _worms: Array[Node3D] = []
var _pour: Array[MeshInstance3D] = []
var _blood: Array[MeshInstance3D] = []


func _dress() -> void:
	_shoulder = Vector2(0.25, 0.43)
	_arm_rest = [Vector3(-0.2, 0.0, -0.08), Vector3(-0.35, 0.0, 0.1)]
	_pool_color = MANURE
	make_legs(SKIN, BOOT, 0.075, Vector3(0.22, 0.13, 0.3))
	tube(_torso, DRESS, Vector3(0.0, 0.21, 0.0), 0.2, 0.44, 0.54)
	ball(_torso, DRESS, Vector3(0.0, 0.47, -0.01), Vector3(0.48, 0.22, 0.38))
	box(_torso, APRON, Vector3(0.0, 0.14, 0.38), Vector3(0.34, 0.33, 0.035), Vector3(-22.0, 0.0, 0.0))
	box(_torso, APRON, Vector3(0.0, 0.39, 0.265), Vector3(0.2, 0.13, 0.035), Vector3(-22.0, 0.0, 0.0), {}, 1)
	ball(_torso, MANURE, Vector3(-0.07, 0.1, 0.41), Vector3(0.11, 0.09, 0.03), {}, 0)
	ball(_torso, BLOOD, Vector3(0.09, 0.22, 0.37), Vector3(0.06, 0.1, 0.03), {}, 0)
	make_arms(DRESS, SKIN, 0.07, 0.14)
	for i: int in _arms.size():
		for nail: int in 3:
			ball(_arms[i], MANURE.darkened(0.4), Vector3(side_of(i) * 0.15 + (nail - 1) * 0.035, -0.34, 0.095), Vector3.ONE * 0.03, {}, 0)
	_bucket = joint(_arms[0], Vector3(-0.17, -0.33, 0.09))
	var pail: Node3D = joint(_bucket, Vector3(0.0, -0.1, 0.0))
	tube(pail, BUCKET, Vector3.ZERO, 0.15, 0.11, 0.2)
	tube(pail, BUCKET.darkened(0.4), Vector3(0.0, 0.1, 0.0), 0.158, 0.158, 0.025, {}, Vector3.ZERO, 1)
	ball(pail, MANURE, Vector3(0.0, 0.1, 0.0), Vector3(0.27, 0.1, 0.27))
	var grip: TorusMesh = TorusMesh.new()
	grip.inner_radius = 0.11
	grip.outer_radius = 0.126
	part(_bucket, grip, paint(STEEL, {}, 1), Vector3(0.0, 0.0, 0.0), Vector3(1.0, 1.0, 0.9), Vector3(90.0, 0.0, 0.0))
	for i: int in 3:
		var root: Node3D = joint(pail, Vector3(sin(i * 2.2) * 0.08, 0.13, cos(i * 2.2) * 0.08))
		capsule(root, WORM, Vector3(0.0, 0.035, 0.0), 0.016, 0.1)
		var tip: Node3D = joint(root, Vector3(0.0, 0.075, 0.0))
		capsule(tip, WORM, Vector3(0.0, 0.025, 0.0), 0.014, 0.075)
		_worms.append(root)
		_worms.append(tip)
	_trowel = joint(_arms[1], Vector3(0.17, -0.29, 0.09))
	tube(_trowel, HAIR, Vector3(0.0, 0.01, 0.0), 0.028, 0.028, 0.13)
	tube(_trowel, STEEL, Vector3(0.0, 0.1, 0.0), 0.014, 0.014, 0.07)
	ball(_trowel, STEEL, Vector3(0.0, 0.21, 0.0), Vector3(0.13, 0.2, 0.035))
	ball(_trowel, BLOOD, Vector3(0.0, 0.26, 0.012), Vector3(0.095, 0.11, 0.028), {"glow": 0.2}, 0)
	ball(_head, SKIN, Vector3(0.0, 0.23, 0.0), Vector3(0.52, 0.5, 0.48))
	_eyes = [eye(_head, Vector3(-0.11, 0.29, 0.21), 0.17), eye(_head, Vector3(0.125, 0.28, 0.215), 0.135)]
	for side: float in [-1.0, 1.0]:
		ball(_head, BLUSH, Vector3(0.175 * side, 0.16, 0.18), Vector3(0.14, 0.11, 0.07), {}, 0)
		ball(_head, HAIR, Vector3(0.235 * side, 0.24, -0.05), Vector3(0.15, 0.28, 0.26))
		var shoot: Node3D = joint(_head, Vector3(0.28 * side, 0.22, -0.02))
		shoot.rotation.z = -1.05 * side
		_sprout(shoot, 0.9)
	ball(_head, SKIN.darkened(0.12), Vector3(0.0, 0.2, 0.25), Vector3(0.085, 0.085, 0.085), {}, 1)
	ball(_head, BLOOD.darkened(0.35), Vector3(0.0, 0.08, 0.215), Vector3(0.24, 0.09, 0.08), {}, 1)
	for i: int in 5:
		box(_head, TOOTH if i != 3 else TOOTH.darkened(0.6), Vector3(-0.074 + i * 0.037, 0.098 + absf(i - 2.0) * 0.007, 0.258 - absf(i - 2.0) * 0.012), Vector3(0.03, 0.038, 0.014), Vector3(0.0, 0.0, sin(i * 3.0) * 8.0), {}, 0)
	for entry: Array in [[Vector3(-0.15, 0.4, -0.27), -0.5], [Vector3(0.09, 0.3, -0.31), 0.4], [Vector3(0.19, 0.46, -0.19), -0.9]]:
		var shoot: Node3D = joint(_torso, entry[0])
		shoot.rotation = Vector3(-0.65, 0.0, entry[1] * 0.4)
		_sprout(shoot, 1.25)
	_hat = joint(_head, Vector3(0.0, 0.44, -0.02))
	_hat.rotation = Vector3(-0.14, 0.0, 0.09)
	tube(_hat, STRAW, Vector3(0.0, -0.015, 0.0), 0.43, 0.45, 0.035, {"stripes": 22.0, "stripe": STRAW.darkened(0.25)})
	ball(_hat, STRAW, Vector3(0.0, 0.07, 0.0), Vector3(0.46, 0.26, 0.44))
	tube(_hat, BAND, Vector3(0.0, 0.025, 0.0), 0.235, 0.24, 0.055, {}, Vector3.ZERO, 1)
	for i: int in 3:
		var angle: float = -0.9 + i * 1.5
		var stem: Node3D = joint(_hat, Vector3(sin(angle) * 0.23, 0.09, cos(angle) * 0.23))
		capsule(stem, LEAF, Vector3(0.0, 0.06, 0.0), 0.02, 0.15)
		var bloom: Node3D = joint(stem, Vector3(0.0, 0.14, 0.02))
		for petal: int in 6:
			var turn: float = TAU * petal / 6.0
			ball(bloom, BAND if i != 1 else DRESS, Vector3(cos(turn) * 0.075, sin(turn) * 0.075, -0.015), Vector3(0.075, 0.075, 0.035), {}, 1)
		ball(bloom, BLACK, Vector3(0.0, 0.0, 0.008), Vector3(0.115, 0.115, 0.05), {}, 0)
		var jaw: Node3D = joint(bloom, Vector3(0.0, 0.0, 0.035))
		for tooth: int in 4:
			tube(jaw, WHITE, Vector3(-0.036 + tooth * 0.024, 0.032, 0.0), 0.012, 0.0, 0.032, {}, Vector3.ZERO, 0)
			tube(jaw, WHITE, Vector3(-0.036 + tooth * 0.024, -0.032, 0.0), 0.0, 0.012, 0.032, {}, Vector3.ZERO, 0)
		_flowers.append(stem)
		_maws.append(jaw)
	_pour = swarm(14, WATER, 0.05)
	_blood = swarm(2, BLOOD, 0.032, {"glow": 0.25})


func _sprout(at: Node3D, size: float) -> void:
	capsule(at, LEAF.darkened(0.2), Vector3(0.0, 0.06 * size, 0.0), 0.015 * size, 0.14 * size)
	var top: Node3D = joint(at, Vector3(0.0, 0.13 * size, 0.0))
	for side: float in [-1.0, 1.0]:
		ball(top, LEAF, Vector3(0.045 * side * size, 0.018, 0.0), Vector3(0.095, 0.036, 0.062) * size, {}, 1)
	_sprouts.append(at)
	_sprouts.append(top)


func _reset(_anim: String, _t: float, _time: float) -> void:
	_arms[0].position = Vector3(-_shoulder.x, _shoulder.y, 0.0)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.0)
	_trowel.visible = true
	hide_all(_pour)


func _act(anim: String, t: float, time: float) -> void:
	var bite: float = 0.0
	var reach: float = 0.0
	_bucket.basis = _arms[0].basis.inverse() * Basis(Vector3.FORWARD, sin(t * TAU) * 0.08)
	upright(_trowel, 1, 0.5, -0.4)
	if anim == "water":
		var found: Vector2 = _water(t)
		bite = found.x
		reach = found.y
	elif anim == "walk":
		_bucket.basis = _arms[0].basis.inverse() * Basis(Vector3.RIGHT, -sin(t * TAU) * 0.5)
		upright(_trowel, 1, 0.4 + sin(t * TAU) * 0.4, -0.4)
		reach = 0.15
	elif anim == "dash":
		_bucket.basis = _arms[0].basis.inverse() * Basis(Vector3.RIGHT, swell(t, 0.22, 0.77) * 1.3)
		upright(_trowel, 1, swell(t, 0.22, 0.77) * 1.5, -0.4)
		spray(_pour, Vector3(-0.45, 0.65, 0.0), 0.8, clampf((t - 0.25) / 0.7, 0.0, 1.0), 0.07)
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		_bucket.basis = _arms[0].basis.inverse() * Basis(Vector3.FORWARD, -hit * 2.4)
		upright(_trowel, 1, 0.0, -0.4 - hit * 1.7)
		bite = hit
		spray(_pour, Vector3(-0.45, 0.8, 0.2), 1.1, t * 1.4, 0.075)
	elif anim == "death":
		var fall: float = ease_out(time / 0.9)
		_bucket.basis = _arms[0].basis.inverse() * Basis(Vector3.FORWARD, -fall * 1.8)
		upright(_trowel, 1, fall * 1.5, -0.8)
		reach = fall * 0.5
		bite = 1.0 if fmod(time * 5.0, 1.0) < 0.5 and time < 2.2 else 0.0
	for i: int in _flowers.size():
		var snap: float = maxf(bite, swell(fmod(t * 2.0 + i * 0.33, 1.0), 0.6, 0.9))
		_flowers[i].rotation = Vector3(sin(t * TAU * 2.0 + i * 2.0) * 0.28 + reach * 0.75, 0.0, cos(t * TAU + i * 2.4) * 0.24)
		_flowers[i].scale = Vector3(1.0, 1.0 + reach * 0.6, 1.0)
		var bloom: Node3D = _maws[i].get_parent_node_3d()
		bloom.rotation.x = -_flowers[i].rotation.x * 0.6
		_maws[i].scale = Vector3(1.0, 1.7 - snap * 1.4, 1.0)
		bloom.scale = Vector3.ONE * (1.0 + snap * 0.18)
	for i: int in _sprouts.size():
		_sprouts[i].rotation.x = (-0.65 if i >= 4 and i % 2 == 0 else 0.0) + sin(t * TAU * 2.0 + i) * 0.14
	for i: int in _worms.size():
		_worms[i].rotation = Vector3(sin(t * TAU * 3.0 + i * 1.9) * 0.55, 0.0, cos(t * TAU * 2.0 + i) * 0.55)
	if anim != "death" and anim != "dash":
		var tip: Vector3 = _body.position + Vector3(0.45, 0.78, 0.42)
		drips(_blood, [tip], 0.5, t, 0.03)
	else:
		hide_all(_blood)


func _water(t: float) -> Vector2:
	var live: float = window(t, 0.06, 0.62, 0.16)
	_arms[0].rotation = _arm_rest[0].lerp(Vector3(-2.7, 0.0, -0.85), live)
	_head.rotation = Vector3(0.14 * live, -0.15 * live, 0.1 * live)
	_bucket.basis = _arms[0].basis.inverse() * Basis(Vector3.BACK, -1.9 * live)
	look(_eyes, 0.8 * live, false, Vector2(-0.4, 0.9 * live))
	if t > 0.22 and t < 0.7:
		for i: int in _pour.size():
			var life: float = fmod(t * 6.0 + i * 0.071, 1.0)
			_pour[i].visible = true
			_pour[i].position = Vector3(-0.42 + life * 0.28 + sin(i * 2.1) * life * 0.12, 1.6 - life * life * 0.5, cos(i * 1.7) * 0.1 * life - 0.05)
			_pour[i].scale = Vector3(0.045, 0.085, 0.045)
	var angry: float = window(t, 0.64, 0.9, 0.08)
	var snap: float = angry * gate(0.0, sin(t * TAU * 16.0))
	if angry > 0.0:
		_head.rotation = Vector3(-0.2 * angry, sin(t * 60.0) * 0.12 * angry, 0.0)
		look(_eyes, 0.2, false, Vector2(sin(t * 50.0), 0.8))
	return Vector2(snap, angry)
