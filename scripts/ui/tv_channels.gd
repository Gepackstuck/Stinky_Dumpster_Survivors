class_name TvChannels
extends Control

signal flipped

var _icon: TextureRect
var _name: Label
var _number: Label
var _static_left: float = 0.0
var _noise: Control


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	var back: ColorRect = ColorRect.new()
	back.color = Balance.TV_CHANNEL_BACK
	back.size = size
	add_child(back)
	_icon = TextureRect.new()
	_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_icon.position = Vector2(size.x * 0.5 - 40.0, 22.0)
	_icon.size = Vector2(80.0, 80.0)
	_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(_icon)
	_name = _label(Vector2(0.0, size.y - 34.0), HORIZONTAL_ALIGNMENT_CENTER, Color.WHITE)
	_number = _label(Vector2(8.0, 6.0), HORIZONTAL_ALIGNMENT_LEFT, OsdStyle.TEXT)
	_noise = Control.new()
	_noise.size = size
	_noise.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_noise.draw.connect(_draw_noise)
	add_child(_noise)


func tune(mod: StringName) -> void:
	_icon.texture = ArtStyle.mod_icon(mod, false)
	_name.text = Balance.WAVE_MOD_DATA[mod]["title"]
	_number.text = tr("КАНАЛ %02d") % (Balance.WAVE_MODS.find(mod) + 1)
	_static_left = Balance.TV_STATIC_SEC
	flipped.emit()


func _process(delta: float) -> void:
	_static_left = maxf(_static_left - delta, 0.0)
	_noise.queue_redraw()


func _draw_noise() -> void:
	var strong: bool = _static_left > 0.0
	var count: int = Balance.TV_STATIC_SPECKS if strong else Balance.TV_STATIC_SPECKS / 8
	for i: int in count:
		var shade: float = randf()
		_noise.draw_rect(Rect2(randf() * size.x, randf() * size.y, randf_range(1.0, 5.0), 1.0), Color(shade, shade, shade, 0.8 if strong else 0.25))
	if strong:
		_noise.draw_rect(Rect2(0.0, randf() * size.y, size.x, randf_range(3.0, 12.0)), Color(1.0, 1.0, 1.0, 0.25))
	_noise.draw_rect(Rect2(Vector2.ZERO, size), OsdStyle.LINE, false, 2.0)


func _label(at: Vector2, align: HorizontalAlignment, color: Color) -> Label:
	var made: Label = Label.new()
	made.position = at
	made.size = Vector2(size.x - at.x, 12.0)
	made.horizontal_alignment = align
	made.add_theme_color_override(&"font_color", color)
	made.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	add_child(made)
	return made
