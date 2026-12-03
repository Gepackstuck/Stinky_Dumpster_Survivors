extends Node

const Stage: GDScript = preload("res://tools/tilt_probe/tilt_stage.gd")
const FlatView: GDScript = preload("res://tools/tilt_probe/tilt_flat_view.gd")
const DeepView: GDScript = preload("res://tools/tilt_probe/tilt_3d_view.gd")
const NAMES: Array[String] = ["1: сейчас в игре", "2: вариант А (2D, сплющенный пол)", "3: вариант Б (3D-камера)"]
const CROWDS: Array[int] = [24, 130]
const SHOTS_DIR: String = "res://tools/_preview/tilt"

var _stage: Node
var _flat: Node2D
var _deep: Node3D
var _label: Label
var _mode: int = 2
var _crowd: int = 0
var _squash: float = 0.68
var _pitch: float = 41.0
var _zoom: float = 1.5
var _ready_done: bool = false
var _auto: bool = false


func _ready() -> void:
	Profile.sandbox = true
	Settings.art_style = "new"
	_auto = OS.get_environment("SHOTS") != ""
	_stage = Stage.new()
	add_child(_stage)
	_stage.build()
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	_stage.freeze_ground()
	_stage.set_crowd(CROWDS[_crowd])
	_flat = FlatView.new()
	add_child(_flat)
	_flat.setup(_stage)
	_deep = DeepView.new()
	add_child(_deep)
	_deep.setup(_stage)
	_deep.rebuild_enemies()
	var air: HdAtmosphere = HdAtmosphere.new()
	add_child(air)
	air.setup(_flat.anchor)
	var layer: CanvasLayer = CanvasLayer.new()
	layer.layer = 5
	add_child(layer)
	_label = Label.new()
	_label.position = Vector2(6.0, 4.0)
	_label.add_theme_font_size_override(&"font_size", 8)
	layer.add_child(_label)
	_apply()
	_ready_done = true
	if _auto:
		_shoot()


func _process(delta: float) -> void:
	if not _ready_done:
		return
	var input: Vector2 = Input.get_vector(&"ui_left", &"ui_right", &"ui_up", &"ui_down")
	_stage.step(delta, input)
	var base_zoom: float = Balance.CAMERA_ZOOM * Balance.HD_ZOOM_MULT * _zoom
	if _mode == 2:
		_deep.sync(get_viewport().get_visible_rect().size.x / base_zoom)
	_flat.sync(base_zoom)


func _unhandled_key_input(event: InputEvent) -> void:
	if not _ready_done or not event is InputEventKey or not event.is_pressed() or event.is_echo():
		return
	var key: InputEventKey = event
	match key.physical_keycode:
		KEY_1, KEY_2, KEY_3:
			_mode = key.physical_keycode - KEY_1
		KEY_C:
			_crowd = (_crowd + 1) % CROWDS.size()
			_stage.set_crowd(CROWDS[_crowd])
			_deep.rebuild_enemies()
		KEY_R:
			_squash = clampf(_squash + 0.04, 0.5, 0.92)
			_pitch = clampf(_pitch + 4.0, 29.0, 69.0)
		KEY_F:
			_squash = clampf(_squash - 0.04, 0.5, 0.92)
			_pitch = clampf(_pitch - 4.0, 29.0, 69.0)
		KEY_E:
			_zoom = clampf(_zoom * 1.15, 0.7, 2.5)
		KEY_Q:
			_zoom = clampf(_zoom / 1.15, 0.7, 2.5)
		KEY_ESCAPE:
			get_tree().quit()
		_:
			return
	_apply()


func _apply() -> void:
	var flat_squash: float = _squash if _mode == 1 else 1.0
	_flat.visible = _mode != 2
	_deep.visible = _mode == 2
	_flat.rebuild(flat_squash, _mode == 1)
	var tilt: String = ""
	if _mode == 1:
		tilt = "   пол %d%%" % roundi(_squash * 100.0)
	if _mode == 2:
		tilt = "   угол камеры %d" % roundi(_pitch)
	_deep.pitch = _pitch
	_label.text = "%s%s   врагов %d\n1/2/3 вариант   R/F наклон   Q/E приближение   C толпа   WASD ходить   Esc выход" % [NAMES[_mode], tilt, CROWDS[_crowd]]


func _shoot() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS_DIR))
	var shots: Array[Dictionary] = [
		{"name": "now", "mode": 0, "squash": 0.72, "pitch": 41.0, "zoom": 1.5, "crowd": 0},
		{"name": "a", "mode": 1, "squash": 0.68, "pitch": 41.0, "zoom": 1.5, "crowd": 0},
		{"name": "b41", "mode": 2, "squash": 0.72, "pitch": 41.0, "zoom": 1.5, "crowd": 0},
		{"name": "b33", "mode": 2, "squash": 0.72, "pitch": 33.0, "zoom": 1.7, "crowd": 0},
		{"name": "now_crowd", "mode": 0, "squash": 0.72, "pitch": 41.0, "zoom": 1.5, "crowd": 1},
		{"name": "a_crowd", "mode": 1, "squash": 0.68, "pitch": 41.0, "zoom": 1.5, "crowd": 1},
		{"name": "b41_crowd", "mode": 2, "squash": 0.72, "pitch": 41.0, "zoom": 1.5, "crowd": 1},
		{"name": "b33_crowd", "mode": 2, "squash": 0.72, "pitch": 33.0, "zoom": 1.7, "crowd": 1},
	]
	for shot: Dictionary in shots:
		_mode = shot["mode"]
		_squash = shot["squash"]
		_pitch = shot["pitch"]
		_zoom = shot["zoom"]
		_crowd = shot["crowd"]
		_stage.set_crowd(CROWDS[_crowd])
		_deep.rebuild_enemies()
		_apply()
		await get_tree().create_timer(1.6).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [SHOTS_DIR, shot["name"]]))
		print("SHOT %s fps=%d" % [shot["name"], Engine.get_frames_per_second()])
	get_tree().quit()
