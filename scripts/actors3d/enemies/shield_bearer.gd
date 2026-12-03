extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.93, 0.66, 0.5)
const TRACK: Color = Color(1.0, 0.04, 0.16)
const STRIPE: Color = Color(0.95, 0.95, 0.92)
const CAP: Color = Color(1.0, 0.92, 0.06)
const SHOE: Color = Color(0.92, 0.92, 0.9)
const LID: Color = Color(0.56, 0.57, 0.63)
const LID_DARK: Color = Color(0.36, 0.36, 0.43)
const RUST: Color = Color(0.7, 0.35, 0.08)
const BLOOD: Color = Color(0.65, 0.02, 0.06)
const IRON: Color = Color(0.25, 0.26, 0.34)
const SEED: Color = Color(0.13, 0.1, 0.08)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ПРЁТ", "length": 0.9},
	{"id": "idle", "title": "СТОИТ", "length": 2.0},
	{"id": "block", "title": "ДЗЫНЬ", "length": 0.8},
	{"id": "attack", "title": "УДАР МОНТИРОВКОЙ", "length": 1.2},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.4},
]

var _lid: Node3D
var _bar: Node3D
var _sparks: Array[MeshInstance3D] = []
var _husks: Array[MeshInstance3D] = []
var _lid_home: Vector3 = Vector3(0.05, 0.19, 0.42)


func _dress() -> void:
	_stoop = 0.16
	_hip = 0.3
	_spread = 0.17
	_shoulder = Vector2(0.28, 0.44)
	_arm_rest = [Vector3(-1.1, 0.55, 0.2), Vector3(-0.4, 0.0, 0.2)]
	make_legs(TRACK, SHOE, 0.095, Vector3(0.24, 0.13, 0.34))
	for i: int in _legs.size():
		box(_legs[i], STRIPE, Vector3(0.095 * side_of(i), -0.11, 0.0), Vector3(0.014, 0.2, 0.045), Vector3.ZERO, {}, 0)
	tube(_torso, TRACK, Vector3(0.0, 0.24, 0.0), 0.25, 0.32, 0.5)
	ball(_torso, TRACK, Vector3(0.0, 0.46, -0.02), Vector3(0.58, 0.28, 0.42))
	box(_torso, STRIPE, Vector3(-0.19, 0.28, 0.2), Vector3(0.03, 0.38, 0.03), Vector3(-10.0, -34.0, 0.0), {}, 0)
	make_arms(TRACK, SKIN, 0.09, 0.17)
	_lid = joint(_torso, _lid_home)
	tube(_lid, LID, Vector3.ZERO, 0.4, 0.4, 0.07, {"dots": 8.0, "stripe": LID_DARK}, Vector3(90.0, 0.0, 0.0))
	var rim: TorusMesh = TorusMesh.new()
	rim.inner_radius = 0.34
	rim.outer_radius = 0.42
	part(_lid, rim, paint(LID_DARK), Vector3(0.0, 0.0, 0.02), Vector3.ONE, Vector3(90.0, 0.0, 0.0))
	ball(_lid, LID_DARK, Vector3(0.0, 0.0, 0.04), Vector3(0.27, 0.27, 0.12), {}, 1)
	box(_lid, LID, Vector3(0.0, 0.0, 0.11), Vector3(0.17, 0.05, 0.05), Vector3.ZERO, {}, 1)
	for entry: Array in [[Vector3(-0.2, 0.13, 0.04), 0.13, RUST], [Vector3(0.17, -0.2, 0.04), 0.17, BLOOD], [Vector3(0.22, 0.14, 0.04), 0.08, LID_DARK], [Vector3(-0.1, -0.24, 0.04), 0.07, BLOOD]]:
		ball(_lid, entry[2], entry[0], Vector3(entry[1], entry[1] * 0.8, 0.025), {}, 0)
	_bar = joint(_arms[1], Vector3(0.17, -0.29, 0.08))
	tube(_bar, IRON, Vector3(0.0, 0.14, 0.0), 0.028, 0.028, 0.46)
	capsule(_bar, IRON, Vector3(0.055, 0.39, 0.0), 0.029, 0.15, {}, Vector3(0.0, 0.0, -68.0))
	ball(_bar, BLOOD, Vector3(0.11, 0.41, 0.0), Vector3(0.07, 0.06, 0.06), {}, 0)
	ball(_head, SKIN, Vector3(0.0, 0.2, 0.0), Vector3(0.48, 0.44, 0.44))
	_eyes = [eye(_head, Vector3(-0.1, 0.25, 0.19), 0.15), eye(_head, Vector3(0.11, 0.245, 0.195), 0.12)]
	for side: float in [-1.0, 1.0]:
		box(_head, SEED, Vector3(0.1 * side, 0.335, 0.2), Vector3(0.14, 0.036, 0.045), Vector3(0.0, 0.0, 19.0 * side), {}, 0)
	ball(_head, SKIN.darkened(0.12), Vector3(0.0, 0.17, 0.23), Vector3(0.09, 0.09, 0.09), {}, 1)
	ball(_head, SEED, Vector3(0.0, 0.075, 0.2), Vector3(0.17, 0.05, 0.06), {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.38, -0.01))
	ball(_hat, CAP, Vector3(0.0, 0.05, -0.01), Vector3(0.54, 0.23, 0.5), {"stripes": 8.0, "stripe": CAP.darkened(0.25)})
	ball(_hat, CAP.darkened(0.2), Vector3(0.0, 0.0, 0.25), Vector3(0.36, 0.05, 0.2))
	_sparks = swarm(8, CAP, 0.07, {"glow": 1.0})
	_husks = swarm(4, SEED, 0.035)


func _reset(_anim: String, _t: float, _time: float) -> void:
	_lid.position = _lid_home
	_lid.rotation = Vector3.ZERO
	_arms[0].position = Vector3(-_shoulder.x, _shoulder.y, 0.0)
	hide_all(_sparks)
	hide_all(_husks)


func _act(anim: String, t: float, time: float) -> void:
	upright(_bar, 1, 0.3, -0.3)
	if anim == "walk":
		_arms[0].rotation = _arm_rest[0]
		_arms[1].rotation = _arm_rest[1] + Vector3(sin(t * TAU) * 0.5, 0.0, 0.0)
		_lid.position.y = _lid_home.y + absf(cos(t * TAU)) * 0.05
		_lid.rotation.z = sin(t * TAU) * 0.1
	elif anim == "idle":
		var beat: float = fmod(t * 3.0, 1.0)
		_head.rotation = Vector3(-0.18 * gate(0.5, t), sin(t * TAU) * 0.3, 0.0)
		spray(_husks, _lid.get_global_transform().origin * 0.0 + Vector3(0.0, 0.85, 0.5), 0.45, beat * 1.6, 0.038)
	elif anim == "block":
		var ring: float = 1.0 - ease_out(t)
		_lid.position = _lid_home + Vector3(0.0, 0.08, -0.16 * ring)
		_lid.rotation = Vector3(0.0, sin(t * 70.0) * 0.2 * ring, sin(t * 53.0) * 0.12 * ring)
		_torso.rotation.x = _stoop - 0.3 * ring
		_head.position.y = _neck.y - 0.14 * ring
		for i: int in _sparks.size():
			var angle: float = TAU * i / _sparks.size()
			_sparks[i].visible = t < 0.5
			_sparks[i].position = Vector3(cos(angle) * (0.3 + t), 0.62 + sin(angle) * (0.3 + t * 0.8), 0.65)
			_sparks[i].scale = Vector3(0.13, 0.03, 0.03) * (1.0 - t * 1.6)
			_sparks[i].rotation = Vector3(0.0, 0.0, angle)
	elif anim == "attack":
		var wind: float = ease_out(t / 0.45) * (1.0 - gate(0.45, t))
		var hit: float = ease_out((t - 0.45) / 0.1) * (1.0 - ease_out((t - 0.7) / 0.3))
		_arms[1].rotation = _arm_rest[1].lerp(Vector3(-3.0, 0.0, 0.5), wind).lerp(Vector3(-0.9, -0.7, -0.4), hit)
		upright(_bar, 1, 0.3 - wind * 0.9 + hit * 1.4, -0.3)
		_torso.rotation = Vector3(_stoop - wind * 0.2 + hit * 0.25, wind * 0.45 - hit * 0.4, 0.0)
		_lid.position = _lid_home + Vector3(-wind * 0.1 - hit * 0.2, 0.0, 0.0)
		_body.position.z = hit * 0.25
	elif anim == "hurt":
		_lid.rotation.z = sin(t * 35.0) * 0.35 * (1.0 - t)
	elif anim == "death":
		upright(_bar, 1, ease_out(time / 0.8) * 1.5, -0.8)
		var roll: float = clampf((time - 0.3) / 1.2, 0.0, 1.0)
		var home: Vector3 = _torso.global_transform.affine_inverse() * (global_transform * Vector3(ease_out(roll) * 0.85, lerpf(0.42, 0.05, ease_out((roll - 0.7) / 0.3)), 0.35))
		_lid.position = _lid_home.lerp(home, ease_out(time / 0.35))
		var flat: float = ease_out((roll - 0.65) / 0.35)
		_lid.basis = _torso.global_basis.inverse() * global_basis * Basis(Vector3.RIGHT, -PI * 0.5 * flat) * Basis(Vector3.BACK, -roll * 9.0)
		for i: int in _arms.size():
			_arms[i].rotation = Vector3(-0.4, 0.0, side_of(i) * (1.2 + ease_out(time / 0.8) * 0.5))
