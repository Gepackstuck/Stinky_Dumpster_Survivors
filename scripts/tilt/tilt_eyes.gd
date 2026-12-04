class_name TiltEyes
extends Node3D

var _eyes: Array[Dictionary] = []
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func build(spots: Array[Vector3]) -> void:
	_rng.randomize()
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
	for spot: Vector3 in spots:
		var pair: Node3D = Node3D.new()
		pair.position = ground(Vector2(middle, middle), spot)
		add_child(pair)
		for side: float in [-1.0, 1.0]:
			var eye: MeshInstance3D = MeshInstance3D.new()
			eye.mesh = ball
			eye.position = Vector3(side * Balance.INTRO_EYE_GAP * Balance.TILT_UNIT, 0.0, 0.0)
			eye.scale = Vector3.ONE * Balance.INTRO_EYE_SIZE * Balance.TILT_UNIT * (1.0 if side < 0.0 else Balance.INTRO_EYE_ODD)
			eye.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			pair.add_child(eye)
		_eyes.append({"node": pair, "phase": _rng.randf() * TAU})


func blink(time: float, from: Vector3, strength: float) -> void:
	for entry: Dictionary in _eyes:
		var pair: Node3D = entry["node"]
		var shut: bool = sin(time * Balance.INTRO_BLINK_SPEED + float(entry["phase"])) > Balance.INTRO_BLINK_AT
		pair.visible = strength > 0.5 and not shut and pair.position.distance_to(from) > Balance.INTRO_EYE_FLEE * Balance.TILT_UNIT


static func ground(focus: Vector2, spot: Vector3) -> Vector3:
	return TiltSprite.ground_point(Vector2(focus.x + spot.x, spot.z)) + Vector3(0.0, spot.y * Balance.TILT_UNIT, 0.0)
