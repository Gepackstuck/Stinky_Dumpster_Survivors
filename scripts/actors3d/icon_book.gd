class_name IconBook
extends RefCounted

const SHEET: String = "res://assets/hd/icons3d/%s.png"
const NAMED: StringName = &"icon3d"
const LIVE: StringName = &"icon3d_live"
const CELL: int = 80
const FRAMES: int = 24

static var _stills: Dictionary = {}


static func still(name: String) -> AtlasTexture:
	if not _stills.has(name):
		var path: String = SHEET % name
		if not ResourceLoader.exists(path):
			return null
		var sheet: Texture2D = load(path)
		_stills[name] = _cut(sheet, name)
	return _stills[name]


static func live(from: AtlasTexture) -> AtlasTexture:
	var made: AtlasTexture = _cut(from.atlas, from.get_meta(NAMED))
	made.set_meta(LIVE, true)
	return made


static func turn(texture: AtlasTexture, frame: int) -> void:
	texture.region = Rect2(posmod(frame, FRAMES) * CELL, 0.0, CELL, CELL)


static func _cut(sheet: Texture2D, name: String) -> AtlasTexture:
	var made: AtlasTexture = AtlasTexture.new()
	made.atlas = sheet
	made.region = Rect2(0.0, 0.0, CELL, CELL)
	made.set_meta(NAMED, name)
	return made


static func model_of(name: String) -> StringName:
	if name.begins_with("perk_w_"):
		return StringName("held_" + name.trim_prefix("perk_w_"))
	if name.begins_with("item_shoes_"):
		return StringName(name.trim_prefix("item_"))
	if PropBook.has(name):
		return name
	return StringName(name.trim_prefix("item_"))
