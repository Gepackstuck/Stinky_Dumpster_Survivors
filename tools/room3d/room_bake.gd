extends Node

const OUT_BODY: String = "res://assets/hd/ui/tv_body.png"
const OUT_ROOM: String = "res://assets/hd/ui/room.png"
const OUT_PROPS: String = "res://assets/hd/ui/room/%s.png"
const BODY_FOV: float = 18.0
const ROOM_FOV: float = 24.0
const PROP_PITCH_DEG: float = 17.0
const PROP_DISTANCE: float = 20.0
const ROOM_SHADE: Color = Color(0.66, 0.62, 0.66)
const ROOM_DIM_EDGE: float = 0.55


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(60.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	_run.call_deferred()


func _run() -> void:
	await _bake_body()
	await _bake_room()
	await _bake_sheet("console", Vector2i(144, 128), 6, 3, false, func(kit: RoomKit, cell: int) -> bool:
		var state: StringName = [&"idle", &"loading", &"chew"][cell / 6]
		var step: int = cell % 6
		if (state == &"idle" and step > 0) or (state == &"loading" and step > 3):
			return false
		kit.console(state, step)
		return true)
	await _bake_sheet("flies", Vector2i(32, 27), 4, 1, false, func(kit: RoomKit, cell: int) -> bool:
		kit.midges(cell)
		return true)
	for entry: Array in [["crate", Vector2i(128, 112)], ["junk", Vector2i(128, 59)], ["remote", Vector2i(60, 28)], ["tape", Vector2i(67, 19)], ["mattress", Vector2i(85, 21)], ["jar", Vector2i(32, 44)], ["slipper", Vector2i(52, 24)]]:
		var name: String = entry[0]
		await _bake_sheet(name, entry[1], 1, 1, false, func(kit: RoomKit, _cell: int) -> bool:
			kit.call(name)
			return true)
	await _bake_sheet("lamp", Vector2i(72, 115), 1, 1, true, func(kit: RoomKit, _cell: int) -> bool:
		kit.lamp()
		return true)
	get_tree().quit()


func _bake_body() -> void:
	var mask: Image = Image.load_from_file(ProjectSettings.globalize_path(TvSet.MASK))
	mask.convert(Image.FORMAT_RGBA8)
	var half: Vector2i = Vector2i(Balance.TV_BODY_SIZE) / 2
	var set_view: TvSet = TvSet.new()
	set_view.build(mask)
	var distance: float = Balance.TV_BODY_SIZE.y * TvSet.PX * 0.5 / tan(deg_to_rad(BODY_FOV) * 0.5)
	var shot: Image = await _render(set_view, half, Vector3(0.0, 0.0, distance), BODY_FOV)
	shot.resize(half.x * 2, half.y * 2, Image.INTERPOLATE_NEAREST)
	for y: int in shot.get_height():
		for x: int in shot.get_width():
			if mask.get_pixel(x, y).a < 0.5:
				shot.set_pixel(x, y, Color(0.0, 0.0, 0.0, 0.0))
			else:
				var got: Color = shot.get_pixel(x, y)
				shot.set_pixel(x, y, Color(got.r, got.g, got.b, 1.0) if got.a > 0.5 else Color(0.06, 0.04, 0.03, 1.0))
	shot.save_png(ProjectSettings.globalize_path(OUT_BODY))
	print("BAKED body")


func _render(content: Node3D, size: Vector2i, eye: Vector3, fov: float) -> Image:
	var camera: Camera3D = Camera3D.new()
	camera.fov = fov
	camera.position = eye
	return await _shoot(content, size, camera)


func _shoot(content: Node3D, size: Vector2i, camera: Camera3D) -> Image:
	var stage: SubViewport = SubViewport.new()
	stage.size = size
	stage.transparent_bg = true
	stage.own_world_3d = true
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	stage.add_child(camera)
	stage.add_child(content)
	add_child(stage)
	for frame: int in 4:
		await RenderingServer.frame_post_draw
	var image: Image = stage.get_texture().get_image()
	image.convert(Image.FORMAT_RGBA8)
	stage.queue_free()
	return image


func _bake_room() -> void:
	var shell: RoomShell = RoomShell.new()
	shell.build()
	var distance: float = RoomShell.SIZE.y * RoomKit.PX * 0.5 / tan(deg_to_rad(ROOM_FOV) * 0.5)
	var half: Vector2i = Vector2i(RoomShell.SIZE) / 2
	var shot: Image = await _render(shell, half, Vector3(0.0, 0.0, distance), ROOM_FOV)
	for y: int in shot.get_height():
		for x: int in shot.get_width():
			var off: Vector2 = Vector2(float(x) / half.x - 0.5, float(y) / half.y - 0.5)
			var light: float = 1.0 - ROOM_DIM_EDGE * clampf(off.length() * 1.5 - 0.1, 0.0, 1.0)
			var got: Color = shot.get_pixel(x, y) * ROOM_SHADE * light
			shot.set_pixel(x, y, Color(got.r, got.g, got.b, 1.0))
	shot.resize(half.x * 2, half.y * 2, Image.INTERPOLATE_NEAREST)
	shot.save_png(ProjectSettings.globalize_path(OUT_ROOM))
	print("BAKED room")


func _bake_sheet(name: String, cell: Vector2i, columns: int, rows: int, hangs: bool, draw: Callable) -> void:
	var sheet: Image = Image.create(cell.x * columns, cell.y * rows, false, Image.FORMAT_RGBA8)
	var pitch: float = 0.0 if hangs else deg_to_rad(PROP_PITCH_DEG)
	var middle: Vector3 = Vector3(0.0, cell.y * RoomKit.PX * (-0.5 if hangs else 0.5), 0.0)
	for index: int in columns * rows:
		var kit: RoomKit = RoomKit.new()
		if not draw.call(kit, index):
			kit.free()
			continue
		var camera: Camera3D = Camera3D.new()
		camera.projection = Camera3D.PROJECTION_ORTHOGONAL
		camera.size = cell.y * RoomKit.PX
		camera.position = middle + Vector3(0.0, sin(pitch), cos(pitch)) * PROP_DISTANCE
		camera.rotation = Vector3(-pitch, 0.0, 0.0)
		var shot: Image = await _shoot(kit, cell, camera)
		for y: int in cell.y:
			for x: int in cell.x:
				var got: Color = shot.get_pixel(x, y)
				if got.a > 0.5:
					sheet.set_pixel(index % columns * cell.x + x, index / columns * cell.y + y, Color(got.r, got.g, got.b, 1.0))
	sheet.save_png(ProjectSettings.globalize_path(OUT_PROPS % name))
	print("BAKED ", name)
