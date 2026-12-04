class_name TiltThicket
extends Node3D

const SHADER: Shader = preload("res://assets/shaders/tilt_thicket.gdshader")
const SHEET: Texture2D = preload("res://assets/hd/tilt/thicket.png")
const CELLS: int = 12
const CELL_ASPECT: float = 64.0 / 96.0

var material: ShaderMaterial = ShaderMaterial.new()
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _spots: Array[Dictionary] = []


func setup() -> void:
	_rng.randomize()
	material.shader = SHADER
	material.set_shader_parameter(&"sheet", SHEET)
	material.set_shader_parameter(&"cells", float(CELLS))
	var arena: float = Balance.ARENA_SIZE
	var far: float = Balance.TILT_OUTSKIRTS_DEPTH
	var inner: Rect2 = Rect2(-Balance.TILT_TORCH_DEPTH.x, -Balance.TILT_TORCH_DEPTH.x, arena + Balance.TILT_TORCH_DEPTH.x * 2.0, arena + Balance.TILT_TORCH_DEPTH.x * 2.0)
	var cell: float = Balance.TILT_THICKET_CELL
	var count: int = int((arena + far * 2.0) / cell)
	for row: int in count:
		for column: int in count:
			var at: Vector2 = Vector2(-far, -far) + Vector2(column + _rng.randf(), row + _rng.randf()) * cell
			if inner.has_point(at) or _rng.randf() > Balance.TILT_THICKET_FILL:
				continue
			_grow(at, _distance(at))
	for step: int in int(arena / Balance.TILT_THICKET_TUFT_STEP):
		var along: float = (float(step) + _rng.randf()) * Balance.TILT_THICKET_TUFT_STEP
		for at: Vector2 in [Vector2(along, 7.0), Vector2(7.0, along), Vector2(arena - 7.0, along), Vector2(along, arena - 5.0)]:
			if _rng.randf() < 0.55:
				_add(at, Balance.TILT_THICKET_LOW_CELLS[0], _rng.randf_range(8.0, 16.0), 0.75)
	_build()


func overgrow(path_x: float) -> void:
	_spots.clear()
	var arena: float = Balance.ARENA_SIZE
	var far: float = Balance.TILT_OUTSKIRTS_DEPTH
	var cell: float = Balance.EXIT_THICKET_CELL
	var count: int = int((arena + far * 2.0) / cell)
	var inside: Rect2 = Rect2(0.0, 0.0, arena, arena).grow(Balance.TILT_TORCH_DEPTH.x)
	for row: int in count:
		for column: int in count:
			var at: Vector2 = Vector2(-far, -far) + Vector2(column + _rng.randf(), row + _rng.randf()) * cell
			if inside.has_point(at) or (at.y > arena and absf(at.x - path_x) < Balance.EXIT_PATH_HALF):
				continue
			var tall: Vector2 = Balance.EXIT_TREE_NEAR if _distance(at) < Balance.TILT_THICKET_NEAR else Balance.EXIT_TREE_FAR
			_add(at, _rng.randi() % CELLS, _rng.randf_range(tall.x, tall.y), _rng.randf_range(Balance.EXIT_TREE_SHINE.x, Balance.EXIT_TREE_SHINE.y))
	_build()


func _distance(at: Vector2) -> float:
	var arena: float = Balance.ARENA_SIZE
	return maxf(maxf(-at.x, at.x - arena), maxf(-at.y, at.y - arena))


func _grow(at: Vector2, distance: float) -> void:
	var front: bool = at.y > Balance.ARENA_SIZE and distance < Balance.TILT_THICKET_FRONT_BAND
	if distance < Balance.TILT_THICKET_NEAR or front:
		var low: Vector2 = Balance.TILT_THICKET_NEAR_HEIGHT
		_add(at, Balance.TILT_THICKET_LOW_CELLS[_rng.randi() % Balance.TILT_THICKET_LOW_CELLS.size()], _rng.randf_range(low.x, low.y), 1.0)
		return
	var tall: Vector2 = Balance.TILT_THICKET_FAR_HEIGHT
	var depth: float = clampf((distance - Balance.TILT_THICKET_NEAR) / (Balance.TILT_OUTSKIRTS_DEPTH * 0.6), 0.0, 1.0)
	_add(at, _rng.randi() % CELLS, _rng.randf_range(tall.x, tall.y), lerpf(0.9, 0.3, depth))


func _add(at: Vector2, kind: int, height: float, shine: float) -> void:
	_spots.append({"at": at, "kind": kind, "height": height, "shine": shine})


func _build() -> void:
	var quad: QuadMesh = QuadMesh.new()
	quad.material = material
	var many: MultiMesh = MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = quad
	many.instance_count = _spots.size()
	var facing: Basis = TiltLights.facing()
	for i: int in _spots.size():
		var spot: Dictionary = _spots[i]
		var height: float = spot["height"]
		var mirrored: float = -1.0 if _rng.randf() < 0.5 else 1.0
		var basis: Basis = facing * Basis.from_scale(Vector3(height * CELL_ASPECT * mirrored, height, 1.0) * Balance.TILT_UNIT)
		many.set_instance_transform(i, Transform3D(basis, TiltSprite.ground_point(spot["at"]) + basis.y * 0.49))
		many.set_instance_custom_data(i, Color(float(spot["kind"]) / 255.0, _rng.randf(), spot["shine"]))
	var holder: MultiMeshInstance3D = MultiMeshInstance3D.new()
	holder.multimesh = many
	holder.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(holder)
