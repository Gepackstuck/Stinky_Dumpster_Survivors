class_name RoomStage
extends Node3D

const GLASS: Shader = preload("res://assets/shaders/tv_glass_dark.gdshader")
const LAMP_GLOW: String = "res://assets/hd/ui/room/lamp_glow.png"

var screen_height: float = 0.0
var tv: TvSet = null
var shelf: CassetteShelf = null
var window_at: Vector3 = Vector3.ZERO
var window_size: Vector2 = Vector2.ZERO
var _walls: RoomShell = null
var _lamp: Node3D = null
var _glow: Sprite3D = null
var _midges: RoomKit = null
var _time: float = 0.0
var _rooms: Array[RoomKit] = []
var _dimmed: float = 0.0


func build(fit_distance: float, view_height: float, with_tv: bool = true) -> void:
	_shell(fit_distance, view_height)
	_floor()
	_stand()
	shelf = CassetteShelf.new()
	add_child(shelf)
	shelf.build()
	_rooms.append_array(shelf.kits)
	if with_tv:
		_tv()
	for entry: Array in Balance.LAUNCH_PROPS:
		var kit: RoomKit = _kit()
		kit.call(StringName(entry[0]))
		kit.position = entry[1]
		kit.scale = Vector3.ONE * float(entry[2])
		kit.rotation_degrees.y = entry[3]
	_hang_lamp()
	_midges = _kit()
	_midges.midges(0)
	_midges.scale = Vector3.ONE * Balance.LAUNCH_LAMP_SCALE


func _process(delta: float) -> void:
	_time += delta
	var swing: float = sin(TAU * _time / Balance.ROOM_LAMP_PERIOD) * Balance.ROOM_LAMP_SWING_DEG
	_lamp.rotation_degrees.z = swing
	var beat: float = 1.0 if sin(_time * 23.0) + sin(_time * 7.3) > -1.5 else 0.25
	_glow.modulate.a = Balance.LAUNCH_GLOW * beat
	var turn: float = _time * 1.7
	_midges.position = Balance.LAUNCH_LAMP_AT + Vector3(cos(turn) * 2.0, -4.6 + sin(turn * 2.1) * 0.8, 0.8 + sin(turn) * 0.8)


func mood(shade: Vector3) -> void:
	for kit: RoomKit in _rooms:
		for skin: MeshInstance3D in kit.skins:
			var material: ShaderMaterial = skin.material_override
			material.set_shader_parameter(&"tone", kit.tone * shade)


func dim(amount: float) -> void:
	if is_equal_approx(amount, _dimmed):
		return
	_dimmed = amount
	var shade: float = lerpf(1.0, Balance.LAUNCH_ROOM_DIM, amount)
	shelf.shade(Color(shade, shade, shade))
	for kit: RoomKit in _rooms:
		for skin: MeshInstance3D in kit.skins:
			var material: ShaderMaterial = skin.material_override
			material.set_shader_parameter(&"tone", kit.tone * shade)


func watch(material: Material) -> void:
	_walls.watch(material)


func _kit() -> RoomKit:
	var kit: RoomKit = RoomKit.new()
	kit.tone = Balance.LAUNCH_PROP_TONE
	_rooms.append(kit)
	add_child(kit)
	return kit


func _shell(fit_distance: float, view_height: float) -> void:
	var shell: RoomShell = RoomShell.new()
	shell.tone = Balance.LAUNCH_WALL_TONE
	shell.build(false)
	_rooms.append(shell)
	var wall: float = view_height * (fit_distance - Balance.LAUNCH_WALL_Z) / fit_distance
	var grow: float = wall / (RoomShell.SIZE.y * RoomKit.PX)
	shell.scale = Vector3.ONE * grow
	shell.position = Vector3(0.0, 0.0, Balance.LAUNCH_WALL_Z + 260.0 * RoomKit.PX * grow)
	add_child(shell)
	_walls = shell
	var pane: Vector2 = RoomShell.WINDOW_AT - RoomShell.SIZE * 0.5
	window_at = shell.position + Vector3(pane.x, -pane.y, RoomShell.WINDOW_FRONT) * RoomKit.PX * grow
	window_size = RoomShell.WINDOW_PANE * RoomKit.PX * grow
	var beyond: RoomKit = _kit()
	beyond.tone = Balance.LAUNCH_WALL_TONE
	beyond.box(beyond, RoomShell.WALL, Vector3(0.0, 10.0, Balance.LAUNCH_WALL_Z - 1.0), Vector3(160.0, 70.0, 0.5), Vector3.ZERO, {}, 0)
	for index: int in 40:
		beyond.box(beyond, RoomShell.WALL_STRIPE, Vector3(-78.0 + index * 4.0, 10.0, Balance.LAUNCH_WALL_Z - 0.7), Vector3(1.1, 70.0, 0.1), Vector3.ZERO, {}, 0)


func _floor() -> void:
	var kit: RoomKit = _kit()
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 5
	var level: float = Balance.LAUNCH_FLOOR_Y
	for row: int in 22:
		var near: float = Balance.LAUNCH_WALL_Z + 1.5 + row * 3.0
		var left: float = -48.0 - rng.randf_range(0.0, 8.0)
		while left < 48.0:
			var long: float = rng.randf_range(9.0, 19.0)
			kit.box(kit, RoomKit.WOOD.darkened(rng.randf_range(0.25, 0.5)), Vector3(left + long * 0.5, level - 0.3, near), Vector3(long - 0.12, 0.6, 2.88), Vector3.ZERO, {}, 1)
			left += long
	kit.box(kit, RoomShell.RUG, Vector3(0.0, level + 0.04, 12.0), Vector3(24.0, 0.08, 17.0), Vector3.ZERO, {}, 1)
	for ring_at: float in [-8.0, -2.7, 2.7, 8.0]:
		kit.box(kit, RoomKit.YELLOW.darkened(0.55), Vector3(ring_at, level + 0.1, 12.0), Vector3(2.1, 0.06, 2.1), Vector3(0.0, 45.0, 0.0), {}, 0)


func _stand() -> void:
	var kit: RoomKit = _kit()
	var top: float = -Balance.TV_BODY_SIZE.y * 0.5 * TvSet.PX
	var level: float = Balance.LAUNCH_FLOOR_Y
	kit.box(kit, RoomKit.WOOD_DARK, Vector3(0.0, top - 0.32, -1.4), Vector3(20.6, 0.6, 4.2))
	for side: float in [-9.2, 9.2]:
		for depth: float in [-3.0, 0.2]:
			kit.box(kit, RoomKit.WOOD_DARK, Vector3(side, (top - 0.6 + level) * 0.5, depth), Vector3(0.7, top - 0.6 - level, 0.7))
	kit.box(kit, RoomKit.WOOD, Vector3(0.0, level + 0.9, -1.4), Vector3(19.0, 0.35, 3.6))
	for index: int in 11:
		var tint: Color = [RoomKit.RED, RoomKit.CYAN, RoomKit.YELLOW, RoomKit.FLESH, RoomKit.SHELL][index % 5]
		kit.box(kit, tint.darkened(0.25), Vector3(-6.0 + index * 0.62 + (4.0 if index > 6 else 0.0), level + 1.75, -0.6), Vector3(0.52, 1.35, 1.9), Vector3(0.0, 0.0, 11.0 if index == 6 else 0.0))


func _tv() -> void:
	var set_view: TvSet = TvSet.new()
	tv = set_view
	var mask: Image = Image.load_from_file(ProjectSettings.globalize_path(TvSet.MASK)) if OS.has_feature("editor") else load(TvSet.MASK).get_image()
	if mask.is_compressed():
		mask.decompress()
	set_view.build(mask)
	add_child(set_view)
	var dark: ShaderMaterial = ShaderMaterial.new()
	dark.shader = GLASS
	set_view.glass(0, -0.31, dark)
	set_view.glass(1, -0.14, dark)
	set_view.glass(2, -0.14, dark)
	for side: float in [-1.0, 1.0]:
		set_view.tube(set_view, TvSet.METAL, Vector3(2.0 + side * 2.2, 6.7, -1.6), 0.06, 0.09, 5.4, {}, Vector3(0.0, 0.0, -side * 30.0))
		set_view.ball(set_view, TvSet.PINK_KEY, Vector3(2.0 + side * 3.55, 9.0, -1.6), Vector3.ONE * 0.45)
	set_view.box(set_view, TvSet.PLATE, Vector3(2.0, 4.8, -1.6), Vector3(2.4, 0.5, 1.4))


func _hang_lamp() -> void:
	_lamp = Node3D.new()
	_lamp.position = Balance.LAUNCH_LAMP_AT
	add_child(_lamp)
	var kit: RoomKit = RoomKit.new()
	kit.tone = Balance.LAUNCH_PROP_TONE
	_rooms.append(kit)
	kit.lamp()
	kit.scale = Vector3.ONE * Balance.LAUNCH_LAMP_SCALE
	_lamp.add_child(kit)
	_glow = Sprite3D.new()
	_glow.texture = load(LAMP_GLOW)
	_glow.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_glow.pixel_size = Balance.LAUNCH_GLOW_SIZE / float(_glow.texture.get_width())
	_glow.position = Vector3(0.0, -88.0 * RoomKit.PX * Balance.LAUNCH_LAMP_SCALE, 0.9)
	var shine: StandardMaterial3D = StandardMaterial3D.new()
	shine.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shine.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	shine.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	shine.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	shine.vertex_color_use_as_albedo = true
	shine.albedo_texture = _glow.texture
	_glow.material_override = shine
	_lamp.add_child(_glow)
