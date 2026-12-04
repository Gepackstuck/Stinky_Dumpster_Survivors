class_name RoomProps
extends CanvasLayer

var _console_state: StringName = &"idle"
var _hum: AudioStreamPlayer


func _ready() -> void:
	layer = Balance.ROOM_PROPS_LAYER
	process_mode = Node.PROCESS_MODE_ALWAYS
	_hum = AudioStreamPlayer.new()
	var hum_stream: AudioStreamWAV = load("res://assets/sfx/tv_hum.wav")
	hum_stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	hum_stream.loop_end = hum_stream.data.size() / (4 if hum_stream.stereo else 2)
	_hum.stream = hum_stream
	_hum.volume_db = Balance.TV_HUM_DB
	add_child(_hum)


func _process(_delta: float) -> void:
	_update_hum()


func set_console_state(state: StringName) -> void:
	if state == _console_state:
		return
	_console_state = state
	match state:
		&"loading":
			AudioManager.play_sfx(&"tape_load", 0.0)
		&"chew":
			AudioManager.play_sfx(&"tape_chew", 0.0)


func _update_hum() -> void:
	var full_view: bool = ArtStyle.tv_view_rect().size.x >= Balance.TV_BODY_SIZE.x * Balance.TV_HUM_FULL_VIEW and ArtStyle.docked() == &""
	var want: bool = ArtStyle.is_tv_scene() and full_view and ArtStyle.wide() >= Balance.TV_HUM_WIDE and Settings.sfx_volume > 0.0 and not Profile.sandbox
	if want and not _hum.playing:
		_hum.volume_db = Balance.TV_HUM_DB + linear_to_db(Settings.sfx_volume)
		_hum.play()
	elif not want and _hum.playing:
		_hum.stop()
