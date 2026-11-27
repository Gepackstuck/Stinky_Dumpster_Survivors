extends Node


func _ready() -> void:
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	var panel: SettingsPanel = SettingsPanel.new()
	add_child(panel)
	await get_tree().create_timer(0.5).timeout
	panel._rows[8].grab_focus()
	panel._change(8, 1)
	await get_tree().create_timer(0.3).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tools/_preview/settings.png"))
	Settings.fx_quality = 2
	Settings.save()
	print("SETTINGS DONE")
	get_tree().quit()
