class_name TiltMood
extends Node


func bind(environment: Environment, moon: DirectionalLight3D, grounds: Array[ShaderMaterial], outer: Array[ShaderMaterial], thicket: ShaderMaterial, motes: StandardMaterial3D, air: HdAtmosphere) -> void:
	var night: Dictionary = Balance.TILT_NIGHT
	environment.ambient_light_color = night["ambient"]
	environment.background_color = night["sky"]
	environment.fog_light_color = night["sky"]
	moon.light_color = night["moon"]
	for material: ShaderMaterial in grounds:
		_dress_ground(material, night["ground"])
	for material: ShaderMaterial in outer:
		_dress_ground(material, night["outer"])
	for key: String in ["body", "rim", "eyes"]:
		thicket.set_shader_parameter(key, night[key])
	motes.albedo_color = night["mote"]
	if air != null:
		air.tint(night["shade"], night["shine"], night["wash"])


func _dress_ground(material: ShaderMaterial, color: Color) -> void:
	material.set_shader_parameter(&"ground", Vector3(color.r, color.g, color.b))
	var patch: Color = Balance.TILT_NIGHT["patch"]
	material.set_shader_parameter(&"patch_light", Vector3(patch.r, patch.g, patch.b))
