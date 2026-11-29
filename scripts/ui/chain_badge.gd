class_name ChainBadge
extends Control
## Серия убийств как значок записи: мигающая красная точка REC, счёт, бонусы мелко и полоска оставшегося времени серии.

const BADGE_SIZE: Vector2 = Vector2(104.0, 30.0)

var _count_label: Label = null
var _bonus_label: Label = null
var _color: Color = OsdStyle.HILITE
var _time_left: float = 0.0
var _window: float = 1.0
var _broken: bool = false
var _clock: float = 0.0


func _ready() -> void:
	size = BADGE_SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	_count_label = _label(Vector2(14.0, 2.0), Vector2(86.0, 12.0))
	_bonus_label = _label(Vector2(4.0, 14.0), Vector2(98.0, 8.0))
	_bonus_label.add_theme_font_size_override(&"font_size", 6)
	_bonus_label.add_theme_color_override(&"font_color", OsdStyle.TEXT)


func _label(pos: Vector2, label_size: Vector2) -> Label:
	var label: Label = Label.new()
	label.position = pos
	label.size = label_size
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	label.add_theme_constant_override(&"shadow_offset_x", 1)
	label.add_theme_constant_override(&"shadow_offset_y", 1)
	add_child(label)
	return label


func show_chain(count: int, color: Color, bonus_text: String, window: float, milestone: bool) -> void:
	_broken = false
	_color = color
	_window = maxf(window, 0.1)
	_time_left = _window
	_count_label.text = "REC  x%d" % count
	_count_label.add_theme_color_override(&"font_color", color)
	_bonus_label.text = bonus_text
	visible = true
	pivot_offset = BADGE_SIZE * 0.5
	scale = Vector2.ONE * (1.35 if milestone else 1.08)
	create_tween().tween_property(self, "scale", Vector2.ONE, 0.2)


func show_broken(count: int) -> void:
	_broken = true
	_color = Color(0.6, 0.85, 1.0)
	_window = 2.0
	_time_left = _window
	_count_label.text = TranslationServer.translate("CHAIN_BADGE_BROKEN")
	_count_label.add_theme_color_override(&"font_color", _color)
	_bonus_label.text = "x%d" % count
	visible = true


func hide_now() -> void:
	visible = false
	_time_left = 0.0


func _process(delta: float) -> void:
	if not visible:
		return
	_clock += delta
	_time_left -= delta
	if _time_left <= 0.0:
		visible = false
		return
	queue_redraw()


func _draw() -> void:
	draw_style_box(OsdStyle.box(OsdStyle.BG_DARK, _color, 1), Rect2(Vector2.ZERO, BADGE_SIZE))
	if not _broken and int(_clock * 2.0) % 2 == 0:
		draw_circle(Vector2(8.0, 8.0), 3.0, Color(1.0, 0.1, 0.15))
	var fraction: float = clampf(_time_left / _window, 0.0, 1.0)
	draw_rect(Rect2(3.0, BADGE_SIZE.y - 5.0, (BADGE_SIZE.x - 6.0) * fraction, 2.0), _color)
