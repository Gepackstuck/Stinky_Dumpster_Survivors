class_name LaunchScene
extends CanvasLayer

static var _shown: bool = false

var _time: float = 0.0
var _camera: Camera3D = null
var _stage: SubViewport = null
var _veil: ColorRect = null
var _root: Control = null
var _fit: float = 0.0
var _room: RoomStage = null
var _next_step: float = 0.0
var _sat: bool = false
var _clicked: bool = false
var _done: bool = false


static func wanted() -> bool:
	if _shown or DisplayServer.get_name() == "headless":
		return false
	return not Profile.sandbox or OS.get_environment("LAUNCH") != ""


static func play(tree: SceneTree) -> void:
	_shown = true
	tree.root.add_child.call_deferred(LaunchScene.new())


func _ready() -> void:
	layer = Balance.LAUNCH_LAYER
	process_mode = Node.PROCESS_MODE_ALWAYS
	var window: Vector2 = Vector2(get_window().size)
	var aspect: float = maxf(window.aspect(), Balance.SAFE_BASE_SIZE.aspect())
	var body: Vector2 = Balance.TV_BODY_SIZE * TvSet.PX
	var view_height: float = maxf(body.y, body.x / aspect)
	_fit = view_height * 0.5 / tan(deg_to_rad(Balance.LAUNCH_FOV) * 0.5)
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_root)
	var wide: int = roundi(minf(window.x, window.y * aspect) / Balance.LAUNCH_PIXEL)
	_stage = SubViewport.new()
	_stage.size = Vector2i(wide, roundi(wide / aspect))
	_stage.own_world_3d = true
	_stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_root.add_child(_stage)
	var frame: TextureRect = TextureRect.new()
	frame.set_anchors_preset(Control.PRESET_FULL_RECT)
	frame.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	frame.stretch_mode = TextureRect.STRETCH_SCALE
	frame.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.texture = _stage.get_texture()
	_root.add_child(frame)
	var sky: Environment = Environment.new()
	sky.background_mode = Environment.BG_COLOR
	sky.background_color = Color.BLACK
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = sky
	_stage.add_child(world)
	_room = RoomStage.new()
	_stage.add_child(_room)
	_room.build(_fit, view_height)
	_camera = Camera3D.new()
	_camera.fov = Balance.LAUNCH_FOV
	_stage.add_child(_camera)
	_camera.make_current()
	_veil = ColorRect.new()
	_veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	_veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_veil.color = Color.BLACK
	_root.add_child(_veil)
	_aim()


func _process(delta: float) -> void:
	if _done:
		return
	_time += minf(delta, Balance.LAUNCH_MAX_DELTA)
	_veil.color.a = 1.0 - clampf(_time / Balance.LAUNCH_FADE_SEC, 0.0, 1.0)
	if _time >= _next_step and _time < Balance.LAUNCH_WALK_SEC:
		_next_step += Balance.LAUNCH_STEP_SEC
		AudioManager.play_sfx(&"room_step", 0.08)
	if not _sat and _time >= Balance.LAUNCH_WALK_SEC + Balance.LAUNCH_SIT_SEC * 0.6:
		_sat = true
		AudioManager.play_sfx(&"room_sit", 0.0)
	if not _clicked and _time >= Balance.LAUNCH_CLICK_AT:
		_clicked = true
		AudioManager.play_sfx(&"console_grab", 0.0)
	_aim()
	if _time >= Balance.LAUNCH_END_SEC:
		_finish()


func _input(event: InputEvent) -> void:
	if _done:
		return
	if event is InputEventMouseMotion or event is InputEventJoypadMotion:
		return
	get_viewport().set_input_as_handled()
	if event.is_pressed() and not event.is_echo() and _time >= Balance.LAUNCH_ARM_SEC:
		_finish()


func _aim() -> void:
	var walk: float = clampf(_time / Balance.LAUNCH_WALK_SEC, 0.0, 1.0)
	var sit: float = clampf((_time - Balance.LAUNCH_WALK_SEC) / Balance.LAUNCH_SIT_SEC, 0.0, 1.0)
	var lean: float = smoothstep(0.0, 1.0, clampf((_time - Balance.LAUNCH_WALK_SEC - Balance.LAUNCH_SIT_SEC) / Balance.LAUNCH_LEAN_SEC, 0.0, 1.0))
	var stood: Vector3 = Balance.LAUNCH_FROM.lerp(Balance.LAUNCH_NEAR + Vector3(0.0, 0.0, _fit), walk)
	var bob: float = absf(sin(_time / Balance.LAUNCH_STEP_SEC * PI)) * Balance.LAUNCH_BOB * (1.0 - smoothstep(0.8, 1.0, walk))
	var seat: Vector3 = Vector3(0.0, 0.0, _fit * Balance.LAUNCH_SEAT)
	var drop: float = ease(sit, 0.45)
	var dip: float = -sin(sit * PI) * Balance.LAUNCH_DIP
	var place: Vector3 = stood.lerp(seat, drop) + Vector3(0.0, bob + dip, 0.0)
	_room.dim(smoothstep(0.0, 1.0, clampf((_time - Balance.LAUNCH_WALK_SEC) / (Balance.LAUNCH_SIT_SEC + Balance.LAUNCH_LEAN_SEC), 0.0, 1.0)))
	_camera.position = place.lerp(Vector3(0.0, 0.0, _fit), lean)
	var look: Vector3 = Balance.LAUNCH_LOOK.lerp(Vector3(0.0, 0.0, 0.0), maxf(smoothstep(0.0, 1.0, sit), lean))
	var sway: float = sin(_time / Balance.LAUNCH_STEP_SEC * PI * 0.5) * Balance.LAUNCH_ROLL * (1.0 - smoothstep(0.7, 1.0, walk))
	_camera.look_at(look.lerp(Vector3.ZERO, lean))
	_camera.rotate_object_local(Vector3.BACK, deg_to_rad(sway))


func _finish() -> void:
	if _done:
		return
	_done = true
	_time = Balance.LAUNCH_END_SEC
	_veil.color.a = 0.0
	_aim()
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ArtStyle.play_power_on()
	var out: Tween = create_tween()
	out.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	out.tween_property(_root, "modulate:a", 0.0, Balance.LAUNCH_OUT_SEC)
	out.tween_callback(queue_free)
