extends "res://scripts/actors3d/rig.gd"

const SKIN: Color = Color(1.0, 0.16, 0.85)
const SKIN_DARK: Color = Color(0.72, 0.06, 0.7)
const COAT: Color = Color(0.13, 0.15, 0.92)
const STRIPE: Color = Color(0.55, 0.1, 0.75)
const BERET: Color = Color(0.98, 0.03, 0.2)
const BELT: Color = Color(0.4, 0.2, 0.12)
const FLESH: Color = Color(0.96, 0.68, 0.52)
const SLIME: Color = Color(0.55, 1.0, 0.2)
const HUSK: Color = Color(0.12, 0.09, 0.07)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "smoke", "title": "ЗАТЯЖКА", "length": 3.0},
	{"id": "drink", "title": "ПЬЁТ", "length": 3.0},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.8},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _body: Node3D
var _torso: Node3D
var _head: Node3D
var _beret: Node3D
var _arms: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _tentacles: Array[Array] = []
var _eyes: Array[Dictionary] = []
var _cigarette: Node3D
var _ember: MeshInstance3D
var _bottle: Node3D
var _drips: Array[MeshInstance3D] = []
var _smoke: Array[MeshInstance3D] = []
var _ink_pool: MeshInstance3D
var _trail: Array[MeshInstance3D] = []


func build() -> void:
	prepare()
	_body = joint(self, Vector3.ZERO)
	for side: float in [-1.0, 1.0]:
		var leg: Node3D = joint(_body, Vector3(0.14 * side, 0.32, 0.0))
		capsule(leg, SKIN_DARK, Vector3(0.0, -0.12, 0.0), 0.075, 0.3)
		ball(leg, FLESH, Vector3(0.0, -0.27, 0.06), Vector3(0.2, 0.11, 0.3))
		_legs.append(leg)
	_torso = joint(_body, Vector3(0.0, 0.32, 0.0))
	tube(_torso, COAT, Vector3(0.0, 0.24, 0.0), 0.2, 0.37, 0.52, {"stripes": 10.0, "stripe": STRIPE})
	tube(_torso, BELT, Vector3(0.0, 0.1, 0.0), 0.33, 0.35, 0.07, {}, Vector3.ZERO, 1)
	ball(_torso, COAT, Vector3(0.0, 0.48, 0.0), Vector3(0.44, 0.2, 0.36))
	for side: float in [-1.0, 1.0]:
		var arm: Node3D = joint(_torso, Vector3(0.24 * side, 0.43, 0.0))
		capsule(arm, COAT, Vector3(0.07 * side, -0.13, 0.0), 0.075, 0.34, {}, Vector3(0.0, 0.0, 28.0 * side))
		ball(arm, FLESH, Vector3(0.15 * side, -0.29, 0.02), Vector3.ONE * 0.15)
		_arms.append(arm)
	_bottle = bottle(_arms[1], Vector3(0.17, -0.26, 0.08), Color(0.2, 0.55, 0.22))
	_head = joint(_torso, Vector3(0.0, 0.54, 0.0))
	ball(_head, SKIN, Vector3(0.0, 0.26, 0.0), Vector3(0.62, 0.62, 0.56), {"dots": 26.0, "stripe": SKIN_DARK})
	_eyes = [eye(_head, Vector3(-0.115, 0.32, 0.25), 0.21), eye(_head, Vector3(0.125, 0.3, 0.255), 0.17)]
	ball(_head, BLACK, Vector3(0.01, 0.14, 0.265), Vector3(0.2, 0.035, 0.04), {}, 0)
	for index: int in 7:
		var spread: float = float(index) / 6.0 - 0.5
		var root: Node3D = joint(_head, Vector3(spread * 0.44, 0.1 - absf(spread) * 0.02, 0.2 - spread * spread * 0.3))
		var chain: Array[Node3D] = [root]
		var thick: float = 0.07 - absf(spread) * 0.025
		var at: Node3D = root
		for segment: int in 3:
			capsule(at, SKIN if segment < 2 else SKIN_DARK, Vector3(0.0, -0.055, 0.0), thick * (1.0 - segment * 0.24), 0.14)
			if segment == 1 and index % 2 == 0:
				ball(at, HUSK, Vector3(0.015, -0.06, thick * 0.9), Vector3(0.03, 0.045, 0.015), {}, 0)
			at = joint(at, Vector3(0.0, -0.1, 0.0))
			chain.append(at)
		_tentacles.append(chain)
	_beret = joint(_head, Vector3(0.0, 0.53, -0.01))
	ball(_beret, BERET, Vector3(0.02, 0.03, 0.0), Vector3(0.72, 0.23, 0.64))
	tube(_beret, BERET.darkened(0.3), Vector3(0.0, -0.05, 0.0), 0.28, 0.27, 0.07)
	tube(_beret, BERET, Vector3(0.05, 0.16, 0.0), 0.02, 0.025, 0.08)
	_cigarette = joint(_head, Vector3(-0.1, 0.13, 0.29))
	tube(_cigarette, WHITE, Vector3(-0.08, 0.0, 0.06), 0.018, 0.018, 0.2, {}, Vector3(0.0, 35.0, 90.0), 1)
	_ember = ball(_cigarette, Color(1.0, 0.45, 0.05), Vector3(-0.165, 0.0, 0.12), Vector3.ONE * 0.05, {"glow": 1.0}, 0)
	_drips = swarm(4, SLIME, 0.035, {"glow": 0.4})
	for index: int in 9:
		_smoke.append(ball(self, Color(0.78, 0.76, 0.84), Vector3.ZERO, Vector3.ONE * 0.1, {}, 1))
	for index: int in 3:
		_trail.append(ball(self, Color(0.4, 0.9, 1.0), Vector3.ZERO, Vector3(0.3 - index * 0.07, 0.42 - index * 0.1, 0.07), {"glow": 0.6}, 0))
	_ink_pool = tube(self, Color(0.2, 0.04, 0.3), Vector3(0.0, 0.005, 0.0), 0.5, 0.52, 0.01, {}, Vector3.ZERO, 1)


func pose(anim: String, time: float, length: float) -> void:
	var t: float = time / length
	var wave: float = sin(t * TAU)
	_body.position = Vector3.ZERO
	_body.rotation = Vector3.ZERO
	_body.scale = Vector3.ONE
	_torso.position = Vector3(0.0, 0.32 + wave * 0.012, 0.0)
	_torso.rotation = Vector3.ZERO
	_torso.scale = Vector3.ONE
	_head.rotation = Vector3(wave * 0.03, 0.0, sin(t * TAU + 1.0) * 0.02)
	_beret.position = Vector3(0.0, 0.53, -0.01)
	_beret.rotation = Vector3(0.0, 0.0, -0.14)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(wave * 0.05, 0.0, side * wave * 0.04)
		_arms[i].position = Vector3(0.24 * side, 0.43, 0.0)
		_legs[i].rotation = Vector3.ZERO
		_legs[i].position = Vector3(0.14 * side, 0.32, 0.0)
	_bottle.visible = anim == "drink"
	_bottle.position = Vector3(0.17, -0.26, 0.08)
	_cigarette.visible = anim != "death"
	_cigarette.rotation = Vector3.ZERO
	_ink_pool.visible = false
	for puff: MeshInstance3D in _smoke:
		puff.visible = false
	for ghost: MeshInstance3D in _trail:
		ghost.visible = false
	flash(0.0)
	look(_eyes, blink(time, 2.0), false, Vector2(sin(t * TAU) * 0.6, 0.0))
	_ember.scale = Vector3.ONE * (0.045 + 0.012 * sin(t * TAU * 3.0))
	_sway(t, 0.1, 1.0, 0.0)
	if anim == "idle":
		_drift_smoke(t, 3, 0.35)
	elif anim == "smoke":
		_smoke_pose(t)
	elif anim == "walk":
		_walk_pose(t)
	elif anim == "drink":
		_drink_pose(t)
	elif anim == "dash":
		_dash_pose(t)
	elif anim == "hurt":
		_hurt_pose(t)
	else:
		_death_pose(time)
	var fall: float = 0.42 if anim != "death" else 0.08
	var chin: Vector3 = Vector3(0.0, 0.84, 0.3) + _body.position
	drips(_drips, [chin + Vector3(-0.13, 0.0, 0.0), chin + Vector3(0.05, 0.02, 0.02), chin + Vector3(0.16, 0.01, -0.03)], fall, t, 0.035)
	if anim == "death" or anim == "dash":
		for drop: MeshInstance3D in _drips:
			drop.visible = false


func _sway(t: float, power: float, speed: float, drag: float) -> void:
	for i: int in _tentacles.size():
		var chain: Array = _tentacles[i]
		var spread: float = float(i) / 6.0 - 0.5
		for s: int in 3:
			var segment: Node3D = chain[s]
			var phase: float = t * TAU * speed + float(i) * 0.9 + float(s) * 1.1
			segment.rotation = Vector3(sin(phase) * power * (1.0 + s * 0.6) - drag * (0.5 + s * 0.4), 0.0, cos(phase) * power * 0.8 + spread * (0.45 if s == 0 else -0.12))


func _drift_smoke(t: float, count: int, reach: float) -> void:
	for i: int in count:
		var life: float = fmod(t + float(i) / count, 1.0)
		var puff: MeshInstance3D = _smoke[i]
		puff.visible = true
		puff.position = Vector3(-0.28 - life * 0.1 + sin(life * 9.0 + i) * 0.05, 0.99 + life * reach * 1.6, 0.4)
		puff.scale = Vector3.ONE * (0.03 + life * 0.09) * (1.0 - pow(life, 4.0))


func _smoke_pose(t: float) -> void:
	var lift: float = ease_out(t / 0.22) * (1.0 - ease_out((t - 0.48) / 0.16))
	_arms[0].rotation = Vector3(-1.9 * lift, 0.0, 0.55 * lift)
	_head.rotation = Vector3(-0.22 * ease_out((t - 0.5) / 0.15) * (1.0 - ease_out((t - 0.85) / 0.12)), 0.0, 0.0)
	var inhale: float = clampf((t - 0.2) / 0.28, 0.0, 1.0) * (1.0 - gate(0.5, t))
	_ember.scale = Vector3.ONE * (0.05 + inhale * 0.045)
	_torso.scale = Vector3.ONE + Vector3(0.08, 0.04, 0.1) * inhale
	look(_eyes, 0.72 if t > 0.24 and t < 0.84 else 0.0, false)
	if t > 0.52:
		var age: float = (t - 0.52) / 0.48
		for i: int in _smoke.size():
			var puff: MeshInstance3D = _smoke[i]
			var own: float = clampf(age * 1.5 - float(i) * 0.06, 0.0, 1.0)
			puff.visible = own > 0.0 and own < 1.0
			puff.position = Vector3(sin(i * 2.4) * own * 0.35, 1.0 + own * 0.55 + cos(i * 1.7) * own * 0.2, 0.35 + own * (0.45 + 0.04 * i))
			puff.scale = Vector3.ONE * (0.06 + own * 0.2) * (1.0 - pow(own, 3.0))


func _walk_pose(t: float) -> void:
	var swing: float = sin(t * TAU)
	var hop: float = absf(cos(t * TAU))
	_body.position = Vector3(0.0, hop * 0.07, 0.0)
	_torso.rotation = Vector3(-0.04, swing * 0.16, swing * 0.07)
	_torso.scale = Vector3(1.0 + (1.0 - hop) * 0.05, 1.0 - (1.0 - hop) * 0.07, 1.0)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_legs[i].rotation = Vector3(swing * side * 0.85, 0.0, 0.0)
		_legs[i].position.y = 0.32 + maxf(-swing * side, 0.0) * 0.07
	_arms[0].rotation = Vector3(swing * 0.75, 0.0, -0.1)
	_arms[1].rotation = Vector3(-0.75 + swing * 0.1, -0.2, 0.0)
	_head.rotation = Vector3(-0.08 + hop * 0.07, -swing * 0.1, 0.0)
	_beret.position.y = 0.53 + (1.0 - hop) * 0.05
	_sway(t, 0.22, 2.0, 0.35)


func _drink_pose(t: float) -> void:
	var lift: float = ease_out((t - 0.08) / 0.2) * (1.0 - ease_out((t - 0.74) / 0.18))
	var gulp: float = sin(clampf((t - 0.3) / 0.42, 0.0, 1.0) * PI * 6.0) * gate(0.3, t) * (1.0 - gate(0.72, t))
	_arms[1].rotation = Vector3(-2.15 * lift, -0.6 * lift, -0.25 * lift)
	_arms[1].position = Vector3(0.24, 0.43 + 0.08 * lift, 0.22 * lift)
	_part(lift)
	_bottle.basis = _arms[1].basis.inverse() * Basis(Vector3.BACK, 1.3 * lift) * Basis(Vector3.RIGHT, -0.3 * lift)
	var rest: Vector3 = _arms[1].transform * Vector3(0.17, -0.26, 0.08)
	_bottle.position = _arms[1].transform.affine_inverse() * rest.lerp(Vector3(0.24, 0.7, 0.43), lift)
	_head.rotation = Vector3(-0.32 * lift, 0.0, 0.05 * gulp)
	_torso.scale = Vector3(1.0 + 0.04 * gulp, 1.0, 1.0 + 0.05 * gulp)
	_cigarette.visible = lift < 0.35
	look(_eyes, 0.8 if lift > 0.8 else 0.0, false)
	if t > 0.8:
		for i: int in 3:
			var own: float = clampf((t - 0.8) / 0.2 - i * 0.15, 0.0, 1.0)
			_smoke[i].visible = own > 0.0 and own < 1.0
			_smoke[i].position = Vector3(0.05 + i * 0.06, 0.95 + own * 0.3, 0.45 + own * 0.2)
			_smoke[i].scale = Vector3.ONE * 0.1 * sin(own * PI)


func _part(lift: float) -> void:
	for i: int in _tentacles.size():
		var chain: Array = _tentacles[i]
		var spread: float = float(i) / 6.0 - 0.5
		var side: float = 1.0 if spread >= 0.0 else -1.0
		var near: float = 1.0 - clampf(absf(spread - 0.1) * 2.2, 0.0, 1.0)
		var first: Node3D = chain[0]
		first.rotation.z += side * near * 1.35 * lift
		first.rotation.x += near * 0.55 * lift


func _dash_pose(t: float) -> void:
	var wind: float = ease_out(t / 0.22) * (1.0 - gate(0.22, t))
	var fly: float = sin(clampf((t - 0.22) / 0.55, 0.0, 1.0) * PI)
	var land: float = sin(clampf((t - 0.77) / 0.23, 0.0, 1.0) * PI)
	_body.position = Vector3(0.0, fly * 0.18, lerpf(-0.55, -0.05, ease_out((t - 0.22) / 0.55)) * gate(0.22, t) - 0.55 * (1.0 - gate(0.22, t)) * wind)
	_body.rotation.x = fly * 0.75 - wind * 0.2
	_body.scale = Vector3(1.0 + wind * 0.16 + land * 0.2 - fly * 0.14, 1.0 - wind * 0.22 - land * 0.24 + fly * 0.2, 1.0)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(fly * 1.6, 0.0, side * fly * 0.5)
		_legs[i].rotation = Vector3(fly * (0.9 + side * 0.35), 0.0, 0.0)
	_sway(t, 0.12, 3.0, fly * 1.1)
	look(_eyes, 0.5 * fly, false, Vector2(0.0, -0.3))
	for i: int in 3:
		_trail[i].visible = fly > 0.2
		_trail[i].position = Vector3(0.0, 0.42, _body.position.z - 0.48 - i * 0.22)


func _hurt_pose(t: float) -> void:
	var hit: float = 1.0 - ease_out(t)
	flash(1.0 if t < 0.1 or (t > 0.2 and t < 0.27) else 0.0)
	_body.position = Vector3(sin(t * 60.0) * 0.05 * hit, 0.0, -0.3 * hit)
	_torso.rotation = Vector3(-0.55 * hit, 0.0, sin(t * 30.0) * 0.18 * hit)
	_torso.scale = Vector3(1.0 + 0.18 * hit, 1.0 - 0.2 * hit, 1.0)
	_head.rotation = Vector3(-0.5 * hit, 0.0, 0.2 * hit)
	_beret.position = Vector3(0.0, 0.53 + 0.4 * sin(minf(t * 1.4, 1.0) * PI), -0.01)
	_beret.rotation = Vector3(0.0, t * 7.0 * hit, -0.14 - hit)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(-0.8 * hit, 0.0, side * 1.5 * hit)
	_sway(t, 0.5 * hit, 4.0, -0.4 * hit)
	look(_eyes, 0.85 * hit, false)


func _death_pose(time: float) -> void:
	var jolt: float = clampf(time / 0.35, 0.0, 1.0)
	var fall: float = pow(clampf((time - 0.35) / 0.5, 0.0, 1.0), 2.0)
	var bounce: float = sin(clampf((time - 0.85) / 0.3, 0.0, 1.0) * PI) * 0.12
	flash(1.0 if time < 0.09 else 0.0)
	_body.position = Vector3(0.0, sin(jolt * PI) * 0.22 + fall * 0.16 + bounce, -fall * 0.25)
	_body.rotation.x = -fall * 1.5
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(-0.4 * jolt, 0.0, side * (1.2 * jolt + 0.5 * fall))
		_legs[i].rotation = Vector3(-0.25 * fall + sin(time * 22.0) * 0.18 * fall * clampf(1.9 - time, 0.0, 1.0) * side, 0.0, side * 0.2 * fall)
	_head.rotation = Vector3(0.25 * fall, 0.35 * fall, 0.0)
	var flew: float = clampf((time - 0.2) / 0.9, 0.0, 1.0)
	_beret.position = Vector3(flew * 0.55, 0.53 + sin(flew * PI) * 0.5 + flew * 0.25, flew * 0.15)
	_beret.rotation = Vector3(flew * 5.0, 0.0, -flew * 4.4)
	look(_eyes, 0.0, time > 0.3)
	_sway(time * 0.4, 0.2 * (1.0 - fall), 2.0, -fall * 0.8)
	var pool: float = ease_out((time - 0.9) / 1.2)
	_ink_pool.visible = pool > 0.0
	_ink_pool.scale = Vector3(pool * 1.25, 1.0, pool)
	_ink_pool.position = Vector3(0.0, 0.006, -0.55)
	for i: int in 6:
		var own: float = clampf((time - 1.0) / 1.4 - i * 0.09, 0.0, 1.0)
		_smoke[i].visible = own > 0.0 and own < 1.0
		_smoke[i].position = Vector3(sin(i * 2.1) * 0.2, 0.25 + own * 1.1, -0.65 + cos(i * 1.4) * 0.2)
		_smoke[i].scale = Vector3.ONE * 0.12 * sin(own * PI)
