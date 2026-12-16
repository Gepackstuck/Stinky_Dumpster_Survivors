class_name TiltLayer
extends Node3D

var _view: SubViewport
var _mesh: MeshInstance3D
var _height: float = 0.0
var _push: float = 0.0


func setup(level: CanvasItem, bit: int, height: float, push: float, on_top: bool) -> void:
	_height = height
	_push = push
	_view = SubViewport.new()
	_view.size = Vector2i(Balance.TILT_FX_SPAN * Balance.TILT_FX_SCALE)
	_view.transparent_bg = true
	_view.world_2d = level.get_viewport().find_world_2d()
	_view.canvas_cull_mask = bit
	_view.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_view)
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_PREMULT_ALPHA
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	material.albedo_texture = _view.get_texture()
	material.no_depth_test = on_top
	material.render_priority = 10 if on_top else -10
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Balance.TILT_FX_SPAN * Balance.TILT_UNIT
	plane.material = material
	_mesh = MeshInstance3D.new()
	_mesh.mesh = plane
	add_child(_mesh)


func set_frozen(frozen: bool) -> void:
	_view.render_target_update_mode = SubViewport.UPDATE_DISABLED if frozen else SubViewport.UPDATE_ALWAYS


func follow(focus: Vector2) -> void:
	var middle: Vector2 = (focus + Vector2(0.0, Balance.TILT_FX_SHIFT)).round()
	var corner: Vector2 = middle - Balance.TILT_FX_SPAN * 0.5
	_view.canvas_transform = Transform2D.IDENTITY.scaled(Vector2.ONE * Balance.TILT_FX_SCALE).translated_local(-corner)
	_mesh.position = TiltSprite.ground_point(middle + Vector2(0.0, _push)) + Vector3(0.0, _height * Balance.TILT_UNIT, 0.0)
