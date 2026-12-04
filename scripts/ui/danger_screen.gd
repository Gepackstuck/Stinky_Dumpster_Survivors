class_name DangerScreen
extends Control

signal stepped(by: int)
signal accepted

const HEAD: Color = Color(1.0, 0.92, 0.2)
const NAME: Color = Color(1.0, 0.25, 0.2)
const PALE: Color = Color(0.9, 0.94, 0.96)
const FACT: Color = Color(1.0, 0.62, 0.3)

var _head: Label = null
var _name: Label = null
var _text: Label = null
var _facts: Label = null
var _keys: Label = null
var _insert: Button = null
var _time: float = 0.0


func build(area: Rect2) -> void:
	position = area.position
	size = area.size
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_head = _line(2.0, 1, HEAD)
	_name = _line(13.0, 2, NAME)
	_text = _line(32.0, 1, PALE)
	_facts = _line(size.y - 54.0, 1, FACT)
	_keys = _line(size.y - 10.0, 1, PALE)
	_arrow("l", Vector2(22.0, size.y * 0.52), -1)
	_arrow("r", Vector2(size.x - 52.0, size.y * 0.52), 1)
	_insert = Button.new()
	_insert.text = tr("CASSETTE_INSERT")
	_insert.size = Vector2(96.0, 18.0)
	_insert.position = Vector2((size.x - 96.0) * 0.5, size.y - 31.0)
	_insert.pivot_offset = _insert.size * 0.5
	_insert.focus_mode = Control.FOCUS_NONE
	_insert.pressed.connect(func() -> void: accepted.emit())
	ShelfStyle.skin_button(_insert)
	add_child(_insert)


func show_level(level: int, open: int) -> void:
	var data: Dictionary = Balance.DANGER_LEVELS[level]
	var locked: bool = level > open
	_head.text = tr("ОПАСНОСТЬ %d ИЗ %d") % [level, Balance.DANGER_LEVELS.size() - 1]
	_name.text = tr(data["name"])
	_insert.disabled = locked
	_insert.modulate.a = 0.35 if locked else 1.0
	if locked:
		_text.text = tr("ПОКА ЗАКРЫТО. СНАЧАЛА ПОБЕДИ НА УРОВНЕ %d") % (level - 1)
		_facts.text = ""
	else:
		_text.text = data["text"]
		_facts.text = "   ".join(_effects(data))
	_keys.text = InputMode.hint(tr("A / D - МЕНЯТЬ     ПРОБЕЛ - ВСТАВИТЬ     ESC - ДРУГАЯ КАССЕТА"), tr("СТРЕЛКИ - МЕНЯТЬ     A - ВСТАВИТЬ     B - ДРУГАЯ КАССЕТА"))


func _effects(data: Dictionary) -> PackedStringArray:
	var facts: PackedStringArray = PackedStringArray()
	var tough: int = roundi((float(data["hp"]) - 1.0) * 100.0)
	var quick: int = roundi((float(data["speed"]) - 1.0) * 100.0)
	if tough > 0:
		facts.append(tr("ХП И УРОН ВРАГОВ: +%d%%") % tough)
	if quick > 0:
		facts.append(tr("СКОРОСТЬ ВРАГОВ: +%d%%") % quick)
	if bool(data["both_bosses"]):
		facts.append(tr("В ФИНАЛЕ ОБА БОССА"))
	if int(data["early_elite"]) > 0:
		facts.append(tr("ЭЛИТА УЖЕ НА ВОЛНЕ %d") % int(data["early_elite"]))
	if facts.is_empty():
		facts.append(tr("БЕЗ НАДБАВОК"))
	return facts


func _arrow(side: String, at: Vector2, by: int) -> void:
	var button: TextureButton = TextureButton.new()
	button.texture_normal = load("res://assets/hd/ui/shelf/arrow_%s.png" % side)
	button.texture_hover = load("res://assets/hd/ui/shelf/arrow_%s_lit.png" % side)
	button.texture_pressed = button.texture_hover
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	button.position = at - Vector2(0.0, 15.0)
	button.scale = Vector2.ONE * 1.5
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(func() -> void: stepped.emit(by))
	add_child(button)


func _line(y: float, scaled: int, color: Color) -> Label:
	var made: Label = Label.new()
	made.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	made.custom_minimum_size = Vector2((size.x - 12.0) / scaled, 0.0)
	made.position = Vector2(6.0, y)
	made.size = Vector2((size.x - 12.0) / scaled, 10.0)
	made.scale = Vector2.ONE * scaled
	made.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	made.mouse_filter = Control.MOUSE_FILTER_IGNORE
	made.add_theme_color_override(&"font_color", color)
	made.add_theme_color_override(&"font_outline_color", Color.BLACK)
	made.add_theme_constant_override(&"outline_size", 3)
	add_child(made)
	return made


func _process(delta: float) -> void:
	_time += delta
	if _insert != null and not _insert.disabled:
		_insert.scale = Vector2.ONE * (1.0 + Balance.BOARD_PULSE * absf(sin(_time * Balance.BOARD_BEAT)))
