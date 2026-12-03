extends "res://scripts/actors3d/creature.gd"

const WALL: Color = Color(0.46, 0.54, 0.74)
const WALL_DARK: Color = Color(0.3, 0.36, 0.55)
const ROOF: Color = Color(0.33, 0.33, 0.4)
const SIGN: Color = Color(0.95, 0.94, 0.88)
const LEG: Color = Color(1.0, 0.85, 0.05)
const SCALE: Color = Color(0.75, 0.5, 0.02)
const SKIN: Color = Color(0.94, 0.68, 0.54)
const CURL: Color = Color(1.0, 0.07, 0.83)
const PHONE: Color = Color(1.0, 0.04, 0.14)
const RUST: Color = Color(0.7, 0.35, 0.08)
const SLUDGE: Color = Color(0.45, 0.27, 0.05)
const WOOD: Color = Color(0.42, 0.22, 0.08)
const MAW: Color = Color(0.17, 0.02, 0.08)
const PAPER: Color = Color(0.96, 0.95, 0.88)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ШАГАЕТ", "length": 1.0},
	{"id": "stamp", "title": "ШТАМПУЕТ КВИТАНЦИИ", "length": 1.4},
	{"id": "phone", "title": "ЗОВЁТ АВАРИЙКУ", "length": 1.4},
	{"id": "bills", "title": "МЕЧЕТ КВИТАНЦИИ", "length": 1.2, "turn": 14.0},
	{"id": "lunch", "title": "ОБЕД", "length": 2.0},
	{"id": "rage", "title": "ЯРОСТЬ", "length": 0.8},
	{"id": "hurt", "title": "ПОЛУЧИЛА", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 3.0},
]

var _booth: Node3D
var _legs: Array[Node3D] = []
var _knees: Array[Node3D] = []
var _clerk: Node3D
var _mouth: Node3D
var _stamp: Node3D
var _phone: Node3D
var _handset: Node3D
var _shutter: Node3D
var _plate: Node3D
var _roof: Node3D
var _eyes: Array[Dictionary] = []
var _bills: Array[Node3D] = []
var _sludge: Array[MeshInstance3D] = []
var _rings: Array[MeshInstance3D] = []
var _dust: Array[MeshInstance3D] = []
var _steam: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = SLUDGE
	_pool_width = 0.7
	for side: float in [-1.0, 1.0]:
		var hip: Node3D = joint(_body, Vector3(0.24 * side, 0.66, -0.03))
		capsule(hip, LEG, Vector3(0.015 * side, -0.14, -0.07), 0.07, 0.35, {"dots": 17.0, "stripe": SCALE}, Vector3(28.0, 0.0, 6.0 * side))
		var knee: Node3D = joint(hip, Vector3(0.03 * side, -0.29, -0.15))
		capsule(knee, LEG, Vector3(0.0, -0.17, 0.08), 0.05, 0.4, {"dots": 17.0, "stripe": SCALE}, Vector3(-26.0, 0.0, 0.0))
		for toe: int in 3:
			var angle: float = (toe - 1) * 0.55
			capsule(knee, LEG, Vector3(sin(angle) * 0.13, -0.35, 0.17 + cos(angle) * 0.13), 0.042, 0.28, {}, Vector3(90.0, rad_to_deg(angle), 0.0))
			tube(knee, MAW, Vector3(sin(angle) * 0.28, -0.36, 0.17 + cos(angle) * 0.28), 0.0, 0.028, 0.09, {}, Vector3(90.0, rad_to_deg(angle), 0.0), 0)
		capsule(knee, LEG, Vector3(0.0, -0.35, 0.08), 0.032, 0.16, {}, Vector3(90.0, 0.0, 0.0))
		_legs.append(hip)
		_knees.append(knee)
	_booth = joint(_body, Vector3(0.0, 0.62, 0.0))
	box(_booth, WALL, Vector3(0.0, 0.48, -0.06), Vector3(0.94, 0.9, 0.6), Vector3.ZERO, {"dots": 8.0, "stripe": WALL_DARK})
	box(_booth, WALL_DARK, Vector3(0.0, 0.04, -0.06), Vector3(0.99, 0.09, 0.65))
	box(_booth, WALL, Vector3(0.0, 0.17, 0.25), Vector3(0.94, 0.25, 0.04), Vector3.ZERO, {}, 0)
	box(_booth, WALL, Vector3(0.0, 0.84, 0.25), Vector3(0.94, 0.18, 0.04), Vector3.ZERO, {}, 0)
	for side: float in [-1.0, 1.0]:
		box(_booth, WALL, Vector3(0.36 * side, 0.52, 0.25), Vector3(0.22, 0.48, 0.04), Vector3.ZERO, {}, 0)
		box(_booth, WOOD, Vector3(0.265 * side, 0.52, 0.28), Vector3(0.04, 0.5, 0.05), Vector3.ZERO, {}, 1)
	box(_booth, MAW, Vector3(0.0, 0.52, 0.245), Vector3(0.5, 0.46, 0.02), Vector3.ZERO, {}, 0)
	box(_booth, WOOD, Vector3(0.0, 0.28, 0.34), Vector3(0.64, 0.06, 0.18))
	_clerk = joint(_booth, Vector3(0.0, 0.45, 0.28))
	ball(_clerk, SKIN, Vector3(0.0, 0.07, 0.0), Vector3(0.38, 0.37, 0.2))
	_eyes = [eye(_clerk, Vector3(-0.085, 0.12, 0.085), 0.12), eye(_clerk, Vector3(0.09, 0.115, 0.09), 0.095)]
	for side: float in [-1.0, 1.0]:
		box(_clerk, MAW, Vector3(0.085 * side, 0.2, 0.115), Vector3(0.12, 0.03, 0.025), Vector3(0.0, 0.0, 24.0 * side), {}, 0)
		tube(_clerk, CURL, Vector3(0.14 * side, 0.22, 0.04), 0.055, 0.055, 0.13, {}, Vector3(0.0, 0.0, 90.0 - 30.0 * side), 1)
	tube(_clerk, CURL, Vector3(0.0, 0.265, 0.045), 0.06, 0.06, 0.16, {}, Vector3(0.0, 0.0, 90.0), 1)
	_mouth = joint(_clerk, Vector3(0.0, -0.035, 0.095))
	ball(_mouth, MAW, Vector3.ZERO, Vector3(0.17, 0.08, 0.05), {}, 1)
	for x: float in [-0.045, 0.0, 0.045]:
		box(_mouth, SIGN, Vector3(x, 0.022, 0.025), Vector3(0.028, 0.027, 0.01), Vector3.ZERO, {}, 0)
	_stamp = joint(_booth, Vector3(-0.2, 0.42, 0.38))
	capsule(_stamp, SKIN, Vector3(0.06, 0.0, -0.06), 0.035, 0.2, {}, Vector3(40.0, 0.0, 55.0))
	tube(_stamp, WOOD, Vector3(0.0, 0.0, 0.02), 0.045, 0.035, 0.13)
	ball(_stamp, WOOD, Vector3(0.0, 0.08, 0.02), Vector3.ONE * 0.085)
	box(_stamp, PHONE, Vector3(0.0, -0.085, 0.02), Vector3(0.13, 0.05, 0.11), Vector3.ZERO, {}, 1)
	_shutter = joint(_booth, Vector3(0.0, 0.76, 0.32))
	box(_shutter, ROOF, Vector3(0.0, -0.24, 0.0), Vector3(0.52, 0.48, 0.035))
	for i: int in 5:
		box(_shutter, WALL_DARK, Vector3(0.0, -0.06 - i * 0.095, 0.022), Vector3(0.5, 0.016, 0.01), Vector3.ZERO, {}, 0)
	_plate = joint(_shutter, Vector3(0.0, -0.24, 0.035))
	box(_plate, SIGN, Vector3.ZERO, Vector3(0.38, 0.17, 0.025))
	for i: int in 4:
		box(_plate, MAW, Vector3(-0.12 + i * 0.08, 0.0, 0.016), Vector3(0.045, 0.09, 0.008), Vector3.ZERO, {}, 0)
		box(_plate, SIGN, Vector3(-0.12 + i * 0.08, 0.0 if i != 2 else -0.03, 0.022), Vector3(0.015, 0.04, 0.006), Vector3.ZERO, {}, 0)
	_roof = joint(_booth, Vector3(0.0, 0.96, -0.06))
	box(_roof, ROOF, Vector3(0.0, 0.03, 0.0), Vector3(1.14, 0.12, 0.8))
	box(_roof, ROOF.darkened(0.25), Vector3(0.0, 0.13, 0.0), Vector3(0.82, 0.1, 0.56))
	box(_roof, SIGN, Vector3(0.0, 0.11, 0.4), Vector3(0.4, 0.19, 0.04))
	for stroke: Array in [[-0.12, 0.028, 0.085, 36.0], [-0.09, -0.005, 0.155, -28.0], [0.05, 0.0, 0.13, 0.0], [0.11, 0.025, 0.1, -32.0], [0.11, -0.035, 0.08, 38.0]]:
		box(_roof, MAW, Vector3(stroke[0], 0.11 + stroke[1], 0.425), Vector3(0.026, stroke[2], 0.01), Vector3(0.0, 0.0, stroke[3]), {}, 0)
	_phone = joint(_booth, Vector3(0.38, 0.38, 0.29))
	box(_phone, PHONE, Vector3.ZERO, Vector3(0.14, 0.18, 0.09))
	ball(_phone, SIGN, Vector3(0.0, -0.01, 0.05), Vector3(0.085, 0.085, 0.015), {}, 1)
	_handset = joint(_phone, Vector3(0.0, 0.13, 0.01))
	capsule(_handset, PHONE, Vector3.ZERO, 0.037, 0.2, {}, Vector3(0.0, 0.0, 90.0))
	for side: float in [-1.0, 1.0]:
		ball(_handset, PHONE.darkened(0.2), Vector3(0.09 * side, -0.025, 0.0), Vector3.ONE * 0.085, {}, 1)
	for side: float in [-1.0, 1.0]:
		tube(_booth, RUST, Vector3(0.53 * side, 0.45, -0.18), 0.055, 0.055, 0.8, {"dots": 18.0, "stripe": WALL_DARK})
		tube(_booth, RUST, Vector3(0.5 * side, 0.82, -0.18), 0.055, 0.055, 0.13, {}, Vector3(0.0, 0.0, 90.0), 1)
		tube(_booth, RUST.darkened(0.3), Vector3(0.53 * side, 0.05, -0.18), 0.07, 0.07, 0.045, {}, Vector3.ZERO, 1)
	for i: int in 12:
		var bill: Node3D = joint(self, Vector3.ZERO)
		box(bill, PAPER, Vector3.ZERO, Vector3(0.18, 0.24, 0.015))
		box(bill, MAW, Vector3(0.0, 0.05, 0.01), Vector3(0.12, 0.018, 0.006), Vector3.ZERO, {}, 0)
		box(bill, PHONE, Vector3(0.025, -0.05, 0.01), Vector3(0.07, 0.07, 0.006), Vector3(0.0, 0.0, 22.0), {}, 0)
		_bills.append(bill)
	_sludge = swarm(4, SLUDGE, 0.055)
	for i: int in 3:
		var torus: TorusMesh = TorusMesh.new()
		torus.inner_radius = 0.9
		torus.outer_radius = 1.0
		torus.rings = 20
		torus.ring_segments = 6
		_rings.append(part(self, torus, paint(LEG, {"glow": 1.0}, 0), Vector3.ZERO, Vector3.ONE, Vector3(90.0, 0.0, 0.0)))
	_dust = swarm(14, ROOF.lightened(0.35), 0.18)
	_steam = swarm(8, WHITE, 0.1)


func _reset(_anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	_booth.position = Vector3(0.0, 0.62 + wave * 0.015, 0.0)
	_booth.rotation = Vector3(0.0, 0.0, wave * 0.03)
	_booth.scale = Vector3.ONE
	_roof.position = Vector3(0.0, 0.96, -0.06)
	_roof.rotation = Vector3.ZERO
	for i: int in _legs.size():
		_legs[i].rotation = Vector3.ZERO
		_legs[i].position.y = 0.66
		_knees[i].rotation = Vector3.ZERO
		_legs[i].scale = Vector3.ONE
	_clerk.position = Vector3(0.0, 0.45, 0.28)
	_clerk.rotation = Vector3.ZERO
	_clerk.visible = true
	_mouth.scale = Vector3(1.0, 1.0 + wave * 0.2, 1.0)
	_stamp.position = Vector3(-0.2, 0.42, 0.38)
	_stamp.visible = true
	_shutter.scale = Vector3(1.0, 0.1, 1.0)
	_plate.visible = false
	_handset.position = Vector3(0.0, 0.13, 0.01)
	_handset.rotation = Vector3.ZERO
	for bill: Node3D in _bills:
		bill.visible = false
		bill.scale = Vector3.ONE
	for ring: MeshInstance3D in _rings:
		ring.visible = false
	look(_eyes, blink(t * 2.0, 1.5), false, Vector2(wave * 0.6, 0.0))
	hide_all(_dust)
	hide_all(_steam)


func _stride(t: float, power: float) -> void:
	for i: int in _legs.size():
		var side: float = -1.0 if i == 0 else 1.0
		var swing: float = sin(t * TAU) * side
		_legs[i].rotation.x = swing * 0.55 * power
		_legs[i].position.y = 0.66 + maxf(-swing, 0.0) * 0.12 * power
		_knees[i].rotation.x = maxf(-swing, 0.0) * 0.7 * power


func _act(anim: String, t: float, time: float) -> void:
	if anim == "walk":
		_stride(t, 1.0)
		_booth.position = Vector3(sin(t * TAU) * 0.07, 0.62 + absf(cos(t * TAU)) * 0.09, 0.0)
		_booth.rotation = Vector3(0.05, sin(t * TAU) * 0.1, -sin(t * TAU) * 0.1)
	elif anim == "stamp":
		var beat: float = fmod(t * 3.0, 1.0)
		var live: float = window(t, 0.02, 0.84, 0.1)
		var raise: float = swell(beat, 0.0, 0.65) * live
		_stamp.position = Vector3(-0.2 + live * 0.12, 0.42 + raise * 0.26, 0.4 + live * 0.05)
		var slam: float = (1.0 - ease_out((beat - 0.65) / 0.3)) * gate(0.65, beat) * live
		_booth.scale = Vector3(1.0 + slam * 0.06, 1.0 - slam * 0.07, 1.0 + slam * 0.04)
		_clerk.rotation.x = slam * 0.3
		_mouth.scale = Vector3(1.0 + slam * 0.3, 1.0 + slam * 1.2, 1.0)
		for i: int in 8:
			var own: float = clampf((t - 0.22 - i * 0.07) / 0.4, 0.0, 1.0)
			_bills[i].visible = own > 0.0 and own < 1.0
			var angle: float = i * 2.4
			_bills[i].position = Vector3(cos(angle) * own * 1.35, 0.1 + sin(own * PI) * 1.25 + (1.0 - own) * 0.8, 0.35 + sin(angle) * own * 0.9)
			_bills[i].rotation = Vector3(own * 7.0, angle, own * 4.0)
	elif anim == "phone":
		var lift: float = window(t, 0.06, 0.78, 0.18)
		_handset.position = Vector3(0.0, 0.13, 0.01).lerp(Vector3(-0.24, 0.2, 0.08), lift)
		_handset.rotation.z = lift * 1.25
		_clerk.rotation.z = -lift * 0.3
		_mouth.scale = Vector3(1.0 + lift * 0.2, 0.4 + absf(sin(t * TAU * 7.0)) * 1.9 * lift + 0.4, 1.0)
		_booth.position.x = sin(t * 90.0) * 0.02 * window(t, 0.0, 0.12, 0.04)
		for i: int in _rings.size():
			var own: float = clampf((t - 0.25 - i * 0.16) / 0.4, 0.0, 1.0)
			_rings[i].visible = own > 0.0 and own < 1.0
			_rings[i].position = Vector3(0.42, 1.15, 0.4 + own * 0.35)
			_rings[i].scale = Vector3.ONE * (0.12 + own * 0.5)
	elif anim == "bills":
		var wind: float = ease_out(t / 0.45) * (1.0 - gate(0.5, t))
		var out: float = (1.0 - ease_out((t - 0.65) / 0.3)) * gate(0.5, t)
		_booth.rotation.x = -wind * 0.22 + out * 0.25
		_booth.scale = Vector3.ONE * (1.0 + wind * 0.08)
		_clerk.position.z = 0.28 + out * 0.14
		_mouth.scale = Vector3(1.0 + out * 0.5, 1.0 + out * 2.2, 1.0)
		var flight: float = (t - 0.5) / 0.46
		for i: int in _bills.size():
			var angle: float = (i - 5.5) * 0.15
			var own: float = clampf(flight * 1.25 - (i % 3) * 0.09, 0.0, 1.0)
			_bills[i].visible = own > 0.0 and own < 1.0
			_bills[i].position = Vector3(sin(angle) * (0.1 + own * 1.7), 1.05 - own * 0.4, 0.45 + cos(angle) * own * 1.4)
			_bills[i].rotation = Vector3(own * 12.0, angle, i * 0.7 + own * 8.0)
	elif anim == "lunch":
		var shut: float = window(t, 0.08, 0.84, 0.1)
		_shutter.scale.y = 0.1 + shut * 0.95
		_plate.visible = shut > 0.9
		_clerk.visible = shut < 0.85
		_stamp.visible = shut < 0.5
		var squat: float = window(t, 0.2, 0.8, 0.16)
		_booth.position.y = 0.62 - squat * 0.3
		for i: int in _legs.size():
			var side: float = -1.0 if i == 0 else 1.0
			_legs[i].position.y = 0.66 - squat * 0.3
			_legs[i].rotation = Vector3(-squat * 0.7, 0.0, side * squat * 0.35)
			_knees[i].rotation.x = squat * 1.0
		_booth.scale = Vector3.ONE * (1.0 + 0.018 * sin(t * TAU * 5.0) * squat)
	elif anim == "rage":
		_stride(t, 1.2)
		_booth.position = Vector3(sin(t * TAU * 7.0) * 0.05, 0.64 + absf(sin(t * TAU * 2.0)) * 0.1, 0.0)
		_booth.rotation.z = sin(t * TAU * 2.0) * 0.14
		_mouth.scale = Vector3(1.35, 2.6 + sin(t * TAU * 4.0) * 0.4, 1.0)
		_clerk.position.z = 0.36
		_stamp.position = Vector3(-0.1, 0.45 + absf(sin(t * TAU * 3.0)) * 0.24, 0.45)
		_handset.position = Vector3(sin(t * TAU * 2.0) * 0.12, 0.2 + absf(sin(t * TAU * 3.0)) * 0.15, 0.05)
		_handset.rotation.z = sin(t * TAU * 3.0) * 1.2
		fume(_steam, Vector3(0.0, 1.75, 0.1), 0.55, t)
	elif anim == "hurt":
		var hit: float = knock(t)
		_roof.position.y = 0.96 + swell(t, 0.0, 0.8) * 0.25
		_roof.rotation.z = sin(t * 26.0) * 0.2 * hit
		_clerk.rotation.z = sin(t * 34.0) * 0.4 * hit
		_mouth.scale = Vector3.ONE * (1.0 + hit * 1.4)
		_stride(t * 3.0, hit * 0.6)
		look(_eyes, 0.85 * hit, false)
		for i: int in 8:
			_bills[i].visible = t < 0.8
			_bills[i].position = Vector3(cos(i * 1.7) * t * 1.4, 1.1 + sin(t * PI) * 0.45 - t * 0.5, 0.35 + sin(i * 2.3) * t * 0.8)
			_bills[i].rotation = Vector3(t * 9.0 + i, t * 6.0, i)
	elif anim == "death":
		var buckle: float = ease_out((time - 0.4) / 0.6)
		var burst: float = clampf((time - 1.05) / 1.1, 0.0, 1.0)
		flash(1.0 if time < 0.09 else 0.0)
		_booth.position = Vector3(sin(time * 42.0) * 0.06 * (1.0 - gate(0.45, time)), 0.62 - buckle * 0.5 + swell(time, 1.0, 1.25) * 0.1, buckle * 0.1)
		_booth.rotation = Vector3(buckle * 0.18, 0.0, buckle * 0.32)
		for i: int in _legs.size():
			var side: float = -1.0 if i == 0 else 1.0
			_legs[i].position.y = 0.66 - buckle * 0.52
			_legs[i].rotation = Vector3(-buckle * 0.5, 0.0, side * buckle * 1.2)
			_knees[i].rotation.x = buckle * 0.9 + sin(time * 24.0 + i) * 0.35 * clampf(2.0 - time, 0.0, 1.0)
		_roof.position += Vector3(ease_out(burst) * 0.65, sin(burst * PI) * 0.5 - ease_out(burst) * 0.4, ease_out(burst) * 0.2)
		_roof.rotation = Vector3(burst * 1.0, 0.0, -ease_out(burst) * 1.1)
		_clerk.position.z = 0.28 + buckle * 0.14
		_clerk.rotation.z = buckle * 0.7
		_clerk.position.y = 0.45 - buckle * 0.1
		look(_eyes, 0.0, time > 0.3)
		for i: int in _bills.size():
			var own: float = clampf((time - 1.05 - i * 0.04) / 1.5, 0.0, 1.0)
			_bills[i].visible = own > 0.0
			var angle: float = TAU * i / _bills.size()
			_bills[i].position = Vector3(cos(angle) * ease_out(own * 1.5) * 1.2 + sin(own * 11.0 + i) * 0.1, maxf(0.85 + sin(minf(own * 2.0, 1.0) * PI) * 0.8 - own * own * 1.1, 0.02), sin(angle) * ease_out(own * 1.5) * 0.85)
			_bills[i].rotation = Vector3(PI * 0.5 * minf(own * 1.6, 1.0), angle, 0.0)
		spray(_dust, Vector3(0.0, 0.25, 0.0), 1.2, (time - 0.85) / 0.8, 0.28)
		spill(time, 1.1)
	if anim != "death":
		var low: Vector3 = _body.position + Vector3(0.0, _booth.position.y + 0.02, -0.18)
		drips(_sludge, [low + Vector3(-0.53, 0.0, 0.0), low + Vector3(0.53, 0.0, 0.0)], 0.5, t, 0.055)
	else:
		hide_all(_sludge)
