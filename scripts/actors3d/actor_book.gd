class_name ActorBook
extends RefCounted

const SOURCE: String = "res://scripts/actors3d/%s/%s.gd"
const SHEET: String = "res://assets/hd/actors/%s.png"
const BOOK: String = "res://assets/hd/actors/book.json"
const BAKED_GROUPS: Array[String] = ["enemies", "companions"]
const GROUPS: Array[String] = ["heroes", "enemies", "bosses", "companions"]

static var _book: Dictionary = {}


static func group_of(id: StringName) -> String:
	for group: String in GROUPS:
		if ResourceLoader.exists(SOURCE % [group, id]):
			return group
	return ""


static func make(id: StringName) -> Node3D:
	var group: String = group_of(id)
	var source: GDScript = load(SOURCE % [group, id])
	var actor: Node3D = source.new()
	actor.worn = Balance.ACTOR_WORN[group]
	actor.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	actor.build()
	return actor


static func all() -> Dictionary:
	if _book.is_empty() and FileAccess.file_exists(BOOK):
		_book = JSON.parse_string(FileAccess.get_file_as_string(BOOK))
	return _book


static func has(id: StringName) -> bool:
	return all().has(String(id))


static func page(id: StringName) -> Dictionary:
	return all()[String(id)]


static func sheet_path(id: StringName) -> String:
	return SHEET % id


static func length_of(page_entry: Dictionary, anim: String) -> float:
	return float(page_entry["anims"][anim]["length"])
