class_name TiltView
extends Node3D

const FLOOR_SHADER: Shader = preload("res://assets/shaders/tilt_floor.gdshader")
const RELIEF: Texture2D = preload("res://assets/hd/tilt/floor_relief.png")
const DAPPLE: Texture2D = preload("res://assets/hd/tilt/floor_dapple.png")
const SolidBatch = preload("res://scripts/tilt/tilt_solid_batch.gd")

static var active: TiltView = null

var _player: Node2D
var _lens: Camera2D = null
var _camera: Camera3D
var _environment: Environment
var _hero_light: OmniLight3D
var _flash: OmniLight3D
var _flash_left: float = 0.0
var _ground_layer: TiltLayer
var _air_layer: TiltLayer
var _mirror: TiltMirror
var _lights: TiltLights
var _mood: TiltMood
var _moon: DirectionalLight3D
var _motes: GPUParticles3D
var _intro: TiltIntro = null
var _exit: TiltExit = null
var _thicket: TiltThicket = null
var _beyond: Array[Node3D] = []
var _actors: TiltActors = null
var _peek: Vector2 = Vector2.ZERO
var _peek_left: float = 0.0
var _focus: Vector2 = Vector2.ZERO
var _frozen: bool = false


static func to_screen(viewport: Viewport, at: Vector2) -> Vector2:
	if active == null or active.get_viewport() != viewport:
		return viewport.get_canvas_transform() * at
	return active.project(at)


static func screen_zoom(viewport: Viewport, at: Vector2) -> float:
	if active == null or active.get_viewport() != viewport:
		return viewport.get_canvas_transform().get_scale().x
	return active.project(at + Vector2(100.0, 0.0)).distance_to(active.project(at)) / 100.0


func setup(level: CanvasItem, player: Node2D, props: ArenaProps, air: HdAtmosphere = null, paced: bool = false) -> void:
	SolidBatch.reset()
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	process_priority = 90
	_player = player
	_lens = player.get_node_or_null(^"Camera2D")
	level.get_viewport().canvas_cull_mask &= ~TiltFloor.ALL_BITS
	if air != null:
		air.drop_flat_ambient()
	var border: ArenaBorder = level.get_node(^"ArenaBorder")
	var graffiti: Array[CanvasItem] = []
	for child: Node in level.get_children():
		if child is Graffiti:
			var item: CanvasItem = child
			graffiti.append(item)
	var floor_view: TiltFloor = TiltFloor.new()
	add_child(floor_view)
	floor_view.setup(level, level.get_node(^"Ground"), border, graffiti)
	if paced and not await _breathe():
		return
	_mood = TiltMood.new()
	add_child(_mood)
	_add_sky()
	var ground_material: ShaderMaterial = _add_floor(floor_view.get_texture())
	_lights = TiltLights.new()
	add_child(_lights)
	_lights.setup(level)
	TiltLights.target = _lights
	var outskirts: TiltOutskirts = TiltOutskirts.new()
	add_child(outskirts)
	await outskirts.setup(border, paced)
	if not is_inside_tree():
		return
	var arena: TiltArena = TiltArena.new()
	add_child(arena)
	arena.setup(props, border, player)
	if paced and not await _breathe():
		return
	var dressing: TiltDressing = TiltDressing.new()
	add_child(dressing)
	dressing.setup(props, _lights)
	if paced and not await _breathe():
		return
	var thicket: TiltThicket = TiltThicket.new()
	add_child(thicket)
	thicket.setup()
	if paced and not await _breathe():
		return
	_thicket = thicket
	_beyond = [outskirts, dressing, arena]
	TiltLights.target = null
	var standins: TiltStandins = TiltStandins.new()
	add_child(standins)
	standins.setup(self)
	var stink: TiltStink = TiltStink.new()
	add_child(stink)
	stink.setup(self)
	var grounds: Array[ShaderMaterial] = [ground_material]
	_mood.bind(_environment, _moon, grounds, outskirts.materials, thicket.material, _add_motes(), air)
	var rig: TiltRig = TiltRig.new()
	add_child(rig)
	rig.setup(_lights, _moon, dressing.accents)
	var angle: float = deg_to_rad(Balance.TILT_PITCH_DEG)
	_ground_layer = TiltLayer.new()
	add_child(_ground_layer)
	_ground_layer.setup(level, TiltFloor.GROUND_BIT, Balance.TILT_GROUND_FX_HEIGHT, 0.0, false)
	_air_layer = TiltLayer.new()
	add_child(_air_layer)
	_air_layer.setup(level, TiltFloor.AIR_BIT, Balance.TILT_AIR_FOOT * cos(angle), Balance.TILT_AIR_FOOT * (1.0 - sin(angle)), true)
	_mirror = TiltMirror.new()
	_mirror.process_priority = 100
	add_child(_mirror)
	_mirror.setup(level, player)
	var actors: TiltActors = TiltActors.new()
	add_child(actors)
	actors.setup(player, self)
	_actors = actors
	SolidBatch.flush()
	for node: Node in [_lights, _mood, outskirts, arena, dressing, thicket, standins, stink, rig, _mirror, actors]:
		node.process_mode = Node.PROCESS_MODE_PAUSABLE
	_add_lights()
	EventBus.weapon_fired.connect(_on_weapon_fired)
	if TiltIntro.wanted():
		_intro = TiltIntro.new()
		_intro.thicket = thicket.material
		add_child(_intro)
	_focus = _focus_goal()
	_aim(0.0)
	if level.get_viewport() == get_tree().root:
		active = self
	set_process(true)


func in_view(at: Vector2, margin: float = 0.0) -> bool:
	var rect: Rect2 = Rect2(_focus + Vector2(0.0, Balance.TILT_FX_SHIFT) - Balance.TILT_FX_SPAN * 0.5, Balance.TILT_FX_SPAN)
	return rect.grow(margin).has_point(at)


func drop_hero() -> void:
	_actors.drop_hero()


func show_gate(at: Vector2, seconds: float) -> void:
	var glow: TiltGate = TiltGate.new()
	add_child(glow)
	glow.setup(at)
	_peek = at
	_peek_left = seconds


func peeking() -> bool:
	return _peek_left > 0.0


func leave(gate: Vector2) -> void:
	if _exit != null or not _player is PlayerController:
		return
	_exit = TiltExit.new()
	_exit.player = _player
	_exit.gate = gate
	_exit.thicket = _thicket
	_exit.beyond = _beyond
	add_child(_exit)


func _breathe() -> bool:
	await get_tree().process_frame
	return is_inside_tree()


func project(at: Vector2) -> Vector2:
	var angle: float = deg_to_rad(Balance.TILT_PITCH_DEG)
	var rise: Vector3 = Vector3(0.0, cos(angle), -sin(angle)) * Balance.TILT_AIR_FOOT * Balance.TILT_UNIT
	return _camera.unproject_position(TiltSprite.ground_point(at + Vector2(0.0, Balance.TILT_AIR_FOOT)) + rise)


func _exit_tree() -> void:
	if active == self:
		active = null
		get_viewport().canvas_cull_mask |= TiltFloor.ALL_BITS


func _process(delta: float) -> void:
	if not is_instance_valid(_player):
		return
	var paused: bool = get_tree().paused
	if paused != _frozen:
		_frozen = paused
		_ground_layer.set_frozen(paused)
		_air_layer.set_frozen(paused)
		_actors.set_paused(paused)
	_aim(delta)
	_flash_left = maxf(_flash_left - delta, 0.0)
	_flash.visible = _flash_left > 0.0
	_flash.light_energy = Balance.TILT_FLASH_ENERGY * _flash_left / Balance.HD_FLASH_SEC


func _aim(delta: float) -> void:
	_peek_left = maxf(_peek_left - delta, 0.0)
	var weight: float = 1.0 - exp(-(Balance.GATE_PEEK_SPEED if _peek_left > 0.0 else Balance.CAMERA_SMOOTH_SPEED) * delta)
	_focus = _focus.lerp(_focus_goal(), weight)
	_mirror.focus = _focus
	_lights.focus = _focus
	_motes.position = TiltSprite.ground_point(_focus) + Vector3(0.0, Balance.TILT_MOTE_BOX.y, 0.0)
	var base_zoom: float = Balance.CAMERA_ZOOM * Balance.HD_ZOOM_MULT * Settings.tilt_zoom
	var view_height: float = Balance.SAFE_BASE_SIZE.y / base_zoom
	var distance: float = view_height * Balance.TILT_UNIT * 0.5 / tan(deg_to_rad(Balance.TILT_FOV_DEG) * 0.5)
	var angle: float = deg_to_rad(Balance.TILT_PITCH_DEG)
	var target: Vector3 = TiltSprite.ground_point(_focus)
	_camera.position = target + Vector3(0.0, sin(angle), cos(angle)) * distance
	_camera.rotation = Vector3(-angle, 0.0, 0.0)
	if _lens != null:
		_camera.h_offset = _lens.offset.x * Balance.TILT_UNIT
		_camera.v_offset = -_lens.offset.y * Balance.TILT_UNIT
	_environment.fog_depth_begin = distance * Balance.TILT_FOG_BEGIN
	_environment.fog_depth_end = distance * Balance.TILT_FOG_END
	if is_instance_valid(_intro) and TiltIntro.active == _intro:
		_intro.pose(_camera, _environment, _focus)
	if _exit != null:
		_exit.pose(_camera, _environment)
	var at: Vector3 = TiltSprite.ground_point(_player.global_position + _mirror.drift(_player))
	_hero_light.position = at + Vector3(0.0, Balance.TILT_HERO_LIGHT_HEIGHT * Balance.TILT_UNIT, 0.0)
	_flash.position = _hero_light.position
	_ground_layer.follow(_focus)
	_air_layer.follow(_focus)


func _focus_goal() -> Vector2:
	var margin: float = Balance.TILT_FOCUS_MARGIN
	if _peek_left > 0.0:
		return _peek.clamp(Vector2.ONE * margin, Vector2.ONE * (Balance.ARENA_SIZE - margin))
	var ahead: Vector2 = _lens.position if _lens != null else Vector2.ZERO
	return (_player.global_position + _mirror.drift(_player) + ahead).clamp(Vector2.ONE * margin, Vector2.ONE * (Balance.ARENA_SIZE - margin))


func _on_weapon_fired(_kind: StringName, _weapon: StringName) -> void:
	_flash_left = Balance.HD_FLASH_SEC


func _add_sky() -> void:
	_environment = Environment.new()
	_environment.background_mode = Environment.BG_COLOR
	_environment.background_color = Balance.TILT_FOG_COLOR
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.ambient_light_energy = Balance.TILT_AMBIENT_ENERGY
	_environment.fog_enabled = true
	_environment.fog_mode = Environment.FOG_MODE_DEPTH
	_environment.fog_light_color = Balance.TILT_FOG_COLOR
	_environment.fog_depth_curve = Balance.TILT_FOG_CURVE
	_moon = DirectionalLight3D.new()
	_moon.light_energy = Balance.TILT_MOON_ENERGY
	_moon.light_specular = 0.3
	_moon.rotation_degrees = Vector3(Balance.TILT_MOON_ANGLE.x, Balance.TILT_MOON_ANGLE.y, 0.0)
	add_child(_moon)
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = _environment
	add_child(world)
	_camera = Camera3D.new()
	_camera.fov = Balance.TILT_FOV_DEG
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_camera)
	_camera.make_current()


func _add_floor(texture: Texture2D) -> ShaderMaterial:
	var span: float = Balance.ARENA_SIZE + Balance.ARENA_BORDER_THICKNESS * 2.0
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = FLOOR_SHADER
	material.set_shader_parameter(&"baked", texture)
	material.set_shader_parameter(&"relief", RELIEF)
	material.set_shader_parameter(&"dapple", DAPPLE)
	material.set_shader_parameter(&"patch_strength", Balance.TILT_FLOOR_PATCH)
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2.ONE * span * Balance.TILT_UNIT
	plane.material = material
	var mesh: MeshInstance3D = MeshInstance3D.new()
	mesh.mesh = plane
	mesh.position = TiltSprite.ground_point(Vector2.ONE * Balance.ARENA_SIZE * 0.5)
	add_child(mesh)
	return material


func _add_motes() -> StandardMaterial3D:
	var motion: ParticleProcessMaterial = ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	motion.emission_box_extents = Balance.TILT_MOTE_BOX
	motion.direction = Vector3(0.4, 1.0, 0.0)
	motion.spread = 60.0
	motion.initial_velocity_min = 0.03
	motion.initial_velocity_max = 0.2
	motion.gravity = Vector3(0.015, 0.01, 0.0)
	motion.scale_min = 0.35
	motion.scale_max = 1.3
	motion.turbulence_enabled = true
	motion.turbulence_noise_strength = 0.4
	motion.turbulence_influence_min = 0.02
	motion.turbulence_influence_max = 0.08
	var fade: Gradient = Gradient.new()
	fade.offsets = PackedFloat32Array([0.0, 0.2, 0.75, 1.0])
	fade.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 0.9), Color(1, 1, 1, 0.6), Color(1, 1, 1, 0)])
	var ramp: GradientTexture1D = GradientTexture1D.new()
	ramp.gradient = fade
	motion.color_ramp = ramp
	var paint: StandardMaterial3D = StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	paint.vertex_color_use_as_albedo = true
	var speck: QuadMesh = QuadMesh.new()
	speck.size = Vector2.ONE * Balance.TILT_MOTE_SIZE
	speck.material = paint
	_motes = GPUParticles3D.new()
	_motes.amount = Balance.TILT_MOTES
	_motes.lifetime = 7.0
	_motes.preprocess = 7.0
	_motes.local_coords = false
	_motes.process_material = motion
	_motes.draw_pass_1 = speck
	_motes.visibility_aabb = AABB(-Balance.TILT_MOTE_BOX * 2.0, Balance.TILT_MOTE_BOX * 4.0)
	add_child(_motes)
	return paint


func _add_lights() -> void:
	_hero_light = _make_light(Balance.HD_PLAYER_LIGHT_COLOR, Balance.TILT_HERO_LIGHT_ENERGY, Balance.TILT_HERO_LIGHT_RANGE)
	_flash = _make_light(Balance.HD_FLASH_COLOR, 0.0, Balance.HD_FLASH_RADIUS)
	_flash.visible = false


func _make_light(color: Color, energy: float, radius: float) -> OmniLight3D:
	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = color
	light.light_energy = energy
	light.light_specular = 0.0
	light.omni_range = radius * Balance.TILT_UNIT
	light.omni_attenuation = Balance.TILT_LIGHT_ATTENUATION
	add_child(light)
	return light
