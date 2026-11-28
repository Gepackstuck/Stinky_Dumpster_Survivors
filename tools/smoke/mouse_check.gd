extends Node

const CASSETTE: PackedScene = preload("res://scenes/ui/cassette_select.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	await get_tree().create_timer(1.0).timeout
	var screen: CassetteSelect = CASSETTE.instantiate()
	get_tree().root.add_child(screen)
	get_tree().current_scene = screen
	await get_tree().create_timer(1.5).timeout
	var inset: float = lerpf(1.0, Balance.CRT_INSET, 1.0 - ArtStyle.frame_flat())
	print("MOUSE frame_flat=%.3f inset=%.3f" % [ArtStyle.frame_flat(), inset])
	var center: Vector2 = get_viewport().get_visible_rect().size * 0.5
	var win_k: Vector2 = Vector2(get_window().size) / get_viewport().get_visible_rect().size
	var ok: int = 0
	for idx: int in [0, 4, 15, 18, 9]:
		var target: Vector2 = screen._cassettes[idx].get_global_rect().get_center()
		var at: Vector2 = center + (target - center) * inset
		var other: int = (idx + 7) % 19
		var away: Vector2 = screen._cassettes[other].get_global_rect().get_center()
		Input.parse_input_event(_motion((center + (away - center) * inset) * win_k))
		await get_tree().create_timer(0.15).timeout
		Input.parse_input_event(_motion(at * win_k))
		await get_tree().create_timer(0.15).timeout
		var got: int = screen.selected_index
		if got == idx:
			ok += 1
		print("MOUSE idx=%d got=%d" % [idx, got])
	print("MOUSE DONE ok=%d/5" % ok)
	get_tree().quit()


func _motion(pos: Vector2) -> InputEventMouseMotion:
	var ev: InputEventMouseMotion = InputEventMouseMotion.new()
	ev.position = pos
	ev.global_position = pos
	return ev
