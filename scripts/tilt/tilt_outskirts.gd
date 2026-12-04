class_name TiltOutskirts
extends Node3D

const FRAMES: int = 4
const FLOOR_SHADER: Shader = preload("res://assets/shaders/tilt_floor.gdshader")

var materials: Array[ShaderMaterial] = []
var _border: ArenaBorder
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _meta: Dictionary = {}
var _placed: Array[Vector3] = []
var _animated: Array[Dictionary] = []
var _time: float = 0.0
var _next: int = 0
var _owed: float = 0.0


func setup(border: ArenaBorder, paced: bool = false) -> void:
	_border = border
	_rng.seed = hash(GameState.seed_word) if GameState.seed_word != "" else randi()
	if FileAccess.file_exists(ArenaProps.META):
		_meta = JSON.parse_string(FileAccess.get_file_as_string(ArenaProps.META))
	var arena: float = Balance.ARENA_SIZE
	var near: float = Balance.ARENA_BORDER_THICKNESS
	var far: float = Balance.TILT_OUTSKIRTS_DEPTH
	var zones: Array[Rect2] = [
		Rect2(-far, -far, arena + far * 2.0, far - near),
		Rect2(-far, arena + near, arena + far * 2.0, far - near),
		Rect2(-far, -near, far - near, arena + near * 2.0),
		Rect2(arena + near, -near, far - near, arena + near * 2.0),
	]
	_add_backdrop(arena, far)
	for side: int in zones.size():
		_add_ground(zones[side], border.side_theme(side))
		_scatter(zones[side], border.side_theme(side))
		if paced:
			await get_tree().process_frame
			if not is_inside_tree():
				return
	_add_lamps(arena)


func _process(delta: float) -> void:
	if _animated.is_empty():
		return
	_time += delta
	_owed = minf(_owed + float(_animated.size()) * delta / ArenaBorder.DECOR_STEP_SEC, float(_animated.size()))
	var step: int = int(_time / ArenaBorder.DECOR_STEP_SEC)
	while _owed >= 1.0:
		_owed -= 1.0
		_next = (_next + 1) % _animated.size()
		var entry: Dictionary = _animated[_next]
		var made: TiltSolid = entry["copy"]
		var frame: int = (step + int(entry["phase"])) % FRAMES
		made.slide_frame(float(frame * int(entry["width"])) / float(entry["sheet"]))


func _add_backdrop(arena: float, far: float) -> void:
	var span: float = arena + far * 2.0
	_add_plane(Rect2(-far, -far, span, span), -0.02, _material(null, ArenaBorder.BACKDROP_COLOR, Vector2.ONE))


func _add_ground(zone: Rect2, theme: int) -> void:
	var texture: Texture2D = _border.ground_texture(theme)
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = FLOOR_SHADER
	material.set_shader_parameter(&"baked", texture)
	material.set_shader_parameter(&"relief", TiltView.RELIEF)
	material.set_shader_parameter(&"dapple", TiltView.DAPPLE)
	material.set_shader_parameter(&"uv_scale", zone.size / Vector2(texture.get_size()))
	material.set_shader_parameter(&"patch_strength", Balance.TILT_FLOOR_PATCH)
	materials.append(material)
	_add_plane(zone, -0.01, material)


func _material(texture: Texture2D, color: Color, repeat: Vector2) -> StandardMaterial3D:
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_texture = texture
	material.albedo_color = color
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
	material.uv1_scale = Vector3(repeat.x, repeat.y, 1.0)
	material.roughness = 1.0
	material.metallic_specular = 0.0
	return material


func _add_plane(zone: Rect2, height: float, material: Material) -> void:
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = zone.size * Balance.TILT_UNIT
	plane.material = material
	var mesh: MeshInstance3D = MeshInstance3D.new()
	mesh.mesh = plane
	mesh.position = TiltSprite.ground_point(zone.get_center()) + Vector3(0.0, height, 0.0)
	add_child(mesh)


func _scatter(zone: Rect2, theme: int) -> void:
	var cell: float = Balance.TILT_OUTSKIRTS_CELL
	for row: int in int(zone.size.y / cell):
		for column: int in int(zone.size.x / cell):
			if _rng.randf() > Balance.TILT_OUTSKIRTS_FILL:
				continue
			var at: Vector2 = zone.position + Vector2(column + _rng.randf_range(0.1, 0.9), row + _rng.randf_range(0.1, 0.9)) * cell
			_place(at, theme)


func _place(at: Vector2, theme: int) -> void:
	var big: bool = _rng.randf() < Balance.TILT_OUTSKIRTS_BIG_SHARE
	match theme:
		ArenaBorder.Zone.HOUSES:
			if big:
				_add_big(at, _border.HOUSE_TEXS)
			else:
				_add_hd_prop(at)
		ArenaBorder.Zone.SWAMP:
			if big:
				_add_big(at, _border.SWAMP_TEXS)
			else:
				_add_sheet(at, ArenaBorder.DECOR_TEXTURE, ArenaBorder.DECOR_SIZE)
		ArenaBorder.Zone.GRAVEYARD:
			if big:
				_add_themed(at, _border.DUMPS_TEX)
			elif _rng.randf() < 0.65:
				_add_themed(at, _border.TOMBS_TEX)
			else:
				_add_hd_prop(at)
		_:
			if _rng.randf() < 0.5:
				_add_hd_prop(at)
			else:
				_add_sheet(at, ArenaBorder.DECOR_TEXTURE, ArenaBorder.DECOR_SIZE)


func _add_themed(at: Vector2, texture: Texture2D) -> void:
	_add_sheet(at, texture, Vector2(texture.get_height() * 1.5, texture.get_height()))


func _add_big(at: Vector2, textures: Array[Texture2D]) -> void:
	var texture: Texture2D = textures[_rng.randi() % textures.size()]
	_add_sheet(at, texture, Vector2(float(texture.get_width()) / FRAMES, texture.get_height()), 1)


func _add_sheet(at: Vector2, texture: Texture2D, cell: Vector2, kinds: int = 0) -> void:
	if not _claim(at, cell.x * 0.5):
		return
	var count: int = kinds if kinds > 0 else int(texture.get_width() / (cell.x * FRAMES))
	var kind: int = _rng.randi() % maxi(count, 1)
	var region: Rect2 = Rect2(Vector2(kind * FRAMES * cell.x, 0.0), cell)
	var depth: float = clampf(cell.x * Balance.TILT_BORDER_DEPTH_SHARE, Balance.TILT_BORDER_DEPTH.x, Balance.TILT_BORDER_DEPTH.y)
	var yaw: float = deg_to_rad(_rng.randf_range(-0.5, 0.5) * Balance.TILT_PROP_YAW_DEG)
	var made: TiltSolid = TiltSolid.slab(self, texture, region, at, 1.0, depth, yaw, _rng.randf() < 0.5, Balance.TILT_OUTSKIRTS_TINT)
	_animated.append({"copy": made, "width": int(cell.x), "sheet": texture.get_width(), "phase": _rng.randi_range(0, FRAMES - 1)})


func _add_hd_prop(at: Vector2) -> void:
	var names: Array = _meta.keys().reduce(func(found: Array, key: String) -> Array:
		if not _meta[key].has("flat") and not _meta[key].has("light"):
			found.append(key)
		return found
	, [])
	if names.is_empty():
		return
	var pick: String = names[_rng.randi() % names.size()]
	var info: Dictionary = _meta[pick]
	var world_w: float = float(info["world_w"]) * _rng.randf_range(Balance.HD_PROPS_SIZE_MIN, Balance.HD_PROPS_SIZE_MAX)
	if _rng.randf() < Balance.TILT_NEW_OUTSKIRTS_SHARE:
		var kinds: Array = TiltSolid.new_kinds(INF)
		pick = "%s_%d" % [kinds[_rng.randi() % kinds.size()], _rng.randi() % 3]
		world_w = TiltSolid.model_width(pick) * _rng.randf_range(Balance.TILT_NEW_SIZE.x, Balance.TILT_NEW_SIZE.y) * 1.25
	if not _claim(at, world_w * 0.5):
		return
	TiltSolid.prop(self, pick, at, world_w, _rng.randf() < 0.5, Balance.TILT_OUTSKIRTS_TINT)


func _add_lamps(arena: float) -> void:
	var names: Array = _meta.keys().reduce(func(found: Array, key: String) -> Array:
		if _meta[key].has("light"):
			found.append(key)
		return found
	, [])
	if names.is_empty():
		return
	var step: float = Balance.TILT_OUTSKIRTS_LIGHT_STEP
	for index: int in int((arena + step) / step):
		for side: int in 4:
			var along: float = float(index) * step + _rng.randf_range(-step, step) * 0.25
			var depth: float = _rng.randf_range(Balance.TILT_OUTSKIRTS_LIGHT_DEPTH.x, Balance.TILT_OUTSKIRTS_LIGHT_DEPTH.y)
			var at: Vector2 = [Vector2(along, -depth), Vector2(along, arena + depth), Vector2(-depth, along), Vector2(arena + depth, along)][side]
			_add_lamp(names[_rng.randi() % names.size()], at)


func _add_lamp(pick: String, at: Vector2) -> void:
	var info: Dictionary = _meta[pick]
	var world_w: float = float(info["world_w"])
	var height: float = float(info["h"]) * world_w / float(info["w"])
	TiltSolid.prop(self, pick, at, world_w, false, Balance.TILT_OUTSKIRTS_TINT)
	if TiltSolid.burns(pick):
		return
	var spec: Dictionary = info["light"]
	var color: Array = spec["color"]
	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = Color(color[0], color[1], color[2])
	light.light_energy = float(spec["energy"]) * Balance.TILT_LAMP_ENERGY
	light.light_specular = 0.0
	light.omni_range = float(spec["radius"]) * 2.0 * Balance.TILT_UNIT
	light.omni_attenuation = Balance.TILT_LIGHT_ATTENUATION
	light.position = TiltSprite.ground_point(at) + Vector3(0.0, maxf(height * 0.7, Balance.TILT_LIGHT_MIN_HEIGHT) * Balance.TILT_UNIT, 0.0)
	add_child(light)


func _claim(at: Vector2, radius: float) -> bool:
	var taken: bool = _placed.any(func(other: Vector3) -> bool: return Vector2(other.x, other.y).distance_to(at) < (other.z + radius) * Balance.TILT_OUTSKIRTS_GAP)
	if not taken:
		_placed.append(Vector3(at.x, at.y, radius))
	return not taken
