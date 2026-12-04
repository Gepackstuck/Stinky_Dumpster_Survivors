extends "res://tools/bot/bot_runner.gd"

const REPORT_SEC: float = 5.0

var _report_left: float = REPORT_SEC
var _frames_was: int = 0
var _usec_was: int = 0


func _ready() -> void:
	OS.set_environment("TILT_BOT", "1")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	super._ready()
	if OS.has_environment("MOD_WAVE"):
		EventBus.wave_started.connect(func(wave: int) -> void:
			if wave >= int(OS.get_environment("MOD_WAVE")):
				GameState.wave_mod = &"thunder")


func _process(delta: float) -> void:
	super._process(delta)
	_report_left -= delta
	if _report_left > 0.0 or not _running or get_tree().paused:
		return
	_report_left = REPORT_SEC
	var now: int = Time.get_ticks_usec()
	var fps: float = float(Engine.get_frames_drawn() - _frames_was) * 1000000.0 / maxf(float(now - _usec_was), 1.0)
	_frames_was = Engine.get_frames_drawn()
	_usec_was = now
	var meshes: int = get_tree().root.find_children("*", "GeometryInstance3D", true, false).size()
	print("LONG w=%d t=%.0f fps=%.0f alive=%d pickups=%d meshes=%d nodes=%d draws=%d phys=%.1f proc=%.1f pos=%s mod=%s" % [GameState.wave, _game_time, fps, get_tree().get_nodes_in_group(&"enemies").size(), get_tree().get_nodes_in_group(&"pickups").size(), meshes, get_tree().get_node_count(), int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)), Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Vector2i(_player.global_position), GameState.wave_mod])
	if GameState.wave > int(OS.get_environment("LAST_WAVE") if OS.has_environment("LAST_WAVE") else "12"):
		get_tree().quit()
