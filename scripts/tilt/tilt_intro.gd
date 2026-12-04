class_name TiltIntro
extends Node3D

signal finished

static var active: TiltIntro = null

var thicket: ShaderMaterial = null

var _time: float = 0.0
var _frames: int = 0
var _hidden: Array[GeometryInstance3D] = []
var _playing: bool = false
var _skipped: bool = false
var _sounds_played: int = 0
var _eyes: Array[Dictionary] = []
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


static func wanted() -> bool:
	return GameState.resume_wave == 0 and GameState.wave == 0 and (not Profile.sandbox or OS.get_environment("INTRO") != "")


func _ready() -> void:
	active = self
	process_mode = Node.PROCESS_MODE_ALWAYS
	_rng.randomize()
	_build_eyes()
	EventBus.wave_started.connect(_on_wave_started)


func _exit_tree() -> void:
	if active == self:
		active = null


func pose(camera: Camera3D, environment: Environment, focus: Vector2) -> void:
	_frames += 1
	if _frames == Balance.INTRO_CLEAR_AFTER_FRAMES:
		_clear_path(focus)
	var total: float = Balance.INTRO_CREEP_SEC + Balance.INTRO_RISE_SEC
	var creep: float = clampf(_time / Balance.INTRO_CREEP_SEC, 0.0, 1.0)
	var rise: float = smoothstep(0.0, 1.0, clampf((_time - Balance.INTRO_CREEP_SEC) / Balance.INTRO_RISE_SEC, 0.0, 1.0))
	var from: Vector3 = _point(focus, Balance.INTRO_FROM)
	var edge: Vector3 = _point(focus, Balance.INTRO_EDGE)
	var low: Vector3 = from.lerp(edge, smoothstep(0.0, 1.0, creep))
	var bob: float = absf(sin(_time * Balance.INTRO_STEP_SPEED)) * Balance.INTRO_BOB * Balance.TILT_UNIT * (1.0 - rise)
	var sway: float = sin(_time * Balance.INTRO_SWAY_SPEED) * Balance.INTRO_SWAY * Balance.TILT_UNIT * (1.0 - rise)
	var aim: Vector3 = _point(focus, Balance.INTRO_LOOK) + Vector3(sway, 0.0, 0.0)
	var low_turn: Quaternion = Basis.looking_at(aim - low).get_rotation_quaternion()
	var final_turn: Quaternion = camera.quaternion
	var middle: Vector3 = Vector3(low.x, camera.position.y, low.z)
	var place: Vector3 = low.lerp(middle, rise).lerp(middle.lerp(camera.position, rise), rise)
	camera.position = place + Vector3(0.0, bob, 0.0)
	camera.quaternion = low_turn.slerp(final_turn, rise)
	var haze: float = minf(rise * Balance.INTRO_FOG_LIFT, 1.0)
	environment.fog_depth_begin = lerpf(Balance.INTRO_FOG.x, environment.fog_depth_begin, haze)
	environment.fog_depth_end = lerpf(Balance.INTRO_FOG.y, environment.fog_depth_end, haze)
	thicket.set_shader_parameter(&"clear_near", Balance.INTRO_CLEAR_NEAR * (1.0 - rise))
	_blink(camera.position, 1.0 - rise)
	if _time >= total:
		_finish()


func _process(delta: float) -> void:
	if not _playing:
		return
	_time += delta
	while _sounds_played < Balance.INTRO_SOUNDS.size() and _time >= Balance.INTRO_SOUND_AT[_sounds_played]:
		if not _skipped:
			AudioManager.play_sfx(Balance.INTRO_SOUNDS[_sounds_played], 0.0)
		_sounds_played += 1


func _input(event: InputEvent) -> void:
	if not _playing or _skipped or _time < Balance.INTRO_ARM_SEC or not event.is_pressed() or event.is_echo():
		return
	if event is InputEventKey or event is InputEventJoypadButton or event is InputEventMouseButton:
		_skipped = true
		_time = maxf(_time, Balance.INTRO_CREEP_SEC + Balance.INTRO_RISE_SEC - Balance.INTRO_SKIP_TAIL_SEC)
		get_viewport().set_input_as_handled()


func _on_wave_started(wave: int) -> void:
	if wave != 1:
		_finish()
		return
	await get_tree().process_frame
	if ArtStyle.dock_busy():
		await ArtStyle.dock_released
	get_tree().paused = true
	_show_hud(false)
	_playing = true


func _finish() -> void:
	if active != self:
		return
	active = null
	thicket.set_shader_parameter(&"clear_near", 0.0)
	for mesh: GeometryInstance3D in _hidden:
		if is_instance_valid(mesh):
			mesh.visible = true
	_hidden.clear()
	if _playing:
		_playing = false
		_show_hud(true)
		get_tree().paused = false
	finished.emit()
	queue_free()


func _clear_path(focus: Vector2) -> void:
	var from: Vector3 = _point(focus, Balance.INTRO_FROM)
	var edge: Vector3 = _point(focus, Balance.INTRO_EDGE)
	var middle: float = TiltSprite.ground_point(focus).x
	var margin: float = Balance.INTRO_PATH_MARGIN * Balance.TILT_UNIT
	var left: float = minf(from.x, minf(edge.x, middle)) - margin
	var right: float = maxf(from.x, maxf(edge.x, middle)) + margin
	var path: AABB = AABB(Vector3(left, 0.0, edge.z - margin), Vector3(right - left, from.y + margin, from.z - edge.z + margin * 2.0))
	for node: Node in get_parent().find_children("*", "MeshInstance3D", true, false):
		var mesh: MeshInstance3D = node
		if not mesh.is_visible_in_tree() or is_ancestor_of(mesh):
			continue
		var bounds: AABB = mesh.global_transform * mesh.get_aabb()
		if bounds.end.y > Balance.INTRO_TALL * Balance.TILT_UNIT and bounds.size.x < Balance.INTRO_WIDE * Balance.TILT_UNIT and bounds.intersects(path):
			mesh.visible = false
			_hidden.append(mesh)


func _show_hud(on: bool) -> void:
	var hud: CanvasLayer = get_tree().current_scene.find_child("Hud", true, false)
	if hud != null:
		hud.visible = on


func _point(focus: Vector2, spot: Vector3) -> Vector3:
	return TiltSprite.ground_point(Vector2(focus.x + spot.x, spot.z)) + Vector3(0.0, spot.y * Balance.TILT_UNIT, 0.0)


func _build_eyes() -> void:
	var paint: StandardMaterial3D = StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = Balance.INTRO_EYE_COLOR
	paint.disable_fog = true
	var ball: SphereMesh = SphereMesh.new()
	ball.radius = 0.5
	ball.height = 1.0
	ball.radial_segments = 8
	ball.rings = 4
	ball.material = paint
	var middle: float = Balance.ARENA_SIZE * 0.5
	for spot: Vector3 in Balance.INTRO_EYES:
		var pair: Node3D = Node3D.new()
		pair.position = _point(Vector2(middle, middle), spot)
		add_child(pair)
		for side: float in [-1.0, 1.0]:
			var eye: MeshInstance3D = MeshInstance3D.new()
			eye.mesh = ball
			eye.position = Vector3(side * Balance.INTRO_EYE_GAP * Balance.TILT_UNIT, 0.0, 0.0)
			eye.scale = Vector3.ONE * Balance.INTRO_EYE_SIZE * Balance.TILT_UNIT * (1.0 if side < 0.0 else Balance.INTRO_EYE_ODD)
			eye.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			pair.add_child(eye)
		_eyes.append({"node": pair, "phase": _rng.randf() * TAU})


func _blink(from: Vector3, strength: float) -> void:
	for entry: Dictionary in _eyes:
		var pair: Node3D = entry["node"]
		var shut: bool = sin(_time * Balance.INTRO_BLINK_SPEED + float(entry["phase"])) > Balance.INTRO_BLINK_AT
		pair.visible = strength > 0.5 and not shut and pair.position.distance_to(from) > Balance.INTRO_EYE_FLEE * Balance.TILT_UNIT
