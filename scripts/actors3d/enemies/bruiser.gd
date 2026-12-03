extends "res://scripts/actors3d/rig.gd"

const VEST: Color = Color(1.0, 0.45, 0.02)
const VEST_DARK: Color = Color(0.7, 0.24, 0.02)
const STRAP: Color = Color(1.0, 0.94, 0.1)
const FLESH: Color = Color(0.96, 0.66, 0.5)
const HAT: Color = Color(1.0, 0.05, 0.86)
const PANTS: Color = Color(0.36, 0.35, 0.42)
const BOOT: Color = Color(0.3, 0.14, 0.05)
const GUT: Color = Color(0.85, 0.08, 0.14)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.0},
	{"id": "walk", "title": "ХОДЬБА", "length": 1.1},
	{"id": "attack", "title": "УДАР", "length": 1.5},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _body: Node3D
var _torso: Node3D
var _belly: MeshInstance3D
var _head: Node3D
var _hat: Node3D
var _jaw: Node3D
var _arms: Array[Node3D] = []
var _elbows: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _eyes: Array[Dictionary] = []
var _brows: Array[MeshInstance3D] = []
var _ring: MeshInstance3D
var _chunks: Array[MeshInstance3D] = []
var _dust: Array[MeshInstance3D] = []
var _pool: MeshInstance3D
var _stars: Array[MeshInstance3D] = []
var _sweat: Array[MeshInstance3D] = []


func build() -> void:
	prepare()
	_body = joint(self, Vector3.ZERO)
	for side: float in [-1.0, 1.0]:
		var leg: Node3D = joint(_body, Vector3(0.22 * side, 0.42, 0.0))
		capsule(leg, PANTS, Vector3(0.0, -0.15, 0.0), 0.12, 0.38)
		ball(leg, BOOT, Vector3(0.01 * side, -0.35, 0.08), Vector3(0.32, 0.17, 0.44))
		_legs.append(leg)
	_torso = joint(_body, Vector3(0.0, 0.42, 0.0))
	_belly = ball(_torso, VEST, Vector3(0.0, 0.33, 0.0), Vector3(1.0, 0.82, 0.72), {"dots": 17.0, "stripe": VEST_DARK})
	tube(_torso, BLACK, Vector3(0.0, 0.14, 0.0), 0.44, 0.4, 0.09, {}, Vector3.ZERO, 1).scale = Vector3(1.0, 1.0, 0.76)
	ball(_torso, Color(0.75, 0.76, 0.8), Vector3(0.0, 0.14, 0.34), Vector3(0.16, 0.13, 0.06))
	for side: float in [-1.0, 1.0]:
		tube(_torso, STRAP, Vector3(0.26 * side, 0.5, 0.265), 0.035, 0.035, 0.34, {}, Vector3(-28.0, 0.0, 8.0 * side), 1)
		var arm: Node3D = joint(_torso, Vector3(0.44 * side, 0.58, 0.0))
		ball(arm, VEST, Vector3.ZERO, Vector3.ONE * 0.3)
		capsule(arm, FLESH, Vector3(0.11 * side, -0.15, 0.0), 0.11, 0.36, {}, Vector3(0.0, 0.0, 34.0 * side))
		var elbow: Node3D = joint(arm, Vector3(0.2 * side, -0.28, 0.0))
		capsule(elbow, FLESH, Vector3(0.03 * side, -0.12, 0.03), 0.12, 0.32, {}, Vector3(-12.0, 0.0, 12.0 * side))
		ball(elbow, FLESH, Vector3(0.06 * side, -0.31, 0.08), Vector3(0.31, 0.27, 0.29))
		for knuckle: int in 3:
			ball(elbow, FLESH.darkened(0.12), Vector3(0.06 * side + (knuckle - 1) * 0.08, -0.34, 0.215), Vector3.ONE * 0.08, {}, 1)
		_arms.append(arm)
		_elbows.append(elbow)
	_head = joint(_torso, Vector3(0.0, 0.7, 0.04))
	ball(_head, FLESH, Vector3(0.0, 0.17, 0.0), Vector3(0.42, 0.42, 0.38))
	_eyes = [eye(_head, Vector3(-0.085, 0.2, 0.17), 0.12), eye(_head, Vector3(0.085, 0.215, 0.17), 0.095)]
	for side: float in [-1.0, 1.0]:
		var bar: BoxMesh = BoxMesh.new()
		bar.size = Vector3(0.13, 0.035, 0.05)
		_brows.append(part(_head, bar, paint(BLACK, {}, 0), Vector3(0.09 * side, 0.285, 0.2), Vector3.ONE, Vector3(0.0, 0.0, 18.0 * side)))
		ball(_head, FLESH.darkened(0.18), Vector3(0.21 * side, 0.16, 0.0), Vector3(0.08, 0.12, 0.08))
	ball(_head, FLESH.darkened(0.15), Vector3(0.0, 0.13, 0.2), Vector3(0.1, 0.08, 0.09), {}, 1)
	_jaw = joint(_head, Vector3(0.0, 0.055, 0.155))
	ball(_jaw, BLACK, Vector3.ZERO, Vector3(0.21, 0.09, 0.06), {}, 0)
	for x: float in [-0.055, 0.04]:
		ball(_jaw, WHITE, Vector3(x, 0.022, 0.03), Vector3(0.04, 0.045, 0.02), {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.34, 0.0))
	tube(_hat, HAT, Vector3(0.0, 0.07, 0.0), 0.17, 0.23, 0.17)
	tube(_hat, HAT.darkened(0.25), Vector3(0.0, -0.01, 0.0), 0.245, 0.245, 0.05)
	ball(_hat, HAT.darkened(0.25), Vector3(0.0, -0.015, 0.2), Vector3(0.3, 0.04, 0.2))
	for hair: int in 22:
		var side: float = -1.0 if hair % 2 == 0 else 1.0
		tube(_arms[hair % 2], BLACK, Vector3((0.1 + (hair % 5) * 0.022) * side, -0.06 - (hair % 7) * 0.034, 0.11), 0.002, 0.007, 0.07, {}, Vector3(70.0, 0.0, float(hair % 3 - 1) * 25.0), 0)
	ball(_torso, Color(0.62, 0.16, 0.36), Vector3(0.43, 0.24, 0.16), Vector3(0.24, 0.22, 0.2), {"dots": 40.0, "stripe": GUT})
	_sweat = swarm(3, Color(0.7, 0.95, 1.0), 0.04, {"glow": 0.3})
	var torus: TorusMesh = TorusMesh.new()
	torus.inner_radius = 0.9
	torus.outer_radius = 1.0
	_ring = part(self, torus, paint(Color(1.0, 0.8, 0.3), {"glow": 1.0}, 0), Vector3(0.0, 0.03, 0.55))
	for i: int in 9:
		_chunks.append(ball(self, GUT if i % 3 != 0 else FLESH.darkened(0.25), Vector3.ZERO, Vector3.ONE * (0.07 + 0.03 * (i % 3))))
		_dust.append(ball(self, Color(0.66, 0.58, 0.5), Vector3.ZERO, Vector3.ONE * 0.12, {}, 1))
	for i: int in 3:
		_stars.append(ball(self, Color(1.0, 0.92, 0.15), Vector3.ZERO, Vector3.ONE * 0.1, {"glow": 1.0}, 1))
	_pool = tube(self, Color(0.42, 0.02, 0.05), Vector3(0.0, 0.006, 0.0), 0.62, 0.66, 0.012, {}, Vector3.ZERO, 1)


func pose(anim: String, time: float, length: float) -> void:
	var t: float = time / length
	var wave: float = sin(t * TAU)
	_body.position = Vector3.ZERO
	_body.rotation = Vector3.ZERO
	_body.scale = Vector3.ONE
	_torso.position = Vector3(0.0, 0.42 + wave * 0.015, 0.0)
	_torso.rotation = Vector3(0.06, 0.0, 0.0)
	_torso.scale = Vector3.ONE
	_belly.scale = Vector3(1.0 + wave * 0.025, 0.82 + wave * 0.02, 0.72 + wave * 0.03)
	_head.rotation = Vector3(0.0, sin(t * TAU) * 0.18, 0.0)
	_hat.position = Vector3(0.0, 0.34, 0.0)
	_hat.rotation = Vector3(-0.08, 0.0, 0.07)
	_jaw.scale = Vector3.ONE
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(wave * 0.07, 0.0, side * wave * 0.05)
		_elbows[i].rotation = Vector3(-0.12 - wave * 0.05, 0.0, 0.0)
		_legs[i].rotation = Vector3.ZERO
		_legs[i].position = Vector3(0.22 * side, 0.42, 0.0)
		_brows[i].position.y = 0.285
	_ring.visible = false
	_pool.visible = false
	for piece: MeshInstance3D in _chunks + _dust + _stars:
		piece.visible = false
	flash(0.0)
	look(_eyes, blink(time, 1.6), false, Vector2(sin(t * TAU) * 0.8, 0.0))
	if anim == "walk":
		_walk_pose(t)
	elif anim == "attack":
		_attack_pose(t)
	elif anim == "hurt":
		_hurt_pose(t)
	elif anim == "death":
		_death_pose(time)
	var brow: Vector3 = Vector3(0.0, 1.42, 0.24) + _body.position
	drips(_sweat, [brow + Vector3(-0.17, 0.0, 0.0), brow + Vector3(0.18, -0.03, -0.02)], 0.35, t, 0.032)
	if anim == "death" or anim == "attack":
		for drop: MeshInstance3D in _sweat:
			drop.visible = false


func _walk_pose(t: float) -> void:
	var swing: float = sin(t * TAU)
	var hop: float = absf(cos(t * TAU))
	var squash: float = pow(1.0 - hop, 3.0)
	_body.position = Vector3(swing * 0.08, hop * 0.09, 0.0)
	_body.rotation.z = -swing * 0.12
	_torso.rotation = Vector3(0.2, swing * 0.24, 0.0)
	_belly.scale = Vector3(1.0 + squash * 0.12, 0.82 - squash * 0.12, 0.72 + squash * 0.08)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_legs[i].rotation = Vector3(swing * side * 0.62, 0.0, 0.0)
		_legs[i].position.y = 0.42 + maxf(-swing * side, 0.0) * 0.1
		_arms[i].rotation = Vector3(-swing * side * 0.85, 0.0, side * 0.16)
		_elbows[i].rotation = Vector3(-0.35 - maxf(swing * side, 0.0) * 0.5, 0.0, 0.0)
	_head.rotation = Vector3(-0.14 + squash * 0.18, -swing * 0.2, swing * 0.08)
	_hat.position.y = 0.34 + squash * 0.08
	for i: int in 4:
		var own: float = fmod(t * 2.0 + float(i % 2) * 0.12, 1.0)
		_dust[i].visible = own < 0.55
		_dust[i].position = Vector3((-0.32 if t < 0.5 else 0.32) + (i - 1.5) * 0.1 * own * 3.0, 0.05 + own * 0.12, -0.05 - own * 0.2)
		_dust[i].scale = Vector3.ONE * 0.13 * (1.0 - own / 0.55)


func _attack_pose(t: float) -> void:
	var raise: float = ease_out(t / 0.4)
	var slam: float = pow(clampf((t - 0.46) / 0.09, 0.0, 1.0), 2.0)
	var rest: float = ease_out((t - 0.74) / 0.26)
	var shake: float = sin(t * 150.0) * 0.025 * gate(0.3, t) * (1.0 - gate(0.46, t))
	_body.position = Vector3(shake, sin(clampf((t - 0.3) / 0.25, 0.0, 1.0) * PI) * 0.22, 0.0)
	_torso.rotation = Vector3(lerpf(-0.38 * raise, 0.7, slam) * (1.0 - rest), 0.0, shake)
	_torso.scale = Vector3(1.0 + slam * 0.14 * (1.0 - rest), 1.0 + raise * 0.1 * (1.0 - slam) - slam * 0.18 * (1.0 - rest), 1.0)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(lerpf(-2.75 * raise, -0.85, slam) * (1.0 - rest), 0.0, side * lerpf(0.35 * raise, -0.12, slam) * (1.0 - rest))
		_elbows[i].rotation = Vector3(lerpf(-0.7 * raise, -0.1, slam) * (1.0 - rest), 0.0, 0.0)
		_legs[i].rotation = Vector3(0.0, 0.0, side * slam * 0.22 * (1.0 - rest))
		_brows[i].position.y = 0.285 - raise * 0.025 * (1.0 - rest)
	_head.rotation = Vector3(lerpf(-0.35 * raise, 0.3, slam) * (1.0 - rest), 0.0, 0.0)
	_jaw.scale = Vector3(1.0 + raise * 0.2 * (1.0 - rest), 1.0 + raise * 1.5 * (1.0 - rest), 1.0)
	look(_eyes, 0.35 * raise * (1.0 - rest), false, Vector2(0.0, -0.4 * slam))
	var burst: float = (t - 0.54) / 0.36
	if burst > 0.0 and burst < 1.0:
		_ring.visible = burst < 0.8
		_ring.scale = Vector3.ONE * (0.2 + ease_out(burst) * 1.15)
		_ring.scale.y = 0.3 * (1.0 - burst)
		for i: int in 9:
			var angle: float = TAU * i / 9.0
			_dust[i].visible = true
			_dust[i].position = Vector3(cos(angle) * ease_out(burst) * 1.0, 0.06 + sin(burst * PI) * 0.25, 0.55 + sin(angle) * ease_out(burst) * 0.6)
			_dust[i].scale = Vector3.ONE * 0.18 * (1.0 - burst)


func _hurt_pose(t: float) -> void:
	var hit: float = 1.0 - ease_out(t)
	flash(1.0 if t < 0.1 or (t > 0.2 and t < 0.27) else 0.0)
	_body.position = Vector3(sin(t * 55.0) * 0.06 * hit, 0.0, -0.24 * hit)
	_torso.rotation = Vector3(-0.42 * hit, sin(t * 24.0) * 0.2 * hit, 0.0)
	_belly.scale = Vector3(1.0 + sin(t * 38.0) * 0.14 * hit, 0.82 - sin(t * 38.0) * 0.12 * hit, 0.72)
	_head.rotation = Vector3(-0.55 * hit, 0.3 * hit, 0.25 * hit)
	_hat.position.y = 0.34 + sin(minf(t * 1.6, 1.0) * PI) * 0.28
	_hat.rotation.z = 0.07 + hit * 0.8
	_jaw.scale = Vector3(1.0, 1.0 + hit, 1.0)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(-0.5 * hit, 0.0, side * 1.15 * hit)
	look(_eyes, 0.9 * hit, false)
	for i: int in 5:
		var own: float = clampf(t / 0.7, 0.0, 1.0)
		_chunks[i].visible = own < 1.0
		_chunks[i].position = Vector3(cos(i * 1.9) * own * 0.8, 0.9 + sin(own * PI) * 0.35 - own * 0.5, 0.35 + sin(i * 2.7) * own * 0.4)


func _death_pose(time: float) -> void:
	var stagger: float = clampf(time / 0.7, 0.0, 1.0)
	var fall: float = pow(clampf((time - 0.7) / 0.55, 0.0, 1.0), 2.2)
	var slam: float = sin(clampf((time - 1.25) / 0.32, 0.0, 1.0) * PI)
	flash(1.0 if time < 0.09 else 0.0)
	_body.position = Vector3(sin(time * 9.0) * 0.09 * (1.0 - fall) * stagger, slam * 0.13 + fall * 0.17, -sin(stagger * PI * 0.5) * 0.2 - fall * 0.55)
	_body.rotation = Vector3(fall * 1.45, 0.0, sin(time * 9.0) * 0.13 * (1.0 - fall))
	_belly.scale = Vector3(1.0 + slam * 0.22, 0.82 - slam * 0.18, 0.72 + slam * 0.1)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(-1.1 * stagger * (1.0 - fall) - 2.4 * fall, 0.0, side * (0.9 * stagger - 0.35 * fall))
		_legs[i].rotation = Vector3(-fall * 0.2 + sin(time * 24.0 + i) * 0.22 * clampf((2.2 - time) * 1.4, 0.0, 1.0) * fall, 0.0, side * fall * 0.28)
	_head.rotation = Vector3(-0.3 * (1.0 - fall) - 0.25 * fall, sin(time * 7.0) * 0.3 * (1.0 - fall), 0.0)
	_jaw.scale = Vector3(1.1, 2.0, 1.0)
	look(_eyes, 0.0, time > 0.25)
	var flew: float = clampf((time - 1.15) / 0.85, 0.0, 1.0)
	_hat.position = Vector3(flew * 0.4, 0.34 + sin(flew * PI) * 0.7, -flew * 0.1)
	_hat.rotation = Vector3(flew * 6.0, 0.0, 0.07 - flew * 3.0)
	for i: int in 3:
		_stars[i].visible = time > 0.15 and time < 1.0
		var angle: float = time * 7.0 + TAU * i / 3.0
		_stars[i].position = Vector3(cos(angle) * 0.33 + _body.position.x, 1.72, sin(angle) * 0.22 + _body.position.z)
	if time > 1.22:
		var out: float = clampf((time - 1.22) / 0.7, 0.0, 1.0)
		for i: int in 9:
			var angle: float = TAU * i / 9.0 + 0.3
			_chunks[i].visible = true
			_chunks[i].position = Vector3(cos(angle) * ease_out(out) * 0.95, maxf(sin(out * PI) * (0.35 + 0.06 * (i % 4)), 0.04), 0.1 + sin(angle) * ease_out(out) * 0.6)
	var pool: float = ease_out((time - 1.35) / 1.2)
	_pool.visible = pool > 0.0
	_pool.scale = Vector3(pool * 1.15, 1.0, pool * 0.85)
	_pool.position = Vector3(0.0, 0.007, 0.1)
