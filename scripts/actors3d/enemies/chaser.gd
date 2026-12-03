extends "res://scripts/actors3d/rig.gd"

const BODY: Color = Color(0.12, 0.2, 0.95)
const SCALES: Color = Color(0.1, 0.9, 0.95)
const SKULL: Color = Color(0.92, 0.08, 0.8)
const EYE: Color = Color(1.0, 0.03, 0.14)
const WING: Color = Color(0.9, 0.9, 0.92)
const WING_TINT: Color = Color(0.2, 0.92, 0.95)
const LEG: Color = Color(0.06, 0.04, 0.06)
const DUNG: Color = Color(0.42, 0.24, 0.07)
const STING: Color = Color(1.0, 0.92, 0.08)
const TONGUE: Color = Color(1.0, 0.25, 0.45)
const TOOTH: Color = Color(0.95, 0.85, 0.3)
const GUT: Color = Color(0.55, 1.0, 0.15)
const HOVER: float = 0.72
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ЛЕТИТ", "length": 0.8},
	{"id": "attack", "title": "УКУС", "length": 1.0, "turn": 14.0},
	{"id": "hurt", "title": "ПОЛУЧИЛА", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.2},
]

var _body: Node3D
var _head: Node3D
var _tail: Node3D
var _jaw: Node3D
var _tongue: Array[Node3D] = []
var _wings: Array[Node3D] = []
var _legs: Array[Node3D] = []
var _knees: Array[Node3D] = []
var _eyes: Array[MeshInstance3D] = []
var _crosses: Array[Node3D] = []
var _drips: Array[MeshInstance3D] = []
var _splash: Array[MeshInstance3D] = []
var _pool: MeshInstance3D


func build() -> void:
	prepare()
	_body = joint(self, Vector3(0.0, HOVER, 0.0))
	_tail = joint(_body, Vector3(0.0, -0.08, -0.08))
	ball(_tail, BODY, Vector3(0.0, -0.13, -0.12), Vector3(0.5, 0.52, 0.56), {"dots": 22.0, "stripe": SCALES})
	for i: int in 26:
		var angle: float = float(i) * 2.4
		var drop: float = -0.34 + float(i) / 26.0 * 0.4
		tube(_tail, LEG, Vector3(cos(angle) * 0.24, drop, -0.12 + sin(angle) * 0.27), 0.0, 0.008, 0.11, {}, Vector3(sin(angle) * 75.0, 0.0, -cos(angle) * 75.0), 0)
	tube(_tail, STING, Vector3(0.0, -0.43, -0.2), 0.045, 0.0, 0.24, {}, Vector3(22.0, 0.0, 0.0))
	ball(_body, BODY, Vector3(0.0, 0.07, 0.02), Vector3(0.36, 0.34, 0.34), {"dots": 25.0, "stripe": LEG})
	_head = joint(_body, Vector3(0.0, 0.2, 0.16))
	ball(_head, SKULL, Vector3(0.0, 0.02, 0.0), Vector3(0.38, 0.34, 0.3), {"dots": 28.0, "stripe": SKULL.darkened(0.4)})
	for entry: Array in [[-0.13, 0.25], [0.14, 0.2]]:
		var size: float = entry[1]
		var orb: MeshInstance3D = ball(_head, EYE, Vector3(entry[0], 0.06, 0.1), Vector3.ONE * size, {"dots": 70.0, "stripe": EYE.darkened(0.45)})
		_eyes.append(orb)
		ball(_head, WHITE, Vector3(entry[0] - size * 0.14, 0.06 + size * 0.18, 0.1 + size * 0.45), Vector3.ONE * size * 0.17, {"glow": 1.0}, 0)
		var cross: Node3D = joint(_head, Vector3(entry[0], 0.06, 0.1 + size * 0.52))
		for angle: float in [45.0, -45.0]:
			var bar: BoxMesh = BoxMesh.new()
			bar.size = Vector3(size * 0.75, size * 0.14, 0.02)
			part(cross, bar, paint(WHITE, {"glow": 0.6}, 0), Vector3.ZERO, Vector3.ONE, Vector3(0.0, 0.0, angle))
		_crosses.append(cross)
	for spike: int in 4:
		var star: BoxMesh = BoxMesh.new()
		star.size = Vector3(0.16, 0.035, 0.035)
		part(_head, star, paint(SKULL, {"glow": 0.8}, 1), Vector3(0.0, 0.22, 0.04), Vector3.ONE, Vector3(0.0, 0.0, spike * 45.0))
	_jaw = joint(_head, Vector3(0.0, -0.1, 0.11))
	ball(_jaw, LEG, Vector3.ZERO, Vector3(0.2, 0.09, 0.1), {}, 1)
	for i: int in 4:
		tube(_jaw, TOOTH, Vector3(-0.06 + i * 0.04, 0.028 if i % 2 == 0 else -0.022, 0.05), 0.016, 0.0, 0.05, {}, Vector3(0.0 if i % 2 == 0 else 180.0, 0.0, 0.0), 0)
	var link: Node3D = joint(_jaw, Vector3(0.02, -0.025, 0.045))
	for i: int in 3:
		capsule(link, TONGUE, Vector3(0.0, -0.035, 0.0), 0.028 - i * 0.006, 0.09)
		_tongue.append(link)
		link = joint(link, Vector3(0.0, -0.065, 0.0))
	for side: float in [-1.0, 1.0]:
		var wing: Node3D = joint(_body, Vector3(0.12 * side, 0.2, -0.08))
		ball(wing, WING, Vector3(0.34 * side, 0.1, -0.02), Vector3(0.58, 0.3, 0.035), {"dots": 18.0, "stripe": WING_TINT})
		for vein: int in 3:
			var line: BoxMesh = BoxMesh.new()
			line.size = Vector3(0.42, 0.012, 0.012)
			part(wing, line, paint(LEG, {}, 0), Vector3(0.3 * side, 0.1 + (vein - 1) * 0.05, 0.004), Vector3.ONE, Vector3(0.0, 0.0, (vein - 1) * 12.0 * side + 16.0 * side))
		_wings.append(wing)
		for pair: int in 3:
			var hip: Node3D = joint(_body, Vector3(0.14 * side, -0.06 - pair * 0.02, 0.12 - pair * 0.13))
			capsule(hip, LEG, Vector3(0.08 * side, -0.03, 0.0), 0.024, 0.2, {}, Vector3(0.0, 0.0, 68.0 * side))
			var knee: Node3D = joint(hip, Vector3(0.16 * side, -0.07, 0.0))
			capsule(knee, LEG, Vector3(0.015 * side, -0.09, 0.0), 0.019, 0.2, {}, Vector3(0.0, 0.0, 10.0 * side))
			ball(knee, DUNG, Vector3(0.03 * side, -0.19, 0.01), Vector3(0.075, 0.06, 0.075))
			_legs.append(hip)
			_knees.append(knee)
	_drips = swarm(4, DUNG, 0.035)
	_splash = swarm(12, GUT, 0.07, {"glow": 0.25})
	_pool = tube(self, GUT.darkened(0.45), Vector3(0.0, 0.006, 0.0), 0.45, 0.48, 0.012, {}, Vector3.ZERO, 1)


func pose(anim: String, time: float, length: float) -> void:
	var t: float = time / length
	_body.position = Vector3(sin(t * TAU) * 0.07, HOVER + sin(t * TAU * 2.0) * 0.06, 0.0)
	_body.rotation = Vector3(0.12, sin(t * TAU) * 0.14, -sin(t * TAU) * 0.12)
	_body.scale = Vector3.ONE
	_head.rotation = Vector3(sin(t * TAU * 2.0 + 1.0) * 0.09, 0.0, sin(t * TAU) * 0.08)
	_tail.rotation = Vector3(sin(t * TAU * 2.0) * 0.16, 0.0, 0.0)
	_jaw.scale = Vector3(1.0, 1.0 + 0.2 * sin(t * TAU * 2.0), 1.0)
	_flap(time, 38.0, 1.0)
	_dangle(t, 0.18)
	_lick(t, 0.3, 0.0)
	for cross: Node3D in _crosses:
		cross.visible = false
	for drop: MeshInstance3D in _splash:
		drop.visible = false
	_pool.visible = false
	flash(0.0)
	if anim == "attack":
		_attack_pose(t)
	elif anim == "hurt":
		_hurt_pose(t)
	elif anim == "death":
		_death_pose(time)
	var tip: Vector3 = _body.position + Vector3(0.0, -0.45, -0.25)
	drips(_drips, [tip, tip + Vector3(0.18, 0.12, 0.2), tip + Vector3(-0.2, 0.1, 0.25)], 0.3, t, 0.03)
	if anim == "death":
		for drop: MeshInstance3D in _drips:
			drop.visible = false


func _flap(time: float, speed: float, reach: float) -> void:
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		var beat: float = sin(time * speed + 0.4)
		_wings[i].rotation = Vector3(0.0, side * (0.25 + beat * 0.15) * reach, side * beat * 0.75 * reach)


func _dangle(t: float, power: float) -> void:
	for i: int in _legs.size():
		var phase: float = t * TAU * 2.0 + float(i) * 1.3
		_legs[i].rotation = Vector3(sin(phase) * power, 0.0, cos(phase) * power * 0.6)
		_knees[i].rotation = Vector3(0.0, 0.0, sin(phase + 1.0) * power)


func _lick(t: float, power: float, stretch: float) -> void:
	for i: int in _tongue.size():
		_tongue[i].rotation = Vector3(sin(t * TAU * 3.0 + i) * power - stretch * (1.1 if i == 0 else 0.3), 0.0, cos(t * TAU * 2.0 + i * 1.4) * power)
		_tongue[i].scale = Vector3(1.0, 1.0 + stretch * 0.35, 1.0)


func _attack_pose(t: float) -> void:
	var wind: float = ease_out(t / 0.35) * (1.0 - gate(0.35, t))
	var dive: float = sin(clampf((t - 0.35) / 0.42, 0.0, 1.0) * PI)
	_body.position = Vector3(0.0, HOVER + wind * 0.22 - dive * 0.22, -wind * 0.35 + dive * 0.42)
	_body.rotation = Vector3(-wind * 0.45 + dive * 0.6, 0.0, 0.0)
	_body.scale = Vector3(1.0 - dive * 0.1, 1.0 - dive * 0.08, 1.0 + dive * 0.22)
	_tail.rotation.x = wind * 0.3 - dive * 0.9
	_jaw.scale = Vector3(1.0 + wind * 0.45, 1.0 + wind * 1.4 + dive * 0.8, 1.0)
	_lick(t, 0.12, dive)
	for i: int in _legs.size():
		_legs[i].rotation.x = -dive * 0.9


func _hurt_pose(t: float) -> void:
	var hit: float = 1.0 - ease_out(t)
	flash(1.0 if t < 0.12 or (t > 0.24 and t < 0.31) else 0.0)
	_body.position = Vector3(sin(t * 60.0) * 0.09 * hit, HOVER - hit * 0.2, -0.35 * hit)
	_body.rotation = Vector3(-0.7 * hit, sin(t * 28.0) * 0.6 * hit, sin(t * 21.0) * 0.5 * hit)
	_body.scale = Vector3(1.0 + 0.2 * hit, 1.0 - 0.22 * hit, 1.0)
	_jaw.scale = Vector3(1.0, 1.0 + hit * 1.5, 1.0)
	_dangle(t * 3.0, 0.7 * hit)
	for i: int in 6:
		_splash[i].visible = t < 0.65
		_splash[i].position = Vector3(cos(i * 1.9) * t * 0.9, HOVER + sin(t * 4.0) * 0.2 - t * 0.5, sin(i * 2.6) * t * 0.5)
		_splash[i].scale = Vector3.ONE * 0.06 * (1.0 - t)


func _death_pose(time: float) -> void:
	var spin: float = clampf(time / 0.8, 0.0, 1.0)
	var drop: float = pow(spin, 2.0)
	var bounce: float = sin(clampf((time - 0.8) / 0.3, 0.0, 1.0) * PI) * 0.14
	flash(1.0 if time < 0.09 else 0.0)
	_body.position = Vector3(sin(spin * TAU) * 0.2 * (1.0 - spin), lerpf(HOVER, 0.3, drop) + sin(spin * PI) * 0.2 + bounce, 0.0)
	_body.rotation = Vector3(-PI * 0.9 * spin, spin * TAU, 0.0)
	_flap(time, 30.0, clampf(1.0 - spin * 1.2, 0.0, 1.0))
	for i: int in 2:
		if spin >= 1.0:
			_wings[i].rotation = Vector3(0.0, 0.0, (-1.0 if i == 0 else 1.0) * -0.5)
	var twitch: float = clampf(2.0 - time, 0.0, 1.0) * gate(0.8, time)
	for i: int in _legs.size():
		var side: float = -1.0 if i < 3 else 1.0
		_legs[i].rotation = Vector3(sin(time * 26.0 + i * 1.7) * 0.5 * twitch, 0.0, -side * 0.5 * spin)
		_knees[i].rotation = Vector3(0.0, 0.0, -side * (0.7 * spin + sin(time * 31.0 + i) * 0.3 * twitch))
	for cross: Node3D in _crosses:
		cross.visible = time > 0.12
	_lick(time * 0.3, 0.2 * twitch, spin * 0.4)
	var out: float = clampf((time - 0.8) / 0.55, 0.0, 1.0)
	if out > 0.0:
		for i: int in _splash.size():
			var angle: float = TAU * i / _splash.size()
			_splash[i].visible = true
			_splash[i].position = Vector3(cos(angle) * ease_out(out) * (0.55 + 0.1 * (i % 3)), maxf(sin(out * PI) * (0.25 + 0.05 * (i % 4)), 0.03), sin(angle) * ease_out(out) * 0.45)
			_splash[i].scale = Vector3.ONE * (0.05 + 0.025 * (i % 3))
	var pool: float = ease_out((time - 0.85) / 0.9)
	_pool.visible = pool > 0.0
	_pool.scale = Vector3(pool * 1.15, 1.0, pool * 0.85)
