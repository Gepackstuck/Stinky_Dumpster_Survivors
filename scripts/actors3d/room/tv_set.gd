class_name TvSet
extends "res://scripts/actors3d/rig.gd"

const MASK: String = "res://assets/hd/ui/tv_mask.png"
const PX: float = 0.01
const WOOD: Color = Color(0.45, 0.27, 0.15)
const WOOD_DARK: Color = Color(0.27, 0.15, 0.09)
const BEZEL: Color = Color(0.17, 0.16, 0.19)
const BEZEL_LIP: Color = Color(0.25, 0.23, 0.27)
const PANEL: Color = Color(0.47, 0.46, 0.43)
const PLATE: Color = Color(0.045, 0.04, 0.055)
const METAL: Color = Color(0.68, 0.67, 0.63)
const BEIGE: Color = Color(0.78, 0.73, 0.57)
const PINK_KEY: Color = Color(0.92, 0.24, 0.6)
const YELLOW_KEY: Color = Color(0.96, 0.86, 0.2)
const CYAN_KEY: Color = Color(0.26, 0.76, 0.9)
const DARK_KEY: Color = Color(0.24, 0.23, 0.27)
const HOLE_STEPS: int = 144
const INK_WIDTH: float = 0.042

var holes: Array[PackedVector2Array] = []
var deck: Node3D = null
var deck_home: Vector3 = Vector3.ZERO
var flap: Node3D = null
var _heavy: ShaderMaterial = null
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


static func at(px: float, py: float, z: float) -> Vector3:
	return Vector3((px - Balance.TV_BODY_SIZE.x * 0.5) * PX, (Balance.TV_BODY_SIZE.y * 0.5 - py) * PX, z)


func build(mask: Image) -> void:
	prepare()
	_rng.seed = 7
	holes = [_trace(mask, Balance.TV_MAIN_RECT), _trace(mask, Balance.TV_TOP_RECT), _trace(mask, Balance.TV_BOTTOM_RECT)]
	_cabinet()
	_bevel(holes[0], 6.0, 30.0, -0.34, 0.08, BEZEL_LIP.lightened(0.06))
	_ridge(holes[0], 31.0, 6.0, -0.33, -0.2, METAL.darkened(0.3))
	for index: int in [1, 2]:
		_bevel(holes[index], 4.0, 15.0, -0.17, 0.1, BEZEL)
		_ridge(holes[index], 15.0, 5.0, -0.16, 0.0, METAL.darkened(0.15))
	_panel()
	_tape(62.0, 50.0)


func paint(color: Color, extra: Dictionary = {}, outline: int = 2) -> ShaderMaterial:
	var own: Dictionary = extra.merged({"rim_scale": 0.0})
	var material: ShaderMaterial = super(color, own, 0)
	if outline > 0:
		material = material.duplicate()
		if _heavy == null:
			_heavy = ShaderMaterial.new()
			_heavy.shader = INK
			_heavy.set_shader_parameter(&"width", INK_WIDTH)
		material.next_pass = _heavy
	return material


static func deck_at() -> Vector3:
	return at(1736.0, 616.0, 0.0)


func chew(step: int) -> Node3D:
	var spill: Node3D = joint(self, deck_at())
	for index: int in 9:
		var along: float = -1.2 + index * 0.3
		var long: float = 0.5 + _rng.randf_range(0.0, 1.5) + (step % 2) * 0.2
		box(spill, RoomKit.TAPE, Vector3(along, -0.2 - long * 0.5, 0.12 + index % 3 * 0.05), Vector3(0.09, long, 0.03), Vector3(0.0, 0.0, _rng.randf_range(-24.0, 24.0)), {}, 1)
		box(spill, RoomKit.TAPE.darkened(0.2), Vector3(along + 0.1, -0.2 - long, 0.15), Vector3(0.32, 0.1, 0.03), Vector3(0.0, 0.0, _rng.randf_range(-70.0, 70.0)), {}, 1)
	return spill


func mood(shade: Vector3) -> void:
	for skin: MeshInstance3D in skins:
		var material: ShaderMaterial = skin.material_override
		material.set_shader_parameter(&"tone", shade)


func door(open: float) -> void:
	flap.rotation_degrees.x = -open * Balance.TV_FLAP_DEG


func _hang(part_mesh: MeshInstance3D, holder: Node3D) -> void:
	part_mesh.reparent(holder, false)
	part_mesh.position -= holder.position


func glass(index: int, z: float, material: Material) -> void:
	var tool: SurfaceTool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hole: PackedVector2Array = holes[index]
	var middle: Vector2 = Vector2.ZERO
	for point: Vector2 in hole:
		middle += point / hole.size()
	for step: int in hole.size():
		for point: Vector2 in [middle, hole[step], hole[(step + 1) % hole.size()]]:
			tool.set_uv((point - middle) / Balance.TV_BODY_SIZE.y)
			tool.add_vertex(at(point.x, point.y, z))
	var made: MeshInstance3D = MeshInstance3D.new()
	made.mesh = tool.commit()
	made.material_override = material
	add_child(made)


func plate(rect: Rect2, z: float, depth: float, color: Color, outline: int = 2) -> MeshInstance3D:
	var middle: Vector2 = rect.get_center()
	return box(self, color, at(middle.x, middle.y, z - depth * 0.5), Vector3(rect.size.x * PX, rect.size.y * PX, depth), Vector3.ZERO, {}, outline)


func _cabinet() -> void:
	plate(Rect2(6.0, 6.0, 1924.0, 916.0), -0.42, 2.6, WOOD_DARK)
	plate(Rect2(8.0, 4.0, 1920.0, 22.0), 0.18, 0.62, WOOD)
	plate(Rect2(8.0, 902.0, 1920.0, 22.0), 0.18, 0.62, WOOD)
	plate(Rect2(2.0, 14.0, 24.0, 900.0), 0.16, 0.6, WOOD)
	plate(Rect2(1910.0, 14.0, 24.0, 900.0), 0.16, 0.6, WOOD)
	for corner: Vector2 in [Vector2(16.0, 16.0), Vector2(1920.0, 16.0), Vector2(16.0, 912.0), Vector2(1920.0, 912.0)]:
		tube(self, METAL.darkened(0.35), at(corner.x, corner.y, 0.2), 0.15, 0.15, 0.1, {}, Vector3(90.0, 0.0, 0.0))
		tube(self, METAL, at(corner.x, corner.y, 0.27), 0.055, 0.055, 0.06, {}, Vector3(90.0, 0.0, 0.0))
	for index: int in 90:
		var top: bool = index % 2 == 0
		var wide: float = _rng.randf_range(24.0, 90.0)
		var left: float = _rng.randf_range(40.0, 1800.0)
		plate(Rect2(left, (6.0 if top else 906.0) + _rng.randf_range(2.0, 13.0), wide, _rng.randf_range(1.5, 3.5)), 0.195, 0.02, WOOD_DARK, 0)
	for edge: Array in [[Rect2(24.0, 24.0, 1890.0, 7.0), -55.0, 0.0], [Rect2(24.0, 897.0, 1890.0, 7.0), 55.0, 0.0], [Rect2(23.0, 28.0, 7.0, 872.0), 0.0, 55.0], [Rect2(1907.0, 28.0, 7.0, 872.0), 0.0, -55.0]]:
		var strip: MeshInstance3D = plate(edge[0], -0.2, 0.2, WOOD.lightened(0.08), 0)
		strip.rotation_degrees = Vector3(edge[1], edge[2], 0.0)
	for index: int in 36:
		var left_side: bool = index % 2 == 0
		plate(Rect2((4.0 if left_side else 1913.0) + _rng.randf_range(2.0, 13.0), _rng.randf_range(40.0, 840.0), _rng.randf_range(1.5, 3.5), _rng.randf_range(20.0, 80.0)), 0.175, 0.02, WOOD_DARK, 0)
	plate(Rect2(24.0, 24.0, 1534.0, 880.0), -0.36, 0.2, BEZEL)
	plate(Rect2(1558.0, 24.0, 354.0, 880.0), -0.36, 0.2, BEZEL)


func _panel() -> void:
	plate(Rect2(1570.0, 34.0, 326.0, 858.0), -0.19, 0.2, PANEL)
	plate(Rect2(1580.0, 236.0, 312.0, 32.0), -0.1, 0.1, PLATE)
	for index: int in 3:
		tube(self, METAL, at(1610.0 + index * 36.0, 252.0, -0.07), 0.07, 0.07, 0.08, {}, Vector3(90.0, 0.0, 0.0))
	for index: int in 5:
		plate(Rect2(1744.0 + index * 20.0, 247.0, 12.0, 6.0), -0.08, 0.04, METAL.darkened(0.2), 0)
	plate(Rect2(1580.0, 466.0, 312.0, 42.0), -0.1, 0.1, PLATE)
	plate(Rect2(1596.0, 485.0, 66.0, 4.0), -0.085, 0.03, METAL.darkened(0.3), 0)
	plate(Rect2(1810.0, 485.0, 66.0, 4.0), -0.085, 0.03, METAL.darkened(0.3), 0)
	_label("ВОЛНА", 1736.0, 487.0, -0.07, CYAN_KEY, 27)
	plate(Rect2(1580.0, 512.0, 312.0, 56.0), -0.12, 0.08, PLATE)
	plate(Rect2(1590.0, 588.0, 292.0, 60.0), -0.182, 0.004, Color.BLACK, 0)
	flap = joint(self, at(1736.0, 584.0, -0.1))
	deck_home = -flap.position
	_hang(plate(Rect2(1580.0, 584.0, 312.0, 68.0), -0.1, 0.06, PLATE), flap)
	deck = joint(flap, deck_home)
	plate(Rect2(1600.0, 596.0, 272.0, 40.0), -0.07, 0.05, BEIGE).reparent(deck, false)
	for hub: float in [1638.0, 1834.0]:
		tube(deck, PLATE, at(hub, 616.0, -0.05), 0.1, 0.1, 0.05, {}, Vector3(90.0, 0.0, 0.0))
		tube(deck, BEIGE, at(hub, 616.0, -0.02), 0.035, 0.035, 0.04, {}, Vector3(90.0, 0.0, 0.0), 0)
	for index: int in 11:
		plate(Rect2(1672.0 + index * 12.0, 614.0, 8.0, 4.0), -0.055, 0.03, PLATE, 0).reparent(deck, false)
	plate(Rect2(1580.0, 668.0, 312.0, 120.0), -0.12, 0.08, PLATE)
	for index: int in 11:
		plate(Rect2(1592.0, 678.0 + index * 9.5, 288.0, 4.5), -0.075, 0.06, PANEL.darkened(0.35), 0)
	tube(self, PLATE.lightened(0.08), at(1736.0, 712.0, -0.06), 0.12, 0.12, 0.06, {}, Vector3(90.0, 0.0, 0.0), 0)
	for index: int in 4:
		_knob(1626.0 + index * 68.0, 828.0, _rng.randf_range(-130.0, 130.0))
	var keys: Array[Color] = [PINK_KEY, DARK_KEY, DARK_KEY, YELLOW_KEY, DARK_KEY, DARK_KEY, CYAN_KEY]
	for index: int in keys.size():
		var sunk: float = -0.06 if index == 3 else 0.0
		plate(Rect2(1598.0 + index * 40.0, 858.0, 28.0, 24.0), 0.02 + sunk, 0.22, keys[index])
	for screw: Vector2 in [Vector2(1582.0, 46.0), Vector2(1884.0, 46.0), Vector2(1582.0, 880.0), Vector2(1884.0, 880.0), Vector2(40.0, 888.0), Vector2(1540.0, 888.0), Vector2(1540.0, 40.0)]:
		tube(self, METAL.darkened(0.2), at(screw.x, screw.y, -0.17 if screw.x > 1560.0 else -0.33), 0.065, 0.065, 0.05, {}, Vector3(90.0, 0.0, 0.0))
		box(self, PLATE, at(screw.x, screw.y, -0.13 if screw.x > 1560.0 else -0.29), Vector3(0.1, 0.022, 0.02), Vector3(0.0, 0.0, _rng.randf_range(-80.0, 80.0)), {}, 0)


func _knob(px: float, py: float, turn: float) -> void:
	var holder: Node3D = joint(self, at(px, py, -0.14))
	tube(holder, PLATE, Vector3.ZERO, 0.215, 0.23, 0.06, {}, Vector3(90.0, 0.0, 0.0))
	tube(holder, METAL, Vector3(0.0, 0.0, 0.12), 0.14, 0.17, 0.22, {}, Vector3(90.0, 0.0, 0.0))
	var mark: Node3D = joint(holder, Vector3(0.0, 0.0, 0.245))
	mark.rotation_degrees.z = turn
	box(mark, PLATE, Vector3(0.0, 0.07, 0.0), Vector3(0.035, 0.13, 0.03), Vector3.ZERO, {}, 0)


func _tape(px: float, py: float) -> void:
	box(self, BEIGE.darkened(0.08), at(px, py, 0.22), Vector3(0.62, 0.17, 0.02), Vector3(0.0, 0.0, -34.0), {}, 1)


func _label(text: String, px: float, py: float, z: float, color: Color, size: int) -> void:
	var made: Label3D = Label3D.new()
	made.text = text
	made.font = preload("res://assets/ui/theme.tres").default_font
	made.font_size = size
	made.pixel_size = PX
	made.modulate = color
	made.outline_size = 0
	made.position = at(px, py, z)
	add_child(made)


func _trace(mask: Image, rect: Rect2) -> PackedVector2Array:
	var middle: Vector2 = rect.get_center()
	var found: PackedVector2Array = PackedVector2Array()
	var longest: float = rect.size.length()
	for index: int in HOLE_STEPS:
		var along: Vector2 = Vector2.from_angle(TAU * index / HOLE_STEPS)
		var reach: float = 0.0
		while reach < longest:
			var spot: Vector2 = middle + along * (reach + 1.0)
			if not rect.grow(8.0).has_point(spot) or mask.get_pixelv(Vector2i(spot)).a >= 0.5:
				break
			reach += 1.0
		found.append(middle + along * reach)
	return found


func _ridge(hole: PackedVector2Array, from: float, wide: float, low: float, high: float, color: Color) -> void:
	_sweep(hole, [Vector2(from, low), Vector2(from + wide * 0.5, high), Vector2(from + wide, low)], color)


func _bevel(hole: PackedVector2Array, inner: float, outer: float, low: float, high: float, color: Color) -> void:
	_sweep(hole, [Vector2(-inner, low), Vector2(outer * 0.45, high), Vector2(outer, high * 0.4), Vector2(outer + 3.0, low)], color)


func _sweep(hole: PackedVector2Array, bands: Array[Vector2], color: Color) -> void:
	var tool: SurfaceTool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	var count: int = hole.size()
	for index: int in count:
		for band: int in bands.size() - 1:
			var corners: Array[Vector3] = [_edge(hole, index, bands[band]), _edge(hole, (index + 1) % count, bands[band]), _edge(hole, (index + 1) % count, bands[band + 1]), _edge(hole, index, bands[band + 1])]
			for corner: int in [0, 1, 2, 0, 2, 3]:
				tool.add_vertex(corners[corner])
	tool.generate_normals()
	var made: MeshInstance3D = MeshInstance3D.new()
	made.mesh = tool.commit()
	var material: ShaderMaterial = paint(color, {}, 0)
	made.material_override = material
	add_child(made)
	skins.append(made)


func _edge(hole: PackedVector2Array, index: int, band: Vector2) -> Vector3:
	var count: int = hole.size()
	var tangent: Vector2 = hole[(index + 2) % count] - hole[(index + count - 2) % count]
	var out: Vector2 = Vector2(tangent.y, -tangent.x).normalized()
	var spot: Vector2 = hole[index] + out * band.x
	return at(spot.x, spot.y, band.y)
