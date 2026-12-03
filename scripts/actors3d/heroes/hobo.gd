extends "res://scripts/actors3d/rig.gd"

const COAT: Color = Color(0.24, 0.95, 0.08)
const FUR: Color = Color(0.6, 0.6, 0.66)
const FUR_DARK: Color = Color(0.36, 0.36, 0.42)
const FLESH: Color = Color(0.96, 0.68, 0.52)
const NOSE: Color = Color(0.98, 0.05, 0.15)
const BEARD: Color = Color(0.86, 0.85, 0.86)
const PANTS: Color = Color(0.34, 0.33, 0.4)
const BELT: Color = Color(0.4, 0.2, 0.12)
const PATCH_PINK: Color = Color(1.0, 0.1, 0.85)
const PATCH_YELLOW: Color = Color(1.0, 0.9, 0.08)
const GLASS: Color = Color(0.1, 0.85, 0.95)
const SAUSAGE: Color = Color(0.86, 0.3, 0.32)
const VOMIT: Color = Color(0.5, 1.0, 0.1)
const CRUMB: Color = Color(0.98, 0.85, 0.4)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "drink", "title": "ПЬЁТ", "length": 3.2},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.9},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _body: Node3D
var _torso: Node3D
var _head: Node3D
var _hat: Node3D
var _flap: Node3D
var _beard: Node3D
var _mouth: Node3D
var _bottle: Node3D
var _arms: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _guts: Array[Node3D] = []
var _eyes: Array[Dictionary] = []
var _flies: Array[MeshInstance3D] = []
var _vomit: Array[MeshInstance3D] = []
var _spill: Array[MeshInstance3D] = []
var _pool: MeshInstance3D


func build() -> void:
	prepare()
	_body = joint(self, Vector3.ZERO)
	for side: float in [-1.0, 1.0]:
		var leg: Node3D = joint(_body, Vector3(0.14 * side, 0.32, 0.0))
		capsule(leg, PANTS, Vector3(0.0, -0.11, 0.0), 0.09, 0.29)
		ball(leg, FLESH, Vector3(0.01 * side, -0.27, 0.07), Vector3(0.22, 0.12, 0.32))
		for toe: int in 3:
			ball(leg, FLESH.darkened(0.15), Vector3(0.01 * side + (toe - 1) * 0.065, -0.29, 0.22), Vector3.ONE * 0.055, {}, 1)
		_legs.append(leg)
	_torso = joint(_body, Vector3(0.0, 0.32, 0.0))
	tube(_torso, COAT, Vector3(0.0, 0.24, 0.0), 0.22, 0.39, 0.52)
	ball(_torso, COAT, Vector3(0.0, 0.47, -0.02), Vector3(0.5, 0.24, 0.42))
	tube(_torso, BELT, Vector3(0.0, 0.13, 0.0), 0.345, 0.365, 0.06, {}, Vector3.ZERO, 1)
	for patch: Array in [[PATCH_PINK, Vector3(-0.17, 0.29, 0.285), 12.0], [PATCH_YELLOW, Vector3(0.2, 0.21, 0.29), -18.0], [PATCH_PINK, Vector3(0.05, 0.36, -0.29), 8.0], [PATCH_YELLOW, Vector3(-0.2, 0.24, -0.29), -10.0]]:
		var square: BoxMesh = BoxMesh.new()
		square.size = Vector3(0.14, 0.13, 0.05)
		part(_torso, square, paint(patch[0], {}, 1), patch[1], Vector3.ONE, Vector3(-14.0 if patch[1].z > 0.0 else 14.0, 0.0, patch[2]))
	ball(_torso, Color(0.35, 0.03, 0.06), Vector3(0.12, 0.09, 0.325), Vector3(0.14, 0.1, 0.07), {}, 1)
	var link: Node3D = joint(_torso, Vector3(0.12, 0.08, 0.37))
	for i: int in 4:
		capsule(link, SAUSAGE, Vector3(0.0, -0.045, 0.0), 0.036 - i * 0.003, 0.11)
		_guts.append(link)
		link = joint(link, Vector3(0.0, -0.085, 0.0))
	for side: float in [-1.0, 1.0]:
		var arm: Node3D = joint(_torso, Vector3(0.26 * side, 0.44, 0.0))
		capsule(arm, COAT, Vector3(0.07 * side, -0.13, 0.02), 0.085, 0.34, {}, Vector3(0.0, 0.0, 28.0 * side))
		ball(arm, FLESH, Vector3(0.15 * side, -0.29, 0.05), Vector3.ONE * 0.16)
		_arms.append(arm)
	_bottle = bottle(_arms[0], Vector3(-0.19, -0.25, 0.11), GLASS)
	_head = joint(_torso, Vector3(0.0, 0.54, 0.02))
	ball(_head, FLESH, Vector3(0.0, 0.24, 0.0), Vector3(0.54, 0.54, 0.5))
	_eyes = [eye(_head, Vector3(-0.11, 0.32, 0.21), 0.19), eye(_head, Vector3(0.13, 0.31, 0.22), 0.13)]
	ball(_head, NOSE, Vector3(-0.01, 0.2, 0.28), Vector3(0.19, 0.16, 0.16), {"dots": 38.0, "stripe": NOSE.darkened(0.35)})
	_beard = joint(_head, Vector3(0.0, 0.13, 0.17))
	for tuft: Array in [[Vector3(0.0, -0.06, 0.04), 0.3], [Vector3(-0.16, -0.01, -0.01), 0.2], [Vector3(0.16, -0.01, -0.01), 0.2], [Vector3(-0.07, -0.17, 0.03), 0.17], [Vector3(0.08, -0.16, 0.03), 0.15], [Vector3(0.0, -0.25, 0.01), 0.11]]:
		ball(_beard, BEARD, tuft[0], Vector3(tuft[1], tuft[1] * 0.86, tuft[1] * 0.62), {"dots": 34.0, "stripe": FUR})
	for i: int in 7:
		ball(_beard, CRUMB if i % 3 != 0 else Color(0.95, 0.92, 0.75), Vector3(sin(i * 2.3) * 0.15, -0.04 - fmod(i * 0.047, 0.16), 0.155 + cos(i) * 0.02), Vector3(0.025, 0.025 + 0.025 * float(i % 3 == 0), 0.025), {}, 0)
	_mouth = joint(_head, Vector3(0.01, 0.075, 0.3))
	ball(_mouth, BLACK, Vector3.ZERO, Vector3(0.15, 0.07, 0.06), {}, 0)
	ball(_mouth, Color(0.9, 0.8, 0.3), Vector3(0.025, 0.012, 0.03), Vector3(0.025, 0.03, 0.02), {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.4, -0.02))
	ball(_hat, FUR, Vector3(0.0, 0.08, 0.0), Vector3(0.64, 0.38, 0.58), {"dots": 30.0, "stripe": FUR_DARK})
	tube(_hat, FUR_DARK, Vector3(0.0, 0.03, 0.0), 0.3, 0.3, 0.07)
	ball(_hat, FUR_DARK, Vector3(0.0, 0.12, 0.27), Vector3(0.11, 0.1, 0.07))
	ball(_hat, FUR, Vector3(-0.32, -0.14, 0.0), Vector3(0.13, 0.32, 0.26), {"dots": 30.0, "stripe": FUR_DARK})
	_flap = joint(_hat, Vector3(0.25, 0.12, 0.0))
	ball(_flap, FUR, Vector3(0.04, 0.09, 0.0), Vector3(0.15, 0.34, 0.24), {"dots": 30.0, "stripe": FUR_DARK})
	_flies = swarm(4, BLACK, 0.07)
	for fly: MeshInstance3D in _flies:
		ball(fly, WHITE, Vector3(0.0, 0.45, -0.1), Vector3(0.9, 0.16, 0.45), {}, 0)
	_vomit = swarm(4, VOMIT, 0.035, {"glow": 0.4})
	_spill = swarm(6, Color(0.9, 0.95, 0.6), 0.04, {"glow": 0.2})
	_pool = tube(self, VOMIT.darkened(0.45), Vector3(0.0, 0.006, 0.0), 0.5, 0.52, 0.012, {}, Vector3.ZERO, 1)


func pose(anim: String, time: float, length: float) -> void:
	var t: float = time / length
	var wave: float = sin(t * TAU)
	_body.position = Vector3.ZERO
	_body.rotation = Vector3.ZERO
	_body.scale = Vector3.ONE
	_torso.position = Vector3(0.0, 0.32 + wave * 0.014, 0.0)
	_torso.rotation = Vector3(0.05, 0.0, sin(t * TAU) * 0.045)
	_torso.scale = Vector3.ONE
	_head.rotation = Vector3(wave * 0.05, 0.0, sin(t * TAU + 1.3) * 0.07)
	_hat.position = Vector3(0.0, 0.4, -0.02)
	_hat.rotation = Vector3(-0.06, 0.0, 0.04)
	_flap.rotation = Vector3(0.0, 0.0, -0.45 + sin(t * TAU * 2.0) * 0.06)
	_mouth.scale = Vector3.ONE
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(wave * 0.05, 0.0, side * wave * 0.04)
		_legs[i].rotation = Vector3.ZERO
		_legs[i].position = Vector3(0.14 * side, 0.32, 0.0)
	_arms[0].rotation.x = -0.35
	_bottle.basis = _arms[0].basis.inverse()
	_bottle.visible = anim != "death"
	_pool.visible = false
	for drop: MeshInstance3D in _spill:
		drop.visible = false
	flash(0.0)
	look(_eyes, blink(time, 1.7), false, Vector2(sin(t * TAU) * 0.7, 0.0))
	_swing_guts(t, 0.14, 1.0, 0.0)
	if anim == "drink":
		_drink_pose(t)
	elif anim == "walk":
		_walk_pose(t)
	elif anim == "dash":
		_dash_pose(t)
	elif anim == "hurt":
		_hurt_pose(t)
	elif anim == "death":
		_death_pose(time)
	var top: Vector3 = Vector3(0.0, 1.38, 0.0) + _body.position
	flies(_flies, top, 0.46, t)
	var chin: Vector3 = Vector3(0.0, 0.82, 0.4) + _body.position
	drips(_vomit, [chin + Vector3(-0.05, 0.0, 0.0), chin + Vector3(0.07, 0.03, -0.01)], 0.45, t, 0.034)
	if anim == "death" or anim == "dash":
		for drop: MeshInstance3D in _vomit:
			drop.visible = false


func _swing_guts(t: float, power: float, speed: float, drag: float) -> void:
	for i: int in _guts.size():
		var phase: float = t * TAU * speed + float(i) * 0.9
		_guts[i].rotation = Vector3(sin(phase) * power * 0.7 - drag * 0.4, 0.0, cos(phase) * power * (1.0 + i * 0.4))


func _drink_pose(t: float) -> void:
	var lift: float = ease_out((t - 0.1) / 0.18) * (1.0 - ease_out((t - 0.74) / 0.18))
	var gulp: float = sin(clampf((t - 0.3) / 0.44, 0.0, 1.0) * PI * 7.0) * gate(0.3, t) * (1.0 - gate(0.74, t))
	_arms[0].rotation = Vector3(-0.35 - 1.85 * lift, 0.75 * lift, 0.3 * lift)
	_bottle.basis = _arms[0].basis.inverse() * Basis(Vector3.RIGHT, -2.0 * lift) * Basis(Vector3.FORWARD, -0.55 * lift)
	_head.rotation = Vector3(-0.34 * lift, 0.0, 0.06 * gulp)
	_torso.rotation.x = 0.05 - 0.16 * lift
	_torso.scale = Vector3(1.0 + 0.05 * gulp, 1.0, 1.0 + 0.06 * gulp)
	_mouth.scale = Vector3.ONE * (1.0 + 0.5 * lift)
	look(_eyes, 0.85 if lift > 0.75 else 0.0, false)
	if t > 0.34 and t < 0.8:
		for i: int in _spill.size():
			var life: float = fmod(t * 9.0 + i * 0.17, 1.0)
			_spill[i].visible = true
			_spill[i].position = Vector3(sin(i * 2.0) * 0.14, 0.86 - life * 0.7, 0.45 + life * 0.08)
			_spill[i].scale = Vector3(0.032, 0.07, 0.032) * (1.0 - life * 0.5)
	if t > 0.82:
		var burp: float = sin(clampf((t - 0.82) / 0.18, 0.0, 1.0) * PI)
		_mouth.scale = Vector3.ONE * (1.0 + burp * 0.9)
		_torso.scale = Vector3.ONE + Vector3(0.1, -0.05, 0.1) * burp
		for i: int in 4:
			_spill[i].visible = burp > 0.2
			_spill[i].position = Vector3((i - 1.5) * 0.09 * burp, 0.95 + burp * 0.12 + i % 2 * 0.08, 0.45 + burp * 0.25)
			_spill[i].scale = Vector3.ONE * 0.11 * burp


func _walk_pose(t: float) -> void:
	var swing: float = sin(t * TAU)
	var hop: float = absf(cos(t * TAU))
	_body.position = Vector3(swing * 0.07, hop * 0.065, 0.0)
	_body.rotation.z = -swing * 0.11
	_torso.rotation = Vector3(-0.05, swing * 0.18, swing * 0.1)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_legs[i].rotation = Vector3(swing * side * 0.8, 0.0, 0.0)
		_legs[i].position.y = 0.32 + maxf(-swing * side, 0.0) * 0.07
	_arms[0].rotation = Vector3(-0.45 + swing * 0.3, 0.0, -0.08)
	_arms[1].rotation = Vector3(-swing * 0.85, 0.0, 0.12)
	_bottle.basis = _arms[0].basis.inverse() * Basis(Vector3.FORWARD, swing * 0.3)
	_head.rotation = Vector3(-0.08 + (1.0 - hop) * 0.14, -swing * 0.12, swing * 0.12)
	_hat.position.y = 0.4 + (1.0 - hop) * 0.04
	_flap.rotation.z = -0.45 - hop * 0.4
	_swing_guts(t, 0.4, 2.0, 0.2)


func _dash_pose(t: float) -> void:
	var wind: float = ease_out(t / 0.22) * (1.0 - gate(0.22, t))
	var fly: float = sin(clampf((t - 0.22) / 0.55, 0.0, 1.0) * PI)
	var land: float = sin(clampf((t - 0.77) / 0.23, 0.0, 1.0) * PI)
	_body.position = Vector3(0.0, fly * 0.16, lerpf(-0.55, -0.1, ease_out((t - 0.22) / 0.55)) * gate(0.22, t) - 0.55 * (1.0 - gate(0.22, t)) * wind)
	_body.rotation.x = fly * 0.75 - wind * 0.2
	_body.scale = Vector3(1.0 + wind * 0.16 + land * 0.2 - fly * 0.14, 1.0 - wind * 0.22 - land * 0.24 + fly * 0.2, 1.0)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(fly * 1.5, 0.0, side * fly * 0.55)
		_legs[i].rotation = Vector3(fly * (0.9 + side * 0.35), 0.0, 0.0)
	_bottle.basis = _arms[0].basis.inverse() * Basis(Vector3.RIGHT, fly * 1.4)
	_flap.rotation.z = -0.45 - fly * 0.9
	_swing_guts(t, 0.2, 3.0, fly * 1.3)
	look(_eyes, 0.5 * fly, false, Vector2(0.0, -0.3))


func _hurt_pose(t: float) -> void:
	var hit: float = 1.0 - ease_out(t)
	flash(1.0 if t < 0.1 or (t > 0.2 and t < 0.27) else 0.0)
	_body.position = Vector3(sin(t * 60.0) * 0.05 * hit, 0.0, -0.3 * hit)
	_torso.rotation = Vector3(-0.55 * hit, 0.0, sin(t * 30.0) * 0.18 * hit)
	_torso.scale = Vector3(1.0 + 0.18 * hit, 1.0 - 0.2 * hit, 1.0)
	_head.rotation = Vector3(-0.5 * hit, 0.0, 0.22 * hit)
	_hat.position = Vector3(0.0, 0.4 + 0.42 * sin(minf(t * 1.4, 1.0) * PI), -0.02)
	_hat.rotation = Vector3(0.0, t * 6.0 * hit, 0.04 - hit)
	_mouth.scale = Vector3.ONE * (1.0 + hit * 1.2)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(-0.8 * hit, 0.0, side * 1.45 * hit)
	_bottle.basis = _arms[0].basis.inverse() * Basis(Vector3.FORWARD, hit * 2.0)
	_swing_guts(t, 0.9 * hit, 4.0, -0.5 * hit)
	look(_eyes, 0.85 * hit, false)
	for i: int in _spill.size():
		_spill[i].visible = t < 0.6
		_spill[i].position = Vector3(cos(i * 1.7) * t * 0.9, 0.9 + sin(t * 5.0) * 0.25 - t * 0.4, 0.4 + sin(i * 2.9) * t * 0.5)
		_spill[i].scale = Vector3.ONE * 0.06 * (1.0 - t)


func _death_pose(time: float) -> void:
	var jolt: float = clampf(time / 0.35, 0.0, 1.0)
	var fall: float = pow(clampf((time - 0.35) / 0.5, 0.0, 1.0), 2.0)
	var bounce: float = sin(clampf((time - 0.85) / 0.3, 0.0, 1.0) * PI) * 0.12
	flash(1.0 if time < 0.09 else 0.0)
	_body.position = Vector3(0.0, sin(jolt * PI) * 0.22 + fall * 0.18 + bounce, -fall * 0.15)
	_body.rotation.x = -fall * 1.48
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		_arms[i].rotation = Vector3(-0.4 * jolt, 0.0, side * (1.2 * jolt + 0.5 * fall))
		_legs[i].rotation = Vector3(-0.25 * fall + sin(time * 22.0) * 0.18 * fall * clampf(1.9 - time, 0.0, 1.0) * side, 0.0, side * 0.22 * fall)
	_head.rotation = Vector3(0.28 * fall, -0.35 * fall, 0.0)
	var flew: float = clampf((time - 0.2) / 0.9, 0.0, 1.0)
	_hat.position = Vector3(-flew * 0.6, 0.4 + sin(flew * PI) * 0.5 + flew * 0.3, flew * 0.2)
	_hat.rotation = Vector3(flew * 5.0, 0.0, 0.04 + flew * 4.4)
	_mouth.scale = Vector3.ONE * (1.0 + fall)
	look(_eyes, 0.0, time > 0.3)
	_swing_guts(time * 0.4, 0.3 * (1.0 - fall), 2.0, -fall * 1.4)
	var pool: float = ease_out((time - 0.9) / 1.2)
	_pool.visible = pool > 0.0
	_pool.scale = Vector3(pool * 1.2, 1.0, pool)
	_pool.position = Vector3(0.0, 0.007, -0.55)
