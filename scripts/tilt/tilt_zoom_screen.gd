class_name TiltZoomScreen
extends CanvasLayer

signal closed

var _bar: TiltZoomBar
var _host: CanvasItem = null
var _host_alpha: float = 1.0
var _dragging: bool = false


static func steps() -> int:
	return roundi((Balance.TILT_ZOOM_MAX - Balance.TILT_ZOOM_MIN) / Balance.TILT_ZOOM_STEP)


static func level() -> int:
	return roundi((Settings.tilt_zoom - Balance.TILT_ZOOM_MIN) / Balance.TILT_ZOOM_STEP)


func _ready() -> void:
	layer = 12
	process_mode = Node.PROCESS_MODE_ALWAYS
	var at: Node = get_parent()
	while at is CanvasItem:
		_host = at
		at = at.get_parent()
	if _host != null:
		_host_alpha = _host.modulate.a
		_host.modulate.a = 0.0
	var screen: Vector2 = get_viewport().get_visible_rect().size
	if TiltView.active == null:
		var demo: TiltDemo = TiltDemo.new()
		demo.size = screen
		add_child(demo)
	var catcher: Control = Control.new()
	catcher.size = screen
	catcher.gui_input.connect(_on_pointer)
	add_child(catcher)
	_bar = TiltZoomBar.new()
	_bar.position = Vector2((screen.x - TiltZoomBar.SIZE.x) * 0.5, screen.y - TiltZoomBar.SIZE.y - 24.0).round()
	_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	catcher.add_child(_bar)
	var hint: Label = Label.new()
	hint.text = InputMode.hint(tr("ZOOM_HINT"), tr("ZOOM_HINT_PAD"))
	hint.position = _bar.position + Vector2(0.0, TiltZoomBar.SIZE.y + 2.0)
	hint.size = Vector2(TiltZoomBar.SIZE.x, 10.0)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.add_theme_color_override(&"font_color", OsdStyle.LINE)
	hint.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	catcher.add_child(hint)


func _exit_tree() -> void:
	if _host != null:
		_host.modulate.a = _host_alpha


func _input(event: InputEvent) -> void:
	if event is InputEventMouse:
		return
	get_viewport().set_input_as_handled()
	if event.is_action_pressed(&"menu_back") or event.is_action_pressed(&"pause") or event.is_action_pressed(&"ui_accept"):
		closed.emit()
	elif event.is_action_pressed(&"move_left") or event.is_action_pressed(&"ui_left"):
		_change(-1)
	elif event.is_action_pressed(&"move_right") or event.is_action_pressed(&"ui_right"):
		_change(1)


func _change(direction: int) -> void:
	Settings.change_zoom(direction)
	_bar.refresh()


func _on_pointer(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_dragging = event.pressed and Rect2(_bar.position, _bar.size).has_point(event.position)
	if not _dragging or not event is InputEventMouse:
		return
	var local_x: float = event.position.x - _bar.position.x - TiltZoomBar.BAR_X
	var goal: int = _bar.bar.step_at(local_x)
	if goal != level():
		Settings.change_zoom(goal - level())
		_bar.refresh()
