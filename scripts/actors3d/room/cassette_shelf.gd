class_name CassetteShelf
extends Node3D

const FACES: String = "res://assets/hd/ui/cassettes/cassette_%s%s.png"

var tapes: Array[TapeModel] = []
var kits: Array[RoomKit] = []


static func span(depth: float) -> float:
	return 2.0 * (Balance.SHELF_EYE.z - depth) * tan(deg_to_rad(Balance.LAUNCH_FOV) * 0.5)


static func unit(depth: float) -> float:
	return span(depth) / Balance.SAFE_BASE_SIZE.y


static func spot(at: Vector2, depth: float) -> Vector3:
	var base: Vector2 = Balance.SAFE_BASE_SIZE
	var wide: float = span(depth)
	return Vector3(Balance.SHELF_EYE.x + (at.x - base.x * 0.5) / base.y * wide, Balance.SHELF_EYE.y + (0.5 - at.y / base.y) * wide, depth)


static func cell_size() -> Vector2:
	return Vector2(86.0, 56.0) * Balance.CASSETTE_SCALE


static func cell(index: int) -> Vector2:
	var row: int = index / Balance.CASSETTE_GRID_COLS
	var column: int = index % Balance.CASSETTE_GRID_COLS
	return Balance.SHELF_GRID + Vector2(column, row) * Balance.SHELF_STEP


static func home(index: int) -> Vector3:
	return spot(cell(index) + cell_size() * 0.5, Balance.SHELF_Z)


static func rest(index: int) -> Vector3:
	return Vector3(-Balance.PICK_LEAN_DEG, sin(index * 7.31) * Balance.PICK_TURN_DEG, 0.0)


func build() -> void:
	var box: Rect2 = Balance.SHELF_BOX
	var ids: Array[StringName] = CharacterLibrary.ids()
	_cabinet(box, ceili(float(ids.size()) / Balance.CASSETTE_GRID_COLS))
	for index: int in ids.size():
		var model: TapeModel = TapeModel.create(cell_size() * unit(Balance.SHELF_Z))
		add_child(model)
		model.position = home(index)
		model.rotation_degrees = rest(index)
		model.paint(load(FACES % [ids[index], "" if Profile.is_unlocked(ids[index]) else "_lock"]), Color.WHITE)
		tapes.append(model)


func shade(color: Color) -> void:
	for model: TapeModel in tapes:
		model.face.modulate = color


func _cabinet(box: Rect2, rows: int) -> void:
	var px: float = unit(Balance.SHELF_Z) / RoomKit.PX
	var wide: float = box.size.x * px
	var tall: float = box.size.y * px
	var back: RoomKit = _kit(spot(box.get_center(), Balance.SHELF_Z - Balance.SHELF_BACK))
	back.slab(0.0, 0.0, wide, tall, RoomKit.WOOD_DARK.darkened(0.35), 0.0, 8.0)
	for side: float in [-0.5, 0.5]:
		back.slab(side * wide, 0.0, 8.0 * px, tall + 8.0 * px, RoomKit.WOOD, 12.0, 34.0)
	back.slab(0.0, -tall * 0.5 - 3.0 * px, wide + 20.0 * px, 8.0 * px, RoomKit.WOOD, 14.0, 40.0)
	back.slab(0.0, -tall * 0.5 - 8.0 * px, wide + 6.0 * px, 3.0 * px, RoomKit.WOOD_DARK, 12.0, 36.0)
	for row: int in rows:
		var line: float = Balance.SHELF_GRID.y + row * Balance.SHELF_STEP.y + cell_size().y + Balance.SHELF_GAP
		var board: RoomKit = _kit(spot(Vector2(box.get_center().x, line), Balance.SHELF_Z - Balance.SHELF_BOARD))
		board.slab(0.0, 0.0, wide - 3.0 * px, 3.0 * px, RoomKit.WOOD, 0.0, 24.0)
	var low: RoomKit = _kit(spot(Vector2(box.get_center().x, box.end.y + Balance.SHELF_DRAWER * 0.5), Balance.SHELF_Z - Balance.SHELF_BACK))
	low.slab(0.0, 0.0, wide + 14.0 * px, Balance.SHELF_DRAWER * px, RoomKit.WOOD.darkened(0.2), 8.0, 36.0)
	var foot: Vector3 = spot(Vector2(box.get_center().x, box.end.y + Balance.SHELF_DRAWER), Balance.SHELF_Z - Balance.SHELF_BACK)
	var drop: float = (foot.y - Balance.LAUNCH_FLOOR_Y) / RoomKit.PX
	for side: float in [-0.46, 0.46]:
		low.slab(side * wide, Balance.SHELF_DRAWER * 0.5 * px + drop * 0.5, 12.0 * px, drop, RoomKit.WOOD_DARK, 8.0, 30.0)


func _kit(at: Vector3) -> RoomKit:
	var kit: RoomKit = RoomKit.new()
	kit.tone = Balance.PICK_TONE * Balance.SHELF_TONE
	add_child(kit)
	kit.position = at
	kits.append(kit)
	return kit
