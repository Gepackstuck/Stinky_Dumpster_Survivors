class_name TapeModel
extends Node3D

var face: Sprite3D = Sprite3D.new()
var wide: float = 1.0


static func create(size: Vector2) -> TapeModel:
	var made: TapeModel = TapeModel.new()
	made.wide = size.x
	var kit: RoomKit = RoomKit.new()
	made.add_child(kit)
	var thick: float = size.x * Balance.TAPE_THICK
	kit.box(kit, RoomKit.DARK.lightened(0.08), Vector3(0.0, 0.0, -thick * 0.5), Vector3(size.x * 0.94, size.y * 0.9, thick))
	kit.box(kit, RoomKit.PAPER.darkened(0.15), Vector3(0.0, size.y * 0.45, -thick * 0.5), Vector3(size.x * 0.7, thick * 0.12, thick * 0.6), Vector3.ZERO, {}, 0)
	made.face.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	made.face.shaded = false
	made.face.position = Vector3(0.0, 0.0, size.x * 0.01)
	made.add_child(made.face)
	return made


func paint(texture: Texture2D, shade: Color) -> void:
	face.texture = texture
	face.pixel_size = wide / texture.get_width()
	face.modulate = shade
