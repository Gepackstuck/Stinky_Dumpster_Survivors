extends Node3D

const TOON: Shader = preload("res://assets/shaders/actor3d_toon.gdshader")
const INK: Shader = preload("res://assets/shaders/actor3d_ink.gdshader")
const BLACK: Color = Color(0.03, 0.02, 0.03)
const WHITE: Color = Color(0.95, 0.94, 0.9)

static var _paints: Dictionary = {}
static var _meshes: Dictionary = {}
static var _ink: ShaderMaterial = null
static var _thin: ShaderMaterial = null

var skins: Array[MeshInstance3D] = []
var worn: float = 0.0


func prepare() -> void:
	if _ink != null:
		return
	_ink = ShaderMaterial.new()
	_thin = ShaderMaterial.new()
	_ink.shader = INK
	_thin.shader = INK
	_thin.set_shader_parameter(&"width", 0.012)


func paint(color: Color, extra: Dictionary = {}, outline: int = 2) -> ShaderMaterial:
	var key: Array = [color, extra, outline, worn]
	if not _paints.has(key):
		var material: ShaderMaterial = ShaderMaterial.new()
		material.shader = TOON
		material.set_shader_parameter(&"base", color)
		material.set_shader_parameter(&"worn", worn)
		if not extra.has("glow"):
			material.set_shader_parameter(&"grime", 0.25 if color == WHITE or color == BLACK else 1.0)
		for name: String in extra:
			material.set_shader_parameter(name, extra[name])
		if outline > 0:
			material.next_pass = _ink if outline == 2 else _thin
		_paints[key] = material
	return _paints[key]


static func _shared(mesh: Mesh) -> Mesh:
	var key: Array = [mesh.get_class()]
	for property: StringName in [&"size", &"radius", &"height", &"top_radius", &"bottom_radius", &"inner_radius", &"outer_radius", &"radial_segments", &"rings", &"ring_segments"]:
		key.append(mesh.get(property))
	if not _meshes.has(key):
		_meshes[key] = mesh
	return _meshes[key]


func joint(parent: Node3D, at: Vector3) -> Node3D:
	var made: Node3D = Node3D.new()
	made.position = at
	parent.add_child(made)
	return made


func part(parent: Node3D, mesh: Mesh, material: Material, at: Vector3, size: Vector3 = Vector3.ONE, turn: Vector3 = Vector3.ZERO) -> MeshInstance3D:
	var made: MeshInstance3D = MeshInstance3D.new()
	made.mesh = _shared(mesh)
	made.material_override = material
	made.position = at
	made.scale = size
	made.rotation_degrees = turn
	parent.add_child(made)
	skins.append(made)
	return made


func ball(parent: Node3D, color: Color, at: Vector3, size: Vector3, extra: Dictionary = {}, outline: int = 2) -> MeshInstance3D:
	return part(parent, ball_mesh(), paint(color, extra, outline), at, size)


func tube(parent: Node3D, color: Color, at: Vector3, top: float, bottom: float, height: float, extra: Dictionary = {}, turn: Vector3 = Vector3.ZERO, outline: int = 2) -> MeshInstance3D:
	var key: Array = [&"tube", top, bottom, height]
	if not _meshes.has(key):
		var mesh: CylinderMesh = CylinderMesh.new()
		mesh.top_radius = top
		mesh.bottom_radius = bottom
		mesh.height = height
		mesh.radial_segments = 14
		mesh.rings = 1
		_meshes[key] = mesh
	return part(parent, _meshes[key], paint(color, extra, outline), at, Vector3.ONE, turn)


func capsule(parent: Node3D, color: Color, at: Vector3, radius: float, height: float, extra: Dictionary = {}, turn: Vector3 = Vector3.ZERO) -> MeshInstance3D:
	var key: Array = [&"capsule", radius, height]
	if not _meshes.has(key):
		var mesh: CapsuleMesh = CapsuleMesh.new()
		mesh.radius = radius
		mesh.height = height
		mesh.radial_segments = 12
		mesh.rings = 3
		_meshes[key] = mesh
	return part(parent, _meshes[key], paint(color, extra), at, Vector3.ONE, turn)


static func ball_mesh() -> Mesh:
	if not _meshes.has(&"ball"):
		var mesh: SphereMesh = SphereMesh.new()
		mesh.radius = 0.5
		mesh.height = 1.0
		mesh.radial_segments = 16
		mesh.rings = 9
		_meshes[&"ball"] = mesh
	return _meshes[&"ball"]


func box(parent: Node3D, color: Color, at: Vector3, size: Vector3, turn: Vector3 = Vector3.ZERO, extra: Dictionary = {}, outline: int = 2) -> MeshInstance3D:
	var key: Array = [&"box", size]
	if not _meshes.has(key):
		var mesh: BoxMesh = BoxMesh.new()
		mesh.size = size
		_meshes[key] = mesh
	return part(parent, _meshes[key], paint(color, extra, outline), at, Vector3.ONE, turn)


func ring(parent: Node3D, material: Material, at: Vector3, inner: float, outer: float, turn: Vector3 = Vector3.ZERO, size: Vector3 = Vector3.ONE) -> MeshInstance3D:
	var key: Array = [&"ring", inner, outer]
	if not _meshes.has(key):
		var mesh: TorusMesh = TorusMesh.new()
		mesh.inner_radius = inner
		mesh.outer_radius = outer
		mesh.rings = 24
		mesh.ring_segments = 8
		_meshes[key] = mesh
	return part(parent, _meshes[key], material, at, size, turn)


func puffs(group: Array[MeshInstance3D], from: Vector3, rise: float, size: float, t: float) -> void:
	for i: int in group.size():
		var life: float = fmod(t + float(i) / group.size(), 1.0)
		group[i].visible = true
		group[i].position = from + Vector3(sin(life * 8.0 + i) * 0.06, life * rise, 0.0)
		group[i].scale = Vector3.ONE * (size * 0.35 + life * size) * (1.0 - pow(life, 4.0))


func spray(group: Array[MeshInstance3D], from: Vector3, reach: float, t: float, size: float) -> void:
	for i: int in group.size():
		group[i].visible = t > 0.0 and t < 1.0
		group[i].position = from + Vector3(cos(i * 1.7) * t * reach, sin(t * PI) * (0.25 + 0.07 * (i % 3)) - t * from.y * 0.8, sin(i * 2.9) * t * reach * 0.6)
		group[i].scale = Vector3.ONE * size * (1.0 - t * 0.6)


func fume(group: Array[MeshInstance3D], at: Vector3, spread: float, t: float) -> void:
	for i: int in group.size():
		var side: float = -1.0 if i % 2 == 0 else 1.0
		var life: float = fmod(t * 2.0 + float(i / 2) * 0.23, 1.0)
		group[i].visible = true
		group[i].position = at + Vector3(side * (spread + life * 0.35), life * 0.4, 0.0)
		group[i].scale = Vector3.ONE * (0.06 + life * 0.15) * (1.0 - life * life)


static func hide_all(group: Array[MeshInstance3D]) -> void:
	for piece: MeshInstance3D in group:
		piece.visible = false


func eye(parent: Node3D, at: Vector3, size: float) -> Dictionary:
	var holder: Node3D = joint(parent, at)
	var open: Node3D = joint(holder, Vector3.ZERO)
	ball(open, WHITE, Vector3.ZERO, Vector3(size, size * 1.1, size * 0.6), {"vivid": 1.0})
	var pupil: MeshInstance3D = ball(open, BLACK, Vector3(0.0, 0.0, size * 0.3), Vector3.ONE * size * 0.42, {}, 0)
	ball(open, WHITE, Vector3(size * 0.08, size * 0.09, size * 0.5), Vector3.ONE * size * 0.13, {"glow": 1.0}, 0)
	for vein: int in 3:
		var angle: float = float(vein) * 2.3 + size * 40.0
		box(open, Color(0.8, 0.05, 0.08), Vector3(cos(angle) * size * 0.32, sin(angle) * size * 0.36, size * 0.265), Vector3(size * 0.26, size * 0.035, size * 0.03), Vector3(0.0, 0.0, rad_to_deg(angle)), {"glow": 0.2}, 0)
	var dead: Node3D = joint(holder, Vector3(0.0, 0.0, size * 0.34))
	for angle: float in [45.0, -45.0]:
		box(dead, BLACK, Vector3.ZERO, Vector3(size * 1.05, size * 0.22, size * 0.12), Vector3(0.0, 0.0, angle), {}, 0)
	dead.visible = false
	return {"open": open, "dead": dead, "pupil": pupil, "size": size}


func look(eyes: Array[Dictionary], lid: float, dead: bool, aim: Vector2 = Vector2.ZERO) -> void:
	for entry: Dictionary in eyes:
		entry["open"].visible = not dead
		entry["dead"].visible = dead
		entry["open"].scale = Vector3(1.0, maxf(1.0 - lid, 0.08), 1.0)
		entry["pupil"].position = Vector3(aim.x * entry["size"] * 0.18, aim.y * entry["size"] * 0.18, entry["size"] * 0.3)


func swarm(count: int, color: Color, size: float, extra: Dictionary = {}) -> Array[MeshInstance3D]:
	var made: Array[MeshInstance3D] = []
	for i: int in count:
		made.append(ball(self, color, Vector3.ZERO, Vector3.ONE * size, extra, 1))
	return made


func flies(group: Array[MeshInstance3D], middle: Vector3, reach: float, t: float) -> void:
	for i: int in group.size():
		var speed: float = float(1 + i % 3)
		var angle: float = t * TAU * speed + float(i) * 2.4
		group[i].visible = true
		group[i].position = middle + Vector3(cos(angle) * reach, sin(angle * 2.0 + i) * reach * 0.4, sin(angle) * reach * 0.7)


func drips(group: Array[MeshInstance3D], from: Array[Vector3], fall: float, t: float, size: float) -> void:
	for i: int in group.size():
		var life: float = fmod(t * 2.0 + float(i) * 0.37, 1.0)
		var origin: Vector3 = from[i % from.size()]
		group[i].visible = true
		group[i].position = origin + Vector3(0.0, -fall * life * life, 0.0)
		group[i].scale = Vector3(size, size * (1.0 + life * 1.3), size) * (1.0 - pow(life, 6.0))


func bottle(parent: Node3D, at: Vector3, glass: Color) -> Node3D:
	var holder: Node3D = joint(parent, at)
	tube(holder, glass, Vector3.ZERO, 0.065, 0.07, 0.22)
	tube(holder, glass, Vector3(0.0, 0.15, 0.0), 0.025, 0.045, 0.09)
	tube(holder, Color(0.85, 0.85, 0.7), Vector3(0.0, -0.01, 0.0), 0.072, 0.072, 0.07, {}, Vector3.ZERO, 0)
	return holder


func flash(amount: float) -> void:
	for skin: MeshInstance3D in skins:
		skin.set_instance_shader_parameter(&"flash", amount)


static func blink(time: float, every: float) -> float:
	var phase: float = fmod(time, every)
	return 1.0 if phase > every - 0.14 else 0.0


static func gate(edge: float, value: float) -> float:
	return 1.0 if value >= edge else 0.0


static func ease_out(t: float) -> float:
	return 1.0 - pow(1.0 - clampf(t, 0.0, 1.0), 3.0)


static func window(t: float, rise: float, fall: float, span: float = 0.18) -> float:
	return ease_out((t - rise) / span) * (1.0 - ease_out((t - fall) / span))


static func swell(t: float, from: float, to: float) -> float:
	return sin(clampf((t - from) / (to - from), 0.0, 1.0) * PI)
