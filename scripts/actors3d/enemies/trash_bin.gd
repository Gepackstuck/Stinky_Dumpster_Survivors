extends "res://scripts/actors3d/creature.gd"

const ZINC: Color = Color(0.4, 0.41, 0.46)
const ZINC_DARK: Color = Color(0.2, 0.2, 0.25)
const LID: Color = Color(0.62, 0.78, 0.9)
const BAG: Color = Color(0.17, 0.16, 0.2)
const PURPLE: Color = Color(0.5, 0.22, 0.6)
const LIME: Color = Color(0.85, 0.95, 0.35)
const BONE: Color = Color(0.92, 0.9, 0.8)
const RED: Color = Color(0.95, 0.12, 0.18)
const GLASS: Color = Color(0.6, 0.8, 0.95)
const GOLD: Color = Color(1.0, 0.82, 0.08)
const SLUDGE: Color = Color(0.4, 0.23, 0.06)
const WHEEL: Color = Color(0.07, 0.06, 0.08)
const ANIMS: Array[Dictionary] = [
	{"id": "idle", "title": "СТОИТ", "length": 2.4},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "РАСПОТРОШЁН", "length": 2.2},
]

var _can: Node3D
var _lid: Node3D
var _junk: Array[Node3D] = []
var _homes: Array[Vector3] = []
var _coin: Node3D
var _flies: Array[MeshInstance3D] = []
var _drips: Array[MeshInstance3D] = []
var _coins: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = SLUDGE
	_pool_width = 0.55
	_can = joint(_body, Vector3(0.0, 0.1, 0.0))
	box(_can, ZINC, Vector3(0.0, 0.29, 0.0), Vector3(0.68, 0.58, 0.54), Vector3.ZERO, {"dots": 11.0, "stripe": ZINC_DARK})
	box(_can, BLACK, Vector3(0.0, 0.59, 0.0), Vector3(0.7, 0.06, 0.56), Vector3.ZERO, {}, 1)
	box(_can, LIME, Vector3(0.15, 0.31, 0.277), Vector3(0.026, 0.23, 0.012), Vector3.ZERO, {"glow": 0.3}, 0)
	box(_can, PURPLE, Vector3(0.23, 0.1, 0.275), Vector3(0.2, 0.16, 0.012), Vector3.ZERO, {}, 0)
	box(_can, BONE, Vector3(-0.08, 0.18, 0.277), Vector3(0.27, 0.08, 0.012), Vector3.ZERO, {}, 0)
	for side: float in [-1.0, 1.0]:
		box(_can, ZINC_DARK, Vector3(0.37 * side, 0.4, 0.0), Vector3(0.07, 0.1, 0.24))
		tube(_body, WHEEL, Vector3(0.23 * side, 0.08, 0.2), 0.09, 0.09, 0.1, {}, Vector3(0.0, 0.0, 90.0))
		tube(_body, WHEEL, Vector3(0.23 * side, 0.08, -0.2), 0.09, 0.09, 0.1, {}, Vector3(0.0, 0.0, 90.0))
	var bag: Node3D = _item(Vector3(0.02, 0.66, 0.0))
	ball(bag, BAG, Vector3.ZERO, Vector3(0.46, 0.28, 0.38))
	tube(bag, BAG, Vector3(0.0, 0.16, 0.0), 0.05, 0.02, 0.1)
	var fish: Node3D = _item(Vector3(-0.23, 0.74, 0.12))
	capsule(fish, BONE, Vector3(0.0, 0.05, 0.0), 0.016, 0.3, {}, Vector3(0.0, 0.0, 24.0))
	for i: int in 3:
		capsule(fish, BONE, Vector3(0.04 - i * 0.035, 0.1 - i * 0.065, 0.0), 0.012, 0.13, {}, Vector3(0.0, 0.0, -66.0))
	var bottle_green: Node3D = _item(Vector3(0.24, 0.72, 0.08))
	tube(bottle_green, RED, Vector3(0.0, 0.05, 0.0), 0.055, 0.06, 0.2, {}, Vector3(0.0, 0.0, -22.0))
	tube(bottle_green, LIME, Vector3(0.07, 0.17, 0.0), 0.022, 0.04, 0.09, {}, Vector3(0.0, 0.0, -22.0))
	var jar: Node3D = _item(Vector3(0.1, 0.72, -0.15))
	tube(jar, GLASS, Vector3(0.0, 0.05, 0.0), 0.07, 0.07, 0.17, {}, Vector3(14.0, 0.0, 12.0))
	_coin = _item(Vector3(-0.07, 0.72, 0.19))
	tube(_coin, GOLD, Vector3.ZERO, 0.07, 0.07, 0.025, {"glow": 0.7}, Vector3(68.0, 20.0, 0.0), 1)
	_lid = joint(_can, Vector3(0.0, 0.66, -0.27))
	box(_lid, LID, Vector3(0.0, 0.05, 0.29), Vector3(0.78, 0.085, 0.62))
	box(_lid, ZINC_DARK, Vector3(0.0, 0.11, 0.29), Vector3(0.24, 0.045, 0.08))
	ball(_lid, SLUDGE, Vector3(-0.38, 0.0, 0.5), Vector3(0.08, 0.17, 0.09), {}, 1)
	_flies = swarm(3, BLACK, 0.055)
	for fly: MeshInstance3D in _flies:
		ball(fly, WHITE, Vector3(0.0, 0.45, -0.1), Vector3(0.9, 0.16, 0.45), {}, 0)
	_drips = swarm(2, SLUDGE, 0.045)
	_coins = swarm(7, GOLD, 0.1, {"glow": 0.5})
	for coin: MeshInstance3D in _coins:
		var disc: CylinderMesh = CylinderMesh.new()
		disc.top_radius = 0.5
		disc.bottom_radius = 0.5
		disc.height = 0.3
		disc.radial_segments = 8
		coin.mesh = disc


func _item(at: Vector3) -> Node3D:
	var made: Node3D = joint(_can, at)
	_junk.append(made)
	_homes.append(at)
	return made


func _reset(_anim: String, t: float, _time: float) -> void:
	_can.position = Vector3(0.0, 0.1, 0.0)
	_can.rotation = Vector3.ZERO
	_can.scale = Vector3.ONE
	_lid.position = Vector3(0.0, 0.66, -0.27)
	_lid.basis = Basis(Vector3.RIGHT, -0.28 - pow(maxf(sin(t * TAU * 2.0), 0.0), 8.0) * 0.07) * Basis(Vector3.BACK, 0.05)
	for i: int in _junk.size():
		_junk[i].position = _homes[i]
		_junk[i].rotation = Vector3.ZERO
	_coin.scale = Vector3.ONE * (1.0 + pow(maxf(sin(t * TAU * 3.0), 0.0), 10.0) * 0.5)
	hide_all(_coins)


func _act(anim: String, t: float, time: float) -> void:
	if anim == "hurt":
		var hit: float = knock(t)
		_body.position.z *= 0.4
		_body.rotation = Vector3(-0.14 * hit, 0.0, sin(t * 34.0) * 0.2 * hit)
		_lid.basis = Basis(Vector3.RIGHT, -0.28 - swell(t, 0.0, 0.7) * 0.8)
		for i: int in _junk.size():
			_junk[i].position = _homes[i] + Vector3(0.0, swell(t, 0.0, 0.7) * (0.12 + 0.04 * i), 0.0)
	elif anim == "death":
		var tip: float = ease_out((time - 0.1) / 0.5)
		flash(1.0 if time < 0.09 else 0.0)
		_body.rotation.z = tip * 1.45
		_body.position = Vector3(tip * 0.2, tip * 0.3 + swell(time, 0.6, 0.9) * 0.1, 0.0)
		var out: float = clampf((time - 0.25) / 0.9, 0.0, 1.0)
		for i: int in _junk.size():
			var angle: float = -1.2 + i * 0.6
			var landing: Vector3 = Vector3(-0.55 - cos(angle) * 0.3 * (1 + i % 2), 0.1 + sin(out * PI) * 0.5, sin(angle) * 0.75)
			var local: Vector3 = _can.global_transform.affine_inverse() * (global_transform * landing)
			_junk[i].position = _homes[i].lerp(local, ease_out(out))
			_junk[i].rotation = Vector3(out * 6.0, i, out * 4.0)
		var fly: Vector3 = _can.global_transform.affine_inverse() * (global_transform * Vector3(-0.85 * out, 0.06 + sin(out * PI) * 0.8, 0.45 * out))
		_lid.position = Vector3(0.0, 0.66, -0.27).lerp(fly, ease_out(out * 2.0))
		_lid.basis = _can.global_basis.inverse() * global_basis * Basis(Vector3.BACK, out * 6.3)
		for i: int in _coins.size():
			var own: float = clampf((time - 0.45) / 0.9, 0.0, 1.0)
			var angle: float = TAU * i / _coins.size() + 0.2
			_coins[i].visible = own > 0.0
			_coins[i].position = Vector3(-0.3 + cos(angle) * ease_out(own) * 0.8, maxf(sin(own * PI) * (0.9 + 0.1 * (i % 3)), 0.03), sin(angle) * ease_out(own) * 0.7)
			_coins[i].rotation = Vector3(own * 11.0 * (1.0 - own), angle, 0.0)
		spill(time, 0.7, Vector3(-0.4, 0.0, 0.0))
	flies(_flies, Vector3(0.0, 1.25, 0.0), 0.35, t)
	if anim != "death":
		drips(_drips, [Vector3(-0.35, 0.68, 0.3), Vector3(0.33, 0.45, 0.28)], 0.4, t, 0.04)
	else:
		hide_all(_drips)
