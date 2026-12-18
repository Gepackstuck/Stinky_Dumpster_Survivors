class_name TiltStink
extends Node3D

const RING_SHADER: Shader = preload("res://assets/shaders/tilt_stink_ring.gdshader")
const FUME_SHADER: Shader = preload("res://assets/shaders/tilt_stink_fume.gdshader")

var _rings: MultiMesh
var _fumes: MultiMesh
var _view: TiltView = null
var _slot_ids: PackedInt64Array = PackedInt64Array()
var _positions: PackedVector2Array = PackedVector2Array()


func setup(view: TiltView = null) -> void:
	_view = view
	_slot_ids.resize(Balance.TILT_STINK_MAX)
	_positions.resize(Balance.TILT_STINK_MAX)
	_rings = _field(RING_SHADER, 1)
	_fumes = _field(FUME_SHADER, 4)


func _process(_delta: float) -> void:
	var used: int = 0
	var flat: Basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3.ONE * Balance.TILT_STINK_RING * Balance.TILT_UNIT)
	var upright: Basis = TiltLights.facing() * Basis.from_scale(Vector3(Balance.TILT_STINK_FUME.x, Balance.TILT_STINK_FUME.y, 1.0) * Balance.TILT_UNIT)
	for node: Node in get_tree().get_nodes_in_group(&"pickups"):
		if used >= Balance.TILT_STINK_MAX:
			break
		if not node is XpPickup or not node.visible:
			continue
		var gem: XpPickup = node
		if _view != null and not _view.in_view(gem.global_position, Balance.TILT_OFFSCREEN_MARGIN):
			continue
		# The shader animates stationary pickups. A slot can be reused after collection.
		var id: int = gem.get_instance_id()
		var position_2d: Vector2 = gem.global_position
		var replaced: bool = _slot_ids[used] != id
		if replaced:
			_slot_ids[used] = id
			var data: Color = Color(float(id % 997) / 997.0, 0.0, 0.0)
			_rings.set_instance_custom_data(used, data)
			_fumes.set_instance_custom_data(used, data)
		if replaced or _positions[used] != position_2d:
			_positions[used] = position_2d
			var at: Vector3 = TiltSprite.ground_point(position_2d + Vector2(0.0, Balance.TILT_PICKUP_FOOT))
			_rings.set_instance_transform(used, Transform3D(flat, at + Vector3(0.0, 0.016, 0.0)))
			_fumes.set_instance_transform(used, Transform3D(upright, at + upright.y * 0.55))
		used += 1
	if _rings.visible_instance_count != used:
		_rings.visible_instance_count = used
		_fumes.visible_instance_count = used


func _field(shader: Shader, priority: int) -> MultiMesh:
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = shader
	material.render_priority = priority
	var quad: QuadMesh = QuadMesh.new()
	quad.material = material
	var many: MultiMesh = MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = quad
	many.instance_count = Balance.TILT_STINK_MAX
	many.visible_instance_count = 0
	var holder: MultiMeshInstance3D = MultiMeshInstance3D.new()
	holder.multimesh = many
	holder.custom_aabb = AABB(Vector3(-100.0, -10.0, -100.0), Vector3(200.0, 20.0, 200.0))
	holder.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(holder)
	return many
