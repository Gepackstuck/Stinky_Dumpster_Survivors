extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.95, 0.66, 0.5)
const VEST: Color = Color(0.9, 0.9, 0.87)
const HAIR: Color = Color(0.58, 0.58, 0.63)
const STACHE: Color = Color(0.3, 0.15, 0.06)
const NOSE: Color = Color(0.72, 0.12, 0.62)
const PANTS: Color = Color(0.14, 0.2, 0.85)
const STRIPE: Color = Color(0.92, 0.92, 0.9)
const SLIPPER: Color = Color(0.55, 0.28, 0.1)
const GLASS: Color = Color(0.05, 0.9, 0.95)
const LIVER: Color = Color(0.55, 0.07, 0.09)
const WOUND: Color = Color(0.3, 0.02, 0.05)
const VOMIT: Color = Color(0.5, 1.0, 0.1)
const PAPER: Color = Color(0.93, 0.9, 0.8)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.6},
	{"id": "swig", "title": "ПЬЁТ И РЫГАЕТ", "length": 3.4},
	{"id": "walk", "title": "ХОДЬБА", "length": 1.0},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _belly: Node3D
var _liver: Node3D
var _bottle: Node3D
var _mouth: Node3D
var _ember: MeshInstance3D
var _smoke: Array[MeshInstance3D] = []
var _vomit: Array[MeshInstance3D] = []
var _burp: Array[MeshInstance3D] = []
var _stash: Vector3 = Vector3(-0.31, 0.1, 0.14)


func _dress() -> void:
	_arm_rest = [Vector3(0.0, 0.0, -0.1), Vector3(0.0, 0.0, 0.12)]
	_stoop = -0.07
	_shoulder = Vector2(0.3, 0.46)
	_neck = Vector3(0.0, 0.57, 0.02)
	_pool_color = VOMIT.darkened(0.45)
	make_legs(PANTS, SLIPPER, 0.095, Vector3(0.23, 0.11, 0.34))
	for i: int in _legs.size():
		box(_legs[i], STRIPE, Vector3(0.094 * side_of(i), -0.12, 0.0), Vector3(0.012, 0.22, 0.045), Vector3.ZERO, {}, 0)
		ball(_legs[i], SKIN, Vector3(0.01 * side_of(i), -0.23, 0.18), Vector3(0.13, 0.07, 0.11), {}, 1)
	tube(_torso, PANTS, Vector3(0.0, 0.04, 0.0), 0.31, 0.27, 0.13)
	_belly = joint(_torso, Vector3(0.0, 0.25, 0.04))
	ball(_belly, VEST, Vector3.ZERO, Vector3(0.78, 0.56, 0.66), {"dots": 15.0, "stripe": Color(0.8, 0.72, 0.4)})
	ball(_belly, SKIN, Vector3(0.0, -0.2, 0.09), Vector3(0.62, 0.22, 0.52), {"dots": 38.0, "stripe": STACHE})
	ball(_belly, WOUND, Vector3(0.0, -0.21, 0.35), Vector3(0.05, 0.06, 0.04), {}, 0)
	ball(_belly, VOMIT, Vector3(-0.06, 0.12, 0.3), Vector3(0.2, 0.13, 0.07), {"glow": 0.3}, 0)
	ball(_belly, VOMIT, Vector3(0.03, 0.02, 0.325), Vector3(0.09, 0.12, 0.05), {"glow": 0.3}, 0)
	ball(_belly, WOUND, Vector3(0.355, -0.02, 0.11), Vector3(0.13, 0.22, 0.2), {}, 1)
	_liver = joint(_belly, Vector3(0.4, -0.02, 0.13))
	capsule(_liver, LIVER, Vector3(0.05, -0.08, 0.02), 0.016, 0.16, {}, Vector3(0.0, 0.0, 32.0))
	ball(_liver, LIVER, Vector3(0.11, -0.19, 0.04), Vector3(0.21, 0.14, 0.14), {"dots": 34.0, "stripe": WOUND})
	ball(_liver, Color(0.35, 0.75, 0.2), Vector3(0.1, -0.23, 0.11), Vector3(0.055, 0.075, 0.04), {}, 1)
	ball(_torso, SKIN, Vector3(0.0, 0.48, -0.02), Vector3(0.56, 0.24, 0.42))
	for side: float in [-1.0, 1.0]:
		box(_torso, VEST, Vector3(0.13 * side, 0.52, 0.17), Vector3(0.075, 0.16, 0.045), Vector3(-32.0, 0.0, 15.0 * side), {}, 1)
	for i: int in 9:
		tube(_torso, STACHE, Vector3(sin(i * 2.3) * 0.09, 0.48 + cos(i * 1.7) * 0.04, 0.2), 0.0, 0.008, 0.07, {}, Vector3(60.0 + i * 6.0, 0.0, i * 40.0), 0)
	make_arms(SKIN, SKIN, 0.09, 0.17)
	_arms[1].get_child(0).scale = Vector3(1.05, 1.0, 1.05)
	_bottle = bottle(_torso, _stash, GLASS)
	box(_torso, PANTS.darkened(0.3), _stash + Vector3(0.0, -0.09, 0.02), Vector3(0.17, 0.1, 0.13), Vector3(0.0, -28.0, 12.0), {}, 1)
	ball(_head, SKIN, Vector3(0.0, 0.22, 0.0), Vector3(0.52, 0.5, 0.47), {"dots": 24.0, "stripe": SKIN.darkened(0.2)})
	ball(_head, SKIN.darkened(0.12), Vector3(0.0, 0.03, 0.08), Vector3(0.38, 0.16, 0.32), {"dots": 46.0, "stripe": HAIR}, 1)
	make_pair(0.17, 0.125, 0.11, 0.3, 0.2)
	ball(_head, NOSE, Vector3(0.0, 0.2, 0.275), Vector3(0.17, 0.15, 0.15), {"dots": 40.0, "stripe": NOSE.darkened(0.4)})
	for side: float in [-1.0, 1.0]:
		ball(_head, STACHE, Vector3(0.09 * side, 0.105, 0.24), Vector3(0.18, 0.085, 0.1), {"dots": 44.0, "stripe": BLACK})
		ball(_head, SKIN.darkened(0.2), Vector3(0.26 * side, 0.23, -0.02), Vector3(0.09, 0.14, 0.09))
		ball(_head, HAIR, Vector3(0.22 * side, 0.34, -0.08), Vector3(0.14, 0.2, 0.26), {"dots": 38.0, "stripe": HAIR.darkened(0.35)}, 1)
	_mouth = joint(_head, Vector3(0.0, 0.035, 0.23))
	ball(_mouth, WOUND, Vector3.ZERO, Vector3(0.13, 0.055, 0.06), {}, 0)
	ball(_mouth, Color(0.85, 0.75, 0.25), Vector3(-0.025, 0.012, 0.028), Vector3(0.028, 0.032, 0.015), {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.38, -0.05))
	_hat_flies = false
	ball(_hat, HAIR, Vector3(0.0, 0.05, -0.02), Vector3(0.52, 0.22, 0.46), {"dots": 38.0, "stripe": HAIR.darkened(0.35)})
	for i: int in 5:
		tube(_hat, HAIR, Vector3(-0.15 + i * 0.075, 0.16, 0.02), 0.0, 0.025, 0.14, {}, Vector3(sin(i * 2.0) * 25.0, 0.0, (i - 2.0) * 18.0), 1)
	var smoke_butt: Node3D = joint(_head, Vector3(-0.29, 0.34, 0.07))
	tube(smoke_butt, PAPER, Vector3.ZERO, 0.019, 0.019, 0.2, {}, Vector3(72.0, -18.0, 0.0), 1)
	_ember = ball(smoke_butt, Color(1.0, 0.45, 0.05), Vector3(-0.032, 0.035, 0.095), Vector3.ONE * 0.048, {"glow": 1.0}, 0)
	_smoke = swarm(4, Color(0.78, 0.76, 0.84), 0.07)
	_vomit = swarm(8, VOMIT, 0.04, {"glow": 0.4})
	_burp = swarm(7, Color(0.6, 0.95, 0.25), 0.1, {"glow": 0.15})


func _reset(_anim: String, t: float, _time: float) -> void:
	_belly.scale = Vector3.ONE * (1.0 + 0.025 * sin(t * TAU * 2.0))
	_belly.rotation = Vector3.ZERO
	_bottle.position = _stash
	_bottle.rotation = Vector3(0.0, 0.0, 0.2)
	_mouth.scale = Vector3.ONE
	hide_all(_burp)
	hide_all(_vomit)


func _act(anim: String, t: float, time: float) -> void:
	var sway: float = sin(t * TAU)
	_liver.rotation = Vector3(sin(t * TAU * 2.0) * 0.14, 0.0, sway * 0.22)
	if anim == "idle":
		_torso.rotation = Vector3(_stoop + sin(t * TAU * 2.0) * 0.05, 0.0, sway * 0.12)
		_head.rotation = Vector3(0.0, 0.0, -sway * 0.14)
	elif anim == "swig":
		_swig(t)
	elif anim == "walk":
		_body.position.x = sway * 0.12
		_body.rotation.z = -sway * 0.16
		_belly.position.y = 0.25 + absf(sin(t * TAU)) * 0.04
		_belly.scale = Vector3(1.0 + absf(cos(t * TAU)) * 0.03, 1.0 - absf(cos(t * TAU)) * 0.05, 1.0)
		_liver.rotation.z = -sin(t * TAU + 0.8) * 0.6
	elif anim == "dash":
		_belly.scale = Vector3(1.0 - swell(t, 0.22, 0.77) * 0.12, 1.0, 1.0 + swell(t, 0.22, 0.77) * 0.18)
		_liver.rotation.x = -swell(t, 0.22, 0.77) * 1.4
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		_belly.scale = Vector3(1.0 + sin(t * 32.0) * 0.14 * hit, 1.0 - sin(t * 32.0) * 0.14 * hit, 1.0)
		_liver.rotation = Vector3(-hit, 0.0, sin(t * 26.0) * hit)
		_mouth.scale = Vector3.ONE * (1.0 + hit * 1.6)
		spray(_vomit, Vector3(0.0, 0.92, 0.35), 0.9, t * 1.4, 0.065)
	elif anim == "death":
		_belly.scale = Vector3.ONE * (1.0 + swell(time, 0.9, 2.8) * 0.06)
		var geyser: float = clampf((time - 1.1) / 1.4, 0.0, 1.0)
		for i: int in _vomit.size():
			var life: float = fmod(geyser * 3.0 + i * 0.125, 1.0)
			_vomit[i].visible = geyser > 0.0 and geyser < 1.0
			_vomit[i].position = Vector3(sin(i * 2.2) * life * 0.3, 0.5 + sin(life * PI) * 0.6, -0.85 + cos(i * 1.6) * life * 0.3)
			_vomit[i].scale = Vector3.ONE * 0.09 * (1.0 - life * 0.5)
	_ember.scale = Vector3.ONE * (0.048 + 0.014 * sin(t * TAU * 3.0))
	puffs(_smoke, Vector3(-0.35, 1.28, 0.2) + _body.position, 0.4, 0.07, t)
	if anim == "dash" or anim == "death":
		hide_all(_smoke)
	if anim != "hurt" and anim != "death" and anim != "swig":
		var chin: Vector3 = Vector3(0.0, 0.86, 0.34) + _body.position
		drips(_vomit.slice(0, 3), [chin + Vector3(-0.05, 0.0, 0.0), chin + Vector3(0.06, 0.02, 0.0)], 0.3, t, 0.032)


func _swig(t: float) -> void:
	var draw: float = window(t, 0.05, 0.62, 0.14)
	var back: float = ease_out((t - 0.64) / 0.12)
	var lift: float = window(t, 0.16, 0.56, 0.12)
	var grab: float = window(t, 0.02, 0.7, 0.12)
	_arms[0].rotation = _arm_rest[0].lerp(Vector3(-0.35, 0.2, -0.12), grab).lerp(Vector3(-2.05, 0.85, 0.3), lift)
	var hand: Vector3 = _torso.global_transform.affine_inverse() * (_arms[0].global_transform * Vector3(-0.15, -0.29, 0.09))
	var carried: float = draw * (1.0 - back)
	var mouth: Vector3 = Vector3(-0.2, 0.6, 0.45)
	_bottle.position = _stash.lerp(hand.lerp(mouth, lift), carried)
	_bottle.basis = Basis(Vector3.FORWARD, 1.35 * lift) * Basis(Vector3.RIGHT, -0.35 * lift) * Basis(Vector3.BACK, 0.2 * (1.0 - lift))
	_torso.rotation = Vector3(_stoop - 0.13 * lift, 0.0, 0.0)
	_head.rotation = Vector3(-0.28 * lift, 0.0, sin(t * 60.0) * 0.04 * gate(0.28, t) * (1.0 - gate(0.55, t)))
	_belly.scale = Vector3.ONE * (1.0 + lift * 0.07)
	look(_eyes, 0.85 if lift > 0.75 else 0.0, false)
	var burp: float = swell(t, 0.7, 0.94)
	if burp > 0.0:
		_mouth.scale = Vector3.ONE * (1.0 + burp * 1.7)
		_head.rotation = Vector3(-0.3 * burp, 0.0, 0.0)
		_belly.scale = Vector3(1.0 - burp * 0.1, 1.0 + burp * 0.05, 1.0 - burp * 0.12)
		var out: float = (t - 0.7) / 0.24
		for i: int in _burp.size():
			_burp[i].visible = true
			_burp[i].position = Vector3(sin(i * 2.4) * out * 0.35, 0.9 + out * 0.4 + cos(i * 1.9) * 0.08, 0.42 + out * (0.3 + i * 0.045))
			_burp[i].scale = Vector3.ONE * (0.07 + out * 0.15) * (1.0 - pow(out, 3.0))
