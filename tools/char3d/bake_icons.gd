extends Node

const OUT: String = "res://assets/hd/icons3d"
const PITCH_DEG: float = 22.0
const BASE_YAW: float = 18.0
const WEAPON_YAW: float = 90.0
const WEAPON_ROLL: float = 0.34
const MARGIN: float = 1.07
const SHEET_COLS: int = 12

var _view: SubViewport
var _camera: Camera3D


func _ready() -> void:
	Profile.sandbox = true
	_run.call_deferred()


func _names() -> Array[String]:
	var names: Array[String] = []
	for folder: Array in [["res://assets/hd/icons", ["item_", "perk_", "stat_"]], ["res://assets/ui", ["mod_"]]]:
		for file: String in ResourceLoader.list_directory(folder[0]):
			var base: String = file.get_basename()
			if file.get_extension() != "png" or base.ends_with("_s"):
				continue
			for prefix: String in folder[1]:
				if base.begins_with(prefix):
					names.append(base)
	for key: String in ActorBook.all():
		if ActorBook.group_of(key) == "heroes":
			if not "item_shoes_%s" % key in names:
				names.append("item_shoes_%s" % key)
	names.sort()
	return names


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	_view = SubViewport.new()
	_view.size = Vector2i(IconBook.CELL, IconBook.CELL)
	_view.transparent_bg = true
	_view.own_world_3d = true
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_view)
	_camera = Camera3D.new()
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	var angle: float = deg_to_rad(PITCH_DEG)
	_camera.position = Vector3(0.0, sin(angle), cos(angle)) * 10.0
	_camera.rotation = Vector3(-angle, 0.0, 0.0)
	_view.add_child(_camera)
	var names: Array[String] = _names()
	var overview: Image = Image.create_empty(IconBook.CELL * SHEET_COLS, IconBook.CELL * ceili(names.size() / float(SHEET_COLS)), false, Image.FORMAT_RGBA8)
	overview.fill(Color(0.2, 0.13, 0.28))
	var missing: Array[String] = []
	for i: int in names.size():
		var model: StringName = IconBook.model_of(names[i])
		if not PropBook.has(model):
			missing.append(names[i])
			continue
		var strip: Image = await _turntable(model)
		strip.save_png(ProjectSettings.globalize_path(IconBook.SHEET % names[i]))
		overview.blend_rect(strip, Rect2i(0, 0, IconBook.CELL, IconBook.CELL), Vector2i(i % SHEET_COLS, i / SHEET_COLS) * IconBook.CELL)
	overview.save_png(ProjectSettings.globalize_path("res://tools/_preview/icons3d.png"))
	print("ICONS ", names.size() - missing.size(), " MISSING ", missing)
	get_tree().quit()


func _turntable(model: StringName) -> Image:
	var pivot: Node3D = Node3D.new()
	pivot.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_view.add_child(pivot)
	var holder: Node3D = Node3D.new()
	pivot.add_child(holder)
	var prop: Node3D = PropBook.make(model)
	var weapon: bool = String(model).begins_with("held_")
	if weapon:
		holder.basis = Basis(Vector3.BACK, WEAPON_ROLL) * Basis(Vector3.UP, deg_to_rad(WEAPON_YAW))
	holder.add_child(prop)
	var bounds: AABB = AABB()
	var first: bool = true
	for skin: MeshInstance3D in prop.skins:
		var box: AABB = pivot.global_transform.affine_inverse() * skin.global_transform * skin.mesh.get_aabb()
		bounds = box if first else bounds.merge(box)
		first = false
	holder.position = -bounds.get_center()
	var reach: float = 0.0
	for corner: int in 8:
		var point: Vector3 = bounds.get_endpoint(corner) - bounds.get_center()
		reach = maxf(reach, Vector2(point.x, point.z).length())
	reach *= 0.9
	var angle: float = deg_to_rad(PITCH_DEG)
	var half: float = bounds.size.y * 0.5 * cos(angle) + reach * sin(angle) * 0.7
	_camera.size = maxf(reach, half) * 2.0 * MARGIN
	var strip: Image = Image.create_empty(IconBook.CELL * IconBook.FRAMES, IconBook.CELL, false, Image.FORMAT_RGBA8)
	for frame: int in IconBook.FRAMES:
		pivot.rotation_degrees.y = BASE_YAW * (0.0 if weapon else 1.0) + 360.0 * frame / IconBook.FRAMES
		prop.tick(frame / 12.0)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image: Image = _view.get_texture().get_image()
		image.convert(Image.FORMAT_RGBA8)
		strip.blit_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), Vector2i(frame * IconBook.CELL, 0))
	pivot.free()
	return strip
