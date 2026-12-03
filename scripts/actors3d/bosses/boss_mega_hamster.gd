extends "res://scripts/actors3d/rig.gd"

const FUR: Color = Color(1.0, 0.45, 0.03)
const FUR_DARK: Color = Color(0.62, 0.24, 0.02)
const PAW: Color = Color(0.8, 0.46, 0.18)
const EAR: Color = Color(1.0, 0.08, 0.86)
const BELLY: Color = Color(0.97, 0.9, 0.72)
const BALD: Color = Color(0.6, 0.58, 0.6)
const SPOT: Color = Color(0.62, 0.1, 0.9)
const RED: Color = Color(1.0, 0.03, 0.1)
const MAW: Color = Color(0.22, 0.02, 0.06)
const TOOTH: Color = Color(0.96, 0.9, 0.68)
const STICK: Color = Color(0.72, 0.72, 0.78)
const MEAT: Color = Color(0.45, 0.2, 0.08)
const BONE: Color = Color(0.93, 0.9, 0.78)
const SEED: Color = Color(0.2, 0.15, 0.1)
const MICROBE: Color = Color(0.4, 1.0, 0.2)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ИДЁТ", "length": 1.2},
	{"id": "spit", "title": "ПЛЕВОК СЕМЕЧКАМИ", "length": 1.5, "turn": 14.0},
	{"id": "slam", "title": "ПРЫЖОК ПУЗОМ", "length": 1.8},
	{"id": "roll", "title": "КАТИТСЯ", "length": 1.6, "turn": 26.0},
	{"id": "rage", "title": "ЯРОСТЬ", "length": 1.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 3.0},
]

var _body: Node3D
var _ball: Node3D
var _head: Node3D
var _cheeks: Array[MeshInstance3D] = []
var _ears: Array[Node3D] = []
var _eyes: Array[Dictionary] = []
var _irises: Array[MeshInstance3D] = []
var _jaw: Node3D
var _tongue: MeshInstance3D
var _paws: Array[Node3D] = []
var _hands: Array[Node3D] = []
var _microbes: Array[MeshInstance3D] = []
var _seeds: Array[MeshInstance3D] = []
var _steam: Array[MeshInstance3D] = []
var _dust: Array[MeshInstance3D] = []
var _ring: MeshInstance3D
var _pool: MeshInstance3D


func build() -> void:
	prepare()
	_body = joint(self, Vector3.ZERO)
	for side: float in [-1.0, 1.0]:
		var paw: Node3D = joint(_body, Vector3(0.42 * side, 0.14, 0.22))
		ball(paw, PAW, Vector3(0.0, -0.02, 0.12), Vector3(0.52, 0.24, 0.62))
		for toe: int in 3:
			ball(paw, BONE, Vector3((toe - 1) * 0.15, -0.07, 0.43), Vector3(0.07, 0.06, 0.1), {}, 1)
		_paws.append(paw)
	_ball = joint(_body, Vector3(0.0, 0.82, 0.0))
	ball(_ball, FUR, Vector3(0.0, -0.03, -0.05), Vector3(1.46, 1.3, 1.16), {"dots": 14.0, "stripe": FUR_DARK})
	ball(_ball, BELLY, Vector3(0.0, -0.26, 0.4), Vector3(0.82, 0.74, 0.5), {"dots": 17.0, "stripe": SPOT})
	for i: int in 4:
		var crack: BoxMesh = BoxMesh.new()
		crack.size = Vector3(0.18, 0.028, 0.02)
		part(_ball, crack, paint(MAW, {}, 0), Vector3(-0.2 + i * 0.12, -0.44 + (0.06 if i % 2 == 0 else 0.0), 0.65 - absf(i - 1.5) * 0.015), Vector3.ONE, Vector3(18.0, 0.0, 34.0 if i % 2 == 0 else -34.0))
	for patch: Array in [[Vector3(-0.64, 0.12, 0.2), 0.34], [Vector3(-0.58, -0.2, 0.32), 0.22], [Vector3(0.62, -0.02, 0.26), 0.3], [Vector3(0.3, 0.45, -0.46), 0.36], [Vector3(-0.35, -0.1, -0.54), 0.3]]:
		ball(_ball, BALD, patch[0], Vector3(patch[1], patch[1], patch[1] * 0.55), {"dots": 30.0, "stripe": BALD.darkened(0.3)}, 1)
	for i: int in 90:
		var up: float = 1.0 - float(i) / 90.0 * 2.0
		var turn: float = float(i) * 2.39996
		var flat: float = sqrt(1.0 - up * up)
		var normal: Vector3 = Vector3(cos(turn) * flat, up, sin(turn) * flat)
		if normal.z > 0.35 and normal.y < 0.7:
			continue
		var spike: MeshInstance3D = tube(_ball, FUR if i % 3 != 0 else FUR_DARK, normal * Vector3(0.73, 0.68, 0.62), 0.0, 0.045, 0.15, {}, Vector3.ZERO, 1)
		spike.basis = Basis(Quaternion(Vector3.UP, (normal + Vector3(0.0, -0.5, -0.2)).normalized()))
	var bone: Node3D = joint(_ball, Vector3(0.7, -0.28, 0.22))
	tube(bone, BONE, Vector3(0.0, 0.0, 0.0), 0.035, 0.035, 0.3, {}, Vector3(0.0, 0.0, 55.0))
	ball(bone, BONE, Vector3(-0.13, 0.09, 0.0), Vector3.ONE * 0.11)
	ball(bone, BONE, Vector3(0.13, -0.09, 0.0), Vector3.ONE * 0.11)
	for side: float in [-1.0, 1.0]:
		var hand: Node3D = joint(_ball, Vector3(0.58 * side, -0.14, 0.42))
		capsule(hand, FUR_DARK, Vector3(0.04 * side, -0.08, 0.06), 0.11, 0.3, {}, Vector3(-30.0, 0.0, 20.0 * side))
		ball(hand, PAW, Vector3(0.07 * side, -0.2, 0.15), Vector3(0.21, 0.18, 0.2))
		_hands.append(hand)
		_cheeks.append(ball(_ball, FUR, Vector3(0.52 * side, -0.02, 0.42), Vector3(0.5, 0.44, 0.44), {"dots": 19.0, "stripe": PAW}))
	for side: float in [-1.0, 1.0]:
		ball(_ball, FUR_DARK, Vector3(0.57 * side, -0.34, -0.2), Vector3(0.46, 0.66, 0.74), {"dots": 15.0, "stripe": FUR})
		var heel: Node3D = joint(_body, Vector3(0.66 * side, 0.1, -0.3))
		ball(heel, PAW, Vector3(0.0, -0.01, 0.06), Vector3(0.34, 0.2, 0.72))
		ball(heel, EAR, Vector3(0.0, -0.02, -0.3), Vector3(0.2, 0.13, 0.1), {}, 1)
		for toe: int in 3:
			ball(heel, BONE, Vector3((toe - 1) * 0.1, -0.05, 0.44), Vector3(0.06, 0.05, 0.1), {}, 1)
	for i: int in 7:
		var along: float = -0.25 + i * 0.36
		var spine: Vector3 = Vector3(0.0, cos(along) * 0.66, -sin(along) * 0.6)
		ball(_ball, FUR_DARK.darkened(0.35), spine, Vector3(0.3 - absf(i - 2.5) * 0.025, 0.16, 0.2), {}, 1)
	var tail: Node3D = joint(_ball, Vector3(0.0, -0.34, -0.58))
	capsule(tail, EAR, Vector3(0.0, 0.02, -0.13), 0.085, 0.36, {}, Vector3(-68.0, 0.0, 0.0))
	ball(tail, EAR.darkened(0.3), Vector3(0.0, 0.09, -0.3), Vector3.ONE * 0.14)
	ball(_ball, BELLY, Vector3(0.0, -0.4, -0.48), Vector3(0.62, 0.4, 0.32), {"dots": 22.0, "stripe": PAW}, 1)
	ball(_ball, MAW, Vector3(0.0, -0.37, -0.63), Vector3(0.1, 0.07, 0.05), {}, 0)
	ball(_ball, FUR_DARK, Vector3(0.0, 0.26, 0.5), Vector3(0.7, 0.5, 0.46), {"dots": 18.0, "stripe": FUR}, 1)
	for side: float in [-1.0, 1.0]:
		ball(_ball, BELLY, Vector3(0.62 * side, -0.4, 0.1), Vector3(0.24, 0.34, 0.6), {"dots": 19.0, "stripe": PAW}, 1)
	_head = joint(_ball, Vector3(0.0, 0.34, 0.66))
	ball(_head, BELLY, Vector3(0.0, -0.08, 0.17), Vector3(0.44, 0.27, 0.34), {"dots": 24.0, "stripe": PAW})
	ball(_head, FUR, Vector3(0.0, 0.06, -0.06), Vector3(0.92, 0.7, 0.52), {"dots": 18.0, "stripe": FUR_DARK})
	_eyes = [eye(_head, Vector3(-0.2, 0.15, 0.18), 0.23), eye(_head, Vector3(0.22, 0.13, 0.19), 0.18)]
	for entry: Dictionary in _eyes:
		var pupil: MeshInstance3D = entry["pupil"]
		pupil.material_override = paint(RED, {"glow": 0.7}, 0)
		_irises.append(pupil)
	for side: float in [-1.0, 1.0]:
		var brow: BoxMesh = BoxMesh.new()
		brow.size = Vector3(0.28, 0.065, 0.1)
		part(_head, brow, paint(FUR_DARK, {}, 2), Vector3(0.21 * side, 0.31, 0.2), Vector3.ONE, Vector3(0.0, 0.0, 20.0 * side))
		var ear: Node3D = joint(_head, Vector3(0.37 * side, 0.34, -0.08))
		ball(ear, EAR, Vector3(0.05 * side, 0.12, 0.0), Vector3(0.28, 0.36, 0.14))
		ball(ear, EAR.darkened(0.45), Vector3(0.05 * side, 0.11, 0.06), Vector3(0.16, 0.22, 0.05), {}, 0)
		_ears.append(ear)
	var skewer: Node3D = joint(_ears[1], Vector3(0.06, 0.16, 0.02))
	tube(skewer, STICK, Vector3.ZERO, 0.018, 0.018, 0.72, {}, Vector3(0.0, 0.0, -58.0), 1)
	tube(skewer, STICK, Vector3(0.33, 0.21, 0.0), 0.0, 0.03, 0.09, {}, Vector3(0.0, 0.0, -58.0), 1)
	ball(skewer, MEAT, Vector3(0.18, 0.115, 0.0), Vector3(0.14, 0.12, 0.14), {"dots": 40.0, "stripe": MAW})
	ball(skewer, Color(0.4, 0.85, 0.2), Vector3(0.1, 0.065, 0.0), Vector3(0.1, 0.09, 0.1))
	ball(skewer, MEAT, Vector3(-0.2, -0.125, 0.0), Vector3(0.13, 0.12, 0.13), {"dots": 40.0, "stripe": MAW})
	ball(_head, EAR, Vector3(0.0, 0.0, 0.34), Vector3(0.16, 0.11, 0.12))
	for side: float in [-1.0, 1.0]:
		for hair: int in 3:
			tube(_head, WHITE, Vector3(0.25 * side, -0.07 - hair * 0.035, 0.22), 0.004, 0.006, 0.34, {}, Vector3(0.0, 0.0, (78.0 + hair * 13.0) * side), 0)
	_jaw = joint(_head, Vector3(0.0, -0.2, 0.25))
	ball(_jaw, MAW, Vector3.ZERO, Vector3(0.4, 0.17, 0.16), {}, 1)
	for i: int in 5:
		tube(_jaw, TOOTH, Vector3(-0.13 + i * 0.065, 0.055, 0.07), 0.032, 0.0, 0.09 + 0.02 * float(i % 2), {}, Vector3.ZERO, 1)
		if i < 4:
			tube(_jaw, TOOTH, Vector3(-0.1 + i * 0.065, -0.055, 0.07), 0.0, 0.028, 0.07, {}, Vector3.ZERO, 1)
	_tongue = ball(_jaw, EAR, Vector3(0.04, -0.05, 0.075), Vector3(0.14, 0.08, 0.12))
	_microbes = swarm(6, MICROBE, 0.085, {"glow": 0.35})
	for microbe: MeshInstance3D in _microbes:
		ball(microbe, BLACK, Vector3(0.18, 0.1, 0.42), Vector3.ONE * 0.28, {}, 0)
		ball(microbe, WHITE, Vector3(-0.2, 0.14, 0.4), Vector3.ONE * 0.34, {}, 0)
	_seeds = swarm(10, SEED, 0.08)
	_steam = swarm(10, Color(0.9, 0.9, 0.95), 0.12)
	_dust = swarm(14, Color(0.66, 0.58, 0.5), 0.15)
	var torus: TorusMesh = TorusMesh.new()
	torus.inner_radius = 0.9
	torus.outer_radius = 1.0
	_ring = part(self, torus, paint(Color(1.0, 0.8, 0.3), {"glow": 1.0}, 0), Vector3(0.0, 0.03, 0.0))
	_pool = tube(self, Color(0.42, 0.02, 0.06), Vector3(0.0, 0.006, 0.0), 1.0, 1.05, 0.012, {}, Vector3.ZERO, 1)


func pose(anim: String, time: float, length: float) -> void:
	var t: float = time / length
	var wave: float = sin(t * TAU)
	_body.position = Vector3.ZERO
	_body.rotation = Vector3.ZERO
	_body.scale = Vector3.ONE
	_ball.position = Vector3(0.0, 0.82, 0.0)
	_ball.rotation = Vector3.ZERO
	_ball.scale = Vector3(1.0 + wave * 0.015, 1.0 - wave * 0.015, 1.0 + wave * 0.02)
	_head.rotation = Vector3(wave * 0.03, 0.0, 0.0)
	_jaw.scale = Vector3(1.0, 1.0 + wave * 0.12, 1.0)
	_tongue.position = Vector3(0.04, -0.05, 0.075)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_paws[i].position = Vector3(0.42 * side, 0.14, 0.22)
		_paws[i].rotation = Vector3.ZERO
		_hands[i].rotation = Vector3.ZERO
		_cheeks[i].scale = Vector3(0.5, 0.44, 0.44) * (1.0 + 0.04 * sin(t * TAU * 2.0 + i))
		_ears[i].rotation = Vector3(0.0, 0.0, sin(t * TAU * 2.0 + i * 2.0) * 0.08)
	for piece: MeshInstance3D in _seeds + _steam + _dust:
		piece.visible = false
	_ring.visible = false
	_pool.visible = false
	flash(0.0)
	look(_eyes, blink(time, 2.1), false, Vector2(wave * 0.4, -0.2))
	_stare(1.0)
	_crawl(t, 1.0)
	if anim == "walk":
		_walk_pose(t)
	elif anim == "spit":
		_spit_pose(t)
	elif anim == "slam":
		_slam_pose(t)
	elif anim == "roll":
		_roll_pose(t)
	elif anim == "rage":
		_rage_pose(t)
	elif anim == "hurt":
		_hurt_pose(t)
	elif anim == "death":
		_death_pose(time)


func _stare(wide: float) -> void:
	for i: int in _irises.size():
		_irises[i].scale = Vector3.ONE * float(_eyes[i]["size"]) * 0.42 * wide


func _crawl(t: float, alive: float) -> void:
	for i: int in _microbes.size():
		var life: float = fmod(t + float(i) / _microbes.size(), 1.0)
		var side: float = -1.0 if i % 2 == 0 else 1.0
		_microbes[i].visible = alive > 0.0
		_microbes[i].position = Vector3(side * (0.06 + life * 0.42), 0.42 - life * 0.4 + absf(sin(life * 20.0)) * 0.03, 0.66 + life * 0.18) + _body.position
		_microbes[i].scale = Vector3.ONE * 0.085 * sin(life * PI) * alive


func _walk_pose(t: float) -> void:
	var swing: float = sin(t * TAU)
	var hop: float = absf(cos(t * TAU))
	var squash: float = pow(1.0 - hop, 3.0)
	_body.position = Vector3(swing * 0.09, hop * 0.07, 0.0)
	_body.rotation.z = -swing * 0.09
	_ball.rotation = Vector3(0.08, swing * 0.16, 0.0)
	_ball.scale = Vector3(1.0 + squash * 0.1, 1.0 - squash * 0.11, 1.0 + squash * 0.07)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_paws[i].position = Vector3(0.42 * side, 0.14 + maxf(swing * side, 0.0) * 0.17, 0.22 + swing * side * 0.2)
		_paws[i].rotation.x = -maxf(swing * side, 0.0) * 0.35
		_hands[i].rotation.x = -swing * side * 0.45
		_ears[i].rotation.z = side * squash * 0.4
	for i: int in 6:
		var own: float = fmod(t * 2.0 + float(i % 2) * 0.1, 1.0)
		_dust[i].visible = own < 0.5
		_dust[i].position = Vector3((-0.5 if t < 0.5 else 0.5) + (i - 2.5) * 0.13 * own * 3.0, 0.07 + own * 0.18, 0.3 - own * 0.5)
		_dust[i].scale = Vector3.ONE * 0.18 * (1.0 - own * 2.0)


func _spit_pose(t: float) -> void:
	var puff: float = ease_out(t / 0.45) * (1.0 - gate(0.5, t))
	var out: float = (1.0 - ease_out((t - 0.5) / 0.4)) * gate(0.5, t)
	for i: int in 2:
		_cheeks[i].scale = Vector3(0.5, 0.44, 0.44) * (1.0 + puff * 0.55 - out * 0.2)
	_ball.rotation.x = -puff * 0.22 + out * 0.28
	_ball.scale = Vector3(1.0 + puff * 0.07, 1.0 + puff * 0.03, 1.0 - out * 0.1)
	_body.position.z = -out * 0.18
	_jaw.scale = Vector3(1.0 - puff * 0.5 + out * 0.4, 1.0 - puff * 0.7 + out * 1.6, 1.0)
	look(_eyes, 0.55 * puff, false)
	var flight: float = (t - 0.5) / 0.45
	if flight > 0.0 and flight < 1.0:
		for i: int in 10:
			var spread: float = (i % 5 - 2.0) * 0.3
			var own: float = clampf(flight * 1.3 - (i / 5) * 0.22, 0.0, 1.0)
			_seeds[i].visible = own > 0.0 and own < 1.0
			_seeds[i].position = Vector3(sin(spread) * own * 1.8, 0.82 - own * own * 0.4, 0.75 + cos(spread) * own * 1.5)
			_seeds[i].scale = Vector3(0.07, 0.06, 0.13)


func _slam_pose(t: float) -> void:
	var crouch: float = ease_out(t / 0.28) * (1.0 - gate(0.3, t))
	var air: float = clampf((t - 0.3) / 0.28, 0.0, 1.0)
	var height: float = sin(air * PI) * 1.05
	var flat: float = (1.0 - ease_out((t - 0.58) / 0.35)) * gate(0.58, t)
	_body.position.y = height
	_ball.position.y = 0.82 - crouch * 0.16 - flat * 0.3
	_ball.scale = Vector3(1.0 + crouch * 0.18 + flat * 0.34 - sin(air * PI) * 0.1, 1.0 - crouch * 0.22 - flat * 0.38 + sin(air * PI) * 0.14, 1.0 + crouch * 0.1 + flat * 0.24)
	_ball.rotation.x = air * 0.35 * (1.0 - gate(0.58, t))
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_hands[i].rotation = Vector3(-sin(air * PI) * 1.2, 0.0, side * (sin(air * PI) * 0.9 + flat * 0.6))
		_ears[i].rotation.z = side * (flat * 0.7 - sin(air * PI) * 0.4)
		_paws[i].position.x = side * (0.42 + flat * 0.2)
	_jaw.scale = Vector3(1.0 + flat * 0.3, 1.0 + sin(air * PI) * 1.2 + flat * 0.6, 1.0)
	var burst: float = (t - 0.58) / 0.36
	if burst > 0.0 and burst < 1.0:
		_ring.visible = burst < 0.75
		_ring.scale = Vector3(1.0, 0.25 * (1.0 - burst), 1.0) * (0.5 + ease_out(burst) * 1.3)
		for i: int in 14:
			var angle: float = TAU * i / 14.0
			_dust[i].visible = true
			_dust[i].position = Vector3(cos(angle) * (0.7 + ease_out(burst) * 0.9), 0.07 + sin(burst * PI) * 0.28, sin(angle) * (0.55 + ease_out(burst) * 0.8))
			_dust[i].scale = Vector3.ONE * 0.24 * (1.0 - burst)
		for i: int in 10:
			var angle: float = TAU * i / 10.0 + 0.3
			_seeds[i].visible = true
			_seeds[i].position = Vector3(cos(angle) * (0.8 + burst * 1.5), 0.2, sin(angle) * (0.7 + burst * 1.2))


func _roll_pose(t: float) -> void:
	var curl: float = ease_out(t / 0.18) * (1.0 - ease_out((t - 0.82) / 0.18))
	var spin: float = clampf((t - 0.18) / 0.64, 0.0, 1.0)
	_ball.rotation.x = spin * TAU * 3.0
	_ball.position.y = 0.82 - curl * 0.1 + absf(sin(spin * TAU * 3.0)) * 0.1 * curl
	_ball.scale = Vector3.ONE * (1.0 - curl * 0.06)
	_body.position = Vector3(sin(spin * TAU * 5.0) * 0.04, 0.0, sin(spin * PI) * 0.25)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_paws[i].position = Vector3(side * 0.42, 0.14 + curl * 0.3, 0.22 - curl * 0.4)
		_hands[i].rotation.x = curl * 1.2
		_ears[i].rotation.z = -side * curl * 0.9
	look(_eyes, curl * 0.7, false)
	_crawl(t, 1.0 - curl)
	if spin > 0.0 and spin < 1.0:
		for i: int in 8:
			var own: float = fmod(t * 7.0 + i * 0.13, 1.0)
			_dust[i].visible = true
			_dust[i].position = Vector3(sin(i * 2.2) * 0.55, 0.06 + own * 0.3, -0.35 - own * 0.8 + _body.position.z)
			_dust[i].scale = Vector3.ONE * 0.24 * (1.0 - own)


func _rage_pose(t: float) -> void:
	var shake: float = sin(t * TAU * 9.0)
	_body.position.x = shake * 0.025
	_ball.scale = Vector3.ONE * (1.06 + 0.035 * sin(t * TAU * 2.0))
	_ball.rotation.x = -0.1
	_jaw.scale = Vector3(1.25, 1.9 + shake * 0.15, 1.0)
	_tongue.position.z = 0.1 + shake * 0.015
	look(_eyes, 0.25, false, Vector2(shake * 0.5, -0.2))
	for entry: Dictionary in _eyes:
		var open: Node3D = entry["open"]
		open.scale = Vector3.ONE * 1.18
	_stare(1.65)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_hands[i].rotation = Vector3(-1.1 + shake * 0.2, 0.0, side * 0.5)
		_ears[i].rotation.z = side * shake * 0.2
	for i: int in 10:
		var side: float = -1.0 if i % 2 == 0 else 1.0
		var own: float = fmod(t * 2.0 + float(i / 2) * 0.2, 1.0)
		_steam[i].visible = true
		_steam[i].position = Vector3(side * (0.52 + own * 0.45), 1.5 + own * 0.45, 0.3)
		_steam[i].scale = Vector3.ONE * (0.07 + own * 0.17) * (1.0 - own * own)


func _hurt_pose(t: float) -> void:
	var hit: float = 1.0 - ease_out(t)
	flash(1.0 if t < 0.1 or (t > 0.2 and t < 0.27) else 0.0)
	_body.position = Vector3(sin(t * 55.0) * 0.08 * hit, 0.0, -0.28 * hit)
	_ball.rotation = Vector3(-0.34 * hit, sin(t * 22.0) * 0.18 * hit, 0.0)
	_ball.scale = Vector3(1.0 + sin(t * 34.0) * 0.12 * hit, 1.0 - sin(t * 34.0) * 0.12 * hit, 1.0)
	_jaw.scale = Vector3(1.0, 1.0 + hit * 1.3, 1.0)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_hands[i].rotation = Vector3(-0.6 * hit, 0.0, side * 1.0 * hit)
		_ears[i].rotation.z = side * hit * 0.8
	look(_eyes, 0.9 * hit, false)
	for i: int in 10:
		_seeds[i].visible = t < 0.65
		_seeds[i].position = Vector3(cos(i * 1.9) * t * 1.5, 1.0 + sin(t * 4.5) * 0.4 - t * 0.7, 0.5 + sin(i * 2.7) * t * 0.7)
		_seeds[i].scale = Vector3.ONE * 0.07 * (1.0 - t)


func _death_pose(time: float) -> void:
	var swell: float = ease_out(time / 1.0) * (1.0 - gate(1.05, time))
	var pop: float = clampf((time - 1.05) / 0.8, 0.0, 1.0)
	var slump: float = ease_out((time - 1.05) / 0.5)
	flash(1.0 if time < 0.09 or (time > 0.98 and time < 1.1) else 0.0)
	_body.position.x = sin(time * 45.0) * 0.05 * swell
	_ball.position.y = 0.82 - slump * 0.44
	_ball.scale = Vector3.ONE * (1.0 + swell * 0.24) * Vector3(1.0 + slump * 0.3, 1.0 - slump * 0.46, 1.0 + slump * 0.2)
	_ball.rotation = Vector3(-slump * 0.16, 0.0, slump * 0.12)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_cheeks[i].scale = Vector3(0.5, 0.44, 0.44) * (1.0 + swell * 0.5 - slump * 0.35)
		_hands[i].rotation = Vector3(-swell * 0.8, 0.0, side * (swell * 0.8 + slump * 0.9))
		_paws[i].position.x = side * (0.42 + slump * 0.25)
		_paws[i].rotation.y = side * slump * 0.5
		_ears[i].rotation.z = -side * slump * 0.8
	_jaw.scale = Vector3(1.0 + slump * 0.3, 1.0 + swell * 0.8 + slump * 1.0, 1.0)
	_tongue.position = Vector3(0.04 + slump * 0.08, -0.05 - slump * 0.07, 0.075 + slump * 0.07)
	look(_eyes, 0.0, time > 0.25)
	_crawl(time / 1.0, 1.0 - gate(1.05, time))
	if pop > 0.0:
		for i: int in _microbes.size():
			var angle: float = TAU * i / _microbes.size()
			_microbes[i].visible = true
			_microbes[i].position = Vector3(cos(angle) * ease_out(pop) * 1.6, maxf(sin(pop * PI) * 0.8, 0.08), 0.3 + sin(angle) * ease_out(pop) * 1.0)
			_microbes[i].scale = Vector3.ONE * 0.13
		for i: int in 10:
			var angle: float = TAU * i / 10.0 + 0.5
			_seeds[i].visible = true
			_seeds[i].position = Vector3(cos(angle) * ease_out(pop) * 1.5, maxf(sin(pop * PI) * (0.9 + 0.1 * (i % 3)), 0.05), sin(angle) * ease_out(pop) * 1.1)
			_seeds[i].scale = Vector3.ONE * 0.11
		for i: int in 14:
			_dust[i].visible = pop < 0.85
			var angle: float = TAU * i / 14.0
			_dust[i].position = Vector3(cos(angle) * ease_out(pop) * 1.4, 0.25 + pop * 0.3, sin(angle) * ease_out(pop) * 1.0)
			_dust[i].scale = Vector3.ONE * 0.3 * (1.0 - pop)
	var pool: float = ease_out((time - 1.15) / 1.4)
	_pool.visible = pool > 0.0
	_pool.scale = Vector3(pool * 1.25, 1.0, pool * 0.95)
