class_name OsdStyle
extends RefCounted

const BG: Color = Color(0.02, 0.05, 0.34, 0.94)
const BG_DARK: Color = Color(0.0, 0.02, 0.18, 0.96)
const LINE: Color = Color(0.55, 0.75, 1.0)
const TEXT: Color = Color(0.92, 0.96, 1.0)
const HILITE: Color = Color(1.0, 0.92, 0.12)
const HILITE_TEXT: Color = Color(0.0, 0.0, 0.1)
const DANGER_BG: Color = Color(0.42, 0.0, 0.06, 0.95)
const DANGER_LINE: Color = Color(1.0, 0.35, 0.35)
const BARS: Array[Color] = [Color(1, 1, 1), Color(1, 1, 0), Color(0, 1, 1), Color(0, 1, 0), Color(1, 0, 1), Color(1, 0, 0), Color(0, 0, 1)]


static func box(bg: Color, line: Color, border: int = 1) -> StyleBoxFlat:
	var style: StyleBoxFlat = StyleBoxFlat.new()
	style.bg_color = bg
	style.border_color = line
	style.set_border_width_all(border)
	style.content_margin_left = 4.0
	style.content_margin_right = 4.0
	style.content_margin_top = 2.0
	style.content_margin_bottom = 2.0
	return style


static func panel() -> StyleBoxFlat:
	return box(Color(BG.r, BG.g, BG.b, 1.0), LINE, 2)


static func skin_button(button: Button, danger: bool = false) -> void:
	var bg: Color = DANGER_BG if danger else BG
	var line: Color = DANGER_LINE if danger else LINE
	button.add_theme_stylebox_override(&"normal", box(bg, line))
	var lit: StyleBoxFlat = box(Color(1.0, 0.45, 0.35) if danger else HILITE, Color.WHITE, 2)
	for key: StringName in [&"hover", &"focus", &"pressed"]:
		button.add_theme_stylebox_override(key, lit)
	button.add_theme_color_override(&"font_color", TEXT)
	var lit_text: Color = Color.WHITE if danger else HILITE_TEXT
	for key: StringName in [&"font_hover_color", &"font_focus_color", &"font_pressed_color"]:
		button.add_theme_color_override(key, lit_text)
	button.add_theme_color_override(&"font_shadow_color", Color(0.0, 0.0, 0.0, 0.8))
	button.add_theme_constant_override(&"shadow_offset_x", 1)
	button.add_theme_constant_override(&"shadow_offset_y", 1)


static func header(host: Control, title: String, channel: String, y: float, width: float) -> void:
	var bar_w: float = width / BARS.size()
	for i: int in BARS.size():
		var bar: Panel = Panel.new()
		var style: StyleBoxFlat = StyleBoxFlat.new()
		style.bg_color = BARS[i]
		bar.add_theme_stylebox_override(&"panel", style)
		bar.position = Vector2(i * bar_w, y)
		bar.size = Vector2(bar_w, 3.0)
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		host.add_child(bar)
	var label: Label = Label.new()
	label.text = title
	label.position = Vector2(4.0, y + 5.0)
	label.size = Vector2(width - 60.0, 12.0)
	label.add_theme_color_override(&"font_color", TEXT)
	label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	label.add_theme_constant_override(&"shadow_offset_x", 1)
	label.add_theme_constant_override(&"shadow_offset_y", 1)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	host.add_child(label)
	var ch: Label = Label.new()
	ch.text = channel
	ch.position = Vector2(width - 56.0, y + 5.0)
	ch.size = Vector2(52.0, 12.0)
	ch.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	ch.add_theme_color_override(&"font_color", HILITE)
	ch.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	ch.add_theme_constant_override(&"shadow_offset_x", 1)
	ch.mouse_filter = Control.MOUSE_FILTER_IGNORE
	host.add_child(ch)


static func cells(value: float, max_value: float, count: int = 10) -> String:
	var on: int = clampi(int(roundf(value / maxf(max_value, 0.0001) * count)), 0, count)
	return "[" + "#".repeat(on) + "-".repeat(count - on) + "]"
