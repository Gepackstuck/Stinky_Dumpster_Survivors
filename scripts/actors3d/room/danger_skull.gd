class_name DangerSkull
extends "res://scripts/actors3d/rig.gd"

const BONES: Array[Color] = [Color(0.93, 0.89, 0.74), Color(0.7, 0.78, 0.46), Color(0.66, 0.58, 0.4), Color(0.72, 0.67, 0.55), Color(0.5, 0.34, 0.28), Color(0.3, 0.2, 0.27)]
const HOLE: Color = Color(0.05, 0.02, 0.04)
const TOOTH: Color = Color(0.95, 0.9, 0.62)
const MEAT: Color = Color(0.6, 0.16, 0.2)
const BRAIN: Color = Color(0.93, 0.5, 0.58)
const WORM: Color = Color(0.9, 0.55, 0.6)
const RUST: Color = Color(0.55, 0.28, 0.12)
const SLIME: Color = Color(0.5, 0.95, 0.2)
const FEELER: Color = Color(0.34, 0.12, 0.3)
const EMBER: Color = Color(1.0, 0.62, 0.05)
const BLOOD: Color = Color(1.0, 0.08, 0.05)

var level: int = 0
var centre: bool = true

var _head: Node3D = null
var _jaw: Node3D = null
var _chains: Array[Dictionary] = []
var _eyes: Array[Dictionary] = []
var _pupils: Array[MeshInstance3D] = []
var _flies: Array[MeshInstance3D] = []
var _drops: Array[MeshInstance3D] = []
var _dangle: Node3D = null
var _time: float = 0.0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


static func create(which: int, locked: bool) -> DangerSkull:
	var made: DangerSkull = DangerSkull.new()
	made.level = which
	made._build()
	if locked:
		made._blacken()
	return made


func _build() -> void:
	prepare()
	_rng.seed = 41 + level
	_head = joint(self, Vector3.ZERO)
	var bone: Color = BONES[level]
	ball(_head, bone, Vector3(0.0, 0.7, 0.0), Vector3(3.4, 3.0, 2.8))
	for side: float in [-1.0, 1.0]:
		ball(_head, bone, Vector3(side * 0.92, -0.38, 0.35), Vector3(1.15, 1.0, 1.4))
		ball(_head, HOLE, Vector3(side * 0.14, -0.3, 1.47), Vector3(0.22, 0.44, 0.22), {}, 0)
	box(_head, bone.darkened(0.08), Vector3(0.0, -0.86, 0.55), Vector3(1.7, 0.68, 1.25))
	ball(_head, HOLE, Vector3(-0.72, 0.36, 1.2), Vector3(1.02, 0.94, 0.6))
	ball(_head, HOLE, Vector3(0.76, 0.44, 1.18), Vector3(1.22, 1.16, 0.6))
	for index: int in 6:
		var long: float = _rng.randf_range(0.26, 0.46)
		box(_head, TOOTH.darkened(level * 0.06), Vector3(-0.65 + index * 0.26, -1.2 - long * 0.4, 1.12), Vector3(0.2, long, 0.16), Vector3(0.0, 0.0, _rng.randf_range(-4.0, 4.0) * (1 + level)), {}, 1)
	_jaw = joint(_head, Vector3(0.0, -1.25, 0.0))
	box(_jaw, bone.darkened(0.14), Vector3(0.0, -0.72, 0.55), Vector3(1.75, 0.42, 1.25))
	ball(_jaw, bone.darkened(0.14), Vector3(0.0, -0.84, 1.05), Vector3(0.9, 0.5, 0.5))
	for index: int in 5:
		if level > 1 and index == 1 + level % 3:
			continue
		var long: float = _rng.randf_range(0.2, 0.36)
		box(_jaw, TOOTH.darkened(level * 0.07), Vector3(-0.52 + index * 0.26, -0.52 + long * 0.45, 1.14), Vector3(0.19, long, 0.15), Vector3(0.0, 0.0, _rng.randf_range(-3.0, 3.0) * (1 + level)), {}, 1)
	match level:
		0:
			_calm()
		1:
			_stinker()
		2:
			_rot()
		3:
			_corpse()
		4:
			_sewer()
		_:
			_bottom()


func _pupil(at: Vector3, size: float, color: Color) -> void:
	_pupils.append(ball(_head, color, at, Vector3.ONE * size, {"glow": 1.0}, 0))


func _calm() -> void:
	_pupil(Vector3(-0.68, 0.3, 1.52), 0.26, WHITE)
	_pupil(Vector3(0.7, 0.4, 1.52), 0.44, WHITE)
	ball(_head, HOLE, Vector3(-0.66, 0.28, 1.65), Vector3.ONE * 0.12, {}, 0)
	ball(_head, HOLE, Vector3(0.62, 0.34, 1.74), Vector3.ONE * 0.16, {}, 0)


func _crack(points: Array[Vector2]) -> void:
	for index: int in points.size() - 1:
		var span: Vector2 = points[index + 1] - points[index]
		var middle: Vector2 = (points[index] + points[index + 1]) * 0.5
		var deep: float = 1.4 * sqrt(maxf(1.0 - pow(middle.x / 1.7, 2.0) - pow((middle.y - 0.7) / 1.5, 2.0), 0.05)) + 0.03
		box(_head, HOLE, Vector3(middle.x, middle.y, deep), Vector3(span.length() + 0.05, 0.09, 0.1), Vector3(0.0, 0.0, rad_to_deg(span.angle())), {}, 0)


func _stinker() -> void:
	_crack([Vector2(0.25, 2.1), Vector2(-0.05, 1.7), Vector2(0.2, 1.45), Vector2(-0.15, 1.05), Vector2(0.02, 0.8)])
	_chain(Vector3(-0.72, 0.28, 1.45), Vector3(-0.2, -0.16, 0.13), 8, 0.32, WORM, 0.16, 5.0)
	_pupil(Vector3(0.76, 0.44, 1.52), 0.24, SLIME)
	_flies = swarm(7, HOLE, 0.17)


func _rot() -> void:
	for patch: Vector3 in [Vector3(-1.05, 1.5, 0.75), Vector3(1.2, -0.25, 0.9), Vector3(-0.9, -0.65, 0.85), Vector3(0.55, 1.95, 0.7), Vector3(-1.45, 0.45, 0.55)]:
		ball(_head, MEAT.darkened(_rng.randf_range(0.0, 0.3)), patch, Vector3(_rng.randf_range(0.5, 0.95), _rng.randf_range(0.35, 0.7), 0.45))
		ball(_head, SLIME.darkened(0.45), patch + Vector3(0.15, -0.1, 0.2), Vector3.ONE * 0.18, {}, 0)
	_crack([Vector2(-0.5, 2.0), Vector2(-0.2, 1.65), Vector2(-0.45, 1.3)])
	_pupil(Vector3(-0.72, 0.36, 1.52), 0.2, EMBER)
	_dangle = joint(_head, Vector3(0.78, 0.36, 1.45))
	tube(_dangle, MEAT, Vector3(0.06, -0.55, 0.06), 0.05, 0.07, 1.15, {}, Vector3(0.0, 0.0, 6.0))
	var loose: Dictionary = eye(_dangle, Vector3(0.13, -1.28, 0.12), 0.7)
	_eyes.append(loose)
	_drops = swarm(6, SLIME, 0.16, {"glow": 0.4})


func _corpse() -> void:
	ball(_head, HOLE, Vector3(0.42, 1.65, 0.92), Vector3(1.55, 1.05, 0.6))
	for index: int in 11:
		ball(_head, BRAIN.darkened(_rng.randf_range(0.0, 0.25)), Vector3(0.42 + _rng.randf_range(-0.55, 0.55), 1.65 + _rng.randf_range(-0.32, 0.32), 1.16 + _rng.randf_range(0.0, 0.14)), Vector3(0.42, 0.3, 0.3))
	for nail: Vector3 in [Vector3(-1.35, 1.55, 40.0), Vector3(-0.7, 2.1, 18.0), Vector3(1.6, 0.95, -62.0), Vector3(-1.75, 0.2, 82.0), Vector3(1.45, -0.55, -108.0)]:
		var out: Vector3 = Vector3(-sin(deg_to_rad(nail.z)), cos(deg_to_rad(nail.z)), 0.0)
		var base: Vector3 = Vector3(nail.x, nail.y, 0.55)
		tube(_head, RUST, base + out * 0.35, 0.09, 0.05, 0.85, {}, Vector3(0.0, 0.0, nail.z))
		tube(_head, RUST.lightened(0.2), base + out * 0.8, 0.22, 0.22, 0.12, {}, Vector3(0.0, 0.0, nail.z))
		ball(_head, MEAT, base, Vector3.ONE * 0.32, {}, 0)
	_pupil(Vector3(-0.72, 0.34, 1.55), 0.26, BLOOD)
	_pupil(Vector3(0.74, 0.42, 1.56), 0.36, BLOOD)
	_drops = swarm(5, MEAT, 0.17)


func _horn(side: float, color: Color) -> void:
	var from: Vector3 = Vector3(side * 1.15, 1.7, 0.2)
	var turn: float = -side * 62.0
	for index: int in 3:
		var out: Vector3 = Vector3(-sin(deg_to_rad(turn)), cos(deg_to_rad(turn)), 0.0)
		var thick: float = 0.34 - index * 0.07
		tube(_head, color.darkened(index * 0.08), from + out * 0.4, thick * 0.9, thick, 0.85, {}, Vector3(0.0, 0.0, turn))
		tube(_head, METAL_EDGE, from + out * 0.8, thick * 1.2, thick * 1.2, 0.14, {}, Vector3(0.0, 0.0, turn))
		from += out * 0.8
		turn += side * 30.0


const METAL_EDGE: Color = Color(0.42, 0.4, 0.38)


func _fangs(length: float) -> void:
	for side: float in [-0.72, -0.3, 0.3, 0.72]:
		var long: float = length * (1.0 if absf(side) > 0.5 else 0.6)
		tube(_head, TOOTH, Vector3(side, -1.18 - long * 0.5, 1.24), 0.14, 0.0, long)
		tube(_jaw, TOOTH, Vector3(side * 0.82, -0.52 + long * 0.35, 1.26), 0.0, 0.12, long * 0.75)


func _sewer() -> void:
	for side: float in [-1.0, 1.0]:
		_horn(side, RUST)
	_fangs(0.95)
	_crack([Vector2(-0.2, 2.1), Vector2(0.1, 1.6), Vector2(-0.25, 1.2), Vector2(0.05, 0.85)])
	for index: int in 3:
		_chain(Vector3(-0.45 + index * 0.45, -1.55, 0.9), Vector3((index - 1) * 0.2, -0.17, 0.12), 8, 0.34, FEELER, 0.22, 3.2 + index)
	_pupil(Vector3(-0.72, 0.36, 1.45), 0.55, EMBER)
	_pupil(Vector3(0.76, 0.44, 1.45), 0.7, EMBER)
	ball(_head, BLOOD, Vector3(-0.7, 0.34, 1.74), Vector3(0.1, 0.34, 0.1), {"glow": 1.0}, 0)
	ball(_head, BLOOD, Vector3(0.74, 0.42, 1.82), Vector3(0.12, 0.44, 0.12), {"glow": 1.0}, 0)
	_drops = swarm(6, SLIME, 0.18, {"glow": 0.6})


func _bottom() -> void:
	for side: float in [-1.0, 1.0]:
		_horn(side, BONES[level].lightened(0.12))
		tube(_head, BONES[level].lightened(0.2), Vector3(side * 0.6, 2.35, 0.1), 0.0, 0.2, 0.95, {}, Vector3(0.0, 0.0, -side * 18.0))
	_fangs(1.15)
	ball(_head, HOLE, Vector3(0.0, 1.45, 1.18), Vector3(1.85, 0.8, 0.6))
	for index: int in 7:
		var x: float = -0.72 + index * 0.24
		tube(_head, TOOTH, Vector3(x, 1.68 - absf(x) * 0.12, 1.46), 0.09, 0.0, 0.34)
		tube(_head, TOOTH, Vector3(x + 0.1, 1.23 + absf(x) * 0.12, 1.46), 0.0, 0.09, 0.3)
	for spot: Vector4 in [Vector4(-0.78, 0.38, 1.5, 0.72), Vector4(0.8, 0.46, 1.52, 0.9), Vector4(-1.25, 1.35, 0.95, 0.42), Vector4(1.3, 1.45, 0.9, 0.5), Vector4(-1.45, -0.35, 0.85, 0.34), Vector4(0.15, 2.15, 0.85, 0.46), Vector4(1.42, -0.42, 0.9, 0.3)]:
		_eyes.append(eye(_head, Vector3(spot.x, spot.y, spot.z), spot.w))
	for index: int in 6:
		var side: float = -1.0 if index % 2 == 0 else 1.0
		_chain(Vector3(side * (0.35 + index * 0.18), -1.45 + (index / 2) * 0.32, 0.5), Vector3(side * (0.18 + index * 0.02), -0.12 + (index / 2) * 0.08, 0.06), 9, 0.36, FEELER.darkened(0.1), 0.26, 2.4 + index * 0.6)
	_drops = swarm(8, BLOOD, 0.18, {"glow": 0.5})


func _chain(from: Vector3, step: Vector3, count: int, size: float, color: Color, sway: float, speed: float) -> void:
	var links: Array[MeshInstance3D] = []
	for index: int in count:
		links.append(ball(_head, color.lightened(index * 0.02), from + step * index, Vector3.ONE * size * (1.0 - index * 0.07), {}, 1))
	_chains.append({"links": links, "from": from, "step": step, "sway": sway, "speed": speed})


func _blacken() -> void:
	var dark: StandardMaterial3D = StandardMaterial3D.new()
	dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dark.albedo_color = Balance.SKULL_LOCKED
	for skin: MeshInstance3D in skins:
		skin.material_override = dark


func _process(delta: float) -> void:
	if not visible:
		return
	_time += delta
	var fury: float = float(level) / 5.0
	var shake: float = Balance.SKULL_SHAKE * fury * fury
	_head.position = Vector3(sin(_time * 41.0) * shake, sin(_time * 1.7) * 0.12 + sin(_time * 53.0) * shake, 0.0)
	_head.rotation_degrees = Vector3(sin(_time * 1.1) * 5.0, sin(_time * 0.8) * 14.0, sin(_time * 0.6) * (3.0 + fury * 5.0))
	var snap: float = pow(maxf(sin(_time * (1.6 + fury * 5.0)), 0.0), 3.0)
	_jaw.rotation_degrees.x = snap * (8.0 + fury * 24.0)
	if level == 5 and centre:
		var lunge: float = pow(maxf(sin(_time * 1.35), 0.0), 8.0)
		_head.position.z = lunge * Balance.SKULL_LUNGE
	for chain: Dictionary in _chains:
		var links: Array = chain["links"]
		var from: Vector3 = chain["from"]
		var step: Vector3 = chain["step"]
		for index: int in links.size():
			var wave: float = sin(_time * float(chain["speed"]) - index * 0.7) * float(chain["sway"]) * index / links.size()
			var link: MeshInstance3D = links[index]
			link.position = from + step * index + Vector3(wave, wave * 0.6, wave * 0.4)
	for index: int in _pupils.size():
		_pupils[index].visible = fposmod(_time + index * 0.13, 3.7) > 0.12
	if not _eyes.is_empty():
		for index: int in _eyes.size():
			look([_eyes[index]], 1.0 if fposmod(_time * 1.3 + index * 0.77, 3.1) < 0.14 else 0.0, false, Vector2(sin(_time * 1.9 + index), cos(_time * 1.4 + index * 2.0)))
	if _dangle != null:
		_dangle.rotation_degrees.z = sin(_time * 2.3) * 16.0
	if not _flies.is_empty():
		flies(_flies, Vector3(0.0, 0.8, 1.0), 2.4, _time * 0.35)
	if not _drops.is_empty():
		drips(_drops, [Vector3(-0.6, -1.7, 1.2), Vector3(0.5, -1.9, 1.25), Vector3(0.05, -2.2, 1.1)], 1.5, _time * 0.4, 0.16)
