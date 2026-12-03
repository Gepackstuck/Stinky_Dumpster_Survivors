extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.52, 0.85, 0.48)
const HAIR: Color = Color(1.0, 0.07, 0.82)
const HOODIE: Color = Color(0.55, 0.1, 0.85)
const PANTS: Color = Color(0.22, 0.2, 0.3)
const SNEAKER: Color = Color(0.92, 0.92, 0.9)
const HALO: Color = Color(1.0, 0.98, 0.88)
const GOLD: Color = Color(1.0, 0.8, 0.1)
const PHONE: Color = Color(0.1, 0.08, 0.12)
const SCREEN: Color = Color(1.0, 0.1, 0.85)
const STICK: Color = Color(0.65, 0.67, 0.72)
const BONE: Color = Color(0.92, 0.9, 0.76)
const GORE: Color = Color(0.4, 0.04, 0.08)
const WORM: Color = Color(1.0, 0.5, 0.55)
const TONGUE: Color = Color(1.0, 0.3, 0.45)
const LIPS: Color = Color(0.95, 0.15, 0.35)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "selfie", "title": "СЕЛФИ", "length": 3.2},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.8},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _jaw: Node3D
var _tongue: Node3D
var _lips: Node3D
var _heart: Node3D
var _selfie: Node3D
var _lit: MeshInstance3D
var _worm: Array[Node3D] = []
var _ring: Array[MeshInstance3D] = []
var _flash: MeshInstance3D
var _likes: Array[MeshInstance3D] = []
var _shards: Array[MeshInstance3D] = []


func _dress() -> void:
	_arm_rest = [Vector3.ZERO, Vector3(-0.55, 0.0, 0.35)]
	_shoulder = Vector2(0.23, 0.43)
	make_legs(PANTS, SNEAKER, 0.068, Vector3(0.19, 0.12, 0.3))
	tube(_torso, HOODIE, Vector3(0.0, 0.25, 0.0), 0.2, 0.29, 0.52)
	ball(_torso, HOODIE, Vector3(0.0, 0.47, -0.01), Vector3(0.46, 0.2, 0.36))
	ball(_torso, HOODIE.darkened(0.2), Vector3(0.0, 0.48, -0.19), Vector3(0.36, 0.26, 0.2))
	ball(_torso, GORE, Vector3(-0.1, 0.21, 0.235), Vector3(0.2, 0.24, 0.1), {}, 1)
	for i: int in 3:
		box(_torso, BONE, Vector3(-0.1, 0.28 - i * 0.07, 0.29), Vector3(0.18, 0.022, 0.02), Vector3(0.0, -12.0, -8.0), {}, 1)
	_heart = joint(_torso, Vector3(-0.1, 0.2, 0.28))
	for side: float in [-1.0, 1.0]:
		ball(_heart, Color(1.0, 0.1, 0.25), Vector3(0.022 * side, 0.014, 0.012), Vector3(0.062, 0.058, 0.04), {"glow": 0.5}, 0)
	tube(_heart, Color(1.0, 0.1, 0.25), Vector3(0.0, -0.028, 0.012), 0.043, 0.0, 0.055, {"glow": 0.5}, Vector3.ZERO, 0)
	for i: int in 9:
		var angle: float = -1.35 + i * 0.34
		ball(_torso, GOLD, Vector3(sin(angle) * 0.17, 0.47 - cos(angle) * 0.12, cos(angle) * 0.1 + 0.15), Vector3.ONE * 0.045, {}, 1)
	make_arms(HOODIE, SKIN, 0.068, 0.13)
	_selfie = joint(_arms[1], Vector3(0.17, -0.29, 0.07))
	tube(_selfie, STICK, Vector3(0.0, 0.17, 0.0), 0.014, 0.014, 0.4)
	var phone: Node3D = joint(_selfie, Vector3(0.0, 0.43, 0.0))
	box(phone, PHONE, Vector3.ZERO, Vector3(0.17, 0.26, 0.035))
	_lit = box(phone, SCREEN, Vector3(0.0, 0.0, 0.021), Vector3(0.13, 0.2, 0.008), Vector3.ZERO, {"glow": 0.9}, 0)
	box(phone, SCREEN, Vector3(0.0, 0.0, -0.021), Vector3(0.12, 0.19, 0.008), Vector3.ZERO, {"glow": 0.7}, 0)
	box(phone, WHITE, Vector3(0.015, 0.02, 0.028), Vector3(0.008, 0.2, 0.004), Vector3(0.0, 0.0, 32.0), {"glow": 1.0}, 0)
	_flash = ball(phone, HALO, Vector3(0.05, 0.1, 0.03), Vector3.ONE * 0.2, {"glow": 1.0}, 0)
	ball(_head, SKIN, Vector3(0.0, 0.26, 0.0), Vector3(0.52, 0.5, 0.48), {"dots": 24.0, "stripe": SKIN.darkened(0.28)})
	_eyes = [eye(_head, Vector3(-0.115, 0.29, 0.21), 0.19)]
	ball(_head, GORE, Vector3(0.13, 0.285, 0.205), Vector3(0.14, 0.16, 0.08), {}, 1)
	for entry: Array in [[-0.115, 0.17], [0.13, 0.16]]:
		ball(_head, SKIN.darkened(0.55), Vector3(entry[0], entry[1], 0.21), Vector3(0.15, 0.045, 0.06), {}, 0)
	var link: Node3D = joint(_head, Vector3(0.13, 0.285, 0.23))
	for i: int in 4:
		capsule(link, WORM, Vector3(0.0, 0.0, 0.03), 0.032 - i * 0.004, 0.095, {}, Vector3(90.0, 0.0, 0.0))
		_worm.append(link)
		link = joint(link, Vector3(0.0, 0.0, 0.065))
	ball(link, WORM, Vector3(0.0, 0.0, 0.01), Vector3.ONE * 0.07)
	for side: float in [-1.0, 1.0]:
		ball(link, BLACK, Vector3(0.018 * side, 0.016, 0.04), Vector3.ONE * 0.018, {}, 0)
	ball(link, LIPS, Vector3(0.0, -0.016, 0.043), Vector3(0.04, 0.025, 0.02), {}, 0)
	ball(_head, SKIN.darkened(0.2), Vector3(0.0, 0.19, 0.25), Vector3(0.075, 0.075, 0.07), {}, 1)
	ball(_head, GORE, Vector3(0.0, 0.095, 0.185), Vector3(0.28, 0.12, 0.12), {}, 0)
	for i: int in 5:
		box(_head, BONE, Vector3(-0.08 + i * 0.04, 0.13, 0.235 - absf(i - 2.0) * 0.008), Vector3(0.028, 0.035, 0.015), Vector3.ZERO, {}, 0)
	_jaw = joint(_head, Vector3(-0.15, 0.09, 0.1))
	capsule(_jaw, GORE, Vector3(0.005, -0.04, 0.02), 0.014, 0.11)
	ball(_jaw, SKIN.darkened(0.12), Vector3(0.14, -0.11, 0.085), Vector3(0.28, 0.1, 0.17), {"dots": 30.0, "stripe": SKIN.darkened(0.35)})
	for i: int in 4:
		box(_jaw, BONE, Vector3(0.08 + i * 0.042, -0.065, 0.14), Vector3(0.028, 0.032, 0.015), Vector3.ZERO, {}, 0)
	_tongue = joint(_jaw, Vector3(0.14, -0.07, 0.15))
	ball(_tongue, TONGUE, Vector3(0.0, -0.035, 0.02), Vector3(0.09, 0.14, 0.045))
	_lips = joint(_head, Vector3(0.0, 0.085, 0.28))
	for side: float in [-1.0, 1.0]:
		ball(_lips, LIPS, Vector3(0.0, 0.032 * side, 0.0), Vector3(0.16, 0.075, 0.1))
	_hat = joint(_head, Vector3(0.0, 0.42, -0.02))
	ball(_hat, HAIR, Vector3(0.0, 0.05, -0.03), Vector3(0.57, 0.25, 0.53), {"dots": 32.0, "stripe": HAIR.darkened(0.35)})
	ball(_hat, HAIR, Vector3(-0.17, 0.0, 0.16), Vector3(0.24, 0.2, 0.2), {"dots": 32.0, "stripe": HAIR.darkened(0.35)}, 1)
	for i: int in 5:
		tube(_hat, HAIR, Vector3(-0.12 + i * 0.08, 0.17, 0.06), 0.0, 0.055, 0.15, {}, Vector3(30.0, 0.0, (i - 2.0) * 22.0), 1)
	var halo: Node3D = joint(_hat, Vector3(0.0, 0.25, -0.02))
	halo.rotation = Vector3(0.12, 0.0, 0.1)
	for i: int in 18:
		var angle: float = TAU * i / 18.0
		_ring.append(ball(halo, HALO, Vector3(cos(angle) * 0.33, 0.0, sin(angle) * 0.3), Vector3(0.095, 0.075, 0.095), {"glow": 0.85}, 1))
	_likes = swarm(6, Color(1.0, 0.15, 0.3), 0.08, {"glow": 0.8})
	_shards = swarm(7, SCREEN, 0.05, {"glow": 0.6})


func _reset(_anim: String, t: float, _time: float) -> void:
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.0)
	_jaw.rotation = Vector3(0.0, 0.0, -0.12 + sin(t * TAU * 2.0) * 0.1)
	_tongue.scale = Vector3(1.0, 0.3, 1.0)
	_lips.visible = false
	_jaw.visible = true
	_flash.visible = false
	_selfie.visible = true
	hide_all(_likes)
	hide_all(_shards)


func _act(anim: String, t: float, time: float) -> void:
	for i: int in _worm.size():
		var phase: float = t * TAU * 2.0 - i * 1.2
		_worm[i].rotation = Vector3(sin(phase) * 0.45, cos(phase * 0.5 + i) * 0.4 + (0.35 if i == 0 else 0.0), 0.0)
	for i: int in _ring.size():
		var lamp: float = 1.0 if (i + int(t * 18.0)) % 6 < 4 else 0.0
		_ring[i].material_override = paint(HALO if lamp > 0.0 else HALO.darkened(0.55), {"glow": 0.85 * lamp}, 1)
	_lit.scale = Vector3.ONE * (1.0 + 0.03 * sin(t * TAU * 6.0))
	_heart.scale = Vector3.ONE * (1.0 + 0.3 * pow(maxf(sin(t * TAU * 3.0), 0.0), 6.0))
	upright(_selfie, 1, 0.12, -0.3)
	if anim == "selfie":
		_pose_selfie(t)
	elif anim == "walk":
		_arms[1].rotation = Vector3(-0.9, 0.0, 0.3 + sin(t * TAU) * 0.08)
		upright(_selfie, 1, 0.1, -0.35 + sin(t * TAU) * 0.2)
		_jaw.rotation.z = -0.12 + sin(t * TAU * 2.0) * 0.32
		_head.rotation.z = 0.12
	elif anim == "dash":
		upright(_selfie, 1, swell(t, 0.22, 0.77) * 1.3, -0.35)
		_jaw.rotation = Vector3(swell(t, 0.22, 0.77) * 0.8, 0.0, -0.2)
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		upright(_selfie, 1, 0.0, -0.3 - hit * 2.2)
		_jaw.rotation = Vector3(0.9 * hit, 0.0, -0.12 - 0.7 * hit + sin(t * 40.0) * 0.4 * hit)
		spray(_shards, Vector3(0.45, 1.1, 0.2), 0.8, t * 1.5, 0.05)
	elif anim == "death":
		var fall: float = ease_out(time / 0.9)
		upright(_selfie, 1, fall * 1.4, -0.9)
		_jaw.rotation = Vector3(0.5 * fall, 0.0, -0.12 - 0.9 * fall)
		_selfie.visible = true
		spray(_shards, Vector3(0.6, 0.45, -0.3), 0.7, (time - 0.9) / 0.8, 0.055)


func _pose_selfie(t: float) -> void:
	var lift: float = window(t, 0.06, 0.82, 0.16)
	_arms[1].rotation = _arm_rest[1].lerp(Vector3(-1.75, -0.25, 0.75), lift)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.12 * lift)
	upright(_selfie, 1, 0.12 + 0.3 * lift, -0.3 - 0.3 * lift)
	_arms[0].rotation = Vector3(-2.0 * lift, 0.4 * lift, -0.9 * lift)
	_torso.rotation = Vector3(_stoop - 0.08 * lift, 0.18 * lift, 0.12 * lift)
	_head.rotation = Vector3(-0.12 * lift, 0.3 * lift, -0.22 * lift)
	var duck: float = window(t, 0.2, 0.42, 0.06)
	var tongue: float = window(t, 0.52, 0.76, 0.06)
	_lips.visible = duck > 0.1
	_lips.scale = Vector3.ONE * (duck * (1.0 + 0.1 * sin(t * 30.0)))
	_jaw.visible = duck < 0.5
	_jaw.rotation.z = -0.12 - tongue * 0.1
	_tongue.scale = Vector3(1.0 + tongue * 0.2, 0.3 + tongue * 1.35, 1.0)
	_tongue.rotation.z = sin(t * TAU * 7.0) * 0.35 * tongue
	look(_eyes, 0.55 * duck, false, Vector2(0.9 * lift, 0.5 * lift))
	_flash.visible = (t > 0.4 and t < 0.45) or (t > 0.72 and t < 0.77)
	if t > 0.42:
		for i: int in _likes.size():
			var own: float = clampf((t - 0.42) * 2.2 - i * 0.13, 0.0, 1.0)
			_likes[i].visible = own > 0.0 and own < 1.0
			_likes[i].position = Vector3(0.45 + sin(own * 8.0 + i) * 0.12, 1.35 + own * 0.55, 0.25)
			_likes[i].scale = Vector3(0.09, 0.08, 0.045) * sin(own * PI)
