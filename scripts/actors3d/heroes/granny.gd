extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.93, 0.68, 0.55)
const ROBE: Color = Color(1.0, 0.07, 0.82)
const FLOWER: Color = Color(1.0, 0.92, 0.3)
const SCARF: Color = Color(1.0, 0.92, 0.05)
const POLKA: Color = Color(0.9, 0.1, 0.15)
const SLIPPER: Color = Color(0.32, 0.26, 0.4)
const VEIN: Color = Color(0.3, 0.25, 0.75)
const FRAME: Color = Color(0.07, 0.05, 0.07)
const WOOD: Color = Color(0.46, 0.26, 0.09)
const NET: Color = Color(0.55, 0.42, 0.2)
const TOOTH: Color = Color(0.95, 0.9, 0.7)
const GUM: Color = Color(0.7, 0.03, 0.1)
const SEED: Color = Color(0.16, 0.12, 0.09)
const HUSK: Color = Color(0.86, 0.8, 0.62)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "seeds", "title": "СЕМЕЧКИ", "length": 3.0},
	{"id": "walk", "title": "КОВЫЛЯЕТ", "length": 1.1},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛА", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _mouth: Node3D
var _cane: Node3D
var _bag: Node3D
var _third: Node3D
var _bag_eyes: Array[Dictionary] = []
var _seed: MeshInstance3D
var _husks: Array[MeshInstance3D] = []
var _rolled: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.24
	_hip = 0.26
	_shoulder = Vector2(0.24, 0.4)
	_neck = Vector3(0.0, 0.49, 0.06)
	_arm_rest = [Vector3(-0.3, 0.0, 0.0), Vector3(-0.5, 0.0, 0.06)]
	_pool_color = GUM.darkened(0.35)
	make_legs(SKIN, SLIPPER, 0.065, Vector3(0.22, 0.12, 0.31))
	for i: int in _legs.size():
		box(_legs[i], VEIN, Vector3(0.025 * side_of(i), -0.1, 0.062), Vector3(0.012, 0.11, 0.008), Vector3(0.0, 0.0, 24.0 * side_of(i)), {}, 0)
		ball(_legs[i], SLIPPER.lightened(0.35), Vector3(0.01 * side_of(i), -0.17, 0.14), Vector3(0.13, 0.05, 0.08), {}, 1)
	tube(_torso, ROBE, Vector3(0.0, 0.2, 0.0), 0.2, 0.42, 0.52)
	ball(_torso, ROBE, Vector3(0.0, 0.42, -0.02), Vector3(0.46, 0.24, 0.38))
	ball(_torso, ROBE.darkened(0.18), Vector3(0.05, 0.36, -0.2), Vector3(0.42, 0.38, 0.34))
	for i: int in 9:
		var angle: float = i * 2.1
		var height: float = 0.06 + fmod(i * 0.13, 0.3)
		var reach: float = 0.405 - height * 0.4
		var bloom: Node3D = joint(_torso, Vector3(sin(angle) * reach, height, cos(angle) * reach))
		bloom.rotation = Vector3(-0.38, angle, 0.0)
		for petal: int in 4:
			ball(bloom, FLOWER, Vector3(cos(petal * PI * 0.5) * 0.028, sin(petal * PI * 0.5) * 0.028, 0.0), Vector3(0.04, 0.04, 0.018), {}, 0)
		ball(bloom, POLKA, Vector3(0.0, 0.0, 0.008), Vector3.ONE * 0.025, {}, 0)
	make_arms(ROBE, SKIN, 0.072, 0.13)
	_third = joint(_torso, Vector3(0.1, 0.52, -0.3))
	capsule(_third, SKIN, Vector3(0.02, 0.07, -0.02), 0.032, 0.18, {}, Vector3(-18.0, 0.0, -16.0))
	ball(_third, SKIN, Vector3(0.045, 0.16, -0.045), Vector3(0.08, 0.075, 0.06))
	for i: int in 3:
		capsule(_third, SKIN, Vector3(0.015 + i * 0.03, 0.21, -0.05), 0.013, 0.065, {}, Vector3(0.0, 0.0, (1.0 - i) * 26.0))
	_cane = joint(_arms[1], Vector3(0.17, -0.28, 0.1))
	tube(_cane, WOOD, Vector3(0.0, -0.13, 0.0), 0.024, 0.02, 0.42)
	capsule(_cane, WOOD, Vector3(-0.045, 0.1, 0.0), 0.027, 0.14, {}, Vector3(0.0, 0.0, 74.0))
	_bag = joint(_arms[0], Vector3(-0.17, -0.34, 0.07))
	tube(_bag, NET, Vector3(0.0, 0.02, 0.0), 0.012, 0.012, 0.08)
	ball(_bag, NET, Vector3(0.0, -0.1, 0.0), Vector3(0.22, 0.19, 0.2), {"stripes": 11.0, "stripe": NET.darkened(0.55)})
	for entry: Array in [[Vector3(-0.05, -0.06, 0.09), 0.085], [Vector3(0.06, -0.11, 0.085), 0.07], [Vector3(-0.1, -0.13, 0.02), 0.065]]:
		_bag_eyes.append(eye(_bag, entry[0], entry[1]))
	for i: int in 6:
		ball(_bag, SEED, Vector3(sin(i * 2.4) * 0.07, -0.015, cos(i * 2.4) * 0.07), Vector3(0.025, 0.045, 0.018), {}, 0)
	ball(_head, SKIN, Vector3(0.0, 0.23, 0.0), Vector3(0.5, 0.5, 0.46), {"dots": 22.0, "stripe": SKIN.darkened(0.15)})
	_eyes = [eye(_head, Vector3(-0.11, 0.3, 0.2), 0.15), eye(_head, Vector3(0.12, 0.29, 0.205), 0.12)]
	for entry: Array in [[-0.11, 0.3, 0.12], [0.12, 0.29, 0.105]]:
		var rim: TorusMesh = TorusMesh.new()
		rim.inner_radius = entry[2] - 0.025
		rim.outer_radius = entry[2]
		part(_head, rim, paint(FRAME, {}, 0), Vector3(entry[0], entry[1], 0.285), Vector3.ONE, Vector3(90.0, 0.0, 0.0))
	box(_head, FRAME, Vector3(0.005, 0.3, 0.29), Vector3(0.05, 0.016, 0.015), Vector3.ZERO, {}, 0)
	ball(_head, SKIN.darkened(0.14), Vector3(0.0, 0.2, 0.25), Vector3(0.09, 0.12, 0.12), {}, 1)
	ball(_head, SKIN.darkened(0.35), Vector3(0.035, 0.165, 0.3), Vector3.ONE * 0.032, {}, 0)
	_mouth = joint(_head, Vector3(0.0, 0.075, 0.215))
	ball(_mouth, GUM, Vector3.ZERO, Vector3(0.34, 0.11, 0.1), {}, 1)
	for i: int in 7:
		var spread: float = (i - 3.0) / 3.0
		tube(_mouth, TOOTH, Vector3(spread * 0.135, 0.022 + spread * spread * 0.02, 0.048 - spread * spread * 0.022), 0.022, 0.0, 0.058, {}, Vector3.ZERO, 0)
		if i < 6:
			tube(_mouth, TOOTH, Vector3(spread * 0.135 + 0.023, -0.028 + spread * spread * 0.014, 0.047 - spread * spread * 0.022), 0.0, 0.019, 0.045, {}, Vector3.ZERO, 0)
	_hat = joint(_head, Vector3(0.0, 0.34, -0.02))
	ball(_hat, SCARF, Vector3(0.0, 0.1, -0.07), Vector3(0.6, 0.36, 0.5), {"dots": 17.0, "stripe": POLKA})
	ball(_hat, SCARF, Vector3(0.0, -0.09, -0.14), Vector3(0.55, 0.44, 0.3), {"dots": 17.0, "stripe": POLKA}, 1)
	for side: float in [-1.0, 1.0]:
		ball(_hat, SCARF, Vector3(0.245 * side, -0.14, -0.01), Vector3(0.13, 0.34, 0.24), {"dots": 17.0, "stripe": POLKA}, 1)
		tube(_hat, SCARF, Vector3(0.07 * side, -0.38, 0.19), 0.045, 0.0, 0.15, {}, Vector3(-22.0, 0.0, 42.0 * side), 1)
	ball(_hat, SCARF.darkened(0.12), Vector3(0.0, -0.33, 0.2), Vector3(0.11, 0.09, 0.09))
	for i: int in 12:
		var up: float = 0.9 - fmod(i * 0.31, 0.95)
		var turn: float = i * 2.39996
		var flat: float = sqrt(1.0 - up * up)
		var normal: Vector3 = Vector3(cos(turn) * flat, up, sin(turn) * flat)
		if normal.z > 0.45 and normal.y < 0.75:
			continue
		ball(_hat, POLKA, Vector3(0.0, 0.1, -0.07) + normal * Vector3(0.292, 0.175, 0.243), Vector3.ONE * 0.065, {}, 0)
	_seed = ball(self, SEED, Vector3.ZERO, Vector3(0.045, 0.065, 0.035))
	_husks = swarm(6, HUSK, 0.04)
	_rolled = swarm(5, WHITE, 0.09)
	for i: int in _rolled.size():
		ball(_rolled[i], BLACK, Vector3(0.0, 0.05, 0.46), Vector3.ONE * 0.4, {}, 0)


func _reset(anim: String, t: float, time: float) -> void:
	_mouth.scale = Vector3(1.0, 1.0 + 0.06 * sin(t * TAU * 2.0), 1.0)
	_seed.visible = false
	_arms[0].position = Vector3(-_shoulder.x, _shoulder.y, 0.0)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.0)
	look(_bag_eyes, blink(time + 0.7, 1.3), anim == "death" and time > 0.9, Vector2(sin(t * TAU * 2.0) * 0.8, 0.0))
	hide_all(_husks)
	hide_all(_rolled)


func _act(anim: String, t: float, time: float) -> void:
	_third.rotation = Vector3(sin(t * TAU * 3.0) * 0.22, 0.0, cos(t * TAU * 2.0) * 0.35)
	_bag.basis = _arms[0].basis.inverse() * Basis(Vector3.FORWARD, sin(t * TAU) * 0.14)
	upright(_cane, 1, 0.0, -0.05)
	if anim == "seeds":
		_seeds_pose(t)
	elif anim == "walk":
		var swing: float = sin(t * TAU)
		_torso.rotation = Vector3(_stoop + 0.08, swing * 0.08, swing * 0.14)
		_arms[1].rotation = Vector3(-0.6 - maxf(swing, 0.0) * 0.6, 0.0, 0.1)
		upright(_cane, 1, -maxf(swing, 0.0) * 0.55 + maxf(-swing, 0.0) * 0.2, -0.05)
		_bag.basis = _arms[0].basis.inverse() * Basis(Vector3.RIGHT, -swing * 0.5)
	elif anim == "dash":
		var fly: float = swell(t, 0.22, 0.77)
		_arms[1].rotation = Vector3(-2.2 * fly, 0.0, 0.3)
		upright(_cane, 1, -1.5 * fly, 0.0)
		_mouth.scale = Vector3(1.0 + fly * 0.2, 1.0 + fly * 0.9, 1.0)
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		upright(_cane, 1, 0.0, -hit * 1.9)
		_bag.basis = _arms[0].basis.inverse() * Basis(Vector3.FORWARD, hit * 1.5)
		_mouth.scale = Vector3(1.0, 1.0 + hit * 1.1, 1.0)
		spray(_husks, Vector3(0.0, 0.86, 0.35), 0.9, t * 1.4, 0.05)
	elif anim == "death":
		upright(_cane, 1, ease_out(time / 0.8) * 1.45, -0.8)
		_mouth.scale = Vector3(1.0, 1.0 + ease_out(time / 0.8) * 0.8, 1.0)
		var roll: float = clampf((time - 0.55) / 1.5, 0.0, 1.0)
		for i: int in _rolled.size():
			_rolled[i].visible = roll > 0.0
			var angle: float = 0.5 + i * 1.35
			_rolled[i].position = Vector3(-0.35 + cos(angle) * ease_out(roll) * (0.65 + 0.08 * i), 0.055 + absf(sin(roll * 9.0 + i)) * 0.2 * (1.0 - roll), -0.1 + sin(angle) * ease_out(roll) * 0.6)
			_rolled[i].rotation = Vector3(roll * 11.0 * (1.0 - roll * 0.5), i, 0.0)
		_third.rotation = Vector3(sin(time * 18.0) * 0.8 * clampf(2.2 - time, 0.0, 1.0), 0.0, 0.3)


func _seeds_pose(t: float) -> void:
	var beat: float = fmod(t * 3.0, 1.0)
	var live: float = window(t, 0.05, 0.84, 0.1)
	var lift: float = window(beat, 0.0, 0.42, 0.28) * live
	_arms[1].rotation = _arm_rest[1].lerp(Vector3(-1.75, -0.85, -0.3), lift)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y + 0.08 * lift, 0.12 * lift)
	upright(_cane, 1, -0.35 * lift, -0.05)
	var crack: float = swell(beat, 0.42, 0.55)
	_mouth.scale = Vector3(1.0 + crack * 0.12, 1.0 + lift * 0.7 - crack * 0.55, 1.0)
	_head.rotation = Vector3(-0.1 * lift + crack * 0.1, sin(t * TAU) * 0.1, crack * 0.08)
	_seed.visible = lift > 0.5 and beat < 0.46
	_seed.position = Vector3(0.05, 0.76 + lift * 0.06, 0.44)
	if beat > 0.58:
		var out: float = (beat - 0.58) / 0.42
		spray(_husks, Vector3(0.02, 0.8, 0.45), 0.55, out, 0.042)
		for husk: MeshInstance3D in _husks:
			husk.position.z += out * 0.35
		_head.rotation.x = 0.16 * swell(out, 0.0, 0.5)
	look(_bag_eyes, 0.0, false, Vector2(1.0, 0.8))
	look(_eyes, 0.6 if crack > 0.4 else 0.0, false, Vector2(sin(t * TAU * 2.0) * 0.8, 0.0))
