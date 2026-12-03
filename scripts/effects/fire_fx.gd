class_name FireFx
extends Node2D
## Горящий враг: языки пламени, дым и искры. Кадры один раз рисуются кодом в лист (FireSheet).

static var _premultiplied: CanvasItemMaterial = null

var _t: float = 0.0
var _size: float = 1.0
var _frame: int = -1
var _sheet: Texture2D = null


func setup(size: float = 1.0) -> void:
	_size = size


func _ready() -> void:
	if _premultiplied == null:
		_premultiplied = CanvasItemMaterial.new()
		_premultiplied.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	material = _premultiplied
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_sheet = FireSheet.texture(get_tree())


func _process(delta: float) -> void:
	if Settings.impact <= 0:
		visible = false
		return
	visible = true
	_t += delta
	var next: int = int(_t * Balance.FIRE_FPS) % FireSheet.frames()
	if next != _frame:
		_frame = next
		queue_redraw()


func _draw() -> void:
	if _frame < 0:
		return
	var area: Rect2 = Rect2(-Balance.FIRE_PIVOT * _size, Vector2(Balance.FIRE_CELL) * _size)
	draw_texture_rect_region(_sheet, area, FireSheet.region(_frame, false))
	if Settings.impact >= 2:
		draw_texture_rect_region(_sheet, area, FireSheet.region(_frame, true))
