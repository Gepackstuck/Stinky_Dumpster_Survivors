extends "res://scripts/actors3d/humanoid.gd"

const FUR: Color = Color(0.57, 0.57, 0.64)
const STRIPE: Color = Color(0.31, 0.3, 0.4)
const BELLY: Color = Color(0.85, 0.82, 0.8)
const PINK: Color = Color(1.0, 0.08, 0.78)
const NOSE: Color = Color(1.0, 0.4, 0.55)
const BOOT: Color = Color(0.4, 0.2, 0.07)
const SCAR: Color = Color(0.86, 0.1, 0.16)
const AMBER: Color = Color(1.0, 0.85, 0.05)
const MILK: Color = Color(0.9, 0.93, 0.95)
const FISH: Color = Color(0.94, 0.92, 0.8)
const BANDAGE: Color = Color(0.93, 0.9, 0.82)
const TOOTH: Color = Color(0.96, 0.94, 0.82)
const TONGUE: Color = Color(1.0, 0.28, 0.45)
const FLEA: Color = Color(0.08, 0.04, 0.05)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.2},
	{"id": "wash", "title": "УМЫВАЕТСЯ", "length": 2.8},
	{"id": "gnaw", "title": "ГЛОЖЕТ СКЕЛЕТ", "length": 2.6},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.8},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _fish: Node3D
var _tongue: Node3D
var _tail: Array[Node3D] = []
var _ears: Array[Node3D] = []
var _fleas: Array[MeshInstance3D] = []
var _tufts: Array[MeshInstance3D] = []
var _bits: Array[MeshInstance3D] = []
var _fish_home: Vector3 = Vector3(0.01, 0.085, 0.29)


func _dress() -> void:
	_stoop = 0.07
	_shoulder = Vector2(0.21, 0.4)
	_neck = Vector3(0.0, 0.49, 0.04)
	_arm_rest = [Vector3(-0.1, 0.0, 0.0), Vector3(-0.1, 0.0, 0.0)]
	make_legs(FUR, BOOT, 0.068, Vector3(0.3, 0.19, 0.44))
	for i: int in _legs.size():
		tube(_legs[i], BOOT, Vector3(0.0, -0.19, 0.0), 0.12, 0.1, 0.15, {}, Vector3.ZERO, 1)
		tube(_legs[i], BOOT.lightened(0.2), Vector3(0.0, -0.115, 0.0), 0.138, 0.13, 0.045, {}, Vector3(0.0, 0.0, 5.0 * side_of(i)), 1)
	ball(_torso, FUR, Vector3(0.0, 0.23, -0.01), Vector3(0.45, 0.58, 0.4), {"stripes": 9.0, "stripe": STRIPE})
	ball(_torso, BELLY, Vector3(0.0, 0.2, 0.11), Vector3(0.29, 0.43, 0.24), {}, 1)
	for i: int in 9:
		box(_torso, SCAR, Vector3(-0.07 + (i % 5) * 0.028 + (0.02 if i > 4 else 0.0), 0.3 - (i / 5) * 0.1, 0.228 - absf((i % 5) - 2.0) * 0.008), Vector3(0.011, 0.07, 0.012), Vector3(-8.0, 0.0, 9.0), {"glow": 0.2}, 0)
	make_arms(FUR, FUR, 0.058, 0.14, {"stripes": 6.0, "stripe": STRIPE})
	for i: int in _arms.size():
		for claw: int in 3:
			tube(_arms[i], TOOTH, Vector3(side_of(i) * 0.15 + (claw - 1) * 0.038, -0.355, 0.07), 0.012, 0.0, 0.055, {}, Vector3.ZERO, 0)
	var link: Node3D = joint(_torso, Vector3(0.0, 0.08, -0.19))
	for i: int in 7:
		capsule(link, PINK, Vector3(0.0, 0.0, -0.055), 0.058 - i * 0.003, 0.15, {}, Vector3(90.0, 0.0, 0.0))
		_tail.append(link)
		if i == 4:
			tube(link, BANDAGE, Vector3(0.0, 0.0, -0.055), 0.065, 0.065, 0.09, {"stripes": 5.0, "stripe": BANDAGE.darkened(0.3)}, Vector3(90.0, 0.0, 0.0), 1)
			ball(link, SCAR, Vector3(0.0, 0.052, -0.05), Vector3(0.045, 0.03, 0.045), {}, 0)
		link = joint(link, Vector3(0.0, 0.0, -0.105))
	ball(_head, FUR, Vector3(0.0, 0.22, 0.0), Vector3(0.56, 0.47, 0.46), {"dots": 14.0, "stripe": STRIPE})
	for i: int in 3:
		box(_head, STRIPE, Vector3(-0.07 + i * 0.07, 0.43, 0.1), Vector3(0.032, 0.05, 0.2), Vector3(24.0, (i - 1) * 14.0, 0.0), {}, 0)
	_eyes = [eye(_head, Vector3(-0.115, 0.27, 0.2), 0.18), eye(_head, Vector3(0.125, 0.265, 0.2), 0.15)]
	for i: int in _eyes.size():
		var open: Node3D = _eyes[i]["open"]
		var white: MeshInstance3D = open.get_child(0)
		white.material_override = paint(AMBER if i == 0 else MILK, {"glow": 0.35})
	var dull: MeshInstance3D = _eyes[1]["pupil"]
	dull.material_override = paint(MILK.darkened(0.2), {}, 0)
	var slit: MeshInstance3D = _eyes[0]["pupil"]
	slit.scale *= Vector3(0.55, 1.5, 1.0)
	box(_head, SCAR, Vector3(0.14, 0.27, 0.315), Vector3(0.018, 0.27, 0.012), Vector3(0.0, 0.0, 27.0), {"glow": 0.2}, 0)
	for side: float in [-1.0, 1.0]:
		ball(_head, BELLY, Vector3(0.062 * side, 0.12, 0.215), Vector3(0.15, 0.11, 0.12), {}, 1)
		for hair: int in 3:
			tube(_head, WHITE, Vector3(0.23 * side, 0.135 - hair * 0.033, 0.21), 0.003, 0.005, 0.27, {}, Vector3(0.0, 0.0, (76.0 + hair * 14.0) * side), 0)
		tube(_head, TOOTH, Vector3(0.04 * side, 0.052, 0.24), 0.016, 0.0, 0.058, {}, Vector3.ZERO, 0)
		var ear: Node3D = joint(_head, Vector3(0.19 * side, 0.4, -0.02))
		ear.rotation.z = -0.32 * side
		tube(ear, FUR, Vector3(0.0, 0.1, 0.0), 0.0, 0.12, 0.24, {})
		tube(ear, NOSE, Vector3(0.0, 0.085, 0.035), 0.0, 0.07, 0.17, {}, Vector3(7.0, 0.0, 0.0), 0)
		_ears.append(ear)
	ball(_ears[1], BLACK, Vector3(0.06, 0.12, 0.04), Vector3(0.07, 0.065, 0.08), {}, 0)
	ball(_head, NOSE, Vector3(0.0, 0.165, 0.275), Vector3(0.08, 0.06, 0.06), {}, 1)
	ball(_head, BLACK, Vector3(0.0, 0.07, 0.205), Vector3(0.14, 0.055, 0.07), {}, 0)
	_tongue = joint(_head, Vector3(0.0, 0.07, 0.24))
	ball(_tongue, TONGUE, Vector3(0.0, -0.01, 0.035), Vector3(0.075, 0.035, 0.11))
	_fish = joint(_head, _fish_home)
	capsule(_fish, FISH, Vector3.ZERO, 0.014, 0.36, {}, Vector3(0.0, 0.0, 90.0))
	for i: int in 5:
		capsule(_fish, FISH, Vector3(-0.085 + i * 0.042, 0.0, 0.004), 0.009, 0.13 - absf(i - 2.0) * 0.018, {}, Vector3(0.0, 0.0, 10.0))
	var skull: PrismMesh = PrismMesh.new()
	skull.size = Vector3(0.13, 0.12, 0.04)
	part(_fish, skull, paint(FISH, {}, 1), Vector3(0.22, 0.0, 0.0), Vector3.ONE, Vector3(0.0, 0.0, -90.0))
	ball(_fish, BLACK, Vector3(0.205, 0.015, 0.025), Vector3.ONE * 0.028, {}, 0)
	part(_fish, skull, paint(FISH, {}, 1), Vector3(-0.21, 0.0, 0.0), Vector3(0.9, 0.8, 0.8), Vector3(0.0, 0.0, -90.0))
	_fleas = swarm(6, FLEA, 0.028)
	_tufts = swarm(8, FUR, 0.07)
	_bits = swarm(5, FISH, 0.04)


func _reset(_anim: String, _t: float, _time: float) -> void:
	_tongue.visible = false
	_tongue.scale = Vector3.ONE
	_arms[0].position = Vector3(-_shoulder.x, _shoulder.y, 0.0)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.0)
	_fish.position = _fish_home
	_fish.rotation = Vector3(0.0, 0.0, -0.12)
	_fish.scale = Vector3.ONE
	hide_all(_tufts)
	hide_all(_bits)


func _act(anim: String, t: float, time: float) -> void:
	var wag: float = 1.0
	var lift: float = 0.62
	var twitch: float = swell(fmod(t * 2.0, 1.0), 0.6, 0.85)
	if anim == "wash":
		_wash(t)
		lift = 0.75
	elif anim == "gnaw":
		_gnaw(t)
		wag = 1.8
	elif anim == "walk":
		wag = 1.5
		_fish.rotation.z = -0.12 + sin(t * TAU * 2.0) * 0.1
	elif anim == "dash":
		lift = 0.1
		wag = 0.4
		for ear: Node3D in _ears:
			ear.rotation.x = -swell(t, 0.15, 0.9) * 0.8
	elif anim == "hurt":
		lift = 0.62 + swell(t, 0.0, 0.8) * 0.4
		wag = 3.0 * (1.0 - t)
		_fish.position += Vector3((1.0 - ease_out(t)) * 0.3, sin(t * PI) * 0.3, 0.1)
		_fish.rotation.z = -0.12 + t * 9.0 * (1.0 - t)
		spray(_tufts, Vector3(0.0, 0.75, 0.1), 0.9, t * 1.4, 0.075)
	elif anim == "death":
		lift = 0.0
		wag = 2.2 * clampf(2.1 - time, 0.0, 1.0)
		var fly: float = clampf((time - 0.2) / 0.8, 0.0, 1.0)
		_fish.position += Vector3(fly * 0.55, sin(fly * PI) * 0.45, fly * 0.2)
		_fish.rotation = Vector3(fly * 5.0, 0.0, -0.12 + fly * 6.0)
		_tongue.visible = time > 0.6
		_tongue.rotation = Vector3(0.7, 0.0, 0.4)
		spray(_tufts, Vector3(0.0, 0.4, -0.5), 0.8, (time - 0.9) / 0.8, 0.07)
	if anim != "dash":
		for i: int in _ears.size():
			_ears[i].rotation = Vector3(0.0, 0.0, (0.32 if i == 0 else -0.32) + (twitch * 0.28 if i == 0 else 0.0))
	for i: int in _tail.size():
		var up: float = lift * (1.0 if i == 0 else 0.42)
		_tail[i].rotation = Vector3(up - (0.3 if i > 4 else 0.0), sin(t * TAU + i * 0.75) * 0.23 * wag + twitch * sin(i * 1.4) * 0.22, 0.0)
	for i: int in _fleas.size():
		var life: float = fmod(t * 3.0 + i * 0.29, 1.0)
		var cycle: float = floor(t * 3.0 + i * 0.29)
		var angle: float = i * 2.4 + cycle * 1.9
		_fleas[i].visible = life < 0.65 and anim != "dash"
		_fleas[i].position = _body.position + Vector3(cos(angle) * (0.24 + life * 0.14), 0.5 + sin(angle * 1.7) * 0.32 + sin(life / 0.65 * PI) * 0.2, sin(angle) * 0.24)
		_fleas[i].scale = Vector3.ONE * 0.03


func _wash(t: float) -> void:
	var live: float = window(t, 0.06, 0.8, 0.14)
	var lick: float = window(t, 0.1, 0.42, 0.08)
	var rub: float = window(t, 0.5, 0.8, 0.08)
	var stroke: float = sin(t * TAU * 8.0)
	_arms[0].rotation = _arm_rest[0].lerp(Vector3(-1.85 - rub * 0.55 + stroke * rub * 0.3, 0.85, 0.3), live)
	_arms[0].position = Vector3(-_shoulder.x, _shoulder.y + 0.1 * live + stroke * rub * 0.05, 0.14 * live)
	_head.rotation = Vector3(0.18 * live - stroke * rub * 0.1, -0.28 * lick + 0.1 * rub, -0.22 * live + stroke * rub * 0.14)
	_fish.position = _fish_home.lerp(Vector3(0.24, 0.07, 0.24), live)
	_tongue.visible = lick > 0.4
	_tongue.scale = Vector3(1.0, 1.0, 0.7 + maxf(sin(t * TAU * 10.0), 0.0) * 0.9)
	_tongue.rotation = Vector3(-0.2 + sin(t * TAU * 10.0) * 0.45, -0.35, 0.0)
	look(_eyes, 0.8 * live, false)


func _gnaw(t: float) -> void:
	var live: float = window(t, 0.04, 0.84, 0.14)
	for i: int in _arms.size():
		var side: float = side_of(i)
		_arms[i].rotation = _arm_rest[i].lerp(Vector3(-1.75, -side * 0.8, -side * 0.2), live)
		_arms[i].position = Vector3(_shoulder.x * side, _shoulder.y + 0.08 * live, 0.13 * live)
	var chew: float = sin(t * TAU * 9.0) * gate(0.2, t) * (1.0 - gate(0.8, t))
	var slide: float = sin(t * TAU * 2.0) * gate(0.2, t) * (1.0 - gate(0.8, t))
	_head.rotation = Vector3(0.1 * live + chew * 0.07, chew * 0.06, slide * 0.2)
	_head.scale = Vector3(1.0 + chew * 0.03, 1.0 - chew * 0.04, 1.0)
	_fish.position = _fish_home + Vector3(slide * 0.09, -0.015 * live, 0.07 * live)
	_fish.rotation = Vector3(chew * 0.4, 0.0, -0.12 * (1.0 - live))
	_fish.scale = Vector3.ONE * (1.0 + 0.2 * live)
	look(_eyes, 0.55 * live, false, Vector2(slide, -0.7 * live))
	if t > 0.22 and t < 0.82:
		for i: int in _bits.size():
			var life: float = fmod(t * 5.0 + i * 0.2, 1.0)
			_bits[i].visible = true
			_bits[i].position = Vector3(sin(i * 2.5) * (0.15 + life * 0.3), 0.86 - life * life * 0.75, 0.45 + life * 0.15)
			_bits[i].scale = Vector3(0.045, 0.016, 0.016) * (1.0 - life * 0.4)
			_bits[i].rotation = Vector3(0.0, life * 6.0, life * 9.0)
