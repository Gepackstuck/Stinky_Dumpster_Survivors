class_name DangerCard
extends Control

const HEAD: Color = Color(0.68, 0.05, 0.04)
const NAME: Color = Color(0.42, 0.03, 0.36)

var _name: Label = null
var _text: Label = null
var _facts: Label = null
var _keys: Label = null


func build(area: Rect2) -> void:
	position = area.position
	size = area.size
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ShelfStyle.panel(ShelfStyle.CARD, Vector2.ZERO, area.size, Vector2(12.0, 12.0)))
	var head: Label = _line(11.0, HEAD)
	head.text = "ТЕПЕРЬ ВЫБЕРИ ОПАСНОСТЬ"
	_name = _line(28.0, NAME)
	_name.add_theme_font_size_override(&"font_size", 16)
	_text = _line(68.0, ShelfStyle.INK)
	_facts = _line(96.0, HEAD)
	_keys = _line(area.size.y - 40.0, ShelfStyle.INK)


func show_level(level: int) -> void:
	var data: Dictionary = Balance.DANGER_LEVELS[level]
	_name.text = "%d. %s" % [level, tr(data["name"])]
	_text.text = data["text"]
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
	_facts.text = "\n".join(facts)
	_keys.text = InputMode.hint(tr("A / D ИЛИ ЧЕРЕПА - МЕНЯТЬ\nПРОБЕЛ - ВСТАВИТЬ КАССЕТУ\nESC - ДРУГАЯ КАССЕТА"), tr("СТРЕЛКИ - МЕНЯТЬ\nA - ВСТАВИТЬ КАССЕТУ\nB - ДРУГАЯ КАССЕТА"))


func _line(y: float, color: Color) -> Label:
	var made: Label = Label.new()
	made.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	made.custom_minimum_size = Vector2(size.x - 22.0, 0.0)
	made.position = Vector2(11.0, y)
	made.size = Vector2(size.x - 22.0, 10.0)
	made.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	made.mouse_filter = Control.MOUSE_FILTER_IGNORE
	made.add_theme_color_override(&"font_color", color)
	made.add_theme_color_override(&"font_shadow_color", Color.TRANSPARENT)
	add_child(made)
	return made
