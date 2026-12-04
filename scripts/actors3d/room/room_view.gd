class_name RoomView
extends Control

var room: RoomStage = null
var camera: Camera3D = null
var fit: float = 0.0
var aspect: float = 1.0


func build(window: Vector2) -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	aspect = maxf(window.aspect(), Balance.SAFE_BASE_SIZE.aspect())
	var body: Vector2 = Balance.TV_BODY_SIZE * TvSet.PX
	var view_height: float = maxf(body.y, body.x / aspect)
	fit = view_height * 0.5 / tan(deg_to_rad(Balance.LAUNCH_FOV) * 0.5)
	var wide: int = roundi(minf(window.x, window.y * aspect) / Balance.LAUNCH_PIXEL)
	var stage: SubViewport = SubViewport.new()
	stage.size = Vector2i(wide, roundi(wide / aspect))
	stage.own_world_3d = true
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(stage)
	var frame: TextureRect = TextureRect.new()
	frame.set_anchors_preset(Control.PRESET_FULL_RECT)
	frame.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	frame.stretch_mode = TextureRect.STRETCH_SCALE
	frame.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.texture = stage.get_texture()
	add_child(frame)
	var sky: Environment = Environment.new()
	sky.background_mode = Environment.BG_COLOR
	sky.background_color = Color.BLACK
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = sky
	stage.add_child(world)
	room = RoomStage.new()
	stage.add_child(room)
	room.build(fit, view_height)
	camera = Camera3D.new()
	camera.fov = Balance.LAUNCH_FOV
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	stage.add_child(camera)
	camera.make_current()
