class_name OsdBar
extends Control
## Полоска громкости как в экранном меню телевизора: ряд ячеек, заполненные светлые, пустые тёмные.

var value: int = 0
var steps: int = 10


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func set_value(new_value: int, new_steps: int) -> void:
	value = new_value
	steps = new_steps
	queue_redraw()


func step_at(local_x: float) -> int:
	return clampi(roundi(local_x / size.x * steps), 0, steps)


func _draw() -> void:
	var gap: float = 1.0
	var cell_w: float = (size.x - gap * (steps - 1)) / steps
	for i: int in steps:
		var rect: Rect2 = Rect2(i * (cell_w + gap), 0.0, cell_w, size.y)
		if i < value:
			draw_rect(rect, OsdStyle.TEXT)
			draw_rect(rect, Color.BLACK, false, 1.0)
		else:
			draw_rect(rect, OsdStyle.BG_DARK)
			draw_rect(rect, OsdStyle.LINE, false, 1.0)
