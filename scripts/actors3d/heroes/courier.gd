extends "res://scripts/actors3d/humanoid.gd"

const SKIN: Color = Color(0.9, 0.66, 0.5)
const JACKET: Color = Color(0.22, 0.98, 0.08)
const CAP: Color = Color(0.18, 0.8, 0.06)
const BOX: Color = Color(1.0, 0.88, 0.04)
const TRIM: Color = Color(1.0, 0.1, 0.82)
const PANTS: Color = Color(0.2, 0.2, 0.3)
const SNEAKER: Color = Color(0.9, 0.9, 0.88)
const CHAIN: Color = Color(0.6, 0.62, 0.7)
const ROT: Color = Color(0.42, 0.24, 0.07)
const TENTACLE: Color = Color(0.55, 0.12, 0.75)
const CRUST: Color = Color(0.95, 0.62, 0.15)
const CHEESE: Color = Color(1.0, 0.86, 0.25)
const SAUCE: Color = Color(0.85, 0.06, 0.06)
const TOOTH: Color = Color(0.96, 0.93, 0.78)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "order", "title": "ЗАКАЗ ОЖИЛ", "length": 3.0},
	{"id": "walk", "title": "ХОДЬБА", "length": 0.8},
	{"id": "dash", "title": "РЫВОК", "length": 0.9, "turn": 38.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.8},
	{"id": "death", "title": "СМЕРТЬ", "length": 2.8},
]

var _pack: Node3D
var _lid: Node3D
var _peeper: Array[Dictionary] = []
var _tentacles: Array[Array] = []
var _grabber: Array[Node3D] = []
var _pizza: Node3D
var _sludge: Array[MeshInstance3D] = []
var _flies: Array[MeshInstance3D] = []
var _crumbs: Array[MeshInstance3D] = []
var _pizza_home: Vector3 = Vector3(0.28, 0.49, 0.13)


func _dress() -> void:
	_stoop = 0.15
	_shoulder = Vector2(0.23, 0.43)
	_pool_color = ROT
	make_legs(PANTS, SNEAKER, 0.065, Vector3(0.2, 0.12, 0.32))
	ball(_legs[1], SKIN, Vector3(0.015, -0.27, 0.22), Vector3(0.085, 0.07, 0.08), {}, 1)
	tube(_torso, JACKET, Vector3(0.0, 0.25, 0.0), 0.19, 0.28, 0.52)
	ball(_torso, JACKET, Vector3(0.0, 0.47, -0.01), Vector3(0.44, 0.2, 0.34))
	box(_torso, PANTS, Vector3(0.0, 0.27, 0.25), Vector3(0.024, 0.4, 0.02), Vector3(-10.0, 0.0, 0.0), {}, 0)
	for side: float in [-1.0, 1.0]:
		box(_torso, BOX.darkened(0.4), Vector3(0.14 * side, 0.4, 0.2), Vector3(0.055, 0.3, 0.035), Vector3(-26.0, 0.0, 6.0 * side), {}, 1)
	make_arms(JACKET, SKIN, 0.068, 0.13)
	for i: int in 6:
		var link: TorusMesh = TorusMesh.new()
		link.inner_radius = 0.06
		link.outer_radius = 0.092
		link.rings = 12
		link.ring_segments = 6
		part(_arms[0], link, paint(CHAIN, {}, 1), Vector3(-0.045 - i * 0.017, -0.085 - i * 0.032, 0.012), Vector3.ONE, Vector3(sin(i * 2.0) * 22.0, 0.0, -28.0 + cos(i * 1.7) * 14.0))
	_pack = joint(_torso, Vector3(0.0, 0.34, -0.38))
	box(_pack, BOX, Vector3.ZERO, Vector3(0.62, 0.58, 0.34))
	box(_pack, TRIM, Vector3(0.0, -0.17, 0.0), Vector3(0.635, 0.065, 0.355), Vector3.ZERO, {}, 1)
	ball(_pack, SAUCE, Vector3(0.0, 0.07, -0.175), Vector3(0.24, 0.2, 0.025), {}, 1)
	ball(_pack, ROT, Vector3(-0.2, -0.28, -0.1), Vector3(0.26, 0.15, 0.16), {}, 0)
	ball(_pack, BLACK, Vector3(0.0, 0.285, 0.0), Vector3(0.52, 0.04, 0.28), {}, 0)
	_lid = joint(_pack, Vector3(0.0, 0.3, -0.16))
	box(_lid, BOX.darkened(0.12), Vector3(0.0, 0.025, 0.17), Vector3(0.64, 0.06, 0.37))
	var peek: Node3D = joint(_pack, Vector3(0.3, 0.2, -0.05))
	ball(peek, TENTACLE.darkened(0.3), Vector3(0.02, 0.0, 0.0), Vector3(0.15, 0.19, 0.2))
	var seer: Dictionary = eye(peek, Vector3(0.085, 0.01, 0.0), 0.15)
	var holder: Node3D = seer["open"]
	holder.get_parent_node_3d().rotation.y = 1.1
	_peeper = [seer]
	for entry: Array in [[Vector3(-0.28, 0.27, 0.0), 1.0], [Vector3(-0.17, 0.3, -0.14), 0.4], [Vector3(0.22, -0.29, -0.14), 2.5], [Vector3(-0.31, -0.1, -0.1), 2.0]]:
		var at: Node3D = joint(_pack, entry[0])
		at.rotation.z = entry[1]
		var chain: Array[Node3D] = []
		for segment: int in 4:
			capsule(at, TENTACLE, Vector3(0.0, 0.05, 0.0), 0.05 - segment * 0.009, 0.13)
			chain.append(at)
			at = joint(at, Vector3(0.0, 0.09, 0.0))
		_tentacles.append(chain)
	var from: Node3D = joint(_pack, Vector3(0.28, 0.26, 0.06))
	for segment: int in 5:
		capsule(from, TENTACLE, Vector3(0.0, 0.055, 0.0), 0.042 - segment * 0.006, 0.14)
		_grabber.append(from)
		from = joint(from, Vector3(0.0, 0.1, 0.0))
	_pizza = joint(_torso, _pizza_home)
	var slice: PrismMesh = PrismMesh.new()
	slice.size = Vector3(0.2, 0.24, 0.05)
	part(_pizza, slice, paint(CHEESE), Vector3.ZERO, Vector3.ONE, Vector3(0.0, 0.0, 180.0))
	capsule(_pizza, CRUST, Vector3(0.0, 0.125, 0.0), 0.036, 0.23, {}, Vector3(0.0, 0.0, 90.0))
	for entry: Array in [[-0.04, 0.05], [0.045, 0.07], [0.0, -0.02]]:
		ball(_pizza, SAUCE, Vector3(entry[0], entry[1], 0.03), Vector3(0.05, 0.05, 0.015), {}, 0)
	for i: int in 3:
		tube(_pizza, TOOTH, Vector3(-0.035 + i * 0.035, -0.06 - 0.012 * (i % 2), 0.028), 0.016, 0.0, 0.045, {}, Vector3.ZERO, 0)
	ball(_head, SKIN, Vector3(0.0, 0.24, 0.0), Vector3(0.48, 0.54, 0.46))
	for side: float in [-1.0, 1.0]:
		ball(_head, SKIN.darkened(0.3), Vector3(0.165 * side, 0.15, 0.13), Vector3(0.1, 0.17, 0.1), {}, 0)
		ball(_head, SKIN.darkened(0.45), Vector3(0.11 * side, 0.2, 0.21), Vector3(0.17, 0.05, 0.05), {}, 0)
	make_pair(0.18, 0.14, 0.11, 0.3, 0.2)
	ball(_head, SKIN.darkened(0.12), Vector3(0.0, 0.18, 0.25), Vector3(0.075, 0.13, 0.09), {}, 1)
	box(_head, BLACK, Vector3(0.01, 0.055, 0.2), Vector3(0.15, 0.022, 0.03), Vector3(0.0, 0.0, -7.0), {}, 0)
	for i: int in 12:
		var angle: float = i * 2.4
		ball(_head, SKIN.darkened(0.5), Vector3(sin(angle) * 0.13, 0.04 + fmod(i * 0.019, 0.08), 0.17 + cos(angle) * 0.03), Vector3.ONE * 0.015, {}, 0)
	_hat = joint(_head, Vector3(0.0, 0.43, -0.01))
	ball(_hat, CAP, Vector3(0.0, 0.05, -0.02), Vector3(0.55, 0.26, 0.52))
	tube(_hat, CAP.darkened(0.35), Vector3(0.0, -0.02, 0.0), 0.24, 0.245, 0.06)
	ball(_hat, CAP.darkened(0.25), Vector3(0.0, -0.02, 0.28), Vector3(0.34, 0.045, 0.28))
	ball(_hat, BOX, Vector3(0.0, 0.09, 0.22), Vector3(0.11, 0.09, 0.05), {}, 1)
	_sludge = swarm(4, ROT, 0.045)
	_flies = swarm(4, BLACK, 0.055)
	for fly: MeshInstance3D in _flies:
		ball(fly, WHITE, Vector3(0.0, 0.45, -0.1), Vector3(0.9, 0.16, 0.45), {}, 0)
	_crumbs = swarm(6, CHEESE, 0.04)


func _reset(_anim: String, t: float, time: float) -> void:
	_lid.rotation = Vector3(-0.18 - maxf(sin(t * TAU * 2.0), 0.0) * 0.12, 0.0, 0.0)
	_pack.scale = Vector3.ONE
	_pizza.position = _pizza_home
	_pizza.rotation = Vector3(-0.1, 0.35, -0.5)
	_pizza.visible = true
	look(_peeper, blink(time + 0.5, 1.1), false, Vector2(sin(t * TAU * 2.0), cos(t * TAU) * 0.5))
	hide_all(_crumbs)
	for segment: Node3D in _grabber:
		segment.visible = false


func _act(anim: String, t: float, time: float) -> void:
	var wild: float = 1.0
	if anim == "order":
		_order(t)
		wild = 1.6
	elif anim == "walk":
		_pack.position.y = 0.34 + absf(cos(t * TAU)) * 0.035
		_lid.rotation.x = -0.15 - absf(sin(t * TAU)) * 0.35
	elif anim == "dash":
		_lid.rotation.x = -swell(t, 0.22, 0.77) * 1.1
		wild = 2.0
	elif anim == "hurt":
		_lid.rotation.x = -swell(t, 0.0, 0.75) * 1.5
		wild = 2.8
		spray(_crumbs, Vector3(0.0, 1.15, -0.35), 1.0, t * 1.3, 0.055)
	elif anim == "death":
		var open: float = ease_out((time - 0.9) / 0.5)
		_lid.rotation.x = -open * 1.9
		wild = 1.0 + open * 1.5
		_pack.scale = Vector3.ONE * (1.0 + swell(time, 0.85, 1.4) * 0.14)
	if anim != "walk":
		_pack.position.y = 0.34
	for i: int in _tentacles.size():
		var chain: Array = _tentacles[i]
		for s: int in chain.size():
			var segment: Node3D = chain[s]
			var phase: float = t * TAU * 2.0 + i * 1.7 + s * 1.2
			segment.rotation = Vector3(sin(phase) * 0.22 * wild, 0.0, cos(phase) * 0.3 * wild + (0.0 if s == 0 else (0.35 if i < 2 else -0.3)))
		var root: Node3D = chain[0]
		root.rotation.z += [1.0, 0.4, 2.6, 1.9][i]
	var low: Vector3 = _body.position + Vector3(0.0, 0.36, -0.52)
	drips(_sludge, [low + Vector3(-0.22, 0.0, 0.0), low + Vector3(0.15, 0.0, -0.03)], 0.32, t, 0.042)
	flies(_flies, Vector3(0.0, 1.0, -0.4) + _body.position, 0.5, t)
	if anim == "death" or anim == "dash":
		hide_all(_sludge)


func _order(t: float) -> void:
	var open: float = window(t, 0.04, 0.82, 0.14)
	_lid.rotation.x = -open * 0.95 - maxf(sin(t * 55.0), 0.0) * 0.15 * window(t, 0.0, 0.18, 0.06)
	_pack.scale = Vector3.ONE + Vector3(0.05, 0.05, 0.05) * maxf(sin(t * TAU * 7.0), 0.0) * open
	var reach: float = window(t, 0.2, 0.52, 0.2)
	var snatch: float = ease_out((t - 0.45) / 0.14)
	var gone: float = ease_out((t - 0.6) / 0.14)
	for i: int in _grabber.size():
		_grabber[i].visible = t > 0.14 and t < 0.86
		_grabber[i].scale = Vector3(1.0, 0.5 + 0.5 * maxf(reach, window(t, 0.15, 0.75, 0.15)), 1.0)
	_grabber[0].rotation = Vector3(0.25 * reach, 0.0, -0.6 - 0.5 * reach)
	for i: int in range(1, _grabber.size()):
		_grabber[i].rotation = Vector3(0.28 * reach, 0.0, -0.42 * reach + sin(t * TAU * 5.0 + i) * 0.18)
	var tip: Vector3 = _torso.global_transform.affine_inverse() * (_grabber[4].global_transform * Vector3(0.0, 0.12, 0.0))
	if t > 0.45:
		_pizza.position = _pizza_home.lerp(tip, snatch).lerp(Vector3(0.1, 0.62, -0.38), gone)
		_pizza.rotation.z = -0.5 - snatch * 1.5 - gone * 2.0
		_pizza.visible = t < 0.74 or t > 0.93
		if t > 0.93:
			_pizza.position = _pizza_home
			_pizza.scale = Vector3.ONE * ease_out((t - 0.93) / 0.07)
	if t <= 0.93:
		_pizza.scale = Vector3.ONE
	_head.rotation = Vector3(0.0, 0.55 * open, 0.05)
	look(_eyes, 0.0, false, Vector2(0.9 * open, -0.3 * snatch))
	if t > 0.74 and t < 0.94:
		var chew: float = (t - 0.74) / 0.2
		spray(_crumbs, Vector3(0.0, 1.05, -0.4), 0.6, chew, 0.045)
		_lid.rotation.x = -open * 0.95 + absf(sin(t * TAU * 9.0)) * 0.35
