class_name TiltZoomBar
extends Panel

const SIZE: Vector2 = Vector2(250.0, 30.0)
const BAR_X: float = 92.0
const BAR_W: float = 118.0

var bar: OsdBar
var _num: Label


func _init() -> void:
	size = SIZE
	add_theme_stylebox_override(&"panel", OsdStyle.panel())
	var title: Label = _label(Vector2(6.0, 9.0), 84.0, OsdStyle.TEXT)
	title.text = tr("SET_ZOOM")
	bar = OsdBar.new()
	bar.position = Vector2(BAR_X, 10.0)
	bar.size = Vector2(BAR_W, 10.0)
	add_child(bar)
	_num = _label(Vector2(BAR_X + BAR_W + 4.0, 9.0), 32.0, OsdStyle.HILITE)
	refresh()


func refresh() -> void:
	bar.set_value(TiltZoomScreen.level(), TiltZoomScreen.steps())
	_num.text = "%.2f" % Settings.tilt_zoom


func _label(at: Vector2, width: float, color: Color) -> Label:
	var label: Label = Label.new()
	label.position = at
	label.size = Vector2(width, 12.0)
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(label)
	return label
