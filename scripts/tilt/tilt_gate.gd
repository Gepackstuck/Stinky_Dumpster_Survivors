class_name TiltGate
extends Node3D

var _light: OmniLight3D = null
var _beams: Array[MeshInstance3D] = []
var _time: float = 0.0


func setup(at: Vector2) -> void:
	position = TiltSprite.ground_point(at)
	_light = OmniLight3D.new()
	_light.light_color = Balance.GATE_GLOW_COLOR
	_light.omni_range = Balance.GATE_LIGHT_RANGE * Balance.TILT_UNIT
	_light.position = Vector3(0.0, Balance.GATE_LIGHT_HEIGHT * Balance.TILT_UNIT, -Balance.GATE_LIGHT_HEIGHT * Balance.TILT_UNIT)
	add_child(_light)
	var fade: Gradient = Gradient.new()
	fade.set_color(0, Color(Balance.GATE_GLOW_COLOR, 0.0))
	fade.set_color(1, Color(Balance.GATE_GLOW_COLOR, 1.0))
	fade.add_point(0.8, Color(Balance.GATE_GLOW_COLOR, 0.45))
	var paint: GradientTexture2D = GradientTexture2D.new()
	paint.gradient = fade
	paint.fill_to = Vector2(0.0, 1.0)
	for index: int in Balance.GATE_BEAMS.size():
		var spot: Vector3 = Balance.GATE_BEAMS[index]
		var material: StandardMaterial3D = StandardMaterial3D.new()
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		material.cull_mode = BaseMaterial3D.CULL_DISABLED
		material.disable_fog = true
		material.albedo_texture = paint
		var quad: QuadMesh = QuadMesh.new()
		quad.size = Vector2(spot.y, spot.z) * Balance.TILT_UNIT
		quad.material = material
		var beam: MeshInstance3D = MeshInstance3D.new()
		beam.mesh = quad
		beam.position = Vector3(spot.x, spot.z * 0.5, 0.0) * Balance.TILT_UNIT
		beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(beam)
		_beams.append(beam)


func _process(delta: float) -> void:
	_time += delta
	_light.light_energy = Balance.GATE_LIGHT_ENERGY * (0.75 + 0.25 * sin(_time * Balance.GATE_PULSE))
	for index: int in _beams.size():
		var material: StandardMaterial3D = _beams[index].mesh.surface_get_material(0)
		material.albedo_color.a = Balance.GATE_BEAM_ALPHA * (0.7 + 0.3 * sin(_time * Balance.GATE_PULSE * 1.7 + index * 2.1))
