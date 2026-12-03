extends "res://scripts/actors3d/rig.gd"

const GOO: Color = Color(0.24, 0.96, 0.08)
const GOO_DARK: Color = Color(0.08, 0.55, 0.12)
const LEG: Color = Color(0.45, 0.26, 0.09)
const MAW: Color = Color(0.12, 0.03, 0.06)
const TONGUE: Color = Color(1.0, 0.08, 0.7)
const TOOTH: Color = Color(0.94, 0.92, 0.75)
const BOOT: Color = Color(0.36, 0.18, 0.08)
const BONE: Color = Color(0.93, 0.91, 0.78)
const DUCK: Color = Color(1.0, 0.86, 0.05)
const BEAK: Color = Color(1.0, 0.45, 0.04)
const BRUSH: Color = Color(0.62, 0.65, 0.74)
const SLUDGE: Color = Color(0.43, 0.25, 0.05)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "burp", "title": "РЫГАЕТ МУСОРОМ", "length": 3.0},
	{"id": "walk", "title": "ПОЛЗЁТ", "length": 0.9},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _body: Node3D
var _mass: Node3D
var _mouth: Node3D
var _legs: Array[Node3D] = []
var _stalks: Array[Node3D] = []
var _eyes: Array[Dictionary] = []
var _tongue: Array[Node3D] = []
var _junk: Array[Node3D] = []
var _homes: Array[Vector3] = []
var _drips: Array[MeshInstance3D] = []
var _flies: Array[MeshInstance3D] = []
var _bubbles: Array[MeshInstance3D] = []
var _gas: Array[MeshInstance3D] = []
var _pool: MeshInstance3D


func build() -> void:
	prepare()
	_body = joint(self, Vector3.ZERO)
	for side: float in [-1.0, 1.0]:
		var leg: Node3D = joint(_body, Vector3(0.24 * side, 0.2, 0.05))
		capsule(leg, LEG, Vector3(0.0, -0.07, 0.0), 0.075, 0.2)
		ball(leg, LEG, Vector3(0.015 * side, -0.15, 0.08), Vector3(0.24, 0.11, 0.3))
		_legs.append(leg)
	_mass = joint(_body, Vector3(0.0, 0.16, 0.0))
	ball(_mass, GOO, Vector3(0.0, 0.26, 0.0), Vector3(0.96, 0.58, 0.84), {"dots": 12.0, "stripe": GOO_DARK})
	ball(_mass, GOO, Vector3(0.0, 0.52, -0.03), Vector3(0.68, 0.62, 0.62), {"dots": 12.0, "stripe": GOO_DARK})
	for i: int in 7:
		var angle: float = 0.5 + i * 0.9
		ball(_mass, GOO, Vector3(sin(angle) * 0.42, 0.07, cos(angle) * 0.36), Vector3(0.24, 0.17 + 0.04 * (i % 3), 0.24))
	for entry: Array in [[-0.17, 0.74, 0.14], [0.2, 0.6, 0.2], [-0.33, 0.45, 0.17]]:
		capsule(_mass, GOO_DARK, Vector3(entry[0], entry[1], entry[2]), 0.035, 0.18, {}, Vector3(-30.0, 0.0, 12.0))
	_mouth = joint(_mass, Vector3(0.02, 0.36, 0.38))
	ball(_mouth, MAW, Vector3.ZERO, Vector3(0.42, 0.2, 0.12))
	for i: int in 4:
		box(_mouth, TOOTH, Vector3(-0.12 + i * 0.08, 0.072 - absf(i - 1.5) * 0.012, 0.05), Vector3(0.05, 0.058 if i != 2 else 0.035, 0.022), Vector3(0.0, 0.0, sin(i * 3.0) * 8.0), {}, 1)
	var link: Node3D = joint(_mouth, Vector3(0.05, -0.045, 0.055))
	for i: int in 4:
		capsule(link, TONGUE, Vector3(0.0, -0.038, 0.0), 0.058 - i * 0.007, 0.11)
		_tongue.append(link)
		link = joint(link, Vector3(0.0, -0.068, 0.0))
	for entry: Array in [[-1.0, 0.26, 0.28], [1.0, 0.33, 0.23]]:
		var stalk: Node3D = joint(_mass, Vector3(0.19 * entry[0], 0.72, 0.05))
		capsule(stalk, GOO, Vector3(0.025 * entry[0], entry[1] * 0.5, 0.0), 0.055, entry[1] + 0.06, {}, Vector3(0.0, 0.0, -9.0 * entry[0]))
		var tip: Node3D = joint(stalk, Vector3(0.055 * entry[0], entry[1] + 0.07, 0.02))
		_eyes.append(eye(tip, Vector3.ZERO, entry[2]))
		_stalks.append(stalk)
	var boot: Node3D = _item(Vector3(-0.38, 0.4, 0.2))
	capsule(boot, BOOT, Vector3(0.0, 0.04, 0.0), 0.075, 0.2)
	ball(boot, BOOT, Vector3(-0.055, -0.07, 0.02), Vector3(0.19, 0.11, 0.13))
	var duck: Node3D = _item(Vector3(0.22, 0.14, 0.42))
	ball(duck, DUCK, Vector3.ZERO, Vector3(0.19, 0.13, 0.13), {"glow": 0.2})
	ball(duck, DUCK, Vector3(0.055, 0.095, 0.015), Vector3.ONE * 0.11, {"glow": 0.2})
	ball(duck, BEAK, Vector3(0.12, 0.085, 0.02), Vector3(0.07, 0.035, 0.055), {}, 1)
	ball(duck, BLACK, Vector3(0.075, 0.115, 0.065), Vector3.ONE * 0.022, {}, 0)
	var bone: Node3D = _item(Vector3(-0.17, 0.12, 0.44))
	capsule(bone, BONE, Vector3.ZERO, 0.028, 0.2, {}, Vector3(0.0, 0.0, 62.0))
	for end: float in [-1.0, 1.0]:
		ball(bone, BONE, Vector3(0.09 * end, 0.048 * end, 0.0), Vector3.ONE * 0.075)
	var brush: Node3D = _item(Vector3(0.37, 0.55, -0.02))
	tube(brush, BONE, Vector3(0.06, 0.1, 0.0), 0.022, 0.022, 0.32, {}, Vector3(0.0, 0.0, -34.0))
	ball(brush, BRUSH, Vector3(0.17, 0.26, 0.0), Vector3(0.15, 0.16, 0.15), {"dots": 30.0, "stripe": SLUDGE})
	var can: Node3D = _item(Vector3(-0.18, 0.46, -0.37))
	tube(can, BRUSH, Vector3.ZERO, 0.08, 0.08, 0.16, {"stripes": 4.0, "stripe": TONGUE}, Vector3(40.0, 0.0, 55.0))
	var fish: Node3D = _item(Vector3(0.25, 0.25, -0.38))
	capsule(fish, BONE, Vector3.ZERO, 0.013, 0.26, {}, Vector3(0.0, 0.0, 70.0))
	for i: int in 4:
		capsule(fish, BONE, Vector3(-0.07 + i * 0.045, -0.025 + i * 0.016, 0.0), 0.009, 0.1, {}, Vector3(0.0, 0.0, -20.0))
	_drips = swarm(6, SLUDGE, 0.045)
	_flies = swarm(4, BLACK, 0.065)
	for fly: MeshInstance3D in _flies:
		ball(fly, WHITE, Vector3(0.0, 0.45, -0.1), Vector3(0.9, 0.16, 0.45), {}, 0)
	_bubbles = swarm(5, GOO.lightened(0.35), 0.07, {"glow": 0.3})
	_gas = swarm(8, Color(0.65, 0.95, 0.2), 0.1, {"glow": 0.15})
	_pool = tube(self, GOO_DARK, Vector3(0.0, 0.007, 0.0), 0.7, 0.74, 0.014, {}, Vector3.ZERO, 1)


func _item(at: Vector3) -> Node3D:
	var made: Node3D = joint(_mass, at)
	_junk.append(made)
	_homes.append(at)
	return made


func pose(anim: String, time: float, length: float) -> void:
	var t: float = time / length
	var wave: float = sin(t * TAU * 2.0)
	_body.position = Vector3.ZERO
	_body.rotation = Vector3.ZERO
	_body.scale = Vector3.ONE
	_mass.position = Vector3(0.0, 0.16, 0.0)
	_mass.rotation = Vector3.ZERO
	_mass.scale = Vector3(1.0 + wave * 0.025, 1.0 - wave * 0.03, 1.0 + wave * 0.025)
	_mouth.scale = Vector3(1.0, 1.0 + sin(t * TAU) * 0.08, 1.0)
	for i: int in _legs.size():
		var side: float = -1.0 if i == 0 else 1.0
		_legs[i].position = Vector3(0.24 * side, 0.2, 0.05)
		_legs[i].rotation = Vector3.ZERO
	for i: int in _stalks.size():
		_stalks[i].rotation = Vector3(sin(t * TAU + i * 2.1) * 0.12, 0.0, cos(t * TAU * 2.0 + i * 1.4) * 0.1)
		_stalks[i].scale = Vector3.ONE
	for i: int in _junk.size():
		_junk[i].visible = true
		_junk[i].scale = Vector3.ONE
		_junk[i].position = _homes[i] + Vector3(sin(t * TAU + i * 1.9) * 0.02, sin(t * TAU * 2.0 + i * 2.3) * 0.028, 0.0)
		_junk[i].rotation = Vector3(0.0, 0.0, sin(t * TAU + i * 2.7) * 0.18)
	_pool.visible = false
	hide_all(_gas)
	flash(0.0)
	look(_eyes, blink(time, 1.8), false, Vector2(wave * 0.6, 0.0))
	_hang(t, 0.14, 0.0)
	if anim == "burp":
		_burp(t)
	elif anim == "walk":
		_walk(t)
	elif anim == "dash":
		_dash(t)
	elif anim == "hurt":
		_hurt(t)
	elif anim == "death":
		_death(time)
	if anim != "death" and anim != "dash":
		var middle: Vector3 = _body.position + Vector3(0.0, 0.3, 0.0)
		drips(_drips, [middle + Vector3(-0.42, 0.0, 0.18), middle + Vector3(0.45, -0.02, 0.1), middle + Vector3(0.05, -0.05, -0.43)], 0.3, t, 0.045)
		flies(_flies, Vector3(0.0, 1.35, 0.0) + _body.position, 0.48, t)
		for i: int in _bubbles.size():
			var life: float = fmod(t * 2.0 + i * 0.2, 1.0)
			_bubbles[i].visible = life < 0.75
			var angle: float = i * 1.4 - 0.9
			_bubbles[i].position = _body.position + Vector3(sin(angle) * 0.36, 0.35 + life * 0.4, cos(angle) * 0.33 + 0.05 - life * 0.12)
			_bubbles[i].scale = Vector3.ONE * (0.03 + life * 0.07)
	else:
		hide_all(_drips)
		hide_all(_flies)
		hide_all(_bubbles)


func _hang(t: float, power: float, drag: float) -> void:
	for i: int in _tongue.size():
		var phase: float = t * TAU * 2.0 - i * 1.0
		_tongue[i].rotation = Vector3(sin(phase) * power - (0.5 if i == 0 else 0.1) - drag * (0.8 if i == 0 else 0.25), 0.0, cos(phase) * power * 1.3)


func _burp(t: float) -> void:
	var gather: float = ease_out(t / 0.35) * (1.0 - gate(0.4, t))
	var blow: float = window(t, 0.4, 0.62, 0.07)
	_mass.scale = Vector3(1.0 + gather * 0.17 - blow * 0.1, 1.0 + gather * 0.12 - blow * 0.17, 1.0 + gather * 0.15)
	_mass.rotation.x = -gather * 0.16 + blow * 0.26
	_mouth.scale = Vector3(1.0 - gather * 0.45 + blow * 0.5, 1.0 - gather * 0.55 + blow * 1.35, 1.0)
	look(_eyes, 0.75 * gather, false)
	for i: int in _stalks.size():
		_stalks[i].scale = Vector3(1.0, 1.0 + gather * 0.25 + blow * 0.1, 1.0)
		_stalks[i].rotation.x -= blow * 0.4
	_hang(t, 0.14 + blow * 0.5, blow * 1.2)
	var flight: float = clampf((t - 0.41) / 0.32, 0.0, 1.0)
	var home: float = ease_out((t - 0.76) / 0.18)
	if flight > 0.0:
		for i: int in _junk.size():
			var spread: float = (i - 2.5) * 0.38
			var out: Vector3 = Vector3(sin(spread) * flight * 1.2, 0.36 + sin(flight * PI) * (0.55 + 0.1 * (i % 3)) - flight * 0.3, 0.38 + cos(spread) * flight * 0.9)
			_junk[i].position = out.lerp(_homes[i], home)
			_junk[i].rotation = Vector3(flight * (7.0 + i), flight * 5.0, flight * (4.0 + i)) * (1.0 - home)
		for i: int in _gas.size():
			var own: float = clampf((t - 0.41) / 0.45 - i * 0.05, 0.0, 1.0)
			_gas[i].visible = own > 0.0 and own < 1.0
			_gas[i].position = Vector3(sin(i * 2.3) * own * 0.45, 0.55 + own * 0.45 + cos(i * 1.8) * 0.1, 0.48 + own * 0.55)
			_gas[i].scale = Vector3.ONE * (0.08 + own * 0.2) * (1.0 - pow(own, 3.0))


func _walk(t: float) -> void:
	var swing: float = sin(t * TAU)
	var hop: float = absf(cos(t * TAU))
	_body.position = Vector3(swing * 0.05, hop * 0.09, 0.0)
	_mass.scale = Vector3(1.0 + (1.0 - hop) * 0.16, 1.0 - (1.0 - hop) * 0.2 + hop * 0.06, 1.0 + (1.0 - hop) * 0.14)
	_mass.rotation = Vector3(-0.03, swing * 0.12, -swing * 0.09)
	for i: int in _legs.size():
		var side: float = -1.0 if i == 0 else 1.0
		_legs[i].rotation.x = swing * side * 0.9
		_legs[i].position.y = 0.2 + maxf(-swing * side, 0.0) * 0.09
	for i: int in _stalks.size():
		_stalks[i].rotation = Vector3(-0.15 + (1.0 - hop) * 0.3, 0.0, swing * 0.28)
	_hang(t, 0.3, 0.2)


func _dash(t: float) -> void:
	var wind: float = ease_out(t / 0.22) * (1.0 - gate(0.22, t))
	var fly: float = sin(clampf((t - 0.22) / 0.55, 0.0, 1.0) * PI)
	var land: float = sin(clampf((t - 0.77) / 0.23, 0.0, 1.0) * PI)
	_body.position = Vector3(0.0, fly * 0.2, lerpf(-0.55, -0.05, ease_out((t - 0.22) / 0.55)) * gate(0.22, t) - 0.55 * (1.0 - gate(0.22, t)) * wind)
	_mass.scale = Vector3(1.0 + wind * 0.3 + land * 0.34 - fly * 0.28, 1.0 - wind * 0.34 - land * 0.36 + fly * 0.05, 1.0 + wind * 0.2 + fly * 0.55 + land * 0.2)
	_mass.rotation.x = fly * 0.28
	for i: int in _stalks.size():
		_stalks[i].rotation.x = -fly * 1.25
		_stalks[i].scale.y = 1.0 + fly * 0.35
	for leg: Node3D in _legs:
		leg.rotation.x = fly * 1.2
	_hang(t, 0.2, fly * 1.5)
	for i: int in _gas.size():
		_gas[i].visible = fly > 0.25
		_gas[i].position = Vector3(sin(i * 2.4) * 0.28, 0.12 + (i % 3) * 0.14, _body.position.z - 0.55 - i * 0.1)
		_gas[i].scale = Vector3.ONE * 0.13 * fly * (1.0 - i * 0.09)


func _hurt(t: float) -> void:
	var hit: float = 1.0 - ease_out(t)
	flash(1.0 if t < 0.1 or (t > 0.2 and t < 0.27) else 0.0)
	var jelly: float = sin(t * 34.0) * hit
	_body.position = Vector3(sin(t * 55.0) * 0.05 * hit, 0.0, -0.3 * hit)
	_mass.scale = Vector3(1.0 + jelly * 0.28, 1.0 - jelly * 0.3, 1.0 + jelly * 0.2)
	_mass.rotation = Vector3(-0.3 * hit, 0.0, jelly * 0.16)
	_mouth.scale = Vector3.ONE * (1.0 + hit * 0.8)
	for i: int in _stalks.size():
		_stalks[i].rotation = Vector3(-0.8 * hit, 0.0, (1.0 if i == 0 else -1.0) * -0.7 * hit + jelly * 0.5)
	for i: int in _junk.size():
		_junk[i].position += _homes[i].normalized() * Vector3(1.0, 0.4, 1.0) * sin(t * PI) * 0.28 * hit
	look(_eyes, 0.8 * hit, false)
	_hang(t, 0.7 * hit, -0.4 * hit)
	spray(_gas, Vector3(0.0, 0.55, 0.3), 1.0, t * 1.4, 0.09)


func _death(time: float) -> void:
	var swell_up: float = ease_out(time / 0.5) * (1.0 - gate(0.55, time))
	var melt: float = ease_out((time - 0.55) / 1.4)
	flash(1.0 if time < 0.09 or (time > 0.5 and time < 0.6) else 0.0)
	_body.position.x = sin(time * 45.0) * 0.05 * swell_up
	_mass.position.y = 0.16 - melt * 0.16
	_mass.scale = Vector3(1.0 + swell_up * 0.2 + melt * 0.45, 1.0 + swell_up * 0.2 - melt * 0.82, 1.0 + swell_up * 0.2 + melt * 0.4)
	_mouth.scale = Vector3(1.0 + melt * 0.3, 1.0 + swell_up * 0.9 + melt * 1.2, 1.0)
	for i: int in _legs.size():
		var side: float = -1.0 if i == 0 else 1.0
		_legs[i].rotation.z = side * melt * 1.4
		_legs[i].position.x = side * (0.24 + melt * 0.3)
	for i: int in _stalks.size():
		var side: float = -1.0 if i == 0 else 1.0
		_stalks[i].rotation = Vector3(melt * 0.6, 0.0, -side * melt * 1.25)
		_stalks[i].scale = Vector3(1.0 + melt * 0.1, (1.0 - melt * 0.3) / maxf(_mass.scale.y, 0.2) * (0.35 + 0.65 * (1.0 - melt)), 1.0 / maxf(_mass.scale.z, 1.0))
	var out: float = clampf((time - 0.6) / 0.9, 0.0, 1.0)
	for i: int in _junk.size():
		var angle: float = TAU * i / _junk.size() + 0.4
		var settled: Vector3 = Vector3(sin(angle) * (0.55 + 0.06 * (i % 3)), 0.12, cos(angle) * 0.5)
		var at: Vector3 = _homes[i].lerp(settled, ease_out(out)) + Vector3(0.0, sin(out * PI) * 0.5, 0.0)
		_junk[i].position = Vector3(at.x, at.y - _mass.position.y, at.z) / _mass.scale
		_junk[i].scale = Vector3.ONE / _mass.scale
	look(_eyes, 0.0, time > 0.5)
	_hang(time * 0.4, 0.2 * (1.0 - melt), -melt * 0.3)
	_pool.visible = melt > 0.05
	_pool.scale = Vector3(0.5 + melt * 0.8, 1.0, 0.45 + melt * 0.65)
