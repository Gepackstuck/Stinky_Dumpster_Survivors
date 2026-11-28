class_name FireFx
extends Node2D
## Горящий враг: несколько рваных языков пламени, дым и искры. Рисуется кодом, без частиц:
## огонь виден даже когда лимит частиц занят.

var _t: float = 0.0
var _size: float = 1.0


func setup(size: float = 1.0) -> void:
	_size = size


func _process(delta: float) -> void:
	if Settings.impact <= 0:
		visible = false
		return
	visible = true
	_t += delta
	queue_redraw()


func _draw() -> void:
	var speed: float = Balance.FIRE_FLICKER_SPEED
	# Дым: редкие тёмные клубы над огнём.
	for i: int in 3:
		var phase: float = _t * 3.2 + float(i) * 2.3
		var smoke_x: float = sin(phase) * 3.0 * _size
		var smoke_y: float = -7.0 * _size - float(i) * 2.2 * _size - fmod(_t * 6.0, 3.0)
		draw_circle(Vector2(smoke_x, smoke_y), (1.8 + float(i) * 0.5) * _size, Color(0.08, 0.07, 0.07, 0.34))
	# Пять тонких языков разной высоты - читается как огонь, а не как конус.
	for i: int in 5:
		var phase2: float = _t * speed + float(i) * 1.7
		var base_x: float = (float(i) - 2.0) * 1.7 * _size
		var height: float = (4.0 + 2.4 * sin(phase2) + (1.2 if i % 2 == 0 else 0.0)) * _size
		var width: float = (1.25 + 0.35 * cos(phase2 * 1.3)) * _size
		var lean: float = sin(phase2 * 0.7) * 1.2 * _size
		var base: Vector2 = Vector2(base_x, 2.0)
		var outer: PackedVector2Array = PackedVector2Array([
			base + Vector2(-width, 0.0),
			base + Vector2(lean, -height),
			base + Vector2(width, 0.0),
		])
		draw_colored_polygon(outer, Color(0.92, 0.15, 0.02, 0.72))
		var inner: PackedVector2Array = PackedVector2Array([
			base + Vector2(-width * 0.48, 0.0),
			base + Vector2(lean * 0.7, -height * 0.58),
			base + Vector2(width * 0.48, 0.0),
		])
		draw_colored_polygon(inner, Color(1.0, 0.72, 0.08, 0.86))
		draw_circle(base + Vector2(lean * 0.35, -height * 0.22), 0.9 * _size, Color(1.0, 1.0, 0.8, 0.9))
	# Искры.
	if Settings.impact >= 2:
		for i: int in 3:
			var p: Vector2 = Vector2(sin(_t * 11.0 + float(i) * 2.0) * 5.0, -3.0 - fmod(_t * 10.0 + float(i) * 2.0, 7.0)) * _size
			draw_circle(p, 0.7 * _size, Color(1.0, 0.9, 0.4, 0.85))
