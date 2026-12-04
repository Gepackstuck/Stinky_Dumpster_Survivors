class_name DangerScreen
extends Control

signal stepped(by: int)
signal accepted
signal cancelled

const SHADE: Color = Color(0.0, 0.01, 0.09, 0.28)

var _channel: Label = null
var _name: Label = null
var _pips: Array[ColorRect] = []
var _text: Label = null
var _facts: Label = null
var _insert: Button = null
var _left: Button = null
var _right: Button = null


func build(area: Rect2) -> void:
	position = area.position
	size = area.size
	theme = preload("res://assets/ui/theme.tres")
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var inner: float = size.x - Balance.OSD_INSET * 2.0
	var side: float = inner * Balance.OSD_SIDE
	for at: float in [Balance.OSD_INSET, size.x - Balance.OSD_INSET - side]:
		var shade: ColorRect = ColorRect.new()
		shade.color = SHADE
		shade.position = Vector2(at, 52.0)
		shade.size = Vector2(side, size.y - 118.0)
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(shade)
	var bars: Control = Control.new()
	bars.position = Vector2(Balance.OSD_INSET, 5.0)
	bars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bars)
	OsdStyle.header(bars, tr("ОПАСНОСТЬ"), "", 0.0, inner)
	_channel = _line(10.0, 1, OsdStyle.HILITE, HORIZONTAL_ALIGNMENT_RIGHT)
	_name = _line(20.0, 2, OsdStyle.HILITE)
	_gauge(42.0, Balance.DANGER_LEVELS.size() - 1)
	var plate: Panel = Panel.new()
	plate.add_theme_stylebox_override(&"panel", OsdStyle.box(OsdStyle.BG, OsdStyle.LINE))
	plate.position = Vector2(Balance.OSD_INSET, size.y - 64.0)
	plate.size = Vector2(inner, 31.0)
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(plate)
	_text = _line(size.y - 61.0, 1, OsdStyle.TEXT)
	_facts = _line(size.y - 48.0, 1, OsdStyle.HILITE)
	var middle: float = size.y * 0.5
	_left = _arrow(Vector2(Balance.OSD_INSET + side - 4.0, middle), -1.0)
	_right = _arrow(Vector2(size.x - Balance.OSD_INSET - side - 18.0, middle), 1.0)
	var back: Button = _button(tr("НАЗАД (ESC)"), Vector2(size.x * 0.5 - 100.0, size.y - 30.0), Vector2(88.0, 16.0))
	back.pressed.connect(func() -> void: cancelled.emit())
	_insert = _button(tr("ПУСК"), Vector2(size.x * 0.5 + 4.0, size.y - 30.0), Vector2(96.0, 16.0))
	_insert.pressed.connect(func() -> void: accepted.emit())
	var keys: Label = _line(size.y - 12.0, 1, OsdStyle.LINE)
	keys.text = InputMode.hint(tr("A / D - КАНАЛ     ПРОБЕЛ - ПУСК"), tr("СТРЕЛКИ - КАНАЛ     A - ПУСК"))


func show_level(level: int, open: int) -> void:
	var data: Dictionary = Balance.DANGER_LEVELS[level]
	var locked: bool = level > open
	var top: int = Balance.DANGER_LEVELS.size() - 1
	_channel.text = "CH %02d" % level
	_name.text = tr(data["name"])
	_name.add_theme_color_override(&"font_color", OsdStyle.DANGER_LINE if locked else OsdStyle.HILITE)
	for index: int in _pips.size():
		_pips[index].color = OsdStyle.DANGER_LINE if index < level else OsdStyle.BG_DARK
	_left.visible = level > 0
	_right.visible = level < top
	_insert.disabled = locked
	_insert.modulate.a = 0.35 if locked else 1.0
	if locked:
		_text.text = tr("НЕТ СИГНАЛА")
		_facts.text = tr("СНАЧАЛА ПОБЕДИ НА УРОВНЕ %d") % (level - 1)
	else:
		_text.text = data["text"]
		_facts.text = "  /  ".join(_effects(data))
	if not locked:
		_insert.grab_focus.call_deferred()


func _gauge(y: float, count: int) -> void:
	var word: Label = _line(y, 1, OsdStyle.LINE, HORIZONTAL_ALIGNMENT_RIGHT)
	word.text = tr("УГРОЗА")
	word.clip_text = false
	word.size = Vector2(size.x * 0.5 - Balance.OSD_INSET - 10.0, 10.0)
	for index: int in count:
		var frame: ColorRect = ColorRect.new()
		frame.color = OsdStyle.LINE
		frame.position = Vector2(size.x * 0.5 + index * 11.0, y + 1.0)
		frame.size = Vector2(9.0, 8.0)
		frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(frame)
		var pip: ColorRect = ColorRect.new()
		pip.position = Vector2(1.0, 1.0)
		pip.size = Vector2(7.0, 6.0)
		pip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		frame.add_child(pip)
		_pips.append(pip)


func _effects(data: Dictionary) -> PackedStringArray:
	var facts: PackedStringArray = PackedStringArray()
	var tough: int = roundi((float(data["hp"]) - 1.0) * 100.0)
	var quick: int = roundi((float(data["speed"]) - 1.0) * 100.0)
	if tough > 0:
		facts.append(tr("ВРАГИ +%d%%") % tough)
	if quick > 0:
		facts.append(tr("СКОРОСТЬ +%d%%") % quick)
	if bool(data["both_bosses"]):
		facts.append(tr("ОБА БОССА"))
	if int(data["early_elite"]) > 0:
		facts.append(tr("ЭЛИТА НА %d-Й") % int(data["early_elite"]))
	if facts.is_empty():
		facts.append(tr("БЕЗ НАДБАВОК"))
	return facts


func _button(text: String, at: Vector2, area: Vector2) -> Button:
	var made: Button = Button.new()
	made.text = text
	made.position = at
	made.size = area
	made.focus_mode = Control.FOCUS_ALL
	OsdStyle.skin_button(made)
	add_child(made)
	return made


func _arrow(at: Vector2, way: float) -> Button:
	var made: Button = _button("", at - Vector2(0.0, 13.0), Vector2(22.0, 26.0))
	made.focus_mode = Control.FOCUS_NONE
	var tip: Polygon2D = Polygon2D.new()
	tip.polygon = PackedVector2Array([Vector2(-4.0 * way, -7.0), Vector2(5.0 * way, 0.0), Vector2(-4.0 * way, 7.0)])
	tip.position = Vector2(11.0, 13.0)
	tip.color = OsdStyle.HILITE
	made.add_child(tip)
	made.mouse_entered.connect(func() -> void: tip.color = OsdStyle.HILITE_TEXT)
	made.mouse_exited.connect(func() -> void: tip.color = OsdStyle.HILITE)
	made.pressed.connect(func() -> void: stepped.emit(int(way)))
	return made


func _line(y: float, scaled: int, color: Color, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_CENTER) -> Label:
	var wide: float = (size.x - Balance.OSD_INSET * 2.0 - 8.0) / scaled
	var made: Label = Label.new()
	made.position = Vector2(Balance.OSD_INSET + 4.0, y)
	made.size = Vector2(wide, 10.0)
	made.scale = Vector2.ONE * scaled
	made.clip_text = true
	made.horizontal_alignment = align
	made.mouse_filter = Control.MOUSE_FILTER_IGNORE
	made.add_theme_color_override(&"font_color", color)
	made.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	made.add_theme_constant_override(&"shadow_offset_x", 1)
	made.add_theme_constant_override(&"shadow_offset_y", 1)
	add_child(made)
	return made
