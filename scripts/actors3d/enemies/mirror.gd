extends "res://scripts/actors3d/creature.gd"

const WOOD: Color = Color(0.46, 0.24, 0.07)
const WOOD_DARK: Color = Color(0.3, 0.14, 0.05)
const GLASS: Color = Color(0.05, 0.88, 0.98)
const CRACK: Color = Color(0.96, 0.98, 1.0)
const FLESH: Color = Color(1.0, 0.08, 0.85)
const MAW: Color = Color(0.14, 0.02, 0.12)
const BLOOD: Color = Color(0.9, 0.02, 0.12)
const LACE: Color = Color(0.95, 0.93, 0.86)
const SHINE: Color = Color(0.75, 1.0, 1.0)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ПОЛЗЁТ", "length": 1.2},
	{"id": "reflect", "title": "ОТРАЖАЕТ", "length": 1.6},
	{"id": "hurt", "title": "ПОЛУЧИЛО", "length": 0.7},
	{"id": "death", "title": "ВДРЕБЕЗГИ", "length": 2.4},
]

var _cabinet: Node3D
var _face: Node3D
var _mouth: Node3D
var _doors: Array[Node3D] = []
var _tentacles: Array[Array] = []
var _eyes: Array[Dictionary] = []
var _shards: Array[MeshInstance3D] = []
var _halo: Array[MeshInstance3D] = []
var _glass: Array[MeshInstance3D] = []
var _blood: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = BLOOD.darkened(0.45)
	_pool_width = 0.6
	for i: int in 4:
		var side: float = -1.0 if i % 2 == 0 else 1.0
		var at: Node3D = joint(_body, Vector3(0.24 * side, 0.26, 0.1 if i < 2 else -0.12))
		at.rotation.y = side * (0.9 if i < 2 else 2.1)
		var chain: Array[Node3D] = []
		for segment: int in 4:
			capsule(at, FLESH, Vector3(0.0, -0.01, 0.07), 0.065 - segment * 0.012, 0.17, {}, Vector3(90.0, 0.0, 0.0))
			chain.append(at)
			at = joint(at, Vector3(0.0, -0.02, 0.13))
		_tentacles.append(chain)
	_cabinet = joint(_body, Vector3(0.0, 0.26, 0.0))
	box(_cabinet, WOOD, Vector3(0.0, 0.1, 0.0), Vector3(0.74, 0.2, 0.34))
	box(_cabinet, LACE, Vector3(0.0, 0.215, 0.02), Vector3(0.6, 0.025, 0.36), Vector3.ZERO, {}, 1)
	for knob: float in [-0.2, 0.2]:
		ball(_cabinet, LACE, Vector3(knob, 0.1, 0.19), Vector3.ONE * 0.055, {}, 1)
	for entry: Array in [[-0.27, FLESH], [0.28, GLASS]]:
		tube(_cabinet, entry[1], Vector3(entry[0], 0.29, 0.1), 0.035, 0.055, 0.12)
		ball(_cabinet, LACE, Vector3(entry[0], 0.37, 0.1), Vector3.ONE * 0.05, {}, 1)
	box(_cabinet, WOOD, Vector3(0.0, 0.62, -0.05), Vector3(0.56, 0.82, 0.12))
	ball(_cabinet, WOOD_DARK, Vector3(0.0, 1.05, -0.05), Vector3(0.36, 0.14, 0.13))
	_face = joint(_cabinet, Vector3(0.0, 0.62, 0.02))
	_glass.append(box(_face, GLASS, Vector3.ZERO, Vector3(0.44, 0.68, 0.03), Vector3.ZERO, {"glow": 0.35}, 1))
	_eyes = [eye(_face, Vector3(-0.01, 0.12, 0.035), 0.24)]
	box(_face, BLOOD, Vector3(0.0, 0.27, 0.05), Vector3(0.27, 0.035, 0.03), Vector3(0.0, 0.0, -8.0), {}, 0)
	_mouth = joint(_face, Vector3(0.0, -0.14, 0.03))
	ball(_mouth, MAW, Vector3.ZERO, Vector3(0.28, 0.14, 0.05), {}, 1)
	for i: int in 4:
		tube(_mouth, CRACK, Vector3(-0.075 + i * 0.05, 0.036, 0.025), 0.022, 0.0, 0.05, {}, Vector3.ZERO, 0)
	for entry: Array in [[Vector3(-0.1, 0.21, 0.025), 36.0, 0.24], [Vector3(-0.15, 0.13, 0.025), -52.0, 0.15], [Vector3(0.13, -0.24, 0.025), 62.0, 0.17]]:
		box(_face, CRACK, entry[0], Vector3(0.016, entry[2], 0.012), Vector3(0.0, 0.0, entry[1]), {"glow": 0.5}, 0)
	for side: float in [-1.0, 1.0]:
		var door: Node3D = joint(_cabinet, Vector3(0.28 * side, 0.6, -0.03))
		box(door, WOOD, Vector3(0.12 * side, 0.0, 0.0), Vector3(0.23, 0.68, 0.07))
		_glass.append(box(door, GLASS, Vector3(0.12 * side, 0.0, 0.04), Vector3(0.15, 0.58, 0.015), Vector3.ZERO, {"glow": 0.35}, 0))
		box(door, CRACK, Vector3(0.12 * side, 0.1 * side, 0.052), Vector3(0.014, 0.28, 0.01), Vector3(0.0, 0.0, 28.0), {"glow": 0.5}, 0)
		_doors.append(door)
	_shards = swarm(10, GLASS, 0.1, {"glow": 0.5})
	for i: int in _shards.size():
		var prism: PrismMesh = PrismMesh.new()
		prism.size = Vector3(0.8, 1.4, 0.25)
		_shards[i].mesh = prism
	var torus: TorusMesh = TorusMesh.new()
	torus.inner_radius = 0.95
	torus.outer_radius = 1.0
	for i: int in 2:
		_halo.append(part(self, torus, paint(SHINE, {"glow": 1.0}, 0), Vector3(0.0, 0.2 + i * 0.7, 0.0), Vector3(0.7, 0.4, 0.7)))
	_blood = swarm(3, BLOOD, 0.04, {"glow": 0.2})


func _reset(_anim: String, t: float, _time: float) -> void:
	_cabinet.position = Vector3(0.0, 0.26, 0.0)
	_cabinet.rotation = Vector3.ZERO
	_face.visible = true
	_mouth.scale = Vector3(1.0, 1.0 + sin(t * TAU * 2.0) * 0.2, 1.0)
	for i: int in _doors.size():
		var side: float = -1.0 if i == 0 else 1.0
		_doors[i].rotation = Vector3(0.0, -side * (0.42 + sin(t * TAU + i) * 0.08), 0.0)
	for glass: MeshInstance3D in _glass:
		glass.visible = true
	for ring: MeshInstance3D in _halo:
		ring.visible = false
	look(_eyes, blink(t * 2.0, 1.5), false, Vector2(sin(t * TAU) * 0.7, 0.0))
	for i: int in _shards.size():
		var angle: float = t * TAU + i * TAU / _shards.size()
		_shards[i].visible = i < 5
		_shards[i].position = Vector3(cos(angle * 1.0) * 0.66, 0.7 + sin(angle * 2.0 + i) * 0.22, sin(angle) * 0.45)
		_shards[i].rotation = Vector3(angle, angle * 2.0, i)
		_shards[i].scale = Vector3.ONE * 0.085


func _crawl(t: float, power: float) -> void:
	for i: int in _tentacles.size():
		var chain: Array = _tentacles[i]
		for s: int in chain.size():
			if s == 0:
				continue
			var segment: Node3D = chain[s]
			var phase: float = t * TAU + i * 1.7 - s * 1.1
			segment.rotation = Vector3(sin(phase) * 0.35 * power, cos(phase) * 0.3 * power, 0.0)


func _act(anim: String, t: float, time: float) -> void:
	_crawl(t, 1.0)
	if anim == "walk":
		_cabinet.position.y = 0.26 + absf(sin(t * TAU)) * 0.07
		_cabinet.rotation = Vector3(0.0, sin(t * TAU) * 0.14, sin(t * TAU) * 0.09)
		_crawl(t, 1.6)
	elif anim == "reflect":
		var live: float = window(t, 0.06, 0.84, 0.12)
		for i: int in _doors.size():
			var side: float = -1.0 if i == 0 else 1.0
			_doors[i].rotation.y = -side * (0.42 - live * 0.42)
		_cabinet.position.y = 0.26 + live * 0.12
		_mouth.scale = Vector3(1.0 + live * 0.3, 1.0 + live * 1.2, 1.0)
		flash(0.45 * live * gate(0.35, sin(t * TAU * 9.0)))
		for i: int in _halo.size():
			_halo[i].visible = live > 0.3
			_halo[i].position.y = 0.3 + fmod(t * 2.0 + i * 0.5, 1.0) * 1.1
		for i: int in _shards.size():
			var angle: float = t * TAU * 3.0 + i * TAU / _shards.size()
			_shards[i].visible = i < 5 or live > 0.5
			_shards[i].position = Vector3(cos(angle) * (0.66 + live * 0.1), 0.75 + sin(i * 2.4) * 0.28 * (1.0 - live), sin(angle) * (0.5 + live * 0.2))
			_shards[i].scale = Vector3.ONE * (0.085 + live * 0.045)
	elif anim == "hurt":
		var hit: float = knock(t)
		_cabinet.rotation.z = sin(t * 28.0) * 0.18 * hit
		for i: int in _doors.size():
			var side: float = -1.0 if i == 0 else 1.0
			_doors[i].rotation.y = -side * (0.42 + sin(t * 26.0 + i * 2.0) * 0.7 * hit)
		for i: int in _shards.size():
			_shards[i].visible = true
			_shards[i].position = Vector3(cos(i * 1.7) * (0.3 + t), 0.8 + sin(t * 4.0) * 0.3 - t * 0.5, 0.2 + sin(i * 2.3) * t)
	elif anim == "death":
		var fall: float = pow(clampf((time - 0.45) / 0.5, 0.0, 1.0), 2.0)
		var burst: float = clampf((time - 0.9) / 0.8, 0.0, 1.0)
		flash(1.0 if time < 0.09 else 0.0)
		_body.position.x = sin(time * 45.0) * 0.05 * (1.0 - gate(0.45, time))
		_cabinet.rotation.x = fall * 1.45
		_cabinet.position = Vector3(0.0, 0.26 - fall * 0.14, fall * 0.1)
		_crawl(time * 0.5, clampf(2.1 - time, 0.0, 1.0) * 1.8)
		look(_eyes, 0.0, time > 0.2)
		for glass: MeshInstance3D in _glass:
			glass.visible = time < 0.9
		_face.visible = time < 0.9
		for i: int in _shards.size():
			var angle: float = TAU * i / _shards.size()
			_shards[i].visible = burst > 0.0
			_shards[i].position = Vector3(cos(angle) * ease_out(burst) * (0.85 + 0.1 * (i % 3)), maxf(sin(burst * PI) * (0.6 + 0.1 * (i % 2)), 0.04), 0.65 + sin(angle) * ease_out(burst) * 0.55)
			_shards[i].rotation = Vector3(PI * 0.5 + (1.0 - burst) * 5.0, angle, 0.0)
			_shards[i].scale = Vector3.ONE * 0.14
		spill(time, 1.0, Vector3(0.0, 0.0, 0.6))
	if anim != "death":
		var edge: Vector3 = _body.position + Vector3(0.0, 0.95, 0.06)
		drips(_blood, [edge + Vector3(-0.17, 0.05, 0.0), edge + Vector3(0.2, -0.3, 0.0), edge + Vector3(0.06, -0.45, 0.01)], 0.4, t, 0.035)
	else:
		hide_all(_blood)
