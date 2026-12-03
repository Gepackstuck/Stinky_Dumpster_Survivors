extends Node3D

const UNIT: float = 0.01
const FOV: float = 42.0
const SHADOW_DIR: Vector2 = Vector2(0.95, 0.42)
const SHADOW_COLOR: Color = Color(0.0, 0.0, 0.0, 0.8)
const GROUND_ENERGY: float = 1.1
const LIGHT_ENERGY: float = 2.2
const HERO_LIGHT_ENERGY: float = 1.3
const FOG_COLOR: Color = Color(0.02, 0.012, 0.025)

var pitch: float = 45.0
var _stage: Node
var _camera: Camera3D
var _environment: Environment
var _attributes: CameraAttributesPractical
var _hero_light: OmniLight3D
var _ring: MeshInstance3D
var _hero_parts: Array[Sprite3D] = []
var _enemy_parts: Array[Array] = []


func setup(stage: Node) -> void:
	_stage = stage
	var arena: float = Balance.ARENA_SIZE * UNIT
	_environment = Environment.new()
	_environment.background_mode = Environment.BG_COLOR
	_environment.background_color = FOG_COLOR
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.ambient_light_color = Balance.HD_AMBIENT
	_environment.ambient_light_energy = GROUND_ENERGY
	_environment.fog_enabled = true
	_environment.fog_mode = Environment.FOG_MODE_DEPTH
	_environment.fog_light_color = FOG_COLOR
	_environment.fog_depth_curve = 1.4
	_attributes = CameraAttributesPractical.new()
	_attributes.dof_blur_far_enabled = true
	_attributes.dof_blur_amount = 0.06
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = _environment
	add_child(world)
	_camera = Camera3D.new()
	_camera.fov = FOV
	_camera.attributes = _attributes
	add_child(_camera)
	_camera.make_current()
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_texture = stage.ground_texture
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	material.albedo_color = stage.GROUND_LIFT
	material.roughness = 1.0
	material.metallic_specular = 0.0
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2.ONE * arena
	plane.material = material
	var ground: MeshInstance3D = MeshInstance3D.new()
	ground.mesh = plane
	ground.position = Vector3(arena * 0.5, 0.0, arena * 0.5)
	add_child(ground)
	_hero_light = _make_light(Balance.HD_PLAYER_LIGHT_COLOR, HERO_LIGHT_ENERGY, Balance.HD_PLAYER_LIGHT_RADIUS, 60.0)
	var torus: TorusMesh = TorusMesh.new()
	torus.inner_radius = Balance.HD_HERO_RING_WIDTH * 0.42 * UNIT
	torus.outer_radius = Balance.HD_HERO_RING_WIDTH * 0.5 * UNIT
	var glow: StandardMaterial3D = StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = Balance.HD_HERO_RING_COLOR
	torus.material = glow
	_ring = MeshInstance3D.new()
	_ring.mesh = torus
	_ring.scale = Vector3(1.0, 0.1, 1.0)
	add_child(_ring)
	for figure: RefCounted in stage.props:
		_make_parts(figure)
		if figure.has_light:
			var light: OmniLight3D = _make_light(figure.light_color, figure.light_energy * LIGHT_ENERGY, figure.light_radius, figure.light_height)
			light.position += _ground_point(figure.pos)
	_hero_parts = _make_parts(stage.hero)
	_hero_parts[0].alpha_cut = SpriteBase3D.ALPHA_CUT_DISABLED
	_hero_parts[0].no_depth_test = true
	_hero_parts[0].render_priority = 5


func rebuild_enemies() -> void:
	for parts: Array in _enemy_parts:
		for part: Sprite3D in parts:
			part.queue_free()
	_enemy_parts.clear()
	for figure: RefCounted in _stage.enemies:
		_enemy_parts.append(_make_parts(figure))


func sync(view_width: float) -> void:
	_place(_hero_parts, _stage.hero)
	for i: int in _enemy_parts.size():
		_place(_enemy_parts[i], _stage.enemies[i])
	var focus: Vector3 = _ground_point(_stage.hero.pos)
	var aspect: float = get_viewport().get_visible_rect().size.aspect()
	var distance: float = view_width * UNIT / aspect * 0.5 / tan(deg_to_rad(FOV) * 0.5)
	var angle: float = deg_to_rad(pitch)
	_camera.position = focus + Vector3(0.0, sin(angle), cos(angle)) * distance
	_camera.rotation = Vector3(-angle, 0.0, 0.0)
	_environment.fog_depth_begin = distance * 1.02
	_environment.fog_depth_end = distance * 1.75
	_attributes.dof_blur_far_distance = distance * 1.18
	_attributes.dof_blur_far_transition = distance * 0.4
	_hero_light.position = focus + Vector3(0.0, 0.6, 0.0)
	_ring.position = focus + Vector3(0.0, 0.006, 0.0)


func _ground_point(at: Vector2) -> Vector3:
	return Vector3(at.x * UNIT, 0.0, at.y * UNIT)


func _make_light(color: Color, energy: float, radius: float, height: float) -> OmniLight3D:
	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = color
	light.light_energy = energy
	light.omni_range = radius * UNIT
	light.omni_attenuation = 1.2
	light.light_specular = 0.0
	light.position = Vector3(0.0, maxf(height, 30.0) * UNIT, 0.0)
	add_child(light)
	return light


func _make_parts(figure: RefCounted) -> Array[Sprite3D]:
	var body: Sprite3D = _make_sprite(figure)
	body.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	body.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	body.modulate = figure.tint
	var shadow: Sprite3D = _make_sprite(figure)
	shadow.modulate = SHADOW_COLOR
	shadow.double_sided = true
	var parts: Array[Sprite3D] = [body, shadow]
	_place(parts, figure)
	return parts


func _make_sprite(figure: RefCounted) -> Sprite3D:
	var sprite: Sprite3D = Sprite3D.new()
	sprite.texture = figure.texture
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.hframes = figure.hframes
	sprite.vframes = figure.vframes
	sprite.pixel_size = figure.scale * UNIT
	sprite.offset = Vector2(0.0, figure.foot / figure.scale)
	sprite.shaded = false
	add_child(sprite)
	return sprite


func _place(parts: Array, figure: RefCounted) -> void:
	var body: Sprite3D = parts[0]
	var shadow: Sprite3D = parts[1]
	body.position = _ground_point(figure.pos)
	body.frame = figure.frame
	body.flip_h = figure.flip
	shadow.frame = figure.frame
	shadow.flip_h = figure.flip
	var cast: Vector3 = Vector3(SHADOW_DIR.x, 0.0, SHADOW_DIR.y)
	shadow.transform = Transform3D(Basis(Vector3.RIGHT, cast, Vector3.UP), _ground_point(figure.pos) + Vector3(0.0, 0.004, 0.0))
