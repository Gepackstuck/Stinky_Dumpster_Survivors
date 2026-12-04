class_name RushMeter
extends Control

var _label: Label
var _bar: OsdBar


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_label = Label.new()
	_label.add_theme_color_override(&"font_color", Balance.RUSH_COLOR)
	_label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_label.size = Vector2(size.x, 10.0)
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(_label)
	_bar = OsdBar.new()
	_bar.position = Vector2(0.0, 11.0)
	_bar.size = Vector2(size.x, 4.0)
	add_child(_bar)
	visible = false


func _process(_delta: float) -> void:
	var left: float = GameState.rush_left()
	visible = left > 0.0
	if not visible:
		return
	_label.text = tr("ДЕДЛАЙН +%d%%") % roundi(GameState.rush)
	var cells: int = ceili(left / Balance.HERO_RUSH_SEC * Balance.RUSH_CELLS)
	if cells != _bar.value:
		_bar.set_value(cells, Balance.RUSH_CELLS)
