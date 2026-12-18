class_name Telegraph
extends Node2D
## Предупреждение об атаке врага (как зоны в Brotato, но злее): зона видна сразу полупрозрачной,
## полосатая заливка наползает от центра и доходит до края ровно в момент удара. На конце - череп.
## Формы: линия (рывок, бросок), круг (удар по площади, облако), конус (веер снарядов).

const STRIPE: Texture2D = preload("res://assets/sprites/tele_stripe.png")
const SKULL: Texture2D = preload("res://assets/sprites/tele_skull.png")
const EDGE: Color = Color(1.0, 0.0, 0.2)
const GHOST_ALPHA: float = 0.45
const FILL_ALPHA: float = 0.85

enum Shape { LINE, CIRCLE, CONE }

var _shape: Shape = Shape.LINE
var _dir: Vector2 = Vector2.RIGHT
var _length: float = 40.0
var _width: float = 6.0          # линия: полуширина; конус: полуугол (рад)
var _total: float = 0.5
var _left: float = 0.5
var _follow: Node2D = null
var _linger: float = 0.0
var _rays: PackedVector2Array = PackedVector2Array()
var _outline: PackedVector2Array
var _closed: PackedVector2Array
var _sides: Array[PackedVector2Array] = []


static func line(tree: SceneTree, from: Vector2, dir: Vector2, length: float, half_width: float, sec: float, follow: Node2D = null) -> Telegraph:
	return _spawn(tree, Shape.LINE, from, dir, length, half_width, sec, follow)


static func path(tree: SceneTree, from: Vector2, dir: Vector2, length: float, half_width: float, sec: float, run_sec: float, follow: Node2D) -> Telegraph:
	var made: Telegraph = _spawn(tree, Shape.LINE, from, dir, length, half_width, sec, follow)
	made._linger = run_sec
	return made


static func circle(tree: SceneTree, center: Vector2, radius: float, sec: float, follow: Node2D = null) -> Telegraph:
	return _spawn(tree, Shape.CIRCLE, center, Vector2.RIGHT, radius, 0.0, sec, follow)


static func cone(tree: SceneTree, from: Vector2, dir: Vector2, half_angle_deg: float, length: float, sec: float, follow: Node2D = null) -> Telegraph:
	return _spawn(tree, Shape.CONE, from, dir, length, deg_to_rad(half_angle_deg), sec, follow)


static func _spawn(tree: SceneTree, shape: Shape, at: Vector2, dir: Vector2, length: float, width: float, sec: float, follow: Node2D) -> Telegraph:
	var t: Telegraph = Telegraph.new()
	t._shape = shape
	t._dir = dir.normalized() if dir != Vector2.ZERO else Vector2.RIGHT
	t._length = length
	t._width = width
	t._total = maxf(sec, 0.05)
	t._left = t._total
	t._follow = follow
	t.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var ground: Node = null if Settings.tilt_view else tree.current_scene.get_node_or_null(^"Ground")   # ребёнок пола: над полом, под телами и пикапами
	(ground if ground != null else tree.current_scene).add_child(t)
	t.global_position = at
	t.add_to_group(&"wave_scoped")
	EventBus.telegraph_shown.emit()
	return t


## Точка внутри зоны удара? (для ботов: обходят телеграфы)
func contains(point: Vector2) -> bool:
	var off: Vector2 = point - global_position
	match _shape:
		Shape.LINE:
			var along: float = off.dot(_dir)
			return along >= 0.0 and along <= _length and absf(off.dot(_dir.orthogonal())) <= _width
		Shape.CIRCLE:
			return off.length() <= _length
		_:
			return off.length() <= _length and absf(_dir.angle_to(off)) <= _width


func _ready() -> void:
	# Local geometry is fixed at spawn. Stripe UVs still follow the world position.
	if _shape == Shape.CIRCLE:
		for i: int in 20:
			_rays.append(Vector2.from_angle(TAU * i / 20.0))
	elif _shape == Shape.CONE:
		_rays.append(Vector2.ZERO)
		for i: int in 9:
			_rays.append(_dir.rotated(lerpf(-_width, _width, i / 8.0)))
	_outline = _points(1.0)
	_closed = _outline.duplicate()
	_closed.append(_outline[0])
	if _shape != Shape.CIRCLE:
		_sides.append(PackedVector2Array([_outline[0], _outline[1]]))
		if _shape == Shape.LINE:
			_sides.append(PackedVector2Array([_outline[3], _outline[2]]))
		else:
			_sides.append(PackedVector2Array([_outline[0], _outline[-1]]))


func _process(delta: float) -> void:
	var was_blinking_or_filling: bool = _left > -0.08
	_left -= delta
	if _left <= 0.0 and _linger > 0.0 and is_instance_valid(_follow):
		_follow = null
	if _follow != null:
		if is_instance_valid(_follow):
			global_position = _follow.global_position
		else:
			queue_free()
			return
	if _left <= -maxf(0.08, _linger):
		queue_free()
		return
	if was_blinking_or_filling:
		queue_redraw()


func _draw() -> void:
	var t: float = clampf(1.0 - _left / _total, 0.0, 1.0)
	var blink: bool = _left <= 0.0 and _left > -0.08
	var ghost: PackedVector2Array = _outline
	if _shape != Shape.CIRCLE and _linger <= 0.0:
		_draw_fading(ghost, t, blink)
		return
	_fill(ghost, Color(1, 1, 1, GHOST_ALPHA))
	_fill(_points(t), Color(1, 1, 1, 1.0 if blink else FILL_ALPHA))
	var closed: PackedVector2Array = _closed
	draw_polyline(closed, Color(0.04, 0.04, 0.04, 0.9), 2.0)   # чёрная подложка: контур читается на любом полу
	draw_polyline(closed, Color.WHITE if blink else EDGE, 1.0)
	if _linger > 0.0:
		_draw_goal(closed, blink)
		return
	draw_texture(SKULL, (-SKULL.get_size() * 0.5).round(), Color(1, 1, 1, 0.5 + 0.5 * t))


func _draw_goal(closed: PackedVector2Array, blink: bool) -> void:
	var glow: Color = Color.WHITE if blink else Balance.TELEGRAPH_PATH_EDGE
	draw_polyline(closed, Color(0.04, 0.04, 0.04, 0.95), 5.0)
	draw_polyline(closed, glow, 2.0)
	var goal: Vector2 = _dir * _length
	draw_arc(goal, _width + 3.0, 0.0, TAU, 24, Color(0.04, 0.04, 0.04, 0.95), 5.0)
	draw_arc(goal, _width + 3.0, 0.0, TAU, 24, glow, 2.0)
	var size: Vector2 = SKULL.get_size() * Balance.TELEGRAPH_GOAL_SKULL
	draw_texture_rect(SKULL, Rect2(goal - size * 0.5, size), false)


## Выстрел и конус: к дальнему концу тают в ноль - снаряд улетает за экран, точки «приземления» нет.
## Без черепа и без торцевой рамки: только боковые края, чтобы не перегружать экран.
func _draw_fading(ghost: PackedVector2Array, t: float, blink: bool) -> void:
	var near: PackedInt32Array = PackedInt32Array([0, 3] if _shape == Shape.LINE else [0])   # вершины у врага (остальные - дальний конец)
	_fill_fading(ghost, near, GHOST_ALPHA * 0.6)
	_fill_fading(_points(t), near, 1.0 if blink else FILL_ALPHA * 0.8)
	var edge: Color = Color.WHITE if blink else EDGE
	var cols: PackedColorArray = PackedColorArray([Color(edge, 0.9), Color(edge, 0.0)])
	for side: PackedVector2Array in _sides:
		draw_polyline_colors(side, PackedColorArray([Color(0.04, 0.04, 0.04, 0.7), Color(0.04, 0.04, 0.04, 0.0)]), 2.0)
		draw_polyline_colors(side, cols, 1.0)


func _fill_fading(pts: PackedVector2Array, near: PackedInt32Array, alpha: float) -> void:
	if pts.size() < 3:
		return
	var uvs: PackedVector2Array = PackedVector2Array()
	var cols: PackedColorArray = PackedColorArray()
	for i: int in pts.size():
		uvs.append((pts[i] + global_position) / 8.0)
		cols.append(Color(1, 1, 1, alpha if i in near else 0.0))
	draw_polygon(pts, cols, uvs, STRIPE)


## Контур формы при заполнении t (0..1).
func _points(t: float) -> PackedVector2Array:
	var radius: float = maxf(_length * t, 1.0)
	if _shape == Shape.LINE:
		var side: Vector2 = _dir.orthogonal() * _width
		var end: Vector2 = _dir * radius
		return PackedVector2Array([side, end + side, end - side, -side])
	return Transform2D.IDENTITY.scaled(Vector2.ONE * radius) * _rays


func _fill(pts: PackedVector2Array, color: Color) -> void:
	if pts.size() < 3:
		return
	var uvs: PackedVector2Array = PackedVector2Array()
	for p: Vector2 in pts:
		uvs.append((p + global_position) / 8.0)   # тайл привязан к миру: полосы не «едут» за врагом
	draw_colored_polygon(pts, color, uvs, STRIPE)
