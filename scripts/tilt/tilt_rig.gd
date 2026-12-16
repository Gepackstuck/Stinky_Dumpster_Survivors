class_name TiltRig
extends Node3D

const GlowCard: GDScript = preload("res://scripts/tilt/tilt_glow_card.gd")

var setup_id: String = ""
var _lights: TiltLights
var _moon: DirectionalLight3D
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _lamps: Array[Dictionary] = []
var _sweeps: Array[Dictionary] = []
var _signs: Array[Dictionary] = []
var _noise: FastNoiseLite = FastNoiseLite.new()
var _time: float = 0.0
var _alarm: bool = false


func setup(lights: TiltLights, moon: DirectionalLight3D, signs: Array[Dictionary]) -> void:
	_lights = lights
	_moon = moon
	_signs = signs
	_noise.frequency = 1.0
	var seed_value: int = hash(GameState.seed_word) if GameState.seed_word != "" else randi()
	_rng.seed = seed_value
	var forced: String = OS.get_environment("LIGHT")
	if forced in Balance.TILT_RIGS:
		setup_id = forced
	elif GameState.light_rig in Balance.TILT_RIGS:
		setup_id = GameState.light_rig
	else:
		setup_id = Balance.TILT_RIGS[absi(seed_value) % Balance.TILT_RIGS.size()]
		GameState.light_rig = setup_id
	match setup_id:
		"lamps":
			_build_lamps()
		"searchlight":
			_build_searchlights()
		"bonfires":
			_build_bonfires()
		"moon":
			_moon.light_energy = Balance.TILT_BRIGHT_MOON_ENERGY
			_moon.light_color = Balance.TILT_BRIGHT_MOON_COLOR
		"headlights":
			_build_headlights()
	EventBus.wave_started.connect(func(_wave: int) -> void: _alarm = GameState.wave_kind == &"boss" or GameState.wave_kind == &"elite")
	EventBus.wave_ended.connect(func(_wave: int) -> void: _alarm = false)


func _process(delta: float) -> void:
	_time += delta
	for lamp: Dictionary in _lamps:
		var light: OmniLight3D = lamp["light"]
		var level: float = 1.0
		if lamp["broken"]:
			level = 1.0 if _noise.get_noise_2d(_time * Balance.TILT_POLE_BLINK, lamp["phase"]) > -0.05 else Balance.TILT_POLE_OFF
		light.light_energy = Balance.TILT_POLE_ENERGY * level
		var head: MeshInstance3D = lamp["head"]
		head.visible = level > 0.5
		var pool: GlowCard = lamp["pool"]
		pool.visible = level > 0.5
	for sweep: Dictionary in _sweeps:
		_drive_sweep(sweep)
	for index: int in _signs.size():
		var light: OmniLight3D = _signs[index]["light"]
		var color: Color = Balance.TILT_SIGN_COLORS[index % Balance.TILT_SIGN_COLORS.size()]
		var energy: float = Balance.TILT_ACCENT_ENERGY
		if _alarm:
			color = Balance.TILT_SIREN_COLOR
			energy *= 0.35 + 1.15 * maxf(sin(_time * Balance.TILT_SIREN_SPEED + index * PI), 0.0)
		elif _noise.get_noise_2d(_time * 2.2, index * 13.0) < -0.42:
			energy *= 0.25
		light.light_color = color
		light.light_energy = energy


func _spots(count: int, margin: float, clear: float) -> Array[Vector2]:
	var arena: float = Balance.ARENA_SIZE
	var found: Array[Vector2] = []
	var columns: int = ceili(sqrt(float(count)))
	var cell: float = (arena - margin * 2.0) / columns
	for index: int in columns * columns:
		if found.size() >= count:
			break
		var at: Vector2 = Vector2.ONE * margin + (Vector2(index % columns, index / columns) + Vector2(_rng.randf_range(0.25, 0.75), _rng.randf_range(0.25, 0.75))) * cell
		if at.distance_to(Vector2.ONE * arena * 0.5) < clear:
			at += Vector2(clear, clear * 0.5)
		if not Graffiti.keeps(at):
			found.append(at)
	return found


func _build_lamps() -> void:
	for at: Vector2 in _spots(Balance.TILT_POLE_COUNT, Balance.TILT_RIG_MARGIN, Balance.TILT_RIG_CLEAR):
		var ground: Vector3 = TiltSprite.ground_point(at)
		var height: float = Balance.TILT_POLE_HEIGHT * Balance.TILT_UNIT
		_pole(ground + Vector3(0.0, height * 0.5, 0.0), Vector3(3.0, Balance.TILT_POLE_HEIGHT, 3.0), Balance.TILT_RIG_METAL)
		_pole(ground + Vector3(0.0, height, 0.0), Vector3(16.0, 5.0, 9.0), Balance.TILT_RIG_METAL)
		var head: MeshInstance3D = _lit(ground + Vector3(0.0, height - 0.045, 0.0), Vector3(12.0, 4.0, 7.0), Balance.TILT_POLE_COLOR)
		var pool: GlowCard = _lights.add_glow(Vector3(ground.x, 0.022, ground.z), Color(Balance.TILT_POLE_COLOR, 0.16), Balance.TILT_POLE_RANGE * 0.85, true)
		var light: OmniLight3D = _omni(ground + Vector3(0.0, height - 0.1, 0.12), Balance.TILT_POLE_COLOR, Balance.TILT_POLE_ENERGY, Balance.TILT_POLE_RANGE)
		_lamps.append({"light": light, "head": head, "pool": pool, "phase": _rng.randf() * 90.0, "broken": _rng.randf() < Balance.TILT_POLE_BROKEN_SHARE})


func _build_bonfires() -> void:
	for at: Vector2 in _spots(Balance.TILT_BONFIRE_COUNT, Balance.TILT_RIG_MARGIN, Balance.TILT_RIG_CLEAR):
		var ground: Vector3 = TiltSprite.ground_point(at)
		_pole(ground + Vector3(0.0, 0.07, 0.0), Vector3(15.0, 14.0, 15.0), Balance.TILT_RIG_METAL)
		_lights.add_fire(ground + Vector3(0.0, 0.14, 0.0), _rng.randf_range(Balance.TILT_BONFIRE_SIZE.x, Balance.TILT_BONFIRE_SIZE.y))


func _build_searchlights() -> void:
	for index: int in Balance.TILT_SEARCH_COUNT:
		var spot: SpotLight3D = _spot(Balance.TILT_SEARCH_COLOR, Balance.TILT_SEARCH_ENERGY, Balance.TILT_SEARCH_HEIGHT * 2.8, Balance.TILT_SEARCH_ANGLE)
		var pool: GlowCard = _lights.add_glow(Vector3.ZERO, Color(Balance.TILT_SEARCH_COLOR, Balance.TILT_SEARCH_GLOW), Balance.TILT_SEARCH_POOL, true)
		_sweeps.append({"light": spot, "pool": pool, "phase": TAU * index / Balance.TILT_SEARCH_COUNT, "speed": Balance.TILT_SEARCH_SPEED * (1.0 if index % 2 == 0 else -0.73)})


func _drive_sweep(sweep: Dictionary) -> void:
	var middle: Vector2 = Vector2.ONE * Balance.ARENA_SIZE * 0.5
	var turn: float = _time * sweep["speed"] + sweep["phase"]
	var at: Vector2 = middle + Vector2(cos(turn), sin(turn * 1.37)) * Balance.ARENA_SIZE * Balance.TILT_SEARCH_REACH
	var ground: Vector3 = TiltSprite.ground_point(at)
	var source: Vector3 = TiltSprite.ground_point(middle.lerp(at, 0.35)) + Vector3(0.0, Balance.TILT_SEARCH_HEIGHT * Balance.TILT_UNIT, 0.0)
	var spot: SpotLight3D = sweep["light"]
	spot.look_at_from_position(source, ground, Vector3.FORWARD)
	var pool: GlowCard = sweep["pool"]
	pool.position = Vector3(ground.x, 0.024, ground.z)


func _build_headlights() -> void:
	var arena: float = Balance.ARENA_SIZE
	for index: int in Balance.TILT_CAR_COUNT:
		var side: int = index % 4
		var along: float = _rng.randf_range(arena * 0.2, arena * 0.8)
		var at: Vector2 = [Vector2(along, -10.0), Vector2(arena + 10.0, along), Vector2(along, arena + 10.0), Vector2(-10.0, along)][side]
		var aim: Vector2 = [Vector2.DOWN, Vector2.LEFT, Vector2.UP, Vector2.RIGHT][side]
		aim = aim.rotated(_rng.randf_range(-0.35, 0.35))
		var ground: Vector3 = TiltSprite.ground_point(at)
		var forward: Vector3 = Vector3(aim.x, 0.0, aim.y)
		var across: Vector3 = Vector3(-aim.y, 0.0, aim.x)
		var body: MeshInstance3D = _pole(ground + Vector3(0.0, 0.17, 0.0), Vector3(44.0, 20.0, 64.0), Balance.TILT_CAR_PAINT)
		body.rotation.y = atan2(aim.x, aim.y)
		var roof: MeshInstance3D = _pole(ground + Vector3(0.0, 0.33, 0.0) - forward * 0.06, Vector3(38.0, 14.0, 32.0), Balance.TILT_RIG_METAL)
		roof.rotation.y = body.rotation.y
		for lamp: float in [-1.0, 1.0]:
			var head: Vector3 = ground + forward * 0.33 + across * 0.15 * lamp + Vector3(0.0, 0.19, 0.0)
			var glass: MeshInstance3D = _lit(head, Vector3(9.0, 6.0, 3.0), Balance.TILT_CAR_LIGHT)
			glass.rotation.y = body.rotation.y
			var spot: SpotLight3D = _spot(Balance.TILT_CAR_LIGHT, Balance.TILT_CAR_ENERGY, Balance.TILT_CAR_RANGE, Balance.TILT_CAR_ANGLE)
			spot.look_at_from_position(head + Vector3(0.0, 0.25, 0.0), head + forward * 2.4 - Vector3(0.0, 0.19, 0.0))
		for step: int in Balance.TILT_CAR_POOLS:
			var far: Vector3 = ground + forward * (0.8 + step * 0.75)
			_lights.add_glow(Vector3(far.x, 0.026 + step * 0.001, far.z), Color(Balance.TILT_CAR_LIGHT, 0.13 - step * 0.025), 90.0 + step * 40.0, true)


func _pole(at: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var paint: StandardMaterial3D = StandardMaterial3D.new()
	paint.albedo_color = color
	paint.roughness = 0.8
	return _box(at, size, paint)


func _lit(at: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var paint: StandardMaterial3D = StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = color
	return _box(at, size, paint)


func _box(at: Vector3, size: Vector3, paint: Material) -> MeshInstance3D:
	var mesh: BoxMesh = BoxMesh.new()
	mesh.size = size * Balance.TILT_UNIT
	mesh.material = paint
	var made: MeshInstance3D = MeshInstance3D.new()
	made.mesh = mesh
	made.position = at
	made.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(made)
	return made


func _omni(at: Vector3, color: Color, energy: float, reach: float) -> OmniLight3D:
	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = color
	light.light_energy = energy
	light.light_specular = 0.4
	light.omni_range = reach * Balance.TILT_UNIT
	light.omni_attenuation = Balance.TILT_LIGHT_ATTENUATION
	light.position = at
	add_child(light)
	return light


func _spot(color: Color, energy: float, reach: float, angle: float) -> SpotLight3D:
	var light: SpotLight3D = SpotLight3D.new()
	light.light_color = color
	light.light_energy = energy
	light.light_specular = 0.4
	light.spot_range = reach * Balance.TILT_UNIT
	light.spot_angle = angle
	light.spot_attenuation = 0.8
	add_child(light)
	return light
