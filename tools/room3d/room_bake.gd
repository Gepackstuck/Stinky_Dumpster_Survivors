extends Node

const OUT_BODY: String = "res://assets/hd/ui/tv_body.png"
const OUT_ROOM: String = "res://assets/hd/ui/room.png"
const BODY_FOV: float = 18.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(60.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	_run.call_deferred()


func _run() -> void:
	await _bake_body()
	await _bake_room()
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
	var view_height: float = Balance.TV_BODY_SIZE.y * TvSet.PX
	var fit: float = view_height * 0.5 / tan(deg_to_rad(Balance.LAUNCH_FOV) * 0.5)
	var stage: RoomStage = RoomStage.new()
	stage.ready.connect(func() -> void:
		stage.build(fit, view_height, false)
		stage.dim(1.0))
	var fov: float = rad_to_deg(atan(view_height * Balance.ROOM_IMAGE_MARGIN * 0.5 / fit)) * 2.0
	var half: Vector2i = Vector2i(Balance.ROOM_IMAGE_SIZE) / 2
	var shot: Image = await _render(stage, half, Vector3(0.0, 0.0, fit), fov)
	shot.resize(half.x * 2, half.y * 2, Image.INTERPOLATE_NEAREST)
	shot.convert(Image.FORMAT_RGB8)
	shot.save_png(ProjectSettings.globalize_path(OUT_ROOM))
	print("BAKED room")
