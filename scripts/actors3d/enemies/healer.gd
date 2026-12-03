extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.93, 0.68, 0.55)
const COAT: Color = Color(0.92, 0.94, 0.94)
const TINT: Color = Color(0.1, 0.9, 0.95)
const PANTS: Color = Color(0.8, 0.82, 0.84)
const SHOE: Color = Color(0.4, 0.4, 0.46)
const RED: Color = Color(1.0, 0.04, 0.12)
const MASK: Color = Color(0.12, 0.1, 0.13)
const JUICE: Color = Color(0.35, 1.0, 0.15)
const STEEL: Color = Color(0.75, 0.78, 0.84)
const LEECH: Color = Color(0.2, 0.05, 0.12)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.0},
	{"id": "walk", "title": "ИДЁТ", "length": 0.8},
	{"id": "heal", "title": "ЛЕЧИТ СВОИХ", "length": 1.4},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.2},
]

var _syringe: Node3D
var _liquid: MeshInstance3D
var _leeches: Array[Node3D] = []
var _bandage: Array[Node3D] = []
var _crosses: Array[Node3D] = []
var _ring: MeshInstance3D
var _splash: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.14
	_hip = 0.38
	_spread = 0.11
	_shoulder = Vector2(0.22, 0.43)
	_arm_rest = [Vector3(-0.35, 0.0, 0.25), Vector3(-0.8, 0.0, 0.05)]
	_pool_color = JUICE.darkened(0.45)
	make_legs(PANTS, SHOE, 0.058, Vector3(0.17, 0.1, 0.27))
	tube(_torso, COAT, Vector3(0.0, 0.22, 0.0), 0.18, 0.29, 0.58)
	ball(_torso, COAT, Vector3(0.0, 0.47, -0.01), Vector3(0.42, 0.2, 0.32))
	for size: Vector3 in [Vector3(0.18, 0.062, 0.03), Vector3(0.062, 0.18, 0.03)]:
		box(_torso, RED, Vector3(0.0, 0.28, 0.255), size, Vector3(-13.0, 0.0, 0.0), {}, 0)
	make_arms(COAT, SKIN, 0.056, 0.11)
	for i: int in _arms.size():
		for k: int in 2:
			var at: Node3D = joint(_arms[i], Vector3(side_of(i) * (0.07 + k * 0.05), -0.16 - k * 0.07, 0.07))
			capsule(at, LEECH, Vector3(0.0, -0.05, 0.0), 0.024, 0.12)
			_leeches.append(at)
	_syringe = joint(_arms[1], Vector3(0.17, -0.29, 0.09))
	tube(_syringe, STEEL, Vector3(0.0, -0.05, 0.0), 0.016, 0.016, 0.08)
	tube(_syringe, STEEL, Vector3(0.0, -0.095, 0.0), 0.05, 0.05, 0.016)
	_liquid = tube(_syringe, JUICE, Vector3(0.0, 0.13, 0.0), 0.062, 0.062, 0.28, {"glow": 0.5})
	for i: int in 3:
		tube(_syringe, MASK, Vector3(0.0, 0.07 + i * 0.065, 0.0), 0.065, 0.065, 0.012, {}, Vector3.ZERO, 0)
	tube(_syringe, STEEL, Vector3(0.0, 0.37, 0.0), 0.0, 0.016, 0.2, {}, Vector3.ZERO, 1)
	ball(_head, SKIN, Vector3(0.0, 0.23, 0.0), Vector3(0.44, 0.5, 0.42))
	_eyes = [eye(_head, Vector3(-0.095, 0.29, 0.18), 0.14), eye(_head, Vector3(0.105, 0.285, 0.185), 0.12)]
	ball(_head, MASK, Vector3(0.0, 0.11, 0.14), Vector3(0.38, 0.2, 0.22), {}, 1)
	ball(_head, RED, Vector3(0.05, 0.09, 0.248), Vector3(0.14, 0.09, 0.025), {"glow": 0.2}, 0)
	for side: float in [-1.0, 1.0]:
		box(_head, MASK, Vector3(0.095 * side, 0.395, 0.185), Vector3(0.11, 0.022, 0.035), Vector3(0.0, 0.0, -16.0 * side), {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.44, -0.02))
	tube(_hat, COAT, Vector3(0.0, 0.06, 0.0), 0.19, 0.23, 0.17)
	for size: Vector3 in [Vector3(0.13, 0.045, 0.03), Vector3(0.045, 0.13, 0.03)]:
		box(_hat, RED, Vector3(0.0, 0.065, 0.215), size, Vector3(-13.0, 0.0, 0.0), {"glow": 0.2}, 0)
	var link: Node3D = joint(_torso, Vector3(-0.15, 0.1, -0.22))
	for i: int in 5:
		box(link, COAT if i % 2 == 0 else TINT.lightened(0.6), Vector3(0.0, 0.0, -0.07), Vector3(0.1, 0.022, 0.15), Vector3.ZERO, {}, 1)
		_bandage.append(link)
		link = joint(link, Vector3(0.0, 0.0, -0.135))
	for i: int in 5:
		var cross: Node3D = joint(self, Vector3.ZERO)
		box(cross, JUICE, Vector3.ZERO, Vector3(0.16, 0.055, 0.04), Vector3.ZERO, {"glow": 0.8}, 1)
		box(cross, JUICE, Vector3.ZERO, Vector3(0.055, 0.16, 0.04), Vector3.ZERO, {"glow": 0.8}, 1)
		_crosses.append(cross)
	var torus: TorusMesh = TorusMesh.new()
	torus.inner_radius = 0.93
	torus.outer_radius = 1.0
	_ring = part(self, torus, paint(JUICE, {"glow": 1.0}, 0), Vector3(0.0, 0.03, 0.0))
	_splash = swarm(8, JUICE, 0.06, {"glow": 0.5})


func _reset(_anim: String, _t: float, _time: float) -> void:
	_ring.visible = false
	_liquid.scale = Vector3.ONE
	for cross: Node3D in _crosses:
		cross.visible = false
	hide_all(_splash)


func _act(anim: String, t: float, time: float) -> void:
	var flutter: float = 0.14
	upright(_syringe, 1, 0.35, -0.2)
	if anim == "idle":
		_head.rotation = Vector3(0.12 + sin(t * TAU * 2.0) * 0.1, 0.0, 0.2)
		_arms[0].rotation.x += sin(t * TAU * 3.0) * 0.14
	elif anim == "walk":
		_arms[1].rotation = _arm_rest[1] + Vector3(sin(t * TAU) * 0.2, 0.0, 0.0)
		flutter = 0.35
	elif anim == "heal":
		var lift: float = window(t, 0.04, 0.78, 0.2)
		_arms[1].rotation = _arm_rest[1].lerp(Vector3(-2.9, 0.0, -0.2), lift)
		_arms[0].rotation = _arm_rest[0].lerp(Vector3(-2.2, 0.0, -0.8), lift)
		upright(_syringe, 1, -0.1 * lift, -0.2)
		_liquid.scale = Vector3(1.0 + swell(t, 0.25, 0.6) * 0.35, 1.0 - gate(0.3, t) * ease_out((t - 0.3) / 0.4) * 0.5, 1.0 + swell(t, 0.25, 0.6) * 0.35)
		_body.position.y = swell(t, 0.28, 0.55) * 0.12
		var wave: float = clampf((t - 0.3) / 0.55, 0.0, 1.0)
		_ring.visible = wave > 0.0 and wave < 1.0
		_ring.scale = Vector3(1.0, 0.3, 1.0) * (0.2 + ease_out(wave) * 1.2)
		for i: int in _crosses.size():
			var own: float = clampf((t - 0.3) / 0.65 - i * 0.07, 0.0, 1.0)
			_crosses[i].visible = own > 0.0 and own < 1.0
			var angle: float = i * 1.4
			_crosses[i].position = Vector3(cos(angle) * (0.35 + own * 0.45), 0.4 + own * 1.1, sin(angle) * (0.3 + own * 0.3))
			_crosses[i].scale = Vector3.ONE * sin(own * PI) * 1.3
	elif anim == "hurt":
		flutter = 0.7 * (1.0 - t)
		upright(_syringe, 1, 0.0, -0.2 - (1.0 - ease_out(t)) * 1.8)
		spray(_splash, Vector3(0.35, 0.9, 0.35), 0.8, t * 1.4, 0.06)
	elif anim == "death":
		upright(_syringe, 1, ease_out(time / 0.8) * 1.5, -0.6)
		flutter = 0.3 * clampf(2.0 - time, 0.0, 1.0)
		spray(_splash, Vector3(0.5, 0.35, -0.3), 0.8, (time - 0.9) / 0.8, 0.08)
	for i: int in _leeches.size():
		_leeches[i].rotation = Vector3(sin(t * TAU * 3.0 + i * 1.8) * 0.6, 0.0, cos(t * TAU * 2.0 + i) * 0.55)
	for i: int in _bandage.size():
		_bandage[i].rotation = Vector3(sin(t * TAU * 2.0 - i) * flutter - (0.5 if i == 0 else -0.05), sin(t * TAU - i * 0.8) * flutter * 1.5, 0.0)
