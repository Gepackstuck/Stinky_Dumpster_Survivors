class_name TiltZoomKeys
extends CanvasLayer

var _bar: TiltZoomBar
var _left: float = 0.0


func _ready() -> void:
	layer = 6
	_bar = TiltZoomBar.new()
	_bar.hide()
	add_child(_bar)


func _process(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	_bar.visible = _left > 0.0


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.is_pressed() or not event is InputEventKey:
		return
	var key: InputEventKey = event
	var direction: int = 0
	if key.physical_keycode in [KEY_MINUS, KEY_KP_SUBTRACT]:
		direction = -1
	elif key.physical_keycode in [KEY_EQUAL, KEY_KP_ADD]:
		direction = 1
	if direction == 0:
		return
	get_viewport().set_input_as_handled()
	Settings.change_zoom(direction)
	_bar.refresh()
	var screen: Vector2 = get_viewport().get_visible_rect().size
	_bar.position = Vector2((screen.x - TiltZoomBar.SIZE.x) * 0.5, screen.y - TiltZoomBar.SIZE.y - 14.0).round()
	_bar.show()
	_left = Balance.TILT_ZOOM_OSD_SEC
