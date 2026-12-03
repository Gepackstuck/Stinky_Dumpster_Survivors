extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.94, 0.66, 0.5)
const VEST: Color = Color(1.0, 0.47, 0.02)
const REFLECT: Color = Color(0.93, 0.98, 0.55)
const SHIRT: Color = Color(0.3, 0.34, 0.42)
const CAP: Color = Color(0.58, 0.58, 0.64)
const HAIR: Color = Color(0.66, 0.66, 0.7)
const PANTS: Color = Color(0.24, 0.22, 0.2)
const BOOT: Color = Color(0.12, 0.1, 0.1)
const SLUDGE: Color = Color(0.42, 0.24, 0.06)
const WOOD: Color = Color(0.45, 0.25, 0.08)
const BONE: Color = Color(0.9, 0.86, 0.72)
const STRAW: Color = Color(1.0, 0.9, 0.08)
const RAT: Color = Color(0.42, 0.4, 0.44)
const PINK: Color = Color(1.0, 0.35, 0.6)
const METAL: Color = Color(0.7, 0.72, 0.75)
const JUNK: Array[Color] = [Color(0.3, 0.9, 0.2), Color(0.9, 0.9, 0.85), Color(1.0, 0.2, 0.2), Color(0.4, 0.8, 1.0)]
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "scratch", "title": "ЧЕШЕТ УСЫ", "length": 2.6},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.9},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.6},
]

var _stache: Node3D
var _rat: Node3D
var _broom: Node3D
var _litter: Array[MeshInstance3D] = []
var _sludge: Array[MeshInstance3D] = []
var _pocket: Vector3 = Vector3(0.17, 0.2, 0.29)


func _dress() -> void:
	_arm_rest = [Vector3(-0.1, 0.0, 0.0), Vector3(-0.28, 0.0, 0.05)]
	_pool_color = SLUDGE
	_shoulder = Vector2(0.25, 0.43)
	make_legs(PANTS, BOOT, 0.09, Vector3(0.24, 0.15, 0.34))
	for leg: Node3D in _legs:
		tube(leg, BOOT, Vector3(0.0, -0.19, 0.0), 0.11, 0.105, 0.14, {}, Vector3.ZERO, 1)
		ball(leg, SLUDGE, Vector3(0.0, -0.27, 0.19), Vector3(0.19, 0.07, 0.14), {}, 0)
	tube(_torso, VEST, Vector3(0.0, 0.25, 0.0), 0.22, 0.34, 0.52)
	ball(_torso, SHIRT, Vector3(0.0, 0.48, -0.01), Vector3(0.48, 0.22, 0.38))
	tube(_torso, REFLECT, Vector3(0.0, 0.1, 0.0), 0.325, 0.34, 0.055, {"glow": 0.35}, Vector3.ZERO, 1)
	tube(_torso, REFLECT, Vector3(0.0, 0.33, 0.0), 0.272, 0.287, 0.045, {"glow": 0.35}, Vector3.ZERO, 1)
	box(_torso, SHIRT, Vector3(0.0, 0.42, 0.24), Vector3(0.1, 0.2, 0.04), Vector3(-16.0, 0.0, 0.0), {}, 0)
	box(_torso, VEST.darkened(0.35), _pocket, Vector3(0.17, 0.11, 0.05), Vector3(-14.0, 26.0, -6.0), {}, 1)
	_rat = joint(_torso, _pocket + Vector3(0.0, 0.07, 0.03))
	ball(_rat, RAT, Vector3.ZERO, Vector3(0.12, 0.11, 0.11))
	ball(_rat, PINK, Vector3(0.0, -0.012, 0.062), Vector3.ONE * 0.035, {}, 0)
	for side: float in [-1.0, 1.0]:
		ball(_rat, PINK, Vector3(0.052 * side, 0.058, 0.0), Vector3(0.055, 0.065, 0.025), {}, 1)
		ball(_rat, BLACK, Vector3(0.028 * side, 0.015, 0.05), Vector3.ONE * 0.022, {}, 0)
		ball(_rat, RAT, Vector3(0.05 * side, -0.07, 0.03), Vector3.ONE * 0.035, {}, 1)
	make_arms(SHIRT, SKIN, 0.08, 0.15)
	_broom = joint(_arms[1], Vector3(0.19, -0.27, 0.07))
	for i: int in 9:
		ball(_broom, BONE if i % 2 == 0 else BONE.darkened(0.2), Vector3(0.0, -0.3 + i * 0.12, 0.0), Vector3(0.075, 0.1, 0.075), {}, 1)
	ball(_broom, BONE, Vector3(0.0, 0.79, 0.0), Vector3(0.14, 0.12, 0.13))
	for side: float in [-1.0, 1.0]:
		ball(_broom, BLACK, Vector3(0.033 * side, 0.8, 0.058), Vector3.ONE * 0.035, {}, 0)
	tube(_broom, WOOD, Vector3(0.0, -0.31, 0.0), 0.075, 0.08, 0.07)
	for i: int in 17:
		var spread: float = float(i % 6) / 5.0 - 0.5
		var depth: float = float(i / 6) - 1.0
		tube(_broom, STRAW if i % 4 != 0 else HAIR.darkened(0.45), Vector3(spread * 0.24, -0.45, depth * 0.055), 0.012, 0.02, 0.24, {}, Vector3(depth * 14.0, 0.0, spread * 38.0), 1)
	ball(_head, SKIN, Vector3(0.0, 0.23, 0.0), Vector3(0.52, 0.52, 0.48), {"dots": 32.0, "stripe": SKIN.darkened(0.16)})
	_eyes = [eye(_head, Vector3(-0.11, 0.31, 0.21), 0.19)]
	var cork: Node3D = joint(_head, Vector3(0.13, 0.3, 0.22))
	tube(cork, METAL, Vector3(0.0, 0.0, 0.02), 0.082, 0.082, 0.05, {"stripes": 18.0, "stripe": METAL.darkened(0.45)}, Vector3(90.0, 0.0, 0.0))
	tube(cork, Color(0.95, 0.1, 0.1), Vector3(0.0, 0.0, 0.05), 0.045, 0.045, 0.012, {}, Vector3(90.0, 0.0, 0.0), 0)
	ball(_head, Color(0.92, 0.45, 0.4), Vector3(0.0, 0.2, 0.27), Vector3(0.15, 0.13, 0.13), {"dots": 40.0, "stripe": SKIN.darkened(0.3)})
	ball(_head, BLACK, Vector3(0.0, 0.055, 0.23), Vector3(0.15, 0.075, 0.07), {}, 0)
	for x: float in [-0.045, 0.02]:
		ball(_head, Color(0.8, 0.7, 0.25), Vector3(x, 0.075, 0.268), Vector3(0.028, 0.035, 0.015), {}, 0)
	_stache = joint(_head, Vector3(0.0, 0.13, 0.25))
	for side: float in [-1.0, 1.0]:
		ball(_stache, HAIR, Vector3(0.11 * side, -0.015, 0.0), Vector3(0.24, 0.12, 0.12), {"dots": 40.0, "stripe": HAIR.darkened(0.3)})
		ball(_stache, HAIR, Vector3(0.235 * side, -0.08, -0.04), Vector3(0.11, 0.17, 0.09), {"dots": 40.0, "stripe": HAIR.darkened(0.3)})
	for i: int in 6:
		box(_stache, JUNK[i % 4], Vector3(sin(i * 2.4) * 0.2, -0.03 - fmod(i * 0.031, 0.07), 0.062 - absf(sin(i * 2.4)) * 0.02), Vector3(0.035, 0.02 + 0.02 * (i % 2), 0.015), Vector3(0.0, 0.0, i * 47.0), {}, 0)
	for side: float in [-1.0, 1.0]:
		ball(_head, HAIR, Vector3(0.24 * side, 0.24, -0.03), Vector3(0.11, 0.2, 0.2), {"dots": 36.0, "stripe": HAIR.darkened(0.3)}, 1)
		box(_head, HAIR, Vector3(0.115 * side, 0.42, 0.22), Vector3(0.14, 0.045, 0.06), Vector3(0.0, 0.0, -13.0 * side), {}, 1)
	_hat = joint(_head, Vector3(0.0, 0.45, -0.01))
	_hat.rotation = Vector3(-0.08, 0.0, -0.06)
	ball(_hat, CAP, Vector3(0.0, 0.07, -0.02), Vector3(0.6, 0.24, 0.56), {"dots": 30.0, "stripe": CAP.darkened(0.3)})
	tube(_hat, CAP.darkened(0.45), Vector3(0.0, 0.0, 0.0), 0.25, 0.25, 0.08)
	ball(_hat, BLACK, Vector3(0.0, -0.015, 0.25), Vector3(0.34, 0.045, 0.2))
	ball(_hat, STRAW, Vector3(0.0, 0.035, 0.25), Vector3(0.08, 0.08, 0.04), {}, 1)
	_litter = swarm(8, JUNK[1], 0.045)
	for i: int in _litter.size():
		_litter[i].material_override = paint(JUNK[i % 4])
	_sludge = swarm(4, SLUDGE, 0.045)


func _reset(_anim: String, _t: float, _time: float) -> void:
	_stache.rotation = Vector3.ZERO
	_stache.scale = Vector3.ONE
	_rat.position = _pocket + Vector3(0.0, 0.07, 0.03)
	hide_all(_litter)


func _act(anim: String, t: float, time: float) -> void:
	var peek: float = window(fmod(t * 2.0, 1.0), 0.15, 0.7, 0.14)
	_rat.position.y = _pocket.y + 0.03 + peek * 0.07 + sin(t * TAU * 6.0) * 0.006
	_rat.rotation = Vector3(0.0, sin(t * TAU * 3.0) * 0.7 * peek, 0.0)
	upright(_broom, 1, 0.0, -0.14)
	if anim == "scratch":
		_scratch(t)
		upright(_broom, 1, 0.0, -0.14)
	elif anim == "walk":
		_arms[1].rotation = Vector3(-0.35 + sin(t * TAU) * 0.5, 0.0, 0.1)
		upright(_broom, 1, sin(t * TAU) * 0.35, -0.2)
		_stache.rotation.z = sin(t * TAU) * 0.12
	elif anim == "dash":
		upright(_broom, 1, swell(t, 0.22, 0.77) * 1.2, -0.3)
		spray(_litter, Vector3(0.0, 0.8, 0.0), 0.7, clampf((t - 0.25) / 0.7, 0.0, 1.0), 0.05)
	elif anim == "hurt":
		upright(_broom, 1, 0.0, -(1.0 - ease_out(t)) * 1.6 - 0.14)
		_rat.position.y += swell(t, 0.0, 0.8) * 0.35
		spray(_litter, Vector3(0.0, 0.9, 0.3), 1.0, t * 1.3, 0.055)
	elif anim == "death":
		var run: float = clampf((time - 1.2) / 0.9, 0.0, 1.0)
		_rat.position = _pocket + Vector3(run * 0.5, 0.08 + absf(sin(run * 22.0)) * 0.05, 0.03 + run * 0.35)
		upright(_broom, 1, ease_out(time / 0.8) * 1.5, -0.5)
	var feet: Vector3 = _body.position + Vector3(0.0, 0.17, 0.22)
	drips(_sludge, [feet + Vector3(-0.2, 0.0, 0.0), feet + Vector3(0.2, 0.0, 0.0)], 0.15, t, 0.045)
	if anim == "death" or anim == "dash":
		hide_all(_sludge)


func _scratch(t: float) -> void:
	var lift: float = window(t, 0.08, 0.76)
	var rub: float = sin(t * TAU * 8.0) * gate(0.22, t) * (1.0 - gate(0.74, t))
	_arms[0].rotation = Vector3(-1.85 * lift + rub * 0.14, 0.8 * lift, 0.28 * lift + rub * 0.16)
	_stache.rotation.z = rub * 0.15
	_stache.scale = Vector3(1.0 + absf(rub) * 0.1, 1.0 - rub * 0.12, 1.0)
	_head.rotation = Vector3(0.05 * lift, 0.14 * lift, 0.14 * lift + rub * 0.035)
	look(_eyes, 0.8 * lift, false)
	if t > 0.24 and t < 0.96:
		for i: int in _litter.size():
			var life: float = fmod((t - 0.24) * 3.2 + i * 0.13, 1.0)
			_litter[i].visible = t < 0.82 or life > 0.4
			_litter[i].position = Vector3(sin(i * 2.3) * (0.2 + life * 0.18), 0.96 - life * life * 0.9, 0.4 + cos(i * 1.6) * 0.07 + life * 0.1)
			_litter[i].rotation = Vector3(life * 7.0, life * 5.0, i)
			_litter[i].scale = Vector3(0.05, 0.028, 0.04)
	if t > 0.8:
		var shake: float = swell(t, 0.8, 1.0)
		_head.rotation.y = sin(t * 75.0) * 0.2 * shake
