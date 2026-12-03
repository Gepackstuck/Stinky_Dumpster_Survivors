extends "res://scripts/actors3d/humanoid.gd"

const PLASTIC: Color = Color(0.9, 0.9, 0.9)
const SUIT: Color = Color(0.55, 0.56, 0.62)
const PANTS: Color = Color(0.34, 0.34, 0.4)
const SHOE: Color = Color(0.08, 0.07, 0.09)
const TIE: Color = Color(1.0, 0.04, 0.14)
const PAPER: Color = Color(0.96, 0.96, 0.93)
const MARK: Color = Color(1.0, 0.92, 0.05)
const OIL: Color = Color(0.07, 0.05, 0.09)
const KEY: Color = Color(0.9, 0.7, 0.15)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.0},
	{"id": "walk", "title": "ИДЁТ", "length": 1.0},
	{"id": "attack", "title": "ХВАТАЕТ", "length": 1.1},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.2},
]

var _mark: Node3D
var _key: Node3D
var _drips: Array[MeshInstance3D] = []
var _parts: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.0
	_hip = 0.36
	_spread = 0.12
	_shoulder = Vector2(0.24, 0.43)
	_arm_rest = [Vector3(-1.45, 0.0, 0.34), Vector3(-1.45, 0.0, -0.34)]
	_pool_color = OIL
	_blink_every = 9.0
	make_legs(PANTS, SHOE, 0.068, Vector3(0.19, 0.12, 0.3))
	tube(_torso, SUIT, Vector3(0.0, 0.25, 0.0), 0.2, 0.27, 0.52)
	box(_torso, SUIT, Vector3(0.0, 0.45, 0.0), Vector3(0.5, 0.16, 0.32))
	box(_torso, PAPER, Vector3(0.0, 0.42, 0.215), Vector3(0.14, 0.2, 0.04), Vector3(-9.0, 0.0, 0.0), {}, 1)
	box(_torso, TIE, Vector3(0.0, 0.32, 0.26), Vector3(0.07, 0.3, 0.03), Vector3(-9.0, 0.0, 0.0), {}, 1)
	make_arms(SUIT, PLASTIC, 0.065, 0.13)
	box(_arms[1], PAPER, Vector3(0.17, -0.36, 0.1), Vector3(0.16, 0.2, 0.02), Vector3(0.0, 0.0, 12.0))
	ball(_head, PLASTIC, Vector3(0.0, 0.25, 0.0), Vector3(0.46, 0.52, 0.42))
	_eyes = [eye(_head, Vector3(-0.09, 0.3, 0.18), 0.1), eye(_head, Vector3(0.095, 0.3, 0.18), 0.1)]
	box(_head, PAPER, Vector3(0.0, 0.14, 0.205), Vector3(0.24, 0.09, 0.02), Vector3(8.0, 0.0, -4.0), {}, 1)
	for i: int in 5:
		var x: float = -0.08 + i * 0.04
		box(_head, OIL, Vector3(x, 0.125 + x * x * 5.0, 0.222), Vector3(0.05, 0.018, 0.008), Vector3(8.0, 0.0, x * 380.0), {}, 0)
	for entry: Array in [[Vector3(0.12, 0.42, 0.14), 38.0], [Vector3(0.15, 0.37, 0.15), -24.0], [Vector3(-0.17, 0.2, 0.13), 15.0]]:
		box(_head, OIL, entry[0], Vector3(0.016, 0.1, 0.012), Vector3(0.0, 0.0, entry[1]), {}, 0)
	_key = joint(_torso, Vector3(0.0, 0.33, -0.3))
	tube(_key, KEY, Vector3(0.0, 0.0, 0.04), 0.03, 0.03, 0.14, {}, Vector3(90.0, 0.0, 0.0))
	for side: float in [-1.0, 1.0]:
		var loop: TorusMesh = TorusMesh.new()
		loop.inner_radius = 0.035
		loop.outer_radius = 0.085
		part(_key, loop, paint(KEY), Vector3(0.095 * side, 0.0, -0.05), Vector3.ONE, Vector3(90.0, 0.0, 0.0))
	_mark = joint(self, Vector3(0.0, 1.62, 0.0))
	box(_mark, MARK, Vector3(0.0, 0.06, 0.0), Vector3(0.09, 0.22, 0.07), Vector3.ZERO, {"glow": 0.8})
	box(_mark, MARK, Vector3(0.0, -0.12, 0.0), Vector3(0.09, 0.08, 0.07), Vector3.ZERO, {"glow": 0.8})
	_drips = swarm(3, OIL, 0.04)
	_parts = swarm(8, PLASTIC, 0.09)


func _reset(_anim: String, _t: float, _time: float) -> void:
	_mark.visible = true
	_mark.scale = Vector3.ONE
	_mark.position = Vector3(0.0, 1.62, 0.0)
	hide_all(_parts)


func _act(anim: String, t: float, time: float) -> void:
	_key.rotation.z = floor(t * 8.0) * PI * 0.25
	_mark.position.y = 1.62 + sin(t * TAU * 2.0) * 0.05
	_mark.rotation.y = sin(t * TAU) * 0.5
	if anim == "walk":
		var step: float = floor(t * 8.0) / 8.0
		var swing: float = sin(step * TAU)
		_body.position = Vector3(0.0, absf(cos(step * TAU)) * 0.04, 0.0)
		_body.rotation.z = -swing * 0.12
		_torso.rotation = Vector3(0.0, swing * 0.1, 0.0)
		_head.rotation = Vector3(0.0, 0.0, 0.18 * signf(swing))
		for i: int in _arms.size():
			_arms[i].rotation = _arm_rest[i] + Vector3(swing * side_of(i) * 0.12, 0.0, 0.0)
		for i: int in _legs.size():
			_legs[i].rotation.x = swing * side_of(i) * 0.6
	elif anim == "idle":
		_head.rotation = Vector3(0.0, 0.0, 0.25 * (gate(0.5, t) - gate(0.8, t)))
	elif anim == "attack":
		var phase: Vector2 = Vector2(ease_out(t / 0.45) * (1.0 - gate(0.45, t)), swell(t, 0.45, 1.0))
		_body.position.z = -phase.x * 0.15 + phase.y * 0.35
		_torso.rotation.x = -phase.x * 0.25 + phase.y * 0.45
		for i: int in _arms.size():
			_arms[i].rotation = _arm_rest[i] + Vector3(-phase.x * 0.7 + phase.y * 0.35, 0.0, side_of(i) * (phase.x * 0.9 - phase.y * 0.5))
		_head.rotation.z = phase.y * 0.5
		_mark.scale = Vector3.ONE * (1.0 + phase.y * 0.6)
	elif anim == "hurt":
		_head.rotation.y = t * 11.0 * (1.0 - t)
		spray(_parts, Vector3(0.0, 0.95, 0.2), 0.8, t * 1.4, 0.065)
		_mark.position.y += swell(t, 0.0, 0.7) * 0.3
	elif anim == "death":
		var off: float = clampf((time - 0.35) / 0.9, 0.0, 1.0)
		_head.position = _neck + Vector3(off * 0.15, off * 0.25 * (1.0 - off) * 4.0, off * 0.2)
		_head.rotation = Vector3(off * 5.0, off * 8.0, 0.0)
		_mark.position.y = lerpf(1.62, 0.08, ease_out((time - 0.6) / 0.5))
		_mark.rotation.z = ease_out((time - 0.6) / 0.5) * 1.5
		_mark.position.x = ease_out(time / 0.9) * 0.5
		spray(_parts, Vector3(0.0, 0.6, -0.3), 1.0, (time - 0.3) / 1.0, 0.08)
	if anim != "death":
		drips(_drips, [_body.position + Vector3(0.14, 1.25, 0.18), _body.position + Vector3(-0.17, 1.02, 0.15)], 0.5, t, 0.032)
	else:
		hide_all(_drips)
