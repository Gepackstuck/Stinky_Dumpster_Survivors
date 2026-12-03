extends "res://scripts/actors3d/humanoid.gd"

const BAG: Color = Color(0.17, 0.16, 0.21)
const BAG_LIGHT: Color = Color(0.28, 0.27, 0.34)
const BIN: Color = Color(0.47, 0.55, 0.72)
const BIN_DARK: Color = Color(0.3, 0.35, 0.5)
const EYE: Color = Color(1.0, 0.92, 0.05)
const WOOD: Color = Color(0.48, 0.26, 0.07)
const PIPE: Color = Color(0.57, 0.57, 0.64)
const SLUDGE: Color = Color(0.45, 0.26, 0.05)
const BONE: Color = Color(0.93, 0.9, 0.78)
const PINK: Color = Color(1.0, 0.08, 0.82)
const RAT: Color = Color(0.5, 0.47, 0.52)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ТОПАЕТ", "length": 1.3},
	{"id": "throw", "title": "КИДАЕТ МЕШОК", "length": 1.3, "turn": 14.0},
	{"id": "pound", "title": "БЬЁТ ПО ЗЕМЛЕ", "length": 1.4},
	{"id": "summon", "title": "ЗОВЁТ ПОДМОГУ", "length": 1.4},
	{"id": "rage", "title": "ЯРОСТЬ", "length": 1.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "РАЗВАЛИВАЕТСЯ", "length": 3.0},
]

var _jaw: Node3D
var _elbows: Array[Node3D] = []
var _lamps: Array[MeshInstance3D] = []
var _sack: Node3D
var _rats: Array[Node3D] = []
var _ring: MeshInstance3D
var _debris: Array[MeshInstance3D] = []
var _sludge: Array[MeshInstance3D] = []
var _flies: Array[MeshInstance3D] = []
var _steam: Array[MeshInstance3D] = []


func _dress() -> void:
	_stoop = 0.08
	_hip = 0.4
	_spread = 0.21
	_shoulder = Vector2(0.45, 0.56)
	_neck = Vector3(0.0, 0.72, 0.04)
	_arm_rest = [Vector3(0.0, 0.0, -0.08), Vector3(0.0, 0.0, 0.08)]
	_pool_color = SLUDGE
	_blink_every = 3.0
	make_legs(PIPE, PIPE.darkened(0.3), 0.12, Vector3(0.32, 0.2, 0.42))
	ball(_torso, BAG, Vector3(0.0, 0.34, 0.0), Vector3(0.86, 0.74, 0.66))
	for entry: Array in [[Vector3(-0.27, 0.5, 0.14), 0.36], [Vector3(0.3, 0.2, 0.12), 0.38], [Vector3(0.2, 0.55, -0.18), 0.34], [Vector3(-0.28, 0.17, -0.2), 0.36], [Vector3(0.0, 0.07, 0.17), 0.4]]:
		ball(_torso, BAG_LIGHT, entry[0], Vector3.ONE * entry[1])
		tube(_torso, BAG_LIGHT, entry[0] + Vector3(0.0, entry[1] * 0.52, 0.0), 0.04, 0.015, 0.08, {}, Vector3(0.0, 0.0, entry[0].x * -60.0), 1)
	ball(_torso, SLUDGE, Vector3(-0.17, 0.27, 0.32), Vector3(0.2, 0.17, 0.08), {}, 0)
	var chain: Node3D = joint(_torso, Vector3(0.0, 0.5, 0.36))
	capsule(chain, BONE, Vector3.ZERO, 0.018, 0.42, {}, Vector3(0.0, 0.0, 90.0))
	for i: int in 6:
		capsule(chain, BONE, Vector3(-0.15 + i * 0.06, -0.015, 0.012), 0.013, 0.13 - absf(i - 2.5) * 0.015)
	ball(chain, BONE, Vector3(0.24, 0.0, 0.0), Vector3(0.12, 0.1, 0.05), {}, 1)
	ball(_torso, PINK, Vector3(-0.38, 0.12, 0.17), Vector3.ONE * 0.1, {}, 1)
	for i: int in 2:
		var side: float = side_of(i)
		var arm: Node3D = joint(_torso, Vector3(_shoulder.x * side, _shoulder.y, 0.0))
		ball(arm, BAG, Vector3(0.02 * side, 0.0, 0.0), Vector3.ONE * 0.31)
		var elbow: Node3D = joint(arm, Vector3(0.22 * side, -0.27, 0.0))
		if side < 0.0:
			box(arm, WOOD, Vector3(0.12 * side, -0.14, 0.0), Vector3(0.14, 0.38, 0.14), Vector3(0.0, 0.0, 38.0 * side))
			box(elbow, WOOD, Vector3(0.03 * side, -0.16, 0.03), Vector3(0.19, 0.34, 0.18), Vector3(-10.0, 0.0, 8.0 * side))
			box(elbow, WOOD.darkened(0.3), Vector3(0.06 * side, -0.38, 0.07), Vector3(0.28, 0.2, 0.26), Vector3(0.0, 18.0, 0.0))
			for nail: int in 3:
				tube(elbow, PIPE, Vector3(0.06 * side + (nail - 1) * 0.08, -0.38, 0.23), 0.0, 0.022, 0.1, {}, Vector3(90.0, 0.0, 0.0), 1)
		else:
			capsule(arm, PIPE, Vector3(0.12 * side, -0.14, 0.0), 0.075, 0.38, {}, Vector3(0.0, 0.0, 38.0 * side))
			ball(elbow, PIPE.darkened(0.25), Vector3.ZERO, Vector3.ONE * 0.21, {}, 1)
			tube(elbow, PIPE, Vector3(0.035 * side, -0.17, 0.03), 0.09, 0.1, 0.34, {}, Vector3(-10.0, 0.0, 8.0 * side))
			ball(elbow, BAG_LIGHT, Vector3(0.065 * side, -0.38, 0.07), Vector3(0.3, 0.27, 0.28))
		_arms.append(arm)
		_elbows.append(elbow)
	box(_head, BIN, Vector3(0.0, 0.23, 0.0), Vector3(0.52, 0.44, 0.44))
	for side: float in [-1.0, 1.0]:
		box(_head, BIN_DARK, Vector3(0.12 * side, 0.29, 0.222), Vector3(0.17, 0.15, 0.02), Vector3(0.0, 0.0, 14.0 * side), {}, 1)
		_lamps.append(ball(_head, EYE, Vector3(0.12 * side, 0.28, 0.23), Vector3(0.12 if side < 0.0 else 0.095, 0.12 if side < 0.0 else 0.095, 0.06), {"glow": 1.0}, 0))
		for rib: int in 2:
			box(_head, BIN_DARK, Vector3(0.265 * side, 0.23, -0.08 + rib * 0.16), Vector3(0.015, 0.36, 0.035), Vector3.ZERO, {}, 0)
	_jaw = joint(_head, Vector3(0.0, 0.08, 0.21))
	box(_jaw, BLACK, Vector3(0.0, 0.0, 0.015), Vector3(0.32, 0.09, 0.03), Vector3.ZERO, {}, 0)
	for i: int in 5:
		box(_jaw, BIN, Vector3(-0.12 + i * 0.06, 0.025 if i % 2 == 0 else -0.025, 0.036), Vector3(0.03, 0.045, 0.012), Vector3.ZERO, {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.49, -0.02))
	_hat.rotation = Vector3(-0.1, 0.0, 0.13)
	box(_hat, PIPE, Vector3.ZERO, Vector3(0.62, 0.09, 0.54))
	box(_hat, BIN_DARK, Vector3(0.0, 0.07, 0.0), Vector3(0.19, 0.05, 0.08), Vector3.ZERO, {}, 1)
	_sack = joint(_elbows[1], Vector3(0.1, -0.56, 0.1))
	ball(_sack, BAG_LIGHT, Vector3.ZERO, Vector3(0.38, 0.35, 0.36))
	tube(_sack, BAG_LIGHT, Vector3(0.0, 0.2, 0.0), 0.075, 0.03, 0.12)
	ball(_sack, SLUDGE, Vector3(0.08, -0.07, 0.15), Vector3(0.12, 0.1, 0.06), {}, 0)
	for entry: Vector3 in [Vector3(-0.38, 0.72, 0.05), Vector3(0.18, 0.28, 0.42)]:
		var rat: Node3D = joint(_torso, entry)
		ball(rat, RAT, Vector3.ZERO, Vector3(0.14, 0.13, 0.15))
		ball(rat, PINK, Vector3(0.0, -0.015, 0.08), Vector3.ONE * 0.04, {}, 0)
		for side: float in [-1.0, 1.0]:
			ball(rat, PINK, Vector3(0.06 * side, 0.07, 0.0), Vector3(0.065, 0.075, 0.03), {}, 1)
			ball(rat, BLACK, Vector3(0.033 * side, 0.02, 0.068), Vector3.ONE * 0.026, {}, 0)
		_rats.append(rat)
	var torus: TorusMesh = TorusMesh.new()
	torus.inner_radius = 0.9
	torus.outer_radius = 1.0
	_ring = part(self, torus, paint(EYE, {"glow": 1.0}, 0), Vector3(0.0, 0.03, 0.0))
	_debris = swarm(16, BAG_LIGHT, 0.17)
	_sludge = swarm(4, SLUDGE, 0.06)
	_flies = swarm(4, BLACK, 0.06)
	for fly: MeshInstance3D in _flies:
		ball(fly, WHITE, Vector3(0.0, 0.45, -0.1), Vector3(0.9, 0.16, 0.45), {}, 0)
	_steam = swarm(8, WHITE, 0.1)


func _reset(anim: String, t: float, _time: float) -> void:
	for i: int in _elbows.size():
		_elbows[i].rotation = Vector3.ZERO
	_sack.visible = anim == "throw" or anim == "walk" or anim == "hurt" or anim == "death"
	_sack.position = Vector3(0.1, -0.56, 0.1)
	_sack.scale = Vector3.ONE
	_jaw.scale = Vector3(1.0, 1.0 + 0.2 * sin(t * TAU * 2.0), 1.0)
	for lamp: MeshInstance3D in _lamps:
		lamp.visible = true
	_ring.visible = false
	hide_all(_debris)
	hide_all(_steam)


func _shock(burst: float) -> void:
	if burst <= 0.0 or burst >= 1.0:
		return
	_ring.visible = burst < 0.75
	_ring.scale = Vector3(1.0, 0.25 * (1.0 - burst), 1.0) * (0.5 + ease_out(burst) * 1.4)
	for i: int in _debris.size():
		var angle: float = TAU * i / _debris.size()
		_debris[i].visible = true
		_debris[i].position = Vector3(cos(angle) * (0.55 + ease_out(burst) * 1.2), 0.07 + sin(burst * PI) * (0.3 + 0.12 * (i % 3)), sin(angle) * (0.45 + ease_out(burst) * 1.0))
		_debris[i].scale = Vector3.ONE * 0.21 * (1.0 - burst * 0.7)


func _act(anim: String, t: float, time: float) -> void:
	var scurry: float = 1.0
	if anim == "walk":
		_body.position.y *= 1.4
		_body.rotation.z *= 1.4
	elif anim == "throw":
		var wind: float = ease_out(t / 0.45) * (1.0 - gate(0.5, t))
		var out: float = (1.0 - ease_out((t - 0.7) / 0.28)) * gate(0.5, t)
		_arms[1].rotation = _arm_rest[1].lerp(Vector3(-3.1, 0.0, 0.4), wind).lerp(Vector3(-1.2, -0.45, -0.2), out)
		_torso.rotation = Vector3(_stoop - wind * 0.25 + out * 0.35, wind * 0.55 - out * 0.35, 0.0)
		var flight: float = (t - 0.54) / 0.4
		if flight > 0.0:
			_sack.visible = flight < 1.0 or t > 0.97
			var hand: Vector3 = _elbows[1].global_transform.affine_inverse() * (global_transform * Vector3(0.3 - flight * 0.3, 1.6 + sin(flight * PI) * 0.5 - flight * 1.4, 0.2 + flight * 1.6))
			_sack.position = hand
			_sack.scale = Vector3.ONE * (1.0 + flight * 0.2)
			spray(_debris, Vector3(0.0, 0.2, 1.8), 0.7, (t - 0.9) / 0.1, 0.17)
	elif anim == "pound":
		var raise: float = ease_out(t / 0.45) * (1.0 - gate(0.52, t))
		var hit: float = (1.0 - ease_out((t - 0.66) / 0.3)) * gate(0.52, t)
		for i: int in _arms.size():
			var side: float = side_of(i)
			_arms[i].rotation = _arm_rest[i].lerp(Vector3(-3.0, 0.0, side * 0.2), raise).lerp(Vector3(-1.0, -side * 0.25, -side * 0.15), hit)
			_elbows[i].rotation.x = -raise * 0.4 - hit * 0.15
		_body.position.y = raise * 0.15 - hit * 0.1
		_torso.rotation.x = _stoop - raise * 0.3 + hit * 0.6
		_torso.scale = Vector3(1.0 + hit * 0.08, 1.0 - hit * 0.1, 1.0)
		_jaw.scale = Vector3(1.0 + hit * 0.2, 1.0 + raise * 1.2, 1.0)
		_shock((t - 0.55) / 0.42)
	elif anim == "summon":
		var live: float = window(t, 0.08, 0.8, 0.2)
		for i: int in _arms.size():
			var side: float = side_of(i)
			_arms[i].rotation = _arm_rest[i].lerp(Vector3(-0.3, 0.0, side * 1.9), live)
			_elbows[i].rotation.z = side * live * 0.7
		_torso.rotation.x = _stoop - live * 0.3
		_head.rotation = Vector3(-0.4 * live, sin(t * 60.0) * 0.1 * live, 0.0)
		_jaw.scale = Vector3(1.0 + live * 0.2, 1.0 + live * 1.8, 1.0)
		_body.position.x = sin(t * 85.0) * 0.02 * live
		scurry = 3.0
		for i: int in _debris.size():
			var life: float = fmod(t * 3.0 + i * 0.0625, 1.0)
			_debris[i].visible = live > 0.4
			var angle: float = TAU * i / _debris.size() + t * 5.0
			_debris[i].position = Vector3(cos(angle) * (1.2 - life * 0.3), 0.06 + life * life * 1.2, sin(angle) * (0.9 - life * 0.2))
			_debris[i].scale = Vector3.ONE * 0.12 * sin(life * PI)
	elif anim == "rage":
		_walk(t)
		_body.position.x += sin(t * TAU * 8.0) * 0.035
		var beat: float = maxf(sin(t * TAU * 2.0), 0.0)
		var other: float = maxf(-sin(t * TAU * 2.0), 0.0)
		_arms[0].rotation = Vector3(-1.4 - beat, 0.7 * (1.0 - beat), -0.2)
		_arms[1].rotation = Vector3(-1.4 - other, -0.7 * (1.0 - other), 0.2)
		_jaw.scale = Vector3(1.2, 2.2, 1.0)
		fume(_steam, Vector3(0.0, 1.75, 0.1), 0.38, t)
		scurry = 3.0
	elif anim == "hurt":
		spray(_debris, Vector3(0.0, 0.95, 0.35), 1.0, t * 1.4, 0.14)
		_jaw.scale = Vector3.ONE * (1.0 + (1.0 - ease_out(t)))
	elif anim == "death":
		var burst: float = clampf((time - 0.9) / 1.0, 0.0, 1.0)
		for i: int in _arms.size():
			_arms[i].position = Vector3(_shoulder.x * side_of(i) * (1.0 + ease_out(burst) * 0.9), _shoulder.y - ease_out(burst) * 0.2, 0.0)
			_arms[i].rotation.x += burst * (3.0 if i == 0 else -2.0)
		_head.position = _neck + Vector3(ease_out(burst) * 0.55, sin(burst * PI) * 0.45, ease_out(burst) * 0.2)
		_head.rotation = Vector3(burst * 4.0, burst * 2.0, 0.0)
		for lamp: MeshInstance3D in _lamps:
			lamp.visible = time < 1.6 or fmod(time * 9.0, 2.0) < 0.7 and time < 2.2
		spray(_debris, Vector3(0.0, 0.35, -0.6), 1.4, burst, 0.25)
	if anim != "death":
		for i: int in _arms.size():
			_arms[i].position = Vector3(_shoulder.x * side_of(i), _shoulder.y, 0.0)
		var low: Vector3 = _body.position + Vector3(0.0, 0.5, 0.0)
		drips(_sludge, [low + Vector3(-0.35, 0.0, 0.25), low + Vector3(0.38, -0.04, 0.18), low + Vector3(0.0, -0.08, -0.35)], 0.45, t, 0.055)
	else:
		hide_all(_sludge)
	flies(_flies, Vector3(0.0, 1.65, 0.0) + _body.position, 0.5, t)
	if anim == "death":
		hide_all(_flies)
	var homes: Array[Vector3] = [Vector3(-0.38, 0.72, 0.05), Vector3(0.18, 0.28, 0.42)]
	for i: int in _rats.size():
		var peek: float = window(fmod(t * scurry + i * 0.5, 1.0), 0.15, 0.65, 0.15)
		_rats[i].position = homes[i] + Vector3(0.0, peek * 0.08, peek * 0.04)
		_rats[i].rotation.y = sin(t * TAU * 3.0 + i * 2.0) * 0.6
		if anim == "death":
			var run: float = clampf((time - 1.2 - i * 0.2) / 1.0, 0.0, 1.0)
			_rats[i].position += Vector3(side_of(i) * run * 1.0, run * 0.1 + absf(sin(run * 20.0)) * 0.06, run * 0.6)
