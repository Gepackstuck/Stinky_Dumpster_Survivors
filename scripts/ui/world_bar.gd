class_name WorldBar
extends Node2D

const FONT_THEME: Theme = preload("res://assets/ui/theme.tres")

var _color: Color = Color.WHITE
var _ratio: float = -1.0
var _text: String = ""
var _host: Node2D = null
var _lift: float = 0.0


static func attach(host: Node2D, lift: float, color: Color) -> WorldBar:
	var made: WorldBar = WorldBar.new()
	made._color = color
	made._host = host
	made._lift = lift
	made.z_index = Balance.WORLD_BAR_DEPTH
	made.top_level = true
	made.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	host.add_child(made)
	made._follow()
	return made


func _process(_delta: float) -> void:
	_follow()


func _follow() -> void:
	var goal: Vector2 = _host.global_position + Vector2(0.0, -_lift)
	if global_position != goal:
		global_position = goal


func put(ratio: float, text: String) -> void:
	var share: float = snappedf(clampf(ratio, 0.0, 1.0), 0.01)
	if share == _ratio and text == _text:
		return
	_ratio = share
	_text = text
	queue_redraw()


func _draw() -> void:
	var size: Vector2 = Balance.WORLD_BAR_SIZE
	var frame: Rect2 = Rect2(-size * 0.5, size)
	draw_rect(frame.grow(2.0), Color(0.0, 0.0, 0.0, 0.92))
	draw_rect(frame.grow(1.0), OsdStyle.LINE, false, 1.0)
	draw_rect(frame, _color.darkened(0.75))
	var filled: float = roundf(size.x * maxf(_ratio, 0.0))
	if filled > 0.0:
		draw_rect(Rect2(frame.position, Vector2(filled, size.y)), _color)
		draw_rect(Rect2(frame.position + Vector2(0.0, size.y - 2.0), Vector2(filled, 2.0)), _color.darkened(0.45))
	for notch: int in range(1, Balance.WORLD_BAR_NOTCHES):
		var x: float = roundf(frame.position.x + size.x * notch / Balance.WORLD_BAR_NOTCHES)
		draw_rect(Rect2(x, frame.position.y, 1.0, size.y), Color(0.0, 0.0, 0.0, 0.7))
	var font: Font = FONT_THEME.default_font
	var span: float = size.x * 2.0
	var baseline: Vector2 = Vector2(-span * 0.5, frame.position.y - 4.0)
	draw_string_outline(font, baseline, _text, HORIZONTAL_ALIGNMENT_CENTER, span, Balance.WORLD_BAR_FONT, 3, Color.BLACK)
	draw_string(font, baseline, _text, HORIZONTAL_ALIGNMENT_CENTER, span, Balance.WORLD_BAR_FONT, Color.WHITE)
