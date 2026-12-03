class_name PropBook
extends RefCounted

const FOLDER: String = "res://scripts/actors3d/props"

static var _owners: Dictionary = {}


static func ids() -> Array:
	if _owners.is_empty():
		for file: String in ResourceLoader.list_directory(FOLDER):
			if file.get_extension() != "gd":
				continue
			var source: GDScript = load("%s/%s" % [FOLDER, file])
			for method: Dictionary in source.get_script_method_list():
				var name: String = method["name"]
				if name.begins_with("m_"):
					_owners[StringName(name.substr(2))] = source
	return _owners.keys()


static func has(id: StringName) -> bool:
	return id in ids()


static func make(id: StringName) -> Node3D:
	if not has(id):
		return null
	var source: GDScript = _owners[id]
	var prop: Node3D = source.new()
	prop.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	prop.prepare()
	prop.call("m_%s" % id)
	return prop
