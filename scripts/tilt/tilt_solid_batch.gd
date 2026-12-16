extends RefCounted

const Bucket = preload("res://scripts/tilt/tilt_solid_bucket.gd")

static var _buckets: Dictionary = {}
static var _closed: Dictionary = {}


static func reset() -> void:
	_buckets.clear()
	_closed.clear()


static func supports(parent: Node3D) -> bool:
	if parent == null or _closed.has(parent.get_instance_id()):
		return false
	var script: Script = parent.get_script()
	if script == null:
		return false
	var file: String = script.resource_path.get_file()
	return file == "tilt_dressing.gd" or file == "tilt_outskirts.gd" or file == "tilt_arena.gd"


static func bucket(parent: Node3D, mesh: Mesh, material: ShaderMaterial) -> Bucket:
	var key: Array = [parent.get_instance_id(), mesh.get_instance_id(), material.get_instance_id()]
	if _buckets.has(key):
		var found: Bucket = _buckets[key]
		return found
	var made: Bucket = Bucket.new()
	made.parent = parent
	made.mesh = mesh
	made.material = material
	_buckets[key] = made
	return made


static func flush() -> void:
	for key: Array in _buckets.keys():
		var made: Bucket = _buckets[key]
		_closed[made.parent.get_instance_id()] = true
		made.build()
	_buckets.clear()
