class_name ShelfStyle
extends RefCounted

const CARD: Texture2D = preload("res://assets/hd/ui/shelf/card.png")
const PLANK: Texture2D = preload("res://assets/hd/ui/shelf/plank.png")
const PLANK_LIT: Texture2D = preload("res://assets/hd/ui/shelf/plank_lit.png")
const TAPE: Texture2D = preload("res://assets/hd/ui/shelf/tape.png")
const INK: Color = Color(0.1, 0.05, 0.06)
const CHALK: Color = Color(0.98, 0.93, 0.78)


static func box(texture: Texture2D, margin: Vector2) -> StyleBoxTexture:
	var style: StyleBoxTexture = StyleBoxTexture.new()
	style.texture = texture
	style.texture_margin_left = margin.x
	style.texture_margin_right = margin.x
	style.texture_margin_top = margin.y
	style.texture_margin_bottom = margin.y
	style.content_margin_left = 3.0
	style.content_margin_right = 3.0
	style.content_margin_top = 1.0
	style.content_margin_bottom = 1.0
	return style


static func panel(texture: Texture2D, at: Vector2, size: Vector2, margin: Vector2) -> Panel:
	var made: Panel = Panel.new()
	made.position = at
	made.size = size
	made.mouse_filter = Control.MOUSE_FILTER_IGNORE
	made.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	made.add_theme_stylebox_override(&"panel", box(texture, margin))
	return made


static func skin_button(button: Button) -> void:
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var margin: Vector2 = Vector2(8.0, 4.0)
	button.add_theme_stylebox_override(&"normal", box(PLANK, margin))
	for key: StringName in [&"hover", &"focus", &"pressed"]:
		button.add_theme_stylebox_override(key, box(PLANK_LIT, margin))
	button.add_theme_color_override(&"font_color", CHALK)
	for key: StringName in [&"font_hover_color", &"font_focus_color", &"font_pressed_color"]:
		button.add_theme_color_override(key, INK)
	button.add_theme_color_override(&"font_shadow_color", Color(0.0, 0.0, 0.0, 0.0))
