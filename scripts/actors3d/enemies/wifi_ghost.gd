extends "res://scripts/actors3d/creature.gd"

const GHOST: Color = Color(0.05, 0.9, 0.98)
const GHOST_DARK: Color = Color(0.12, 0.35, 0.95)
const ANTENNA: Color = Color(0.1, 0.07, 0.12)
const TIP: Color = Color(1.0, 0.04, 0.14)
const MAW: Color = Color(0.05, 0.02, 0.14)
const CABLE: Color = Color(0.4, 0.08, 0.6)
const LAMP: Color = Color(1.0, 0.92, 0.08)
const COPPER: Color = Color(1.0, 0.55, 0.15)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ПАРИТ", "length": 1.4},
	{"id": "attack", "title": "ОРЁТ", "length": 1.1},
	{"id": "hurt", "title": "ПОМЕХИ", "length": 0.7},
	{"id": "death", "title": "СЕТЬ ПРОПАЛА", "length": 2.2},
]

var _ghost: Node3D
var _mouth: Node3D
var _antennas: Array[Node3D] = []
var _cable: Array[Node3D] = []
var _bars: Array[MeshInstance3D] = []
var _skirt: Array[Node3D] = []
var _rings: Array[MeshInstance3D] = []
var _eyes: Array[Dictionary] = []
var _glitch: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = GHOST_DARK
	_pool_width = 0.4
	_rest = Vector3(0.0, 0.22, 0.0)
	_body.position = _rest
	_ghost = joint(_body, Vector3(0.0, 0.52, 0.0))
	box(_ghost, GHOST, Vector3(0.0, 0.02, 0.0), Vector3(0.62, 0.42, 0.34))
	ball(_ghost, GHOST, Vector3(0.0, 0.21, 0.0), Vector3(0.64, 0.22, 0.36))
	for i: int in 4:
		var at: Node3D = joint(_ghost, Vector3(-0.23 + i * 0.153, -0.2, 0.0))
		tube(at, GHOST if i % 2 == 0 else GHOST_DARK, Vector3(0.0, -0.1, 0.0), 0.095, 0.0, 0.23)
		_skirt.append(at)
	_eyes = [eye(_ghost, Vector3(-0.14, 0.09, 0.17), 0.21), eye(_ghost, Vector3(0.15, 0.08, 0.172), 0.18)]
	_mouth = joint(_ghost, Vector3(0.0, -0.1, 0.175))
	ball(_mouth, MAW, Vector3.ZERO, Vector3(0.3, 0.15, 0.06), {}, 1)
	for i: int in 3:
		_bars.append(box(_ghost, LAMP, Vector3(-0.06 + i * 0.06, 0.21 + i * 0.015, 0.185), Vector3(0.036, 0.035 + i * 0.03, 0.02), Vector3.ZERO, {"glow": 0.9}, 1))
	for side: float in [-1.0, 1.0]:
		var antenna: Node3D = joint(_ghost, Vector3(0.22 * side, 0.27, -0.03))
		tube(antenna, ANTENNA, Vector3(0.0, 0.17, 0.0), 0.028, 0.034, 0.36)
		ball(antenna, TIP, Vector3(0.0, 0.38, 0.0), Vector3.ONE * 0.13, {"glow": 0.5})
		_antennas.append(antenna)
	var link: Node3D = joint(_ghost, Vector3(0.0, -0.22, -0.08))
	for i: int in 6:
		capsule(link, CABLE, Vector3(0.0, -0.045, 0.0), 0.028, 0.12)
		_cable.append(link)
		link = joint(link, Vector3(0.0, -0.085, 0.0))
	box(link, WHITE, Vector3.ZERO, Vector3(0.09, 0.07, 0.07))
	for i: int in 3:
		tube(link, COPPER, Vector3((i - 1) * 0.025, -0.065, 0.0), 0.007, 0.007, 0.07, {"glow": 0.4}, Vector3(0.0, 0.0, (i - 1) * 22.0), 0)
	for i: int in 3:
		var torus: TorusMesh = TorusMesh.new()
		torus.inner_radius = 0.92
		torus.outer_radius = 1.0
		torus.rings = 24
		torus.ring_segments = 6
		_rings.append(part(_body, torus, paint(GHOST, {"glow": 0.9}, 0), Vector3(0.0, 0.5, 0.4), Vector3.ONE, Vector3(90.0, 0.0, 0.0)))
	_glitch = swarm(12, GHOST, 0.07, {"glow": 0.8})
	for piece: MeshInstance3D in _glitch:
		var cube: BoxMesh = BoxMesh.new()
		cube.size = Vector3.ONE
		piece.mesh = cube


func _reset(_anim: String, t: float, _time: float) -> void:
	_body.position.y = _rest.y + sin(t * TAU) * 0.09
	_ghost.visible = true
	_ghost.position = Vector3(0.0, 0.52, 0.0)
	_ghost.rotation = Vector3(0.08, sin(t * TAU) * 0.14, sin(t * TAU + 1.0) * 0.07)
	_ghost.scale = Vector3.ONE
	_mouth.scale = Vector3(1.0, 1.0 + sin(t * TAU * 2.0) * 0.18, 1.0)
	for i: int in _antennas.size():
		var side: float = -1.0 if i == 0 else 1.0
		_antennas[i].rotation = Vector3(sin(t * TAU * 2.0 + i) * 0.1, 0.0, -0.4 * side + sin(t * TAU * 3.0 + i * 2.0) * 0.07)
	for i: int in _skirt.size():
		_skirt[i].rotation = Vector3(sin(t * TAU * 2.0 + i * 1.5) * 0.3, 0.0, cos(t * TAU + i) * 0.2)
	for i: int in _cable.size():
		_cable[i].rotation = Vector3(0.12 + sin(t * TAU - i * 0.9) * 0.22, 0.0, cos(t * TAU - i * 0.7) * 0.3)
	for i: int in _bars.size():
		_bars[i].visible = fmod(t * 3.0, 1.0) > i * 0.27
	for ring: MeshInstance3D in _rings:
		ring.visible = false
	look(_eyes, 0.0, false, Vector2(sin(t * TAU) * 0.5, 0.0))
	hide_all(_glitch)


func _act(anim: String, t: float, time: float) -> void:
	if anim == "attack":
		var phase: Vector2 = lunge(t, 0.35)
		_body.position.z = -phase.x * 0.25 + phase.y * 0.3
		_ghost.scale = Vector3.ONE * (1.0 + phase.y * 0.18)
		_ghost.rotation.x = -phase.x * 0.35 + phase.y * 0.3
		_mouth.scale = Vector3(1.0 + phase.y * 0.4, 1.0 + phase.y * 1.7, 1.0)
		for i: int in _rings.size():
			var own: float = clampf((t - 0.38) / 0.55 - i * 0.2, 0.0, 1.0)
			_rings[i].visible = own > 0.0 and own < 1.0
			_rings[i].position.z = 0.3 + own * 0.7
			_rings[i].scale = Vector3.ONE * (0.15 + own * 0.5)
		for i: int in _bars.size():
			_bars[i].visible = true
	elif anim == "hurt":
		var hit: float = knock(t)
		var tick: float = floor(t * 24.0)
		_ghost.position.x = sin(tick * 7.7) * 0.18 * hit
		_ghost.scale = Vector3(1.0 + sin(tick * 3.1) * 0.4 * hit, 1.0 - sin(tick * 3.1) * 0.3 * hit, 1.0)
		_ghost.visible = fmod(tick, 5.0) != 3.0 or hit < 0.3
		for i: int in _bars.size():
			_bars[i].visible = false
		_noise(tick, hit)
	elif anim == "death":
		var tick: float = floor(time * 20.0)
		var gone: float = ease_out((time - 0.25) / 0.9)
		flash(1.0 if time < 0.09 else 0.0)
		look(_eyes, 0.0, time > 0.15)
		_ghost.position.x = sin(tick * 7.7) * 0.2 * gone
		_ghost.position.y = 0.52 - gone * 0.45
		_ghost.scale = Vector3(1.0 + gone * 0.5, maxf(1.0 - gone, 0.04), 1.0)
		_ghost.visible = time < 1.1 and (gone < 0.4 or fmod(tick, 3.0) != 0.0)
		for i: int in _bars.size():
			_bars[i].visible = false
		_noise(tick, clampf(1.8 - time, 0.0, 1.0))
		for i: int in _antennas.size():
			_antennas[i].rotation.z = (-1.0 if i == 0 else 1.0) * -(0.4 + gone * 1.4)
		spill(time, 0.9)


func _noise(tick: float, amount: float) -> void:
	for i: int in _glitch.size():
		var seed: float = i * 5.7 + tick * 2.3
		_glitch[i].visible = amount > 0.15 and sin(seed * 2.9) > -0.3
		_glitch[i].position = _body.position + Vector3(sin(seed) * 0.55, 0.5 + cos(seed * 1.6) * 0.4, cos(seed * 0.8) * 0.25)
		_glitch[i].scale = Vector3(0.04 + 0.14 * absf(sin(seed * 1.3)), 0.035, 0.035) * amount
