extends Node


func _ready() -> void:
	Profile.sandbox = true
	Settings.art_style = "new"
	await get_tree().create_timer(2.0).timeout
	var mat: ShaderMaterial = ArtStyle.get(&"_grade_mat")
	print("WD mat=%s body_tex=%s" % [mat, ArtStyle.get(&"_body_tex")])
	if mat != null:
		print("WD body_size=%s view=%s frame_flat=%s power=%s use_frozen=%s live=%s" % [mat.get_shader_parameter(&"body_size"), mat.get_shader_parameter(&"view_rect"), mat.get_shader_parameter(&"frame_flat"), mat.get_shader_parameter(&"power"), mat.get_shader_parameter(&"use_frozen"), mat.get_shader_parameter(&"live_target")])
	get_tree().quit()
