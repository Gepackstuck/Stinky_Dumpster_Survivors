class_name TiltSolid
extends RefCounted

const SHADER: Shader = preload("res://assets/shaders/tilt_solid.gdshader")
const SHADOW_SHADER: Shader = preload("res://assets/shaders/tilt_solid_shadow.gdshader")
const BATCH_SHADER: Shader = preload("res://assets/shaders/tilt_solid_batch.gdshader")
const SHADOW_BATCH_SHADER: Shader = preload("res://assets/shaders/tilt_solid_shadow_batch.gdshader")
const SolidBucket = preload("res://scripts/tilt/tilt_solid_bucket.gd")
const SolidBatch = preload("res://scripts/tilt/tilt_solid_batch.gd")
const MODELS_PATH: String = "res://assets/hd/props3d.json"
const MODELS_DIR: String = "res://assets/hd/props3d/"
const TRIMMED_PATH: String = "res://assets/hd/props_tilt.json"
const TRIMMED_DIR: String = "res://assets/hd/props_tilt/"
const KINDS_PATH: String = "res://assets/hd/props3d_new.json"
const SHADE_FRONT: Color = Color(1.0, 1.0, 1.0)
const SHADE_BACK: Color = Color(0.62, 0.62, 0.66)
const SHADE_SIDE: Color = Color(0.74, 0.74, 0.8)
const SHADE_TOP: Color = Color(1.16, 1.14, 1.1)
const SHADE_UNDER: Color = Color(0.45, 0.45, 0.5)
const EDGE_SIDE: Color = Color(0.42, 0.4, 0.46)
const EDGE_TOP: Color = Color(0.66, 0.63, 0.66)
const EDGE_UNDER: Color = Color(0.3, 0.28, 0.34)

static var _models: Dictionary = {}
static var _trimmed: Dictionary = {}
static var _meshes: Dictionary = {}
static var _materials: Dictionary = {}
static var _kinds: Dictionary = {}
static var _tinted: Dictionary = {}

var body: MeshInstance3D = null
var shadow: MeshInstance3D = null
var _basis: Basis = Basis.IDENTITY
var _body_bucket: SolidBucket = null
var _shadow_bucket: SolidBucket = null
var _body_index: int = -1
var _shadow_index: int = -1
var _transform: Transform3D = Transform3D.IDENTITY
var _tint: Color = Color.WHITE
var _shift: float = 0.0


static func prop(parent: Node3D, name: String, at: Vector2, world_w: float, mirrored: bool, tint: Color, casts: bool = true) -> TiltSolid:
	_load()
	var base: String = ArenaProps._base(name)
	var chance: int = absi(hash(Vector2i(at)))
	var yaw: float = deg_to_rad(float(chance % 1000) / 1000.0 * 2.0 - 1.0) * Balance.TILT_PROP_YAW_DEG
	var variant: String = name if _models.has(name) else "%s_%d" % [base, chance % 3]
	if _models.has(variant):
		var model: Dictionary = _models[variant]
		var texture: Texture2D = load(MODELS_DIR + variant + ".png")
		var built: TiltSolid = _stand(parent, _model_mesh(variant, model, texture), texture, at, world_w / float(model["width"]), yaw + (PI if mirrored else 0.0), 0.0, tint, false, casts)
		if TiltLights.target != null and not parent is TiltStandins:
			TiltLights.target.attach(model, built._transform)
		return built
	var picture: Texture2D = load((TRIMMED_DIR if _trimmed.has(name) else ArenaProps.DIR) + name + ".png")
	var whole: Rect2 = Rect2(Vector2.ZERO, picture.get_size())
	var lying: bool = base in Balance.TILT_LYING or _is_junk(name)
	var depth: float = Balance.TILT_LYING_DEPTH if lying else Balance.TILT_THICKNESS.get(base, Balance.TILT_THICKNESS_DEFAULT)
	var size: float = float(_trimmed[name]["scale"]) if _trimmed.has(name) else world_w / whole.size.x
	if _trimmed.has(name):
		size *= world_w / maxf(float(_trimmed[name]["width"]), 1.0)
	var mesh: ArrayMesh = _slab_mesh(picture, whole, depth / maxf(size, 0.001))
	var made: TiltSolid = _stand(parent, mesh, picture, at, size, yaw * (3.0 if lying else 1.0), -PI * 0.5 if lying else 0.0, tint, mirrored, casts and not lying)
	return made


static func slab(parent: Node3D, texture: Texture2D, region: Rect2, at: Vector2, size: float, depth: float, yaw: float, mirrored: bool, tint: Color) -> TiltSolid:
	var picture: Texture2D = TiltSprite.plain(texture)
	var lying: bool = region.size.x > region.size.y * Balance.TILT_LYING_ASPECT
	var thick: float = Balance.TILT_LYING_DEPTH if lying else depth
	return _stand(parent, _slab_mesh(picture, region, thick / maxf(size, 0.001)), picture, at, size, yaw, -PI * 0.5 if lying else 0.0, tint, mirrored, true)


static func new_kinds(widest: float) -> Array:
	_load()
	var fitting: Array = _kinds["new"].reduce(func(found: Array, kind: String) -> Array:
		if model_width(kind + "_0") <= widest:
			found.append(kind)
		return found
	, [])
	return fitting


static func debris_kinds() -> Array:
	_load()
	return _kinds["debris"]


static func model_width(name: String) -> float:
	_load()
	return float(_models[name]["width"])


static func swappable(name: String) -> bool:
	_load()
	var base: String = ArenaProps._base(name)
	return not base in Balance.TILT_LYING and not _is_junk(name)


static func burns(name: String) -> bool:
	_load()
	return _models.has(name) and _models[name].has("fires")


func pose(at: Vector2, size: float) -> void:
	_set_place(Transform3D(_basis * Basis.from_scale(Vector3.ONE * size), TiltSprite.ground_point(at)))


func slide_frame(offset: float) -> void:
	_shift = offset
	if body != null:
		body.set_instance_shader_parameter(&"shift", offset)
	if shadow != null:
		shadow.set_instance_shader_parameter(&"shift", offset)
	_push_custom()


func paint(tint: Color) -> void:
	_tint = tint
	if body != null:
		body.set_instance_shader_parameter(&"tint", Vector4(tint.r, tint.g, tint.b, tint.a))
	if shadow != null:
		shadow.set_instance_shader_parameter(&"tint", Vector4(0.0, 0.0, 0.0, Balance.TILT_SHADOW_COLOR.a * tint.a))
	_push_custom()


func move_to(at: Vector2) -> void:
	_set_place(Transform3D(_transform.basis, TiltSprite.ground_point(at)))


func free_parts() -> void:
	if body != null:
		body.queue_free()
	if shadow != null:
		shadow.queue_free()
	if _body_bucket != null:
		_body_bucket.set_custom(_body_index, Color(_shift, 0.0, 0.0, 0.0))
	if _shadow_bucket != null:
		_shadow_bucket.set_custom(_shadow_index, Color(_shift, 0.0, 0.0, 0.0))


func _set_place(place: Transform3D) -> void:
	_transform = place
	if body != null:
		body.transform = place
	if shadow != null:
		shadow.transform = place
	if _body_bucket != null:
		_body_bucket.set_transform(_body_index, place)
	if _shadow_bucket != null:
		_shadow_bucket.set_transform(_shadow_index, place)


func _push_custom() -> void:
	if _body_bucket != null:
		_body_bucket.set_custom(_body_index, Color(_shift, _tint.a, 0.0, 0.0))
	if _shadow_bucket != null:
		_shadow_bucket.set_custom(_shadow_index, Color(_shift, Balance.TILT_SHADOW_COLOR.a * _tint.a, 0.0, 0.0))


static func _is_junk(name: String) -> bool:
	return _trimmed.has(name) and _trimmed[name].get("junk", false)


static func _load() -> void:
	if not _models.is_empty():
		return
	_models = JSON.parse_string(FileAccess.get_file_as_string(MODELS_PATH))
	_trimmed = JSON.parse_string(FileAccess.get_file_as_string(TRIMMED_PATH))
	_kinds = JSON.parse_string(FileAccess.get_file_as_string(KINDS_PATH))


static func _stand(parent: Node3D, mesh: ArrayMesh, texture: Texture2D, at: Vector2, size: float, yaw: float, tip: float, tint: Color, mirrored: bool = false, casts: bool = true) -> TiltSolid:
	var made: TiltSolid = TiltSolid.new()
	var turn: Basis = Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, tip)
	var basis: Basis = turn * Basis.from_scale(Vector3(-size if mirrored else size, size, size) * Balance.TILT_UNIT)
	var lift: float = 0.0 if tip == 0.0 else Balance.TILT_LYING_DEPTH * 0.5 * Balance.TILT_UNIT
	var place: Transform3D = Transform3D(basis, TiltSprite.ground_point(at) + Vector3(0.0, lift, 0.0))
	made._basis = basis
	made._transform = place
	made._tint = tint
	if SolidBatch.supports(parent):
		var body_mesh: ArrayMesh = _tinted_mesh(mesh, Color(tint.r, tint.g, tint.b))
		made._body_bucket = SolidBatch.bucket(parent, body_mesh, _material(texture, BATCH_SHADER))
		made._body_index = made._body_bucket.add(place, Color(0.0, tint.a, 0.0, 0.0))
		if casts:
			var shadow_material: ShaderMaterial = _material(texture, SHADOW_BATCH_SHADER)
			made._shadow_bucket = SolidBatch.bucket(parent, mesh, shadow_material)
			made._shadow_bucket.expand = Vector3(2.0, 0.5, 2.0)
			made._shadow_index = made._shadow_bucket.add(place, Color(0.0, Balance.TILT_SHADOW_COLOR.a * tint.a, 0.0, 0.0))
		return made
	made.body = _instance(parent, mesh, _material(texture, SHADER))
	made.shadow = _instance(parent, mesh, _material(texture, SHADOW_SHADER))
	made.shadow.custom_aabb = mesh.get_aabb().grow(mesh.get_aabb().get_longest_axis_size())
	made.body.transform = place
	made.shadow.transform = place
	made.paint(tint)
	made.shadow.visible = casts
	return made


static func _tinted_mesh(mesh: ArrayMesh, tint: Color) -> ArrayMesh:
	var key: Array = [mesh, roundi(tint.r * 255.0), roundi(tint.g * 255.0), roundi(tint.b * 255.0)]
	if _tinted.has(key):
		var found: ArrayMesh = _tinted[key]
		return found
	var made: ArrayMesh = ArrayMesh.new()
	for surface: int in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(surface)
		var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
		for index: int in colors.size():
			var color: Color = colors[index]
			colors[index] = Color(color.r * tint.r, color.g * tint.g, color.b * tint.b, color.a)
		arrays[Mesh.ARRAY_COLOR] = colors
		made.add_surface_from_arrays(mesh.surface_get_primitive_type(surface), arrays)
	_tinted[key] = made
	return made


static func _instance(parent: Node3D, mesh: ArrayMesh, material: ShaderMaterial) -> MeshInstance3D:
	var made: MeshInstance3D = MeshInstance3D.new()
	made.mesh = mesh
	made.material_override = material
	made.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(made)
	return made


static func _material(texture: Texture2D, shader: Shader) -> ShaderMaterial:
	var key: Array = [texture, shader]
	if not _materials.has(key):
		var material: ShaderMaterial = ShaderMaterial.new()
		material.shader = shader
		material.set_shader_parameter(&"sheet", texture)
		if shader == SHADOW_SHADER or shader == SHADOW_BATCH_SHADER:
			material.set_shader_parameter(&"cast", Balance.TILT_SHADOW_DIR)
			material.render_priority = -1
		else:
			material.set_shader_parameter(&"self_light", Balance.TILT_SOLID_SELF_LIGHT)
		_materials[key] = material
	var made: ShaderMaterial = _materials[key]
	return made


static func _quad(tool: SurfaceTool, corners: Array[Vector3], uvs: Array[Vector2], shade: Color) -> void:
	for index: int in [0, 1, 2, 0, 2, 3]:
		tool.set_color(shade)
		tool.set_uv(uvs[index])
		tool.add_vertex(corners[index])


static func _uvs(rect: Array, sheet: Vector2) -> Array[Vector2]:
	var from: Vector2 = Vector2(rect[0], rect[1]) / sheet
	var to: Vector2 = Vector2(rect[0] + rect[2], rect[1] + rect[3]) / sheet
	return [from, Vector2(to.x, from.y), to, Vector2(from.x, to.y)]


static func _model_mesh(name: String, model: Dictionary, texture: Texture2D) -> ArrayMesh:
	if _meshes.has(name):
		return _meshes[name]
	var tool: SurfaceTool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var sheet: Vector2 = texture.get_size()
	for part: Dictionary in model["parts"]:
		match part["shape"]:
			"box":
				_add_box(tool, part, sheet)
			"cyl":
				_add_cylinder(tool, part, sheet)
			_:
				_add_panel(tool, part, sheet)
	_meshes[name] = tool.commit()
	return _meshes[name]


static func _placing(part: Dictionary) -> Transform3D:
	var at: Array = part["at"]
	var turn: Basis = Basis(Vector3.UP, deg_to_rad(part.get("yaw", 0.0))) * Basis(Vector3.RIGHT, deg_to_rad(part.get("tilt", 0.0)))
	return Transform3D(turn, Vector3(at[0], at[1], at[2]))


static func _add_box(tool: SurfaceTool, part: Dictionary, sheet: Vector2) -> void:
	var size: Array = part["size"]
	var taper: Array = part["taper"]
	var place: Transform3D = _placing(part)
	var low: Vector2 = Vector2(size[0], size[2]) * 0.5
	var high: Vector2 = low * Vector2(taper[0], taper[1])
	var top: float = size[1]
	var a: Vector3 = place * Vector3(-high.x, top, high.y)
	var b: Vector3 = place * Vector3(high.x, top, high.y)
	var c: Vector3 = place * Vector3(low.x, 0.0, low.y)
	var d: Vector3 = place * Vector3(-low.x, 0.0, low.y)
	var e: Vector3 = place * Vector3(-high.x, top, -high.y)
	var f: Vector3 = place * Vector3(high.x, top, -high.y)
	var g: Vector3 = place * Vector3(low.x, 0.0, -low.y)
	var h: Vector3 = place * Vector3(-low.x, 0.0, -low.y)
	var faces: Dictionary = part["faces"]
	_quad(tool, [a, b, c, d], _uvs(faces["front"], sheet), SHADE_FRONT)
	_quad(tool, [f, e, h, g], _uvs(faces["back"], sheet), SHADE_BACK)
	_quad(tool, [b, f, g, c], _uvs(faces["side"], sheet), SHADE_SIDE)
	_quad(tool, [e, a, d, h], _uvs(faces["side"], sheet), SHADE_SIDE)
	_quad(tool, [e, f, b, a], _uvs(faces["top"], sheet), SHADE_TOP)
	_quad(tool, [d, c, g, h], _uvs(faces["side"], sheet), SHADE_UNDER)


static func _add_cylinder(tool: SurfaceTool, part: Dictionary, sheet: Vector2) -> void:
	var place: Transform3D = _placing(part)
	var along_z: bool = part["axis"] == "z"
	var radius: float = part["radius"]
	var upper: float = part["top_radius"]
	var height: float = part["height"]
	var side: Array = part["faces"]["side"]
	var cap: Array = part["faces"]["top"]
	var count: int = Balance.TILT_SOLID_CIRCLE
	var point: Callable = func(turn: float, far: bool) -> Vector3:
		var reach: float = upper if far else radius
		if along_z:
			return place * Vector3(cos(turn) * reach, sin(turn) * reach, height * (0.5 if far else -0.5))
		return place * Vector3(cos(turn) * reach, height if far else 0.0, sin(turn) * reach)
	for i: int in count:
		var from: float = TAU * float(i) / float(count)
		var to: float = TAU * float(i + 1) / float(count)
		var strip: Array = [side[0] + side[2] * float(i) / float(count), side[1], float(side[2]) / float(count), side[3]]
		var middle: float = (from + to) * 0.5
		var facing: float = cos(middle) * 0.5 + 0.5 if along_z else sin(middle) * 0.5 + 0.5
		var shade: Color = SHADE_BACK.lerp(SHADE_FRONT, facing)
		_quad(tool, [point.call(from, true), point.call(to, true), point.call(to, false), point.call(from, false)], _uvs(strip, sheet), shade)
		for far: bool in ([true, false] if along_z else [true]):
			var center: Vector3 = place * (Vector3(0.0, 0.0, height * (0.5 if far else -0.5)) if along_z else Vector3(0.0, height, 0.0))
			var middle_uv: Vector2 = Vector2(cap[0] + cap[2] * 0.5, cap[1] + cap[3] * 0.5)
			var half: Vector2 = Vector2(cap[2], cap[3]) * 0.5
			var cap_shade: Color = (SHADE_FRONT if far else SHADE_BACK) if along_z else SHADE_TOP
			tool.set_color(cap_shade)
			tool.set_uv(middle_uv / sheet)
			tool.add_vertex(center)
			for turn: float in [from, to]:
				tool.set_color(cap_shade)
				tool.set_uv((middle_uv + Vector2(cos(turn), sin(turn)) * half) / sheet)
				tool.add_vertex(point.call(turn, far))


static func _add_panel(tool: SurfaceTool, part: Dictionary, sheet: Vector2) -> void:
	var size: Array = part["size"]
	var place: Transform3D = _placing(part)
	var half: float = size[0] * 0.5
	var top: float = size[1]
	_quad(tool, [place * Vector3(-half, top, 0.0), place * Vector3(half, top, 0.0), place * Vector3(half, 0.0, 0.0), place * Vector3(-half, 0.0, 0.0)], _uvs(part["faces"]["front"], sheet), SHADE_FRONT)


static func _slab_mesh(texture: Texture2D, region: Rect2, depth: float) -> ArrayMesh:
	var key: Array = [texture, region, snappedf(depth, 1.0)]
	if _meshes.has(key):
		return _meshes[key]
	var image: Image = texture.get_image()
	if image.is_compressed():
		image.decompress()
	var piece: Image = image.get_region(Rect2i(region))
	var used: Rect2i = piece.get_used_rect()
	var sheet: Vector2 = texture.get_size()
	var tool: SurfaceTool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var half: float = maxf(depth, 0.5) * 0.5
	var left: float = -float(used.size.x) * 0.5
	var top: float = float(used.size.y)
	var edge: float = left - float(used.position.x)
	var far: float = edge + region.size.x
	var height: float = float(used.end.y)
	var uvs: Array[Vector2] = _uvs([region.position.x, region.position.y, region.size.x, height], sheet)
	for side: float in [half, -half]:
		_quad(tool, [Vector3(edge, height, side), Vector3(far, height, side), Vector3(far, 0.0, side), Vector3(edge, 0.0, side)], uvs, SHADE_FRONT if side > 0.0 else SHADE_BACK)
	var steps: Array[Vector2i] = [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]
	for y: int in range(used.position.y, used.end.y):
		for x: int in range(used.position.x, used.end.x):
			if piece.get_pixel(x, y).a < 0.5:
				continue
			for step: Vector2i in steps:
				var next: Vector2i = Vector2i(x, y) + step
				if Rect2i(Vector2i.ZERO, piece.get_size()).has_point(next) and piece.get_pixelv(next).a >= 0.5:
					continue
				var inner: Vector2i = Vector2i(x, y) - step * 2
				if not Rect2i(Vector2i.ZERO, piece.get_size()).has_point(inner) or piece.get_pixelv(inner).a < 0.5:
					inner = Vector2i(x, y)
				var uv: Vector2 = (region.position + Vector2(inner) + Vector2(0.5, 0.5)) / sheet
				var x0: float = left + float(x - used.position.x)
				var y1: float = top - float(y - used.position.y)
				var x1: float = x0 + 1.0
				var y0: float = y1 - 1.0
				var from: Vector2 = Vector2(x0, y1)
				var to: Vector2 = Vector2(x1, y1)
				if step == Vector2i.DOWN:
					from = Vector2(x0, y0)
					to = Vector2(x1, y0)
				elif step == Vector2i.LEFT:
					to = Vector2(x0, y0)
				elif step == Vector2i.RIGHT:
					from = Vector2(x1, y1)
					to = Vector2(x1, y0)
				var shade: Color = EDGE_TOP if step == Vector2i.UP else (EDGE_UNDER if step == Vector2i.DOWN else EDGE_SIDE)
				_quad(tool, [Vector3(from.x, from.y, half), Vector3(to.x, to.y, half), Vector3(to.x, to.y, -half), Vector3(from.x, from.y, -half)], [uv, uv, uv, uv], shade)
	_meshes[key] = tool.commit()
	return _meshes[key]
