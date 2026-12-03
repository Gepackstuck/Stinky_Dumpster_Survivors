extends "res://scripts/actors3d/humanoid.gd"

const FUR: Color = Color(0.56, 0.56, 0.63)
const MOHAWK: Color = Color(0.25, 1.0, 0.07)
const PINK: Color = Color(1.0, 0.08, 0.8)
const JACKET: Color = Color(0.16, 0.15, 0.2)
const STUD: Color = Color(0.82, 0.84, 0.9)
const PANTS: Color = Color(0.3, 0.29, 0.38)
const BOOT: Color = Color(0.12, 0.08, 0.07)
const BELLY: Color = Color(0.86, 0.62, 0.62)
const TOOTH: Color = Color(1.0, 0.86, 0.12)
const GLASS: Color = Color(0.1, 0.55, 0.22)
const BUTTON: Color = Color(1.0, 0.05, 0.1)
const PIN: Color = Color(0.9, 0.92, 0.96)
const RUST: Color = Color(0.65, 0.32, 0.08)
const BOOZE: Color = Color(0.9, 0.75, 0.2)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.2},
	{"id": "swig", "title": "ПЬЁТ И СКАЛИТСЯ", "length": 3.0},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.8},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _snout: Node3D
var _jaw: Node3D
var _button: Node3D
var _lamp: MeshInstance3D
var _rose: Node3D
var _tail: Array[Node3D] = []
var _pins: Array[MeshInstance3D] = []
var _spill: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.1
	_shoulder = Vector2(0.23, 0.43)
	_arm_rest = [Vector3.ZERO, Vector3(-0.4, 0.0, 0.1)]
	make_legs(PANTS, BOOT, 0.062, Vector3(0.3, 0.18, 0.42))
	for leg: Node3D in _legs:
		tube(leg, BOOT, Vector3(0.0, -0.2, 0.0), 0.1, 0.115, 0.13, {}, Vector3.ZERO, 1)
		box(leg, STUD, Vector3(0.0, -0.18, 0.115), Vector3(0.12, 0.022, 0.02), Vector3.ZERO, {}, 0)
	tube(_torso, JACKET, Vector3(0.0, 0.25, 0.0), 0.19, 0.28, 0.52)
	ball(_torso, JACKET, Vector3(0.0, 0.47, -0.01), Vector3(0.46, 0.2, 0.36))
	ball(_torso, BELLY, Vector3(0.0, 0.2, 0.18), Vector3(0.24, 0.34, 0.16), {}, 1)
	var sign: TorusMesh = TorusMesh.new()
	sign.inner_radius = 0.062
	sign.outer_radius = 0.078
	part(_torso, sign, paint(BUTTON, {"glow": 0.3}, 0), Vector3(0.0, 0.21, 0.27), Vector3.ONE, Vector3(78.0, 0.0, 0.0))
	for turn: float in [24.0, -24.0, 90.0]:
		box(_torso, BUTTON, Vector3(0.0, 0.21 if turn != 90.0 else 0.2, 0.275), Vector3(0.016, 0.19 if turn != 90.0 else 0.14, 0.012), Vector3(-12.0, 0.0, turn), {"glow": 0.3}, 0)
	for side: float in [-1.0, 1.0]:
		box(_torso, JACKET.lightened(0.18), Vector3(0.14 * side, 0.4, 0.21), Vector3(0.09, 0.24, 0.045), Vector3(-26.0, 0.0, 22.0 * side), {}, 1)
	make_arms(JACKET, FUR, 0.072, 0.13)
	for i: int in _arms.size():
		for spike: int in 3:
			tube(_arms[i], STUD, Vector3(side_of(i) * (0.02 + spike * 0.045), 0.075 - spike * 0.045, 0.0), 0.0, 0.028, 0.085, {}, Vector3(0.0, 0.0, -side_of(i) * (18.0 + spike * 22.0)), 1)
	for i: int in 8:
		var angle: float = -1.4 + i * 0.4
		ball(_torso, STUD, Vector3(sin(angle) * 0.255, 0.075, cos(angle) * 0.255), Vector3.ONE * 0.04, {}, 1)
	_rose = joint(_arms[1], Vector3(0.17, -0.29, 0.08))
	tube(_rose, GLASS, Vector3(0.0, 0.03, 0.0), 0.058, 0.025, 0.14)
	tube(_rose, GLASS, Vector3(0.0, -0.06, 0.0), 0.025, 0.025, 0.09)
	for i: int in 6:
		var angle: float = TAU * i / 6.0
		tube(_rose, GLASS.lightened(0.25), Vector3(cos(angle) * 0.047, 0.12 + 0.02 * (i % 2), sin(angle) * 0.047), 0.0, 0.022, 0.07 + 0.045 * (i % 2), {}, Vector3(sin(angle) * 12.0, 0.0, -cos(angle) * 12.0), 1)
	var link: Node3D = joint(_torso, Vector3(0.0, 0.1, -0.24))
	for i: int in 7:
		capsule(link, PINK, Vector3(0.0, 0.0, -0.05), 0.045 - i * 0.004, 0.13, {}, Vector3(90.0, 0.0, 0.0))
		_tail.append(link)
		if i == 4:
			var ring: TorusMesh = TorusMesh.new()
			ring.inner_radius = 0.03
			ring.outer_radius = 0.06
			part(link, ring, paint(RUST, {}, 1), Vector3(0.0, 0.0, -0.05), Vector3.ONE, Vector3(90.0, 0.0, 0.0))
		link = joint(link, Vector3(0.0, 0.0, -0.095))
	ball(_head, FUR, Vector3(0.0, 0.23, -0.01), Vector3(0.48, 0.46, 0.44), {"dots": 18.0, "stripe": FUR.darkened(0.3)})
	ball(_head, BELLY, Vector3(0.18, 0.12, 0.08), Vector3(0.13, 0.14, 0.17), {}, 0)
	_snout = joint(_head, Vector3(0.0, 0.16, 0.18))
	tube(_snout, FUR, Vector3(0.0, 0.0, 0.1), 0.06, 0.14, 0.22, {}, Vector3(90.0, 0.0, 0.0))
	ball(_snout, PINK, Vector3(0.0, 0.015, 0.215), Vector3(0.13, 0.1, 0.09))
	for side: float in [-1.0, 1.0]:
		box(_snout, TOOTH, Vector3(0.026 * side, -0.095, 0.17), Vector3(0.044, 0.1, 0.024), Vector3(-8.0, 0.0, 3.0 * side), {}, 1)
		for hair: int in 2:
			tube(_snout, WHITE, Vector3(0.18 * side, -0.01 - hair * 0.04, 0.14), 0.004, 0.006, 0.25, {}, Vector3(0.0, 0.0, (80.0 + hair * 16.0) * side), 0)
	_jaw = joint(_snout, Vector3(0.0, -0.075, 0.08))
	ball(_jaw, FUR.darkened(0.2), Vector3(0.0, -0.025, 0.015), Vector3(0.16, 0.065, 0.16), {}, 1)
	for i: int in 4:
		tube(_jaw, TOOTH, Vector3(-0.045 + i * 0.03, 0.012, 0.075), 0.0, 0.012, 0.035, {}, Vector3.ZERO, 0)
	_eyes = [eye(_head, Vector3(-0.115, 0.3, 0.18), 0.18)]
	_button = joint(_head, Vector3(0.125, 0.29, 0.2))
	tube(_button, BUTTON, Vector3.ZERO, 0.072, 0.072, 0.04, {}, Vector3(90.0, 0.0, 0.0))
	_lamp = ball(_button, BUTTON, Vector3(0.0, 0.0, 0.022), Vector3(0.095, 0.095, 0.03), {"glow": 0.9}, 0)
	for hole: int in 4:
		ball(_button, BLACK, Vector3(0.018 * (1.0 if hole % 2 == 0 else -1.0), 0.018 * (1.0 if hole < 2 else -1.0), 0.038), Vector3.ONE * 0.016, {}, 0)
	for side: float in [-1.0, 1.0]:
		var ear: Node3D = joint(_head, Vector3(0.24 * side, 0.38, -0.05))
		ball(ear, PINK, Vector3(0.07 * side, 0.08, 0.0), Vector3(0.28, 0.3, 0.075))
		ball(ear, PINK.darkened(0.4), Vector3(0.07 * side, 0.075, 0.035), Vector3(0.16, 0.18, 0.03), {}, 0)
		var pin: TorusMesh = TorusMesh.new()
		pin.inner_radius = 0.028
		pin.outer_radius = 0.043
		_pins.append(part(ear, pin, paint(PIN, {}, 1), Vector3(0.17 * side, 0.1, 0.02), Vector3(1.0, 1.0, 1.5), Vector3(0.0, 0.0, 90.0)))
	_hat = joint(_head, Vector3(0.0, 0.42, -0.02))
	_hat_flies = false
	for i: int in 7:
		var along: float = -0.75 + i * 0.37
		tube(_hat, MOHAWK, Vector3(0.0, cos(along) * 0.12 - 0.01, -sin(along) * 0.2), 0.0, 0.058, 0.27 - absf(i - 2.5) * 0.024, {"glow": 0.15}, Vector3(rad_to_deg(-along), 0.0, 0.0))
	_spill = swarm(6, BOOZE, 0.04, {"glow": 0.3})


func _reset(_anim: String, _t: float, _time: float) -> void:
	_jaw.rotation = Vector3.ZERO
	_snout.scale = Vector3.ONE
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.0)
	_hat.scale = Vector3.ONE
	_rose.visible = true
	hide_all(_spill)


func _act(anim: String, t: float, time: float) -> void:
	var twitch: float = swell(fmod(t * 2.0, 1.0), 0.55, 0.85)
	for i: int in _tail.size():
		var up: float = 0.55 if i == 0 else 0.24 - i * 0.012
		_tail[i].rotation = Vector3(up, sin(t * TAU + i * 0.8) * 0.18 + twitch * sin(i * 1.5) * 0.3, 0.0)
	_lamp.material_override = paint(BUTTON, {"glow": 0.9}, 0) if fmod(t * 4.0, 1.0) < 0.6 else paint(BUTTON.darkened(0.6), {}, 0)
	var glint: int = int(t * 12.0) % 4
	for i: int in _pins.size():
		_pins[i].material_override = paint(WHITE, {"glow": 1.0}, 1) if glint == i * 2 else paint(PIN, {}, 1)
	_snout.rotation = Vector3(sin(t * TAU * 6.0) * 0.02, 0.0, 0.0)
	upright(_rose, 1, 0.15, -0.2)
	if anim == "swig":
		_swig(t)
	elif anim == "walk":
		_arms[1].rotation = Vector3(-0.55 + sin(t * TAU) * 0.35, 0.0, 0.18)
		upright(_rose, 1, 0.25, -0.35)
		_hat.scale = Vector3(1.0, 1.0 + absf(sin(t * TAU)) * 0.08, 1.0)
	elif anim == "dash":
		var fly: float = swell(t, 0.22, 0.77)
		for i: int in _tail.size():
			_tail[i].rotation = Vector3(0.1 + sin(t * 20.0 + i) * 0.12, 0.0, 0.0)
		_jaw.rotation.x = fly * 0.5
		_hat.scale = Vector3(1.0, 1.0 - fly * 0.2, 1.0 + fly * 0.3)
		upright(_rose, 1, fly * 1.3, -0.3)
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		_jaw.rotation.x = hit * 0.9
		_hat.scale = Vector3(1.0 + hit * 0.2, 1.0 - hit * 0.45, 1.0)
		upright(_rose, 1, 0.0, -hit * 2.0)
		spray(_spill, Vector3(0.35, 0.65, 0.3), 0.9, t * 1.5, 0.05)
	elif anim == "death":
		_jaw.rotation.x = ease_out(time / 0.6) * 0.7
		_hat.scale = Vector3(1.0 + ease_out((time - 0.9) / 0.6) * 0.15, 1.0 - ease_out((time - 0.9) / 0.6) * 0.55, 1.0)
		upright(_rose, 1, ease_out(time / 0.8) * 1.5, -0.8)
		for i: int in _tail.size():
			_tail[i].rotation = Vector3(0.0, sin(time * 14.0 + i) * 0.3 * clampf(2.0 - time, 0.0, 1.0), 0.0)
		_lamp.material_override = paint(BUTTON.darkened(0.6), {}, 0)


func _swig(t: float) -> void:
	var lift: float = window(t, 0.06, 0.48, 0.16)
	_arms[1].rotation = _arm_rest[1].lerp(Vector3(-2.0, -0.85, -0.3), lift)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y + 0.09 * lift, 0.17 * lift)
	upright(_rose, 1, 0.15 - 0.5 * lift, -0.2 - 1.35 * lift)
	_head.rotation = Vector3(-0.34 * lift, 0.0, sin(t * 70.0) * 0.035 * gate(0.22, t) * (1.0 - gate(0.46, t)))
	look(_eyes, 0.7 if lift > 0.8 else 0.0, false)
	if t > 0.24 and t < 0.5:
		for i: int in _spill.size():
			var life: float = fmod(t * 9.0 + i * 0.17, 1.0)
			_spill[i].visible = true
			_spill[i].position = Vector3(sin(i * 2.0) * 0.12, 0.84 - life * 0.65, 0.47)
			_spill[i].scale = Vector3(0.03, 0.065, 0.03) * (1.0 - life * 0.5)
	var grin: float = window(t, 0.64, 0.9, 0.07)
	_jaw.rotation.x = grin * 0.65 + lift * 0.3
	_snout.scale = Vector3(1.0 + grin * 0.2, 1.0 + grin * 0.1, 1.0)
	if grin > 0.1:
		_head.rotation = Vector3(0.12 * grin, sin(t * TAU * 5.0) * 0.28 * grin, 0.12 * grin)
		_torso.rotation = Vector3(_stoop + 0.2 * grin, 0.0, 0.0)
		look(_eyes, 0.35 * grin, false, Vector2(0.0, 0.3))
