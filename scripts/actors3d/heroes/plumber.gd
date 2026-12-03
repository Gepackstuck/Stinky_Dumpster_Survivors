extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.93, 0.65, 0.49)
const OVERALL: Color = Color(0.13, 0.17, 0.92)
const SHIRT: Color = Color(1.0, 0.86, 0.08)
const CAP: Color = Color(1.0, 0.04, 0.16)
const BOOT: Color = Color(0.14, 0.1, 0.07)
const SLUDGE: Color = Color(0.45, 0.27, 0.05)
const PIPE: Color = Color(0.55, 0.44, 0.36)
const RUST: Color = Color(0.7, 0.34, 0.07)
const STEEL: Color = Color(0.72, 0.74, 0.8)
const WOOD: Color = Color(0.6, 0.38, 0.14)
const RUBBER: Color = Color(0.7, 0.1, 0.07)
const RAT: Color = Color(0.45, 0.42, 0.47)
const PINK: Color = Color(1.0, 0.35, 0.6)
const BUTTON: Color = Color(1.0, 0.82, 0.12)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "knock", "title": "СТУЧИТ ПО ТРУБЕ", "length": 3.0},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.9},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _pipe: Node3D
var _rat: Node3D
var _wrench: Node3D
var _plunger: Node3D
var _sludge: Array[MeshInstance3D] = []
var _clang: Array[MeshInstance3D] = []
var _rat_home: Vector3 = Vector3(0.36, 0.33, 0.33)


func _dress() -> void:
	_shoulder = Vector2(0.27, 0.44)
	_arm_rest = [Vector3(-0.1, 0.0, -0.05), Vector3(-0.45, 0.0, 0.1)]
	_pool_color = SLUDGE
	make_legs(OVERALL, BOOT, 0.09, Vector3(0.25, 0.16, 0.35))
	for leg: Node3D in _legs:
		tube(leg, BOOT, Vector3(0.0, -0.19, 0.0), 0.11, 0.112, 0.15, {}, Vector3.ZERO, 1)
		ball(leg, SLUDGE, Vector3(0.0, -0.13, 0.0), Vector3(0.22, 0.06, 0.22), {}, 0)
	tube(_torso, OVERALL, Vector3(0.0, 0.2, 0.0), 0.26, 0.32, 0.42)
	tube(_torso, SHIRT, Vector3(0.0, 0.46, 0.0), 0.2, 0.26, 0.14)
	ball(_torso, SHIRT, Vector3(0.0, 0.5, -0.01), Vector3(0.48, 0.2, 0.38))
	box(_torso, OVERALL, Vector3(0.0, 0.41, 0.24), Vector3(0.3, 0.18, 0.045), Vector3(-17.0, 0.0, 0.0), {}, 1)
	for side: float in [-1.0, 1.0]:
		box(_torso, OVERALL, Vector3(0.14 * side, 0.53, 0.17), Vector3(0.07, 0.17, 0.045), Vector3(-34.0, 0.0, -4.0 * side), {}, 1)
		ball(_torso, BUTTON, Vector3(0.11 * side, 0.45, 0.28), Vector3.ONE * 0.07, {}, 1)
	ball(_torso, SLUDGE, Vector3(-0.13, 0.12, 0.28), Vector3(0.19, 0.14, 0.07), {}, 0)
	_pipe = joint(_torso, Vector3(0.0, 0.3, 0.0))
	_pipe.rotation = Vector3(0.0, -0.75, 0.12)
	for side: float in [-1.0, 1.0]:
		tube(_pipe, PIPE, Vector3(0.0, 0.0, 0.39 * side), 0.095, 0.095, 0.28, {"dots": 18.0, "stripe": RUST}, Vector3(90.0, 0.0, 0.0))
		tube(_pipe, RUST, Vector3(0.0, 0.0, 0.54 * side), 0.125, 0.125, 0.065, {}, Vector3(90.0, 0.0, 0.0))
		tube(_pipe, BLACK, Vector3(0.0, 0.0, 0.578 * side), 0.078, 0.078, 0.012, {}, Vector3(90.0, 0.0, 0.0), 0)
		ball(_pipe, RUBBER.darkened(0.4), Vector3(0.0, 0.0, 0.265 * side), Vector3(0.28, 0.26, 0.09), {}, 0)
	_rat_home = _pipe.transform * Vector3(0.0, 0.0, 0.55)
	_rat = joint(_torso, _rat_home)
	_rat.rotation.y = -0.75
	ball(_rat, RAT, Vector3.ZERO, Vector3(0.13, 0.12, 0.15))
	ball(_rat, PINK, Vector3(0.0, -0.012, 0.085), Vector3.ONE * 0.04, {}, 0)
	for side: float in [-1.0, 1.0]:
		ball(_rat, PINK, Vector3(0.058 * side, 0.068, -0.01), Vector3(0.065, 0.075, 0.025), {}, 1)
		ball(_rat, BLACK, Vector3(0.033 * side, 0.022, 0.065), Vector3.ONE * 0.026, {}, 0)
		tube(_rat, WHITE, Vector3(0.07 * side, -0.025, 0.07), 0.003, 0.004, 0.11, {}, Vector3(0.0, 0.0, 82.0 * side), 0)
	make_arms(SHIRT, SKIN, 0.085, 0.16)
	_wrench = joint(_arms[1], Vector3(0.17, -0.29, 0.09))
	tube(_wrench, RUBBER, Vector3(0.0, 0.06, 0.0), 0.034, 0.034, 0.3)
	tube(_wrench, STEEL, Vector3(0.0, 0.27, 0.0), 0.028, 0.028, 0.14)
	box(_wrench, STEEL, Vector3(0.0, 0.38, 0.0), Vector3(0.12, 0.11, 0.075))
	box(_wrench, STEEL, Vector3(0.1, 0.45, 0.0), Vector3(0.14, 0.055, 0.075), Vector3(0.0, 0.0, 12.0))
	box(_wrench, STEEL, Vector3(0.09, 0.35, 0.0), Vector3(0.1, 0.045, 0.065), Vector3.ZERO, {}, 1)
	ball(_wrench, RUST, Vector3(-0.02, 0.38, 0.04), Vector3(0.08, 0.07, 0.02), {}, 0)
	ball(_head, SKIN, Vector3(0.0, 0.22, 0.0), Vector3(0.52, 0.48, 0.48))
	make_pair(0.18, 0.14, 0.11, 0.3, 0.2)
	ball(_head, Color(0.95, 0.42, 0.4), Vector3(0.0, 0.19, 0.28), Vector3(0.16, 0.14, 0.14))
	for side: float in [-1.0, 1.0]:
		ball(_head, BLACK, Vector3(0.12 * side, 0.095, 0.25), Vector3(0.25, 0.12, 0.11))
		ball(_head, BLACK, Vector3(0.25 * side, 0.12, 0.19), Vector3(0.12, 0.11, 0.09))
		ball(_head, SKIN.darkened(0.18), Vector3(0.26 * side, 0.24, -0.02), Vector3(0.09, 0.14, 0.09))
		ball(_head, BLACK, Vector3(0.19 * side, 0.34, -0.1), Vector3(0.17, 0.2, 0.25), {}, 1)
	ball(_head, BLACK, Vector3(0.0, 0.025, 0.22), Vector3(0.11, 0.045, 0.05), {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.43, -0.01))
	_hat.rotation = Vector3(-0.07, 0.0, 0.05)
	ball(_hat, CAP, Vector3(0.0, 0.05, -0.02), Vector3(0.58, 0.26, 0.54))
	tube(_hat, CAP.darkened(0.3), Vector3(0.0, -0.025, 0.0), 0.25, 0.255, 0.065)
	ball(_hat, CAP.darkened(0.2), Vector3(0.0, -0.025, 0.28), Vector3(0.34, 0.045, 0.24))
	ball(_hat, WHITE, Vector3(0.0, 0.07, 0.235), Vector3(0.12, 0.12, 0.045), {}, 1)
	_plunger = joint(_hat, Vector3(-0.06, 0.15, -0.03))
	_plunger.rotation = Vector3(-0.12, 0.0, 0.26)
	ball(_plunger, RUBBER, Vector3(0.0, 0.02, 0.0), Vector3(0.28, 0.17, 0.28))
	tube(_plunger, RUBBER.darkened(0.25), Vector3(0.0, -0.025, 0.0), 0.145, 0.155, 0.04, {}, Vector3.ZERO, 1)
	tube(_plunger, WOOD, Vector3(0.0, 0.23, 0.0), 0.026, 0.026, 0.3)
	ball(_plunger, WOOD, Vector3(0.0, 0.39, 0.0), Vector3.ONE * 0.075)
	_sludge = swarm(6, SLUDGE, 0.045)
	_clang = swarm(6, BUTTON, 0.05, {"glow": 1.0})


func _reset(_anim: String, _t: float, _time: float) -> void:
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.0)
	_rat.position = _rat_home
	_rat.scale = Vector3.ONE
	_rat.visible = true
	hide_all(_clang)


func _act(anim: String, t: float, time: float) -> void:
	var peek: float = window(fmod(t + 0.2, 1.0), 0.2, 0.55, 0.14)
	var forward: Vector3 = _pipe.transform.basis.z
	_rat.position = _rat_home + forward * (-0.11 + peek * 0.13)
	_rat.rotation.y = -0.75 + sin(t * TAU * 4.0) * 0.4 * peek
	_plunger.rotation = Vector3(-0.12 + sin(t * TAU * 2.0) * 0.06, 0.0, 0.26 + sin(t * TAU) * 0.08)
	upright(_wrench, 1, 0.15, -0.3)
	if anim == "knock":
		_knock(t)
	elif anim == "walk":
		_arms[1].rotation = Vector3(-0.5 + sin(t * TAU) * 0.45, 0.0, 0.14)
		upright(_wrench, 1, sin(t * TAU) * 0.45, -0.35)
		_plunger.rotation.x = -0.12 - absf(cos(t * TAU)) * 0.2
	elif anim == "dash":
		upright(_wrench, 1, swell(t, 0.22, 0.77) * 1.4, -0.3)
		_plunger.rotation.x = -swell(t, 0.22, 0.85) * 0.9
	elif anim == "hurt":
		upright(_wrench, 1, 0.0, -0.3 - (1.0 - ease_out(t)) * 1.8)
		_plunger.rotation = Vector3(sin(t * 28.0) * (1.0 - t) * 0.8, 0.0, 0.26 + sin(t * 22.0) * (1.0 - t))
		_rat.position = _rat_home + forward * (swell(t, 0.0, 0.7) * 0.35)
		spray(_sludge, _body.position + Vector3(0.3, 0.7, 0.4), 1.0, t * 1.4, 0.07)
	elif anim == "death":
		upright(_wrench, 1, ease_out(time / 0.8) * 1.5, -0.7)
		var run: float = clampf((time - 1.3) / 1.0, 0.0, 1.0)
		_rat.position = _rat_home + forward * (0.02 + run * 0.7) + Vector3(0.0, sin(run * PI) * 0.35 + absf(sin(run * 20.0)) * 0.04, 0.0)
		_rat.scale = Vector3.ONE * (1.0 + run * 0.15)
		for i: int in _sludge.size():
			var life: float = fmod(time * 2.0 + i * 0.17, 1.0)
			_sludge[i].visible = time > 1.0 and time < 2.4
			_sludge[i].position = Vector3(0.35 + sin(i * 2.4) * life * 0.2, 0.35 + sin(life * PI) * 0.45, -0.75 + cos(i * 1.9) * life * 0.3)
			_sludge[i].scale = Vector3.ONE * 0.075 * (1.0 - life)
	if anim != "death" and anim != "hurt":
		var low: Vector3 = _body.position + Vector3(0.0, 0.63, 0.0)
		drips(_sludge, [low + Vector3(-0.37, 0.0, -0.4), low + Vector3(0.37, 0.0, 0.42), _body.position + Vector3(-0.17, 0.4, 0.3)], 0.45, t, 0.045)
		if anim == "dash":
			hide_all(_sludge)


func _knock(t: float) -> void:
	var live: float = window(t, 0.04, 0.6, 0.12)
	var beat: float = fmod(t * 6.0, 1.0)
	var raise: float = swell(beat, 0.0, 0.75) * live
	_arms[1].rotation = _arm_rest[1].lerp(Vector3(-1.0 - raise * 0.75, -0.55, -0.15), live)
	_arms[1].position = Vector3(_shoulder.x, _shoulder.y, 0.1 * live)
	upright(_wrench, 1, 0.15 + (1.5 - raise * 1.5) * live, -0.3 - 0.6 * live)
	_head.rotation = Vector3(0.18 * live, 0.35 * live, 0.12 * live)
	look(_eyes, 0.0, false, Vector2(0.8 * live, -0.9 * live))
	var strike: float = (1.0 - ease_out(beat / 0.28)) * gate(0.15, t) * (1.0 - gate(0.62, t))
	_torso.rotation.z += sin(t * 130.0) * 0.045 * strike
	_pipe.scale = Vector3.ONE * (1.0 + strike * 0.07)
	for i: int in _clang.size():
		var angle: float = TAU * i / _clang.size()
		var tip: Vector3 = _torso.transform * (_rat_home + _pipe.transform.basis.z * 0.02)
		_clang[i].visible = strike > 0.2
		_clang[i].position = tip + Vector3(cos(angle) * (0.14 + (1.0 - strike) * 0.2), sin(angle) * (0.14 + (1.0 - strike) * 0.2), 0.08)
		_clang[i].scale = Vector3(0.1, 0.028, 0.028) * strike
		_clang[i].rotation = Vector3(0.0, 0.0, angle)
	var out: float = window(t, 0.66, 0.9, 0.08)
	if out > 0.0:
		_rat.position = _rat_home + _pipe.transform.basis.z * (0.02 + out * 0.17)
		_rat.rotation.y = -0.75 + sin(t * TAU * 5.0) * 0.8
		_head.rotation = Vector3(0.25 * out, 0.55 * out, 0.15 * out)
