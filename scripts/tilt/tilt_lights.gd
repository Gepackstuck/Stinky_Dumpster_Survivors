class_name TiltLights
extends Node3D

const FLAME_SHADER: Shader = preload("res://assets/shaders/tilt_flame_mm.gdshader")
const GLOW_SHADER: Shader = preload("res://assets/shaders/tilt_glow_mm.gdshader")
const GlowCard: GDScript = preload("res://scripts/tilt/tilt_glow_card.gd")
const CARD_CAP: int = 512

static var target: TiltLights = null

var focus: Vector2 = Vector2.ZERO
var _quad: QuadMesh = QuadMesh.new()
var _flame_mm: MultiMesh = null
var _glow_mm: MultiMesh = null
var _flame_used: int = 0
var _glow_used: int = 0
var _flickers: Array[Dictionary] = []
var _pool: Array[OmniLight3D] = []
var _bursts: Array[Dictionary] = []
var _shots: Dictionary = {}
var _level: Node
var _noise: FastNoiseLite = FastNoiseLite.new()
var _time: float = 0.0
var _count: int = 0
var _tick: bool = false


func setup(level: Node) -> void:
	_level = level
	_glow_mm = _cards(GLOW_SHADER, 2)
	_flame_mm = _cards(FLAME_SHADER, 3)
	_noise.frequency = 1.0
	for i: int in Balance.TILT_DYNAMIC_LIGHTS:
		var light: OmniLight3D = _omni(Color.WHITE, 0.0, 100.0)
		light.visible = false
		_pool.append(light)
	get_tree().node_added.connect(_on_node_added)


static func facing() -> Basis:
	return Basis(Vector3.RIGHT, -deg_to_rad(Balance.TILT_PITCH_DEG))


func add_fire(at: Vector3, size: float) -> void:
	var basis: Basis = facing() * Basis.from_scale(Vector3(size * 1.15, size * 1.75, 1.0) * Balance.TILT_UNIT)
	_add_flame(Transform3D(basis, at + basis.y * 0.46), randf() * 40.0)
	var halo: GlowCard = add_glow(at + Vector3(0.0, size * 0.5 * Balance.TILT_UNIT, 0.0), Balance.TILT_FIRE_GLOW, size * 4.6, false)
	if size < Balance.TILT_FIRE_LIGHT_SIZE or _count >= Balance.TILT_FIRE_LIGHT_MAX:
		return
	_count += 1
	var strength: float = clampf(size / Balance.TILT_FIRE_EMBERS_SIZE, 0.45, 1.25)
	var light: OmniLight3D = _omni(Balance.TILT_FIRE_COLOR, Balance.TILT_FIRE_ENERGY * strength, size * Balance.TILT_FIRE_RANGE)
	light.position = at + Vector3(0.0, maxf(size, 10.0) * Balance.TILT_UNIT, 0.0)
	light.light_specular = 0.6
	var floor_glow: GlowCard = add_glow(Vector3(at.x, 0.02, at.z), Color(Balance.TILT_FIRE_GLOW, Balance.TILT_FIRE_FLOOR_ALPHA), size * 10.0, true)
	_flickers.append({"light": light, "base": light.light_energy, "at": light.position, "at2": Vector2(at.x, at.z) / Balance.TILT_UNIT, "phase": randf() * 100.0, "halo": halo, "floor": floor_glow})
	if size >= Balance.TILT_FIRE_EMBERS_SIZE:
		_add_embers(at + Vector3(0.0, size * 0.6 * Balance.TILT_UNIT, 0.0), size)


func add_glow(at: Vector3, color: Color, size: float, flat: bool) -> GlowCard:
	var turn: Basis = Basis(Vector3.RIGHT, -PI * 0.5) if flat else facing()
	var card: GlowCard = GlowCard.new()
	if _glow_used >= CARD_CAP:
		return card
	var index: int = _glow_used
	_glow_used += 1
	card.setup(_glow_mm, index, at, turn * Basis.from_scale(Vector3.ONE * size * Balance.TILT_UNIT), color)
	_glow_mm.visible_instance_count = _glow_used
	return card


func add_source(at: Vector3, color: Color, scale_units: float) -> void:
	add_glow(at, Color(color, Balance.TILT_SOURCE_GLOW_ALPHA), 34.0 * scale_units, false)
	var light: OmniLight3D = _omni(color, Balance.TILT_MODEL_GLOW_ENERGY, Balance.TILT_MODEL_GLOW_RANGE * scale_units)
	light.position = at
	_flickers.append({"light": light, "base": light.light_energy, "at": at, "at2": Vector2(at.x, at.z) / Balance.TILT_UNIT, "phase": randf() * 100.0, "halo": null, "floor": null})


func add_accent(at: Vector2, color: Color) -> OmniLight3D:
	var light: OmniLight3D = _omni(color, Balance.TILT_ACCENT_ENERGY, Balance.TILT_ACCENT_RANGE)
	light.position = TiltSprite.ground_point(at) + Vector3(0.0, 0.42, 0.0)
	light.light_specular = 0.4
	return light


func attach(entry: Dictionary, place: Transform3D) -> void:
	var size: float = place.basis.x.length() / Balance.TILT_UNIT
	for fire: Array in entry.get("fires", []):
		add_fire(place * Vector3(fire[0], fire[1], fire[2]), float(fire[3]) * size)
	if entry.has("glow"):
		var glow: Array = entry["glow"]
		var rgb: Array = glow[3]
		add_source(place * Vector3(glow[0], glow[1], glow[2]), Color(rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0), size)


func burst(at: Vector2, color: Color) -> void:
	_bursts.append({"at": at, "color": color, "left": Balance.TILT_BURST_SEC})
	if _bursts.size() > Balance.TILT_DYNAMIC_LIGHTS:
		_bursts.pop_front()


func _process(delta: float) -> void:
	_time += delta
	_tick = not _tick
	if _tick:
		_update_flickers()
	_drive_pool(delta)


func _update_flickers() -> void:
	var limit: float = Balance.TILT_LIGHT_FOCUS_RANGE
	var limit2: float = limit * limit
	for entry: Dictionary in _flickers:
		var light: OmniLight3D = entry["light"]
		var at2: Vector2 = entry["at2"]
		var near: bool = at2.distance_squared_to(focus) <= limit2
		if light.visible != near:
			light.visible = near
		if not near:
			continue
		var wave: float = _noise.get_noise_2d(_time * 3.4, entry["phase"]) * 0.55 + _noise.get_noise_2d(_time * 11.0, entry["phase"] + 17.0) * 0.35
		light.light_energy = entry["base"] * (1.0 + wave)
		light.position = entry["at"] + Vector3(_noise.get_noise_2d(_time * 5.0, entry["phase"] + 31.0), 0.0, _noise.get_noise_2d(_time * 5.0, entry["phase"] + 53.0)) * 0.06
		var ground: GlowCard = entry["floor"]
		if ground != null:
			ground.set_tint(Color(Balance.TILT_FIRE_GLOW, 0.2 * (1.0 + wave)))


func _drive_pool(delta: float) -> void:
	var used: int = 0
	var limit: int = _pool.size()
	for i: int in range(_bursts.size() - 1, -1, -1):
		var flash: Dictionary = _bursts[i]
		var left: float = float(flash["left"]) - delta
		flash["left"] = left
		if left <= 0.0:
			_bursts.remove_at(i)
			continue
		if used >= limit or not _near(flash["at"]):
			continue
		_place_light(used, flash["at"], flash["color"], Balance.TILT_BURST_ENERGY * left / Balance.TILT_BURST_SEC, Balance.TILT_BURST_RANGE)
		used += 1
	for node: Node in get_tree().get_nodes_in_group(&"fires"):
		if not node is Node2D:
			continue
		var burning: Node2D = node
		if not burning.visible:
			continue
		var energy: float = Balance.TILT_BURN_ENERGY * randf_range(0.8, 1.15)
		if used >= limit or not _near(burning.global_position):
			continue
		_place_light(used, burning.global_position, Balance.TILT_FIRE_COLOR, energy, Balance.TILT_BURN_RANGE)
		used += 1
	for id: int in _shots.keys():
		var shot: Node2D = _shots[id].get_ref()
		if shot == null or not shot.is_inside_tree():
			_shots.erase(id)
			continue
		if not shot.visible:
			continue
		if used >= limit or not _near(shot.global_position):
			continue
		var hostile: bool = shot is EnemyProjectile
		var color: Color = Balance.TILT_ENEMY_SHOT_COLOR
		if not hostile:
			color = shot.trail_color
		_place_light(used, shot.global_position, color, Balance.TILT_SHOT_ENERGY, Balance.TILT_SHOT_RANGE)
		used += 1
	for i: int in range(used, limit):
		_pool[i].visible = false


func _near(at: Vector2) -> bool:
	return at.distance_to(focus) <= Balance.TILT_FX_SPAN.x * 0.5


func _place_light(index: int, at: Vector2, color: Color, energy: float, reach: float) -> void:
	var light: OmniLight3D = _pool[index]
	light.visible = true
	light.light_color = color
	light.light_energy = energy
	light.omni_range = reach * Balance.TILT_UNIT
	light.position = TiltSprite.ground_point(at) + Vector3(0.0, 0.22, 0.12)


func _on_node_added(node: Node) -> void:
	if not is_instance_valid(_level) or not _level.is_ancestor_of(node):
		return
	if node is Projectile or node is EnemyProjectile:
		_shots[node.get_instance_id()] = weakref(node)
		return
	var script: Script = node.get_script()
	if script != null and script.resource_path.ends_with("shape_fx.gd"):
		_burst_late.call_deferred(weakref(node))


func _burst_late(ref: WeakRef) -> void:
	var ring: Node2D = ref.get_ref()
	if ring != null and ring.is_inside_tree() and ring.get(&"mode") == &"ring":
		burst(ring.global_position, ring.get(&"color"))


func _cards(shader: Shader, priority: int) -> MultiMesh:
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = shader
	material.render_priority = priority
	var many: MultiMesh = MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = _quad
	many.instance_count = CARD_CAP
	many.visible_instance_count = 0
	var holder: MultiMeshInstance3D = MultiMeshInstance3D.new()
	holder.multimesh = many
	holder.material_override = material
	holder.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(holder)
	return many


func _add_flame(place: Transform3D, seed_value: float) -> void:
	if _flame_used >= CARD_CAP:
		return
	var index: int = _flame_used
	_flame_used += 1
	_flame_mm.set_instance_transform(index, place)
	_flame_mm.set_instance_custom_data(index, Color(seed_value, 0.0, 0.0, 0.0))
	_flame_mm.visible_instance_count = _flame_used


func _omni(color: Color, energy: float, reach: float) -> OmniLight3D:
	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = color
	light.light_energy = energy
	light.light_specular = 0.2
	light.omni_range = reach * Balance.TILT_UNIT
	light.omni_attenuation = Balance.TILT_LIGHT_ATTENUATION
	add_child(light)
	return light


func _add_embers(at: Vector3, size: float) -> void:
	var motion: ParticleProcessMaterial = ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	motion.emission_sphere_radius = size * 0.3 * Balance.TILT_UNIT
	motion.direction = Vector3.UP
	motion.spread = 24.0
	motion.initial_velocity_min = 0.16
	motion.initial_velocity_max = 0.5
	motion.gravity = Vector3(0.05, 0.12, 0.0)
	motion.scale_min = 0.5
	motion.scale_max = 1.4
	var paint: StandardMaterial3D = StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	paint.albedo_color = Color(1.0, 0.62, 0.16)
	var spark: QuadMesh = QuadMesh.new()
	spark.size = Vector2.ONE * 0.016
	spark.material = paint
	var embers: GPUParticles3D = GPUParticles3D.new()
	embers.amount = 14
	embers.lifetime = 1.5
	embers.preprocess = randf() * 1.5
	embers.process_material = motion
	embers.draw_pass_1 = spark
	embers.position = at
	add_child(embers)
