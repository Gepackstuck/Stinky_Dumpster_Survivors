extends "res://scripts/actors3d/humanoid.gd"

const BODY: Color = Color(0.57, 0.57, 0.64)
const WING: Color = Color(0.35, 0.35, 0.44)
const NECK: Color = Color(0.58, 0.12, 0.86)
const SHEEN: Color = Color(0.12, 0.85, 0.35)
const BEAK: Color = Color(1.0, 0.9, 0.05)
const FOOT: Color = Color(1.0, 0.08, 0.82)
const HAT: Color = Color(0.08, 0.07, 0.11)
const BAND: Color = Color(1.0, 0.03, 0.14)
const GOLD: Color = Color(1.0, 0.8, 0.08)
const CIGAR: Color = Color(0.5, 0.27, 0.08)
const BLADE: Color = Color(0.76, 0.8, 0.9)
const SPLAT: Color = Color(0.95, 0.96, 0.92)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ВАЖНО ЛЕТИТ", "length": 0.9},
	{"id": "dive", "title": "ПИКИРУЕТ", "length": 1.1, "turn": 38.0},
	{"id": "bomb", "title": "БОМБИТ", "length": 1.4},
	{"id": "feathers", "title": "МЕЧЕТ ПЕРЬЯ", "length": 1.1, "turn": 14.0},
	{"id": "rage", "title": "ЯРОСТЬ", "length": 0.8},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _wings: Array[Node3D] = []
var _tail: Node3D
var _beak: Node3D
var _ember: MeshInstance3D
var _bombs: Array[Node3D] = []
var _bomb_homes: Array[Vector3] = []
var _knives: Array[Node3D] = []
var _splats: Array[MeshInstance3D] = []
var _smoke: Array[MeshInstance3D] = []
var _feathers: Array[MeshInstance3D] = []
var _steam: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.0
	_hip = 0.36
	_spread = 0.2
	_shoulder = Vector2(0.4, 0.5)
	_neck = Vector3(0.0, 0.68, 0.12)
	_pool_color = Color(0.55, 0.02, 0.08)
	for i: int in 2:
		var side: float = side_of(i)
		var leg: Node3D = joint(_body, Vector3(_spread * side, _hip, 0.0))
		capsule(leg, FOOT, Vector3(0.0, -0.16, 0.0), 0.055, 0.34)
		for toe: int in 3:
			var angle: float = (toe - 1) * 0.55
			capsule(leg, FOOT, Vector3(sin(angle) * 0.13, -0.32, cos(angle) * 0.13), 0.042, 0.27, {}, Vector3(90.0, rad_to_deg(angle), 0.0))
		var ring: TorusMesh = TorusMesh.new()
		ring.inner_radius = 0.048
		ring.outer_radius = 0.085
		part(leg, ring, paint(GOLD, {"glow": 0.35}, 1), Vector3(0.0, -0.2, 0.0))
		_legs.append(leg)
	ball(_torso, BODY, Vector3(0.0, 0.34, -0.03), Vector3(0.82, 0.74, 0.82), {"dots": 11.0, "stripe": WING})
	ball(_torso, NECK, Vector3(0.0, 0.62, 0.11), Vector3(0.56, 0.2, 0.52))
	ball(_torso, SHEEN, Vector3(0.0, 0.69, 0.14), Vector3(0.47, 0.15, 0.44), {}, 1)
	for i: int in 4:
		var angle: float = -0.75 + i * 0.5
		var bomb: Node3D = joint(_torso, Vector3(sin(angle) * 0.41, 0.2 - cos(angle) * 0.03, cos(angle) * 0.38))
		capsule(bomb, SPLAT, Vector3.ZERO, 0.055, 0.17)
		tube(bomb, HAT, Vector3(0.0, 0.1, 0.0), 0.012, 0.012, 0.06, {}, Vector3.ZERO, 0)
		_bombs.append(bomb)
		_bomb_homes.append(bomb.position)
	tube(_torso, CIGAR, Vector3(0.0, 0.2, -0.03), 0.405, 0.415, 0.045, {}, Vector3.ZERO, 0)
	_tail = joint(_torso, Vector3(0.0, 0.26, -0.4))
	for i: int in 5:
		var spread: float = (i - 2.0) * 0.28
		capsule(_tail, WING if i % 2 == 0 else BODY, Vector3(sin(spread) * 0.2, -0.015 * absf(i - 2.0), -cos(spread) * 0.19), 0.065, 0.44, {}, Vector3(90.0, -rad_to_deg(spread), 0.0))
	for i: int in 2:
		var side: float = side_of(i)
		var wing: Node3D = joint(_torso, Vector3(_shoulder.x * side, _shoulder.y, -0.02))
		ball(wing, WING, Vector3(0.24 * side, -0.07, -0.03), Vector3(0.54, 0.3, 0.2))
		for stripe: int in 2:
			box(wing, BODY.lightened(0.3), Vector3(0.28 * side, -0.05 - stripe * 0.09, 0.075), Vector3(0.36, 0.028, 0.03), Vector3(0.0, 0.0, -14.0 * side), {}, 0)
		for blade: int in 5:
			var knife: Node3D = joint(wing, Vector3((0.14 + blade * 0.1) * side, -0.17 - sin(blade * 0.6) * 0.02, -0.03))
			knife.rotation.z = side * (0.12 + blade * 0.2)
			box(knife, BLADE, Vector3(0.0, -0.11, 0.0), Vector3(0.07, 0.22, 0.03), Vector3.ZERO, {"glow": 0.15}, 1)
			tube(knife, BLADE, Vector3(0.0, -0.27, 0.0), 0.04, 0.0, 0.1, {"glow": 0.15}, Vector3.ZERO, 1)
		_wings.append(wing)
		_arms.append(wing)
	ball(_head, BODY, Vector3(0.0, 0.18, 0.0), Vector3(0.46, 0.45, 0.43), {"dots": 13.0, "stripe": WING})
	_eyes = [eye(_head, Vector3(-0.12, 0.2, 0.17), 0.18), eye(_head, Vector3(0.13, 0.2, 0.175), 0.15)]
	var left: MeshInstance3D = _eyes[0]["pupil"]
	left.material_override = paint(BAND, {"glow": 0.8}, 0)
	var glass: MeshInstance3D = _eyes[1]["open"].get_child(0)
	glass.material_override = paint(BEAK, {"glow": 0.6})
	var rim: TorusMesh = TorusMesh.new()
	rim.inner_radius = 0.082
	rim.outer_radius = 0.108
	part(_head, rim, paint(GOLD, {"glow": 0.4}, 1), Vector3(0.13, 0.2, 0.245), Vector3.ONE, Vector3(90.0, 0.0, 0.0))
	capsule(_head, GOLD, Vector3(0.22, 0.04, 0.23), 0.008, 0.2, {}, Vector3(0.0, 0.0, 17.0))
	for side: float in [-1.0, 1.0]:
		box(_head, HAT, Vector3(0.12 * side, 0.315, 0.2), Vector3(0.15, 0.036, 0.045), Vector3(0.0, 0.0, 21.0 * side), {}, 0)
	_beak = joint(_head, Vector3(0.0, 0.08, 0.21))
	tube(_beak, BEAK, Vector3(0.0, 0.015, 0.1), 0.0, 0.085, 0.22, {}, Vector3(97.0, 0.0, 0.0))
	tube(_beak, BEAK.darkened(0.3), Vector3(0.0, -0.05, 0.07), 0.0, 0.056, 0.15, {}, Vector3(87.0, 0.0, 0.0))
	var smoke_butt: Node3D = joint(_beak, Vector3(0.07, -0.025, 0.09))
	tube(smoke_butt, CIGAR, Vector3(0.12, 0.0, 0.05), 0.036, 0.036, 0.24, {}, Vector3(0.0, -24.0, 90.0), 1)
	_ember = ball(smoke_butt, BAND, Vector3(0.24, 0.0, 0.105), Vector3.ONE * 0.075, {"glow": 1.0}, 0)
	_hat = joint(_head, Vector3(0.0, 0.4, -0.02))
	_hat.rotation = Vector3(-0.06, 0.0, -0.08)
	tube(_hat, HAT, Vector3.ZERO, 0.29, 0.29, 0.035)
	tube(_hat, HAT, Vector3(0.0, 0.08, 0.0), 0.18, 0.19, 0.14)
	ball(_hat, HAT, Vector3(0.0, 0.15, 0.0), Vector3(0.36, 0.18, 0.36), {}, 1)
	tube(_hat, BAND, Vector3(0.0, 0.045, 0.0), 0.196, 0.196, 0.05, {}, Vector3.ZERO, 0)
	for i: int in 9:
		var knife: Node3D = joint(self, Vector3.ZERO)
		tube(knife, BLADE, Vector3(0.0, 0.0, 0.12), 0.0, 0.05, 0.14, {"glow": 0.4}, Vector3(90.0, 0.0, 0.0), 1)
		box(knife, WING, Vector3(0.0, 0.0, -0.05), Vector3(0.09, 0.022, 0.22), Vector3.ZERO, {}, 1)
		_knives.append(knife)
	_splats = swarm(12, SPLAT, 0.11)
	_smoke = swarm(4, Color(0.78, 0.76, 0.84), 0.08)
	_feathers = swarm(10, BODY, 0.1)
	_steam = swarm(8, WHITE, 0.1)


func _reset(_anim: String, _t: float, _time: float) -> void:
	_beak.rotation = Vector3.ZERO
	_tail.rotation = Vector3(0.22, 0.0, 0.0)
	for i: int in _bombs.size():
		_bombs[i].visible = true
		_bombs[i].position = _bomb_homes[i]
		_bombs[i].rotation = Vector3.ZERO
	for knife: Node3D in _knives:
		knife.visible = false
	hide_all(_splats)
	hide_all(_feathers)
	hide_all(_steam)


func _beat(angle: float, fold: float = 0.0) -> void:
	for i: int in _wings.size():
		var side: float = side_of(i)
		_wings[i].rotation = Vector3(0.0, side * fold, side * angle)


func _hover(t: float, speed: float, height: float) -> void:
	_body.position = Vector3(0.0, height + sin(t * TAU * speed) * 0.07, 0.0)
	_beat(sin(t * TAU * speed + 1.2) * 0.55 + 0.15)
	for leg: Node3D in _legs:
		leg.rotation = Vector3(0.45, 0.0, 0.0)


func _act(anim: String, t: float, time: float) -> void:
	if anim == "walk":
		_body.rotation = Vector3(0.1, 0.0, 0.0)
		_torso.rotation = Vector3.ZERO
		_head.rotation = Vector3(0.0, sin(t * TAU) * 0.18, 0.0)
		_hover(t, 1.0, 0.24)
	elif anim == "dive":
		var rise: float = ease_out(t / 0.4) * (1.0 - gate(0.45, t))
		var plunge: float = swell(t, 0.45, 0.98)
		_hover(t, 3.0, 0.24)
		_body.position = Vector3(0.0, 0.24 + rise * 0.45 - plunge * 0.18, -rise * 0.25 + plunge * 0.45)
		_body.rotation.x = -rise * 0.4 + plunge * 0.8
		if plunge > 0.0:
			_beat(0.55, plunge * 0.9)
		_beak.rotation.x = -plunge * 0.2
		spray(_feathers, Vector3(0.0, 0.8, -0.5), 0.7, (t - 0.45) / 0.55, 0.09)
	elif anim == "bomb":
		_hover(t, 2.0, 0.5)
		_body.rotation.x = -0.15
		_head.rotation.x = 0.35
		look(_eyes, 0.35, false, Vector2(0.0, -1.0))
		for i: int in _bombs.size():
			var own: float = clampf((t - 0.18 - i * 0.12) / 0.34, 0.0, 1.0)
			if own > 0.0:
				var target: Vector3 = Vector3((i - 1.5) * 0.55, 0.08, 0.35 + absf(i - 1.5) * 0.12)
				var local: Vector3 = _torso.global_transform.affine_inverse() * (global_transform * target)
				_bombs[i].position = _bomb_homes[i].lerp(local, own * own)
				_bombs[i].visible = own < 1.0 or t > 0.95
				var burst: float = clampf((t - 0.52 - i * 0.12) / 0.25, 0.0, 1.0)
				for k: int in 3:
					var piece: MeshInstance3D = _splats[i * 3 + k]
					piece.visible = burst > 0.0 and burst < 1.0
					piece.position = target + Vector3(cos(k * 2.1) * burst * 0.35, sin(burst * PI) * 0.22, sin(k * 2.1) * burst * 0.3)
					piece.scale = Vector3.ONE * 0.16 * (1.0 - burst * 0.5)
	elif anim == "feathers":
		var wind: float = ease_out(t / 0.45) * (1.0 - gate(0.5, t))
		var fling: float = (1.0 - ease_out((t - 0.68) / 0.3)) * gate(0.5, t)
		_beat(wind * 0.85 + fling * 0.15, wind * 0.75 - fling * 1.15)
		_torso.rotation.x = -wind * 0.2 + fling * 0.2
		_body.position.z = -fling * 0.18
		_beak.rotation.x = -fling * 0.25
		var flight: float = (t - 0.52) / 0.44
		for i: int in _knives.size():
			var angle: float = (i - 4) * 0.19
			_knives[i].visible = flight > 0.0 and flight < 1.0
			_knives[i].position = Vector3(sin(angle) * (0.3 + flight * 1.6), 0.8, cos(angle) * (0.3 + flight * 1.5))
			_knives[i].rotation = Vector3(0.0, angle, flight * 9.0)
	elif anim == "rage":
		_hover(t, 3.0, 0.3)
		_body.position.x = sin(t * TAU * 7.0) * 0.035
		_beak.rotation.x = -0.35 - sin(t * TAU * 4.0) * 0.12
		_head.scale = Vector3.ONE * 1.1
		for entry: Dictionary in _eyes:
			var open: Node3D = entry["open"]
			open.scale = Vector3.ONE * 1.15
		fume(_steam, Vector3(0.0, 1.55, 0.2), 0.36, t)
	elif anim == "hurt":
		var hit: float = 1.0 - ease_out(t)
		_beat(1.1 * hit + sin(t * TAU * 5.0) * 0.4 * hit)
		_beak.rotation.x = -hit * 0.35
		spray(_feathers, Vector3(0.0, 0.85, 0.0), 1.2, t * 1.3, 0.11)
	elif anim == "death":
		_beat(0.9 * clampf(time / 0.3, 0.0, 1.0) - ease_out((time - 0.8) / 0.4) * 1.5)
		for i: int in _legs.size():
			_legs[i].rotation.x = -ease_out(time / 0.9) * 0.55 + sin(time * 26.0 + i) * 0.22 * clampf(2.0 - time, 0.0, 1.0)
		for i: int in _feathers.size():
			var own: float = clampf((time - 0.15) / 2.3, 0.0, 1.0)
			_feathers[i].visible = own > 0.0
			var angle: float = TAU * i / _feathers.size()
			_feathers[i].position = Vector3(cos(angle) * ease_out(own * 2.0) * 1.0 + sin(own * 12.0 + i) * 0.09, maxf(0.85 + sin(minf(own * 2.5, 1.0) * PI) * 0.65 - own * own * 1.1, 0.03), -0.3 + sin(angle) * ease_out(own * 2.0) * 0.75)
			_feathers[i].rotation = Vector3(0.0, angle + own * 5.0, 0.5 * (1.0 - own))
		spray(_splats, Vector3(0.0, 0.3, -0.5), 1.1, (time - 0.9) / 0.9, 0.15)
	for i: int in _feathers.size():
		_feathers[i].scale = Vector3(0.065, 0.03, 0.2)
	_ember.scale = Vector3.ONE * (0.07 + 0.025 * sin(t * TAU * 3.0))
	puffs(_smoke, _body.position + Vector3(0.4, 0.98, 0.62), 0.45, 0.09, t)
	if anim == "dive" or anim == "death":
		hide_all(_smoke)
