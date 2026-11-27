extends CanvasLayer
## Счётчик FPS поверх всего (F3 - вкл/выкл, запоминается). Показывает FPS, худший кадр за последние секунды, врагов и объекты.

const WINDOW_SEC: float = 0.5
const GOOD_FPS: float = 55.0
const OK_FPS: float = 30.0

var _label: Label = null
var _acc: float = 0.0
var _frames: int = 0
var _worst: float = 0.0
var _worst_shown: float = 0.0
var _worst_age: float = 0.0


func _ready() -> void:
	layer = 200
	process_mode = Node.PROCESS_MODE_ALWAYS
	_label = Label.new()
	_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_label.add_theme_font_size_override(&"font_size", 8)
	_label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_label.add_theme_constant_override(&"shadow_offset_x", 1)
	_label.add_theme_constant_override(&"shadow_offset_y", 1)
	_label.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_label.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_label.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_label.offset_right = -4.0
	_label.offset_bottom = -2.0
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(_label)
	_label.visible = Settings.show_fps


func _unhandled_input(event: InputEvent) -> void:
	var key: InputEventKey = event as InputEventKey
	if key != null and key.pressed and not key.echo and key.keycode == KEY_F3:
		Settings.show_fps = not Settings.show_fps
		Settings.save()
		_label.visible = Settings.show_fps
		get_viewport().set_input_as_handled()
	elif key != null and key.pressed and not key.echo and key.keycode == KEY_F4:
		Settings.fx_quality = (Settings.fx_quality + 1) % 3
		Settings.save()
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	_worst = maxf(_worst, delta)
	_worst_age += delta
	_acc += delta
	_frames += 1
	if _acc < WINDOW_SEC:
		return
	if _worst_age >= 3.0:
		_worst_shown = _worst
		_worst = 0.0
		_worst_age = 0.0
	else:
		_worst_shown = maxf(_worst_shown, _worst)
	var fps: float = float(_frames) / _acc
	_acc = 0.0
	_frames = 0
	if not _label.visible:
		return
	_label.add_theme_color_override(&"font_color", Color(0.4, 1.0, 0.3) if fps >= GOOD_FPS else (Color(1.0, 0.9, 0.2) if fps >= OK_FPS else Color(1.0, 0.25, 0.2)))
	var enemies: int = get_tree().get_nodes_in_group(&"enemies").size()
	_label.text = "FPS %d  (худший кадр %d мс)  врагов %d  объектов %d" % [roundi(fps), roundi(_worst_shown * 1000.0), enemies, int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))]
