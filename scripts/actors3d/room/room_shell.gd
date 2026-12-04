class_name RoomShell
extends "res://scripts/actors3d/room/room_kit.gd"

const SIZE: Vector2 = Vector2(3840.0, 1080.0)
const FLOOR_AT: float = 750.0
const WINDOW_AT: Vector2 = Vector2(430.0, 330.0)
const WINDOW_PANE: Vector2 = Vector2(288.0, 356.0)
const WINDOW_FRONT: float = -206.5
const WALL: Color = Color(0.3, 0.4, 0.22)
const WALL_STRIPE: Color = Color(0.24, 0.32, 0.18)
const NIGHT: Color = Color(0.07, 0.1, 0.24)
const RUG: Color = Color(0.4, 0.12, 0.16)


func build(grounded: bool = true) -> void:
	_wall()
	_window(WINDOW_AT.x, WINDOW_AT.y)
	_portrait(900.0, 400.0)
	_portrait(2980.0, 300.0)
	_shelf(3320.0, 380.0)
	_radiator(430.0, 650.0)
	_cobweb(30.0, 30.0, 1.0)
	_cobweb(3810.0, 30.0, -1.0)
	if not grounded:
		return
	_floor()
	_rug(1920.0, 930.0)
	for heap: Vector2 in [Vector2(250.0, 900.0), Vector2(690.0, 830.0), Vector2(1180.0, 1010.0), Vector2(2750.0, 1000.0), Vector2(3150.0, 840.0), Vector2(3600.0, 930.0)]:
		_heap(heap.x, heap.y)


func watch(material: Material) -> void:
	var quad: QuadMesh = QuadMesh.new()
	quad.size = WINDOW_PANE * PX
	quad.material = material
	var pane: MeshInstance3D = MeshInstance3D.new()
	pane.mesh = quad
	pane.position = spot(WINDOW_AT.x - SIZE.x * 0.5, WINDOW_AT.y - SIZE.y * 0.5, WINDOW_FRONT)
	add_child(pane)


func place(px: float, py: float, wide: float, tall: float, color: Color, z: float, deep: float, turn: float = 0.0, outline: int = 2) -> MeshInstance3D:
	return slab(px - SIZE.x * 0.5, py - SIZE.y * 0.5, wide, tall, color, z, deep, turn, {}, outline)


func lump(px: float, py: float, wide: float, tall: float, color: Color, z: float, deep: float, outline: int = 2) -> MeshInstance3D:
	return blob(px - SIZE.x * 0.5, py - SIZE.y * 0.5, wide, tall, color, z, deep, {}, outline)


func _wall() -> void:
	place(1920.0, 360.0, 4300.0, 820.0, WALL, -260.0, 20.0, 0.0, 0)
	for index: int in 30:
		place(40.0 + index * 130.0, 360.0, 34.0, 820.0, WALL_STRIPE, -248.0, 3.0, 0.0, 0)
	for index: int in 26:
		var at: Vector2 = Vector2(_rng.randf_range(0.0, 3840.0), _rng.randf_range(40.0, 680.0))
		var turn: float = _rng.randf_range(-70.0, 70.0)
		for piece: int in 4:
			place(at.x + piece * 9.0 * (1.0 if turn > 0.0 else -1.0), at.y + piece * 26.0, 4.0, 30.0, DARK, -245.0, 2.0, (turn if piece % 2 == 0 else -turn * 0.5) * 0.6, 0)
	for index: int in 14:
		var torn: Vector2 = Vector2(_rng.randf_range(0.0, 3840.0), _rng.randf_range(40.0, 640.0))
		place(torn.x, torn.y, _rng.randf_range(40.0, 90.0), _rng.randf_range(60.0, 150.0), PAPER.darkened(0.35), -243.0, 3.0, _rng.randf_range(-14.0, 14.0), 1)


func _floor() -> void:
	place(1920.0, FLOOR_AT + 190.0, 4300.0, 380.0, WOOD_DARK, -250.0, 20.0, 0.0, 0)
	place(1920.0, FLOOR_AT, 4300.0, 22.0, WOOD, -225.0, 26.0)
	var rows: Array[float] = [34.0, 46.0, 62.0, 84.0, 108.0]
	var top: float = FLOOR_AT + 14.0
	for row: int in rows.size():
		var left: float = -120.0 - _rng.randf_range(0.0, 200.0)
		while left < 3900.0:
			var long: float = _rng.randf_range(260.0, 520.0)
			place(left + long * 0.5, top + rows[row] * 0.5, long - 6.0, rows[row] - 5.0, WOOD.darkened(_rng.randf_range(0.2, 0.42)), -232.0 + row * 4.0, 6.0, 0.0, 1)
			left += long
		top += rows[row]


func _window(px: float, py: float) -> void:
	place(px, py, 330.0, 400.0, WOOD_DARK, -236.0, 24.0)
	place(px, py, WINDOW_PANE.x, WINDOW_PANE.y, NIGHT, -220.0, 6.0)
	for index: int in 70:
		place(px + _rng.randf_range(-130.0, 130.0), py + _rng.randf_range(-165.0, 160.0), 3.0, _rng.randf_range(14.0, 34.0), CYAN.darkened(0.45), -214.0, 2.0, -16.0, 0)
	lump(px + 74.0, py - 96.0, 66.0, 66.0, BONE, -212.0, 8.0)
	for side: float in [-1.0, 1.0]:
		lump(px - 60.0 + side * 22.0, py + 40.0, 17.0, 12.0 if side < 0.0 else 18.0, YELLOW, -210.0, 6.0)
	place(px, py, 18.0, 362.0, WOOD_DARK, -206.0, 8.0)
	place(px, py, 294.0, 18.0, WOOD_DARK, -204.0, 8.0)
	place(px, py + 214.0, 370.0, 28.0, WOOD, -190.0, 52.0)
	for side: float in [-1.0, 1.0]:
		place(px + side * 196.0, py + 4.0, 84.0, 440.0, RUG.darkened(0.25), -196.0, 22.0, side * 3.0)
		for fold: int in 3:
			place(px + side * (176.0 + fold * 22.0), py + 8.0, 7.0, 425.0, DARK, -182.0, 3.0, side * 3.0, 0)
	place(px, py - 232.0, 520.0, 14.0, METAL.darkened(0.35), -180.0, 14.0)


func _portrait(px: float, py: float) -> void:
	var tilt: float = _rng.randf_range(-7.0, 7.0)
	place(px, py, 196.0, 236.0, WOOD, -230.0, 20.0, tilt)
	place(px, py, 160.0, 200.0, PAPER.darkened(0.25), -216.0, 6.0, tilt)
	lump(px, py - 26.0, 78.0, 94.0, CLOTH, -210.0, 10.0)
	lump(px, py + 70.0, 128.0, 76.0, STRIPE.darkened(0.3), -212.0, 10.0)
	for side: float in [-1.0, 1.0]:
		lump(px + side * 18.0, py - 34.0, 15.0, 15.0 if side < 0.0 else 24.0, Color.WHITE, -202.0, 5.0, 1)
		lump(px + side * 18.0, py - 34.0, 5.0, 5.0, DARK, -198.0, 4.0, 0)
	place(px + 2.0, py + 2.0, 40.0, 5.0, DARK, -200.0, 3.0, tilt * 2.0, 0)


func _shelf(px: float, py: float) -> void:
	place(px, py, 420.0, 22.0, WOOD, -200.0, 80.0, -2.0)
	for side: float in [-160.0, 160.0]:
		place(px + side, py + 34.0, 18.0, 54.0, WOOD_DARK, -220.0, 36.0)
	var tints: Array[Color] = [RED, CYAN.darkened(0.2), YELLOW.darkened(0.2), DARK, FLESH, SHELL, RED.darkened(0.3), STRIPE]
	for index: int in 8:
		var tall: float = _rng.randf_range(60.0, 96.0)
		place(px - 190.0 + index * 30.0, py - 12.0 - tall * 0.5, 24.0, tall, tints[index], -204.0, 52.0, _rng.randf_range(-6.0, 6.0))
	for index: int in 2:
		var at: float = px + 90.0 + index * 76.0
		lump(at, py - 44.0, 56.0, 66.0, GLASS, -196.0, 52.0)
		lump(at, py - 40.0, 26.0, 26.0, FLESH if index == 0 else BONE, -168.0, 18.0, 1)
		place(at, py - 82.0, 40.0, 14.0, METAL.darkened(0.2), -196.0, 38.0)


func _radiator(px: float, py: float) -> void:
	for index: int in 9:
		place(px - 128.0 + index * 32.0, py, 24.0, 136.0, METAL.darkened(0.35), -214.0, 34.0)
	place(px, py - 54.0, 300.0, 12.0, METAL.darkened(0.45), -196.0, 10.0)
	place(px, py + 54.0, 300.0, 12.0, METAL.darkened(0.45), -196.0, 10.0)


func _rug(px: float, py: float) -> void:
	place(px, py, 2300.0, 230.0, RUG, -190.0, 4.0)
	place(px, py, 2150.0, 170.0, RUG.darkened(0.25), -184.0, 4.0, 0.0, 1)
	for index: int in 14:
		place(px - 980.0 + index * 150.0, py, 66.0, 66.0, YELLOW.darkened(0.5), -178.0, 4.0, 45.0, 1)


func _heap(px: float, py: float) -> void:
	for index: int in 3:
		var at: Vector2 = Vector2(px + _rng.randf_range(-90.0, 90.0), py + _rng.randf_range(-26.0, 26.0))
		var wide: float = _rng.randf_range(80.0, 150.0)
		lump(at.x, at.y - wide * 0.3, wide, wide * 0.78, BAG.lightened(_rng.randf_range(0.0, 0.1)), -150.0 + index * 22.0, wide * 0.7)
		lump(at.x + 6.0, at.y - wide * 0.72, 24.0, 26.0, BAG, -140.0 + index * 22.0, 20.0)
	place(px + 110.0, py + 18.0, 110.0, 22.0, PAPER.darkened(0.2), -70.0, 60.0, _rng.randf_range(-12.0, 12.0))
	place(px - 112.0, py + 8.0, 30.0, 82.0, GLASS, -60.0, 30.0, _rng.randf_range(-80.0, 80.0))


func _cobweb(px: float, py: float, side: float) -> void:
	for ray: int in 6:
		var turn: float = deg_to_rad(ray * 18.0)
		var aim: Vector2 = Vector2(cos(turn) * side, sin(turn))
		place(px + aim.x * 120.0, py + aim.y * 120.0, 250.0, 2.5, SHELL, -150.0, 2.0, rad_to_deg(atan2(-aim.y, aim.x)), 0)
	for loop: int in 3:
		for ray: int in 5:
			var from: Vector2 = Vector2(cos(deg_to_rad(ray * 18.0)) * side, sin(deg_to_rad(ray * 18.0))) * (70.0 + loop * 65.0)
			var to: Vector2 = Vector2(cos(deg_to_rad(ray * 18.0 + 18.0)) * side, sin(deg_to_rad(ray * 18.0 + 18.0))) * (70.0 + loop * 65.0)
			var middle: Vector2 = (from + to) * 0.5
			place(px + middle.x, py + middle.y, from.distance_to(to), 2.0, SHELL, -150.0, 2.0, rad_to_deg(atan2(-(to.y - from.y), to.x - from.x)), 0)
