class_name FireSheet
extends Node2D

static var _view: SubViewport = null


static func frames() -> int:
	return roundi(Balance.FIRE_LOOP_SEC * Balance.FIRE_FPS)


static func texture(tree: SceneTree) -> Texture2D:
	if not is_instance_valid(_view):
		_view = SubViewport.new()
		var rows: int = ceili(float(frames()) / Balance.FIRE_SHEET_COLS)
		_view.size = Balance.FIRE_CELL * Vector2i(Balance.FIRE_SHEET_COLS, rows * 2)
		_view.transparent_bg = true
		_view.disable_3d = true
		_view.world_2d = World2D.new()
		_view.render_target_update_mode = SubViewport.UPDATE_ONCE
		_view.add_child(FireSheet.new())
		tree.root.add_child.call_deferred(_view)
	return _view.get_texture()


static func region(frame: int, sparks: bool) -> Rect2:
	var rows: int = ceili(float(frames()) / Balance.FIRE_SHEET_COLS)
	var cell: Vector2i = Vector2i(frame % Balance.FIRE_SHEET_COLS, frame / Balance.FIRE_SHEET_COLS + (rows if sparks else 0))
	return Rect2(cell * Balance.FIRE_CELL, Balance.FIRE_CELL)


func _draw() -> void:
	for frame: int in frames():
		var t: float = frame / Balance.FIRE_FPS
		draw_set_transform(region(frame, false).position + Balance.FIRE_PIVOT)
		_flames(t)
		draw_set_transform(region(frame, true).position + Balance.FIRE_PIVOT)
		_sparks(t)


func _wave(t: float, turns: int) -> float:
	return t * TAU * turns / Balance.FIRE_LOOP_SEC


func _flames(t: float) -> void:
	for i: int in 3:
		var phase: float = _wave(t, Balance.FIRE_SMOKE_TURNS) + float(i) * 2.3
		var smoke_x: float = sin(phase) * 3.0
		var smoke_y: float = -7.0 - float(i) * 2.2 - fmod(t * 6.0, 3.0)
		draw_circle(Vector2(smoke_x, smoke_y), 1.8 + float(i) * 0.5, Color(0.08, 0.07, 0.07, 0.34))
	for i: int in 5:
		var phase2: float = _wave(t, Balance.FIRE_FLICKER_TURNS) + float(i) * 1.7
		var base_x: float = (float(i) - 2.0) * 1.7
		var height: float = 4.0 + 2.4 * sin(phase2) + (1.2 if i % 2 == 0 else 0.0)
		var width: float = 1.25 + 0.35 * cos(_wave(t, Balance.FIRE_WIDTH_TURNS) + float(i) * 2.2)
		var lean: float = sin(_wave(t, Balance.FIRE_LEAN_TURNS) + float(i) * 1.2) * 1.2
		var base: Vector2 = Vector2(base_x, 2.0)
		draw_colored_polygon(PackedVector2Array([base + Vector2(-width, 0.0), base + Vector2(lean, -height), base + Vector2(width, 0.0)]), Color(0.92, 0.15, 0.02, 0.72))
		draw_colored_polygon(PackedVector2Array([base + Vector2(-width * 0.48, 0.0), base + Vector2(lean * 0.7, -height * 0.58), base + Vector2(width * 0.48, 0.0)]), Color(1.0, 0.72, 0.08, 0.86))
		draw_circle(base + Vector2(lean * 0.35, -height * 0.22), 0.9, Color(1.0, 1.0, 0.8, 0.9))


func _sparks(t: float) -> void:
	for i: int in 3:
		var at: Vector2 = Vector2(sin(_wave(t, Balance.FIRE_SPARK_TURNS) + float(i) * 2.0) * 5.0, -3.0 - fmod(t * 10.5 + float(i) * 2.0, 7.0))
		draw_circle(at, 0.7, Color(1.0, 0.9, 0.4, 0.85))
