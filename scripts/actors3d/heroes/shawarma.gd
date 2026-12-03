extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.92, 0.64, 0.46)
const APRON: Color = Color(0.9, 0.89, 0.85)
const SHIRT: Color = Color(0.78, 0.78, 0.8)
const STRAP: Color = Color(0.45, 0.24, 0.1)
const CHEF: Color = Color(0.94, 0.93, 0.9)
const PANTS: Color = Color(0.25, 0.23, 0.28)
const SHOE: Color = Color(0.15, 0.1, 0.08)
const STAIN: Color = Color(0.8, 0.5, 0.1)
const BLOOD: Color = Color(0.75, 0.03, 0.07)
const GOLD: Color = Color(1.0, 0.8, 0.08)
const MEAT: Color = Color(0.62, 0.24, 0.08)
const CHAR: Color = Color(0.33, 0.11, 0.05)
const STEEL: Color = Color(0.78, 0.8, 0.86)
const TAIL: Color = Color(1.0, 0.42, 0.62)
const GREASE: Color = Color(1.0, 0.75, 0.15)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "slice", "title": "СРЕЗАЕТ МЯСО", "length": 2.8},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.9},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _spit: Node3D
var _cone: Node3D
var _knife: Node3D
var _tail: Array[Node3D] = []
var _watcher: Array[Dictionary] = []
var _pocket_tail: Node3D
var _slices: Array[MeshInstance3D] = []
var _grease: Array[MeshInstance3D] = []
var _flies: Array[MeshInstance3D] = []


func _dress() -> void:
	_shoulder = Vector2(0.27, 0.44)
	_arm_rest = [Vector3(-0.42, 0.0, -0.12), Vector3(-0.35, 0.0, 0.1)]
	_pool_color = STAIN.darkened(0.5)
	make_legs(PANTS, SHOE, 0.088, Vector3(0.23, 0.13, 0.32))
	tube(_torso, SHIRT, Vector3(0.0, 0.25, 0.0), 0.23, 0.33, 0.52)
	ball(_torso, SHIRT, Vector3(0.0, 0.48, -0.01), Vector3(0.52, 0.23, 0.4))
	box(_torso, APRON, Vector3(0.0, 0.17, 0.31), Vector3(0.4, 0.36, 0.045), Vector3(-11.0, 0.0, 0.0))
	box(_torso, APRON, Vector3(0.0, 0.41, 0.27), Vector3(0.25, 0.14, 0.04), Vector3(-17.0, 0.0, 0.0), {}, 1)
	for side: float in [-1.0, 1.0]:
		box(_torso, STRAP, Vector3(0.1 * side, 0.52, 0.22), Vector3(0.042, 0.16, 0.035), Vector3(-34.0, 0.0, -10.0 * side), {}, 1)
	for entry: Array in [[BLOOD, Vector3(-0.1, 0.23, 0.34), Vector2(0.14, 0.12)], [STAIN, Vector3(0.11, 0.09, 0.36), Vector2(0.12, 0.09)], [BLOOD, Vector3(0.06, 0.3, 0.325), Vector2(0.05, 0.11)], [STAIN.darkened(0.4), Vector3(-0.04, 0.05, 0.37), Vector2(0.09, 0.06)]]:
		ball(_torso, entry[0], entry[1], Vector3(entry[2].x, entry[2].y, 0.025), {}, 0)
	for i: int in 9:
		var angle: float = -1.35 + i * 0.34
		ball(_torso, GOLD, Vector3(sin(angle) * 0.15, 0.54 - cos(angle) * 0.1, cos(angle) * 0.08 + 0.22), Vector3.ONE * 0.042, {"glow": 0.2}, 1)
	box(_torso, SHIRT.darkened(0.3), Vector3(-0.3, 0.13, 0.12), Vector3(0.13, 0.12, 0.08), Vector3(0.0, -58.0, 0.0), {}, 1)
	_pocket_tail = joint(_torso, Vector3(-0.35, 0.17, 0.14))
	var link: Node3D = _pocket_tail
	for i: int in 4:
		capsule(link, TAIL, Vector3(-0.035, -0.035, 0.0), 0.025 - i * 0.004, 0.11, {}, Vector3(0.0, 0.0, -42.0))
		link = joint(link, Vector3(-0.062, -0.062, 0.0))
	make_arms(SHIRT, SKIN, 0.085, 0.16)
	_spit = joint(_arms[0], Vector3(-0.18, -0.28, 0.13))
	tube(_spit, STEEL, Vector3(0.0, 0.19, 0.0), 0.017, 0.017, 0.82)
	tube(_spit, STEEL.darkened(0.4), Vector3(0.0, -0.035, 0.0), 0.075, 0.09, 0.035)
	_cone = joint(_spit, Vector3(0.0, 0.26, 0.0))
	tube(_cone, MEAT, Vector3.ZERO, 0.185, 0.08, 0.46, {"stripes": 13.0, "stripe": CHAR})
	for i: int in 4:
		var ring: float = -0.15 + i * 0.12
		tube(_cone, CHAR if i % 2 == 0 else MEAT, Vector3(0.0, ring, 0.0), 0.117 + i * 0.027, 0.113 + i * 0.027, 0.028, {}, Vector3.ZERO, 1)
	_watcher = [eye(_cone, Vector3(0.03, 0.1, 0.155), 0.11)]
	for side: float in [-1.0, 1.0]:
		var paw: Node3D = joint(_cone, Vector3(0.12 * side, -0.06, 0.08))
		capsule(paw, MEAT.lightened(0.25), Vector3(0.035 * side, -0.045, 0.03), 0.032, 0.12, {}, Vector3(-26.0, 0.0, 40.0 * side))
		ball(paw, TAIL, Vector3(0.07 * side, -0.095, 0.055), Vector3.ONE * 0.055, {}, 1)
	link = joint(_cone, Vector3(-0.13, 0.1, -0.04))
	for i: int in 5:
		capsule(link, TAIL, Vector3(-0.045, 0.0, 0.0), 0.028 - i * 0.004, 0.12, {}, Vector3(0.0, 0.0, 90.0))
		_tail.append(link)
		link = joint(link, Vector3(-0.085, 0.0, 0.0))
	_knife = joint(_arms[1], Vector3(0.17, -0.29, 0.1))
	tube(_knife, STRAP, Vector3(0.0, -0.02, 0.0), 0.028, 0.028, 0.13)
	box(_knife, STEEL, Vector3(0.0, 0.21, 0.0), Vector3(0.025, 0.31, 0.12), Vector3.ZERO, {"glow": 0.2})
	box(_knife, BLOOD, Vector3(0.0, 0.3, 0.025), Vector3(0.032, 0.13, 0.055), Vector3.ZERO, {}, 0)
	ball(_head, SKIN, Vector3(0.0, 0.23, 0.0), Vector3(0.52, 0.5, 0.48))
	ball(_head, SKIN.darkened(0.2), Vector3(0.0, 0.07, 0.07), Vector3(0.4, 0.17, 0.32), {"dots": 44.0, "stripe": BLACK}, 1)
	make_pair(0.17, 0.13, 0.11, 0.32, 0.2)
	ball(_head, SKIN.darkened(0.13), Vector3(0.0, 0.22, 0.27), Vector3(0.13, 0.15, 0.13), {}, 1)
	for side: float in [-1.0, 1.0]:
		ball(_head, BLACK, Vector3(0.11 * side, 0.115, 0.255), Vector3(0.24, 0.12, 0.12))
		tube(_head, BLACK, Vector3(0.25 * side, 0.14, 0.2), 0.0, 0.045, 0.15, {}, Vector3(0.0, 0.0, -52.0 * side), 1)
		box(_head, BLACK, Vector3(0.115 * side, 0.43, 0.215), Vector3(0.14, 0.04, 0.05), Vector3(0.0, 0.0, 14.0 * side), {}, 0)
	ball(_head, GOLD, Vector3(0.035, 0.045, 0.24), Vector3(0.035, 0.04, 0.02), {"glow": 0.4}, 0)
	_hat = joint(_head, Vector3(0.0, 0.46, -0.02))
	_hat.rotation = Vector3(-0.08, 0.0, -0.09)
	tube(_hat, CHEF, Vector3(0.0, 0.14, 0.0), 0.23, 0.2, 0.32)
	for i: int in 5:
		var angle: float = TAU * i / 5.0
		ball(_hat, CHEF, Vector3(cos(angle) * 0.12, 0.32, sin(angle) * 0.12), Vector3(0.26, 0.2, 0.26), {}, 1)
	ball(_hat, STAIN, Vector3(0.08, 0.17, 0.2), Vector3(0.13, 0.15, 0.04), {}, 0)
	ball(_hat, BLOOD, Vector3(-0.12, 0.07, 0.175), Vector3(0.09, 0.07, 0.04), {}, 0)
	_slices = swarm(5, MEAT, 0.1)
	_grease = swarm(5, GREASE, 0.035, {"glow": 0.3})
	_flies = swarm(4, BLACK, 0.055)
	for fly: MeshInstance3D in _flies:
		ball(fly, WHITE, Vector3(0.0, 0.45, -0.1), Vector3(0.9, 0.16, 0.45), {}, 0)


func _reset(anim: String, t: float, time: float) -> void:
	_cone.rotation = Vector3(0.0, sin(t * TAU) * 0.35, 0.0)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.0)
	_knife.visible = true
	look(_watcher, blink(time + 0.9, 1.5), anim == "death" and time > 1.3, Vector2(sin(t * TAU * 2.0) * 0.9, cos(t * TAU) * 0.4))
	hide_all(_slices)


func _act(anim: String, t: float, time: float) -> void:
	upright(_spit, 0, 0.0, 0.0)
	upright(_knife, 1, 0.25, -0.35)
	var wag: float = 1.0
	if anim == "slice":
		_slice(t)
		wag = 2.0
	elif anim == "walk":
		upright(_spit, 0, sin(t * TAU) * 0.16, sin(t * TAU) * 0.14)
		upright(_knife, 1, sin(t * TAU) * 0.5, -0.4)
		_cone.rotation.y = t * TAU
	elif anim == "dash":
		upright(_spit, 0, swell(t, 0.22, 0.77) * 1.1, 0.25)
		upright(_knife, 1, swell(t, 0.22, 0.77) * 1.5, -0.4)
		_cone.rotation.y = t * TAU * 3.0
		wag = 2.2
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		upright(_spit, 0, 0.0, hit * 0.9)
		upright(_knife, 1, 0.0, -0.35 - hit * 1.8)
		_cone.rotation.y = hit * 8.0
		wag = 2.5
		spray(_slices, Vector3(-0.45, 0.9, 0.25), 0.8, t * 1.4, 0.07)
	elif anim == "death":
		var fall: float = ease_out(time / 0.9)
		upright(_spit, 0, fall * 0.4, fall * 1.45)
		upright(_knife, 1, fall * 1.5, -0.7)
		var free: float = clampf((time - 1.2) / 1.0, 0.0, 1.0)
		_cone.rotation = Vector3(0.0, free * 7.0, sin(free * 20.0) * 0.25 * (1.0 - free))
		wag = 3.0 * clampf(2.3 - time, 0.0, 1.0)
	for i: int in _tail.size():
		var phase: float = t * TAU * 2.0 - i * 1.0
		_tail[i].rotation = Vector3(0.0, sin(phase) * 0.3 * wag, sin(phase * 0.5) * 0.18 * wag + (0.0 if i == 0 else 0.12))
	_pocket_tail.rotation = Vector3(0.0, 0.0, sin(t * TAU * 2.0) * 0.22)
	var brow: Vector3 = _body.position + Vector3(0.0, 1.18, 0.24)
	drips(_grease, [brow + Vector3(-0.25, 0.0, -0.05), brow + Vector3(0.26, -0.04, -0.06), _body.position + Vector3(-0.45, 0.65, 0.38)], 0.4, t, 0.032)
	flies(_flies, Vector3(-0.45, 1.25, 0.2) + _body.position, 0.28, t)
	if anim == "death" or anim == "dash":
		hide_all(_grease)
	if anim == "death":
		hide_all(_flies)


func _slice(t: float) -> void:
	var live: float = window(t, 0.05, 0.82, 0.14)
	_arms[0].rotation = _arm_rest[0].lerp(Vector3(-0.85, 0.35, -0.05), live)
	var stroke: float = fmod(t * 4.0, 1.0)
	var cut: float = ease_out(stroke * 1.6) * (1.0 - gate(0.72, stroke)) + (1.0 - ease_out((stroke - 0.72) / 0.28)) * gate(0.72, stroke)
	_arms[1].rotation = _arm_rest[1].lerp(Vector3(-1.75 + cut * 1.0, -1.05, -0.35), live)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y + 0.05 * live, 0.18 * live)
	upright(_spit, 0, 0.0, -0.08 * live)
	upright(_knife, 1, 0.25 + live * 1.1, -0.35 - live * 0.85)
	_cone.rotation.y = t * TAU
	_head.rotation = Vector3(0.1 * live, -0.3 * live, -0.08 * live)
	look(_eyes, 0.2 * live, false, Vector2(-0.9 * live, -0.2))
	look(_watcher, 0.0, false, Vector2(sin(t * TAU * 6.0), -0.7 * live))
	for i: int in _slices.size():
		var life: float = fmod(t * 4.0 - i * 0.2 + 2.0, 1.0)
		_slices[i].visible = t > 0.14 + i * 0.05 and t < 0.86
		_slices[i].position = Vector3(-0.36 + life * 0.28 + i * 0.02, maxf(1.0 - life * life * 1.3, 0.04), 0.48 + life * 0.2)
		_slices[i].scale = Vector3(0.11, 0.035, 0.075)
		_slices[i].rotation = Vector3(life * 6.0, i, life * 4.0)
