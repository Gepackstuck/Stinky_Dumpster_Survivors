class_name TiltView
extends Node3D

var zoom: float = Balance.TILT_ZOOM_DEFAULT
var _player: Node2D
var _hero_sprite: Sprite2D
var _hero: TiltSprite
var _hero_foot: float = 0.0
var _camera: Camera3D
var _environment: Environment
var _hero_light: OmniLight3D
var _ring: MeshInstance3D
var _focus: Vector2 = Vector2.ZERO
var _root_mask: int = 0


func setup(level: CanvasItem, player: Node2D, props: ArenaProps, air: HdAtmosphere) -> void:
	_player = player
	_root_mask = get_viewport().canvas_cull_mask
	get_viewport().canvas_cull_mask = _root_mask & ~(TiltFloor.WORLD_BIT | TiltFloor.FLOOR_BIT)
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
	_add_sky()
	_add_floor(floor_view.get_texture())
	var outskirts: TiltOutskirts = TiltOutskirts.new()
	add_child(outskirts)
	outskirts.setup(border)
	var arena: TiltArena = TiltArena.new()
	add_child(arena)
	arena.setup(props, border, player)
	_add_hero()
	_focus = _focus_goal()


func _exit_tree() -> void:
	if _root_mask != 0:
		get_viewport().canvas_cull_mask = _root_mask


func _process(delta: float) -> void:
	_focus = _focus.lerp(_focus_goal(), 1.0 - exp(-Balance.CAMERA_SMOOTH_SPEED * delta))
	var base_zoom: float = Balance.CAMERA_ZOOM * Balance.HD_ZOOM_MULT * zoom
	var view_height: float = Balance.SAFE_BASE_SIZE.y / base_zoom
	var distance: float = view_height * Balance.TILT_UNIT * 0.5 / tan(deg_to_rad(Balance.TILT_FOV_DEG) * 0.5)
	var angle: float = deg_to_rad(Balance.TILT_PITCH_DEG)
	var target: Vector3 = TiltSprite.ground_point(_focus)
	_camera.position = target + Vector3(0.0, sin(angle), cos(angle)) * distance
	_camera.rotation = Vector3(-angle, 0.0, 0.0)
	_environment.fog_depth_begin = distance * Balance.TILT_FOG_BEGIN
	_environment.fog_depth_end = distance * Balance.TILT_FOG_END
	var at: Vector3 = TiltSprite.ground_point(_player.global_position)
	_hero_light.position = at + Vector3(0.0, Balance.TILT_HERO_LIGHT_HEIGHT * Balance.TILT_UNIT, 0.0)
	_ring.position = TiltSprite.ground_point(_player.global_position + Vector2(0.0, _hero_foot)) + Vector3(0.0, 0.006, 0.0)
	_hero.copy(_hero_sprite, _player.global_position + Vector2(0.0, _hero_foot), _hero_foot, Color.WHITE)


func _focus_goal() -> Vector2:
	var margin: float = Balance.TILT_FOCUS_MARGIN
	return _player.global_position.clamp(Vector2.ONE * margin, Vector2.ONE * (Balance.ARENA_SIZE - margin))


func _add_sky() -> void:
	_environment = Environment.new()
	_environment.background_mode = Environment.BG_COLOR
	_environment.background_color = Balance.TILT_FOG_COLOR
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.ambient_light_color = Balance.HD_AMBIENT
	_environment.ambient_light_energy = Balance.TILT_AMBIENT_ENERGY
	_environment.fog_enabled = true
	_environment.fog_mode = Environment.FOG_MODE_DEPTH
	_environment.fog_light_color = Balance.TILT_FOG_COLOR
	_environment.fog_depth_curve = Balance.TILT_FOG_CURVE
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = _environment
	add_child(world)
	_camera = Camera3D.new()
	_camera.fov = Balance.TILT_FOV_DEG
	add_child(_camera)
	_camera.make_current()


func _add_floor(texture: Texture2D) -> void:
	var span: float = Balance.ARENA_SIZE + Balance.ARENA_BORDER_THICKNESS * 2.0
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_texture = texture
	material.albedo_color = Balance.TILT_GROUND_LIFT
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	material.roughness = 1.0
	material.metallic_specular = 0.0
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2.ONE * span * Balance.TILT_UNIT
	plane.material = material
	var mesh: MeshInstance3D = MeshInstance3D.new()
	mesh.mesh = plane
	mesh.position = TiltSprite.ground_point(Vector2.ONE * Balance.ARENA_SIZE * 0.5)
	add_child(mesh)


func _add_hero() -> void:
	_hero_sprite = _player.get_node(^"Sprite2D")
	var info: Dictionary = ArtStyle.info("res://assets/sprites/player_%s.png" % GameState.character)
	_hero_foot = float(info.get("foot", 24.0))
	_hero = TiltSprite.standing(self)
	_hero.body.alpha_cut = SpriteBase3D.ALPHA_CUT_DISABLED
	_hero.body.no_depth_test = true
	_hero.body.render_priority = 5
	_hero_light = OmniLight3D.new()
	_hero_light.light_color = Balance.HD_PLAYER_LIGHT_COLOR
	_hero_light.light_energy = Balance.TILT_HERO_LIGHT_ENERGY
	_hero_light.light_specular = 0.0
	_hero_light.omni_range = Balance.HD_PLAYER_LIGHT_RADIUS * Balance.TILT_UNIT
	_hero_light.omni_attenuation = Balance.TILT_LIGHT_ATTENUATION
	add_child(_hero_light)
	var torus: TorusMesh = TorusMesh.new()
	torus.inner_radius = Balance.HD_HERO_RING_WIDTH * 0.42 * Balance.TILT_UNIT
	torus.outer_radius = Balance.HD_HERO_RING_WIDTH * 0.5 * Balance.TILT_UNIT
	var glow: StandardMaterial3D = StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = Balance.HD_HERO_RING_COLOR
	torus.material = glow
	_ring = MeshInstance3D.new()
	_ring.mesh = torus
	_ring.scale = Vector3(1.0, 0.1, 1.0)
	add_child(_ring)
