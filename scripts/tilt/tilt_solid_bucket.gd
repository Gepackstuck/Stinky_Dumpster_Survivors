extends RefCounted

var parent: Node3D = null
var mesh: Mesh = null
var material: ShaderMaterial = null
var expand: Vector3 = Vector3.ZERO
var records_t: Array[Transform3D] = []
var records_c: Array[Color] = []
var multimesh: MultiMesh = null


func add(place: Transform3D, custom: Color) -> int:
	records_t.append(place)
	records_c.append(custom)
	return records_t.size() - 1


func set_transform(index: int, place: Transform3D) -> void:
	if multimesh != null:
		multimesh.set_instance_transform(index, place)
		return
	records_t[index] = place


func set_custom(index: int, custom: Color) -> void:
	if multimesh != null:
		multimesh.set_instance_custom_data(index, custom)
		return
	records_c[index] = custom


func build() -> void:
	if records_t.is_empty():
		return
	var box: AABB = mesh.get_aabb()
	var bounds: AABB = AABB()
	var first: bool = true
	for place: Transform3D in records_t:
		for corner: int in 8:
			var point: Vector3 = box.position + Vector3(box.size.x if corner & 1 else 0.0, box.size.y if corner & 2 else 0.0, box.size.z if corner & 4 else 0.0)
			var at: Vector3 = place * point
			if first:
				bounds = AABB(at, Vector3.ZERO)
				first = false
			else:
				bounds = bounds.expand(at)
	bounds.position -= expand
	bounds.size += expand * 2.0
	var many: MultiMesh = MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = mesh
	many.instance_count = records_t.size()
	for index: int in records_t.size():
		many.set_instance_transform(index, records_t[index])
		many.set_instance_custom_data(index, records_c[index])
	var holder: MultiMeshInstance3D = MultiMeshInstance3D.new()
	holder.multimesh = many
	holder.material_override = material
	holder.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.custom_aabb = bounds
	parent.add_child(holder)
	multimesh = many
	records_t.clear()
	records_c.clear()
