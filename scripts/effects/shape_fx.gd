extends Node2D
## Короткие вспышки: кольцо взрыва и вспышка выстрела. Сами рисуются и удаляются.

var mode: StringName = &"ring"
var radius_max: float = 40.0
var color: Color = Color(1.0, 0.55, 0.0)
var life: float = 0.35
var dir: Vector2 = Vector2.RIGHT
var _t: float = 0.0


func _process(delta: float) -> void:
	_t += delta
	if _t >= life:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var k: float = clampf(_t / life, 0.0, 1.0)
	if mode == &"kill":
		var burst_k: float = 1.0 - k * k
		var points: PackedVector2Array = PackedVector2Array()
		for i: int in 16:
			var reach: float = radius_max * (0.7 + 0.5 * k) * (1.0 if i % 2 == 0 else 0.34) * (1.0 if i % 4 == 0 else 0.75)
			points.append(Vector2.from_angle(TAU * i / 16.0) * reach)
		draw_colored_polygon(points, Color(1.0, 1.0, 1.0, burst_k))
		draw_circle(Vector2.ZERO, radius_max * 0.38 * burst_k + 0.5, Color(1.0, 1.0, 1.0, burst_k))
	elif mode == &"impact":   # звезда удара: длинные лучи вдоль удара, короткие поперёк, белое ядро
		var r: float = radius_max * (0.7 + 0.5 * k)
		var a: float = 1.0 - k
		for i: int in 4:
			var d: Vector2 = dir.rotated(i * PI * 0.5)
			var ray_len: float = r * (1.0 if i % 2 == 0 else 0.55)
			var side: Vector2 = d.orthogonal() * 1.6 * (1.0 - k)
			draw_colored_polygon(PackedVector2Array([side, d * ray_len, -side]), Color(color.r, color.g, color.b, a))
			draw_colored_polygon(PackedVector2Array([side * 0.5, d * ray_len * 0.6, -side * 0.5]), Color(1.0, 1.0, 1.0, a))
		draw_circle(Vector2.ZERO, r * 0.3 * (1.0 - k) + 0.5, Color(1.0, 1.0, 1.0, a))
	elif mode == &"ring":
		var r: float = radius_max * (1.0 - pow(1.0 - k, 3.0))
		draw_circle(Vector2.ZERO, r * 0.75, Color(1.0, 0.95, 0.4, (1.0 - k) * 0.55))
		draw_circle(Vector2.ZERO, r * 0.45, Color(1.0, 1.0, 1.0, (1.0 - k) * 0.7))
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 32, Color(color.r, color.g, color.b, 1.0 - k), 3.0 * (1.0 - k) + 1.0)
		draw_arc(Vector2.ZERO, r * 0.7, 0.0, TAU, 24, Color(1.0, 0.2, 0.0, (1.0 - k) * 0.8), 2.0)
	elif mode == &"crit":   # крит: тонкие кольца и лучи, без белой заливки - не закрывает бой
		var rc: float = radius_max * (0.9 + k * 0.55)
		var ac: float = 1.0 - k
		draw_arc(Vector2.ZERO, rc, 0.0, TAU, 28, Color(color.r, color.g, color.b, ac), 1.0)
		draw_arc(Vector2.ZERO, rc * 0.68, 0.0, TAU, 20, Color(1.0, 1.0, 0.8, ac * 0.9), 1.0)
		for i: int in 10:
			var a: float = float(i) * TAU / 10.0 + k * 0.6
			var from: Vector2 = Vector2.from_angle(a) * rc * 0.72
			draw_line(from, Vector2.from_angle(a) * rc * (1.0 + 0.22 * (1.0 - k)), Color(1.0, 1.0, 0.75, ac), 1.0)
		draw_circle(Vector2.ZERO, 1.5 * (1.0 - k) + 0.5, Color(1.0, 1.0, 1.0, ac))
	elif mode == &"shock":   # тонкая ударная волна: урон по герою, салют
		var rs: float = radius_max * (1.0 - pow(1.0 - k, 2.0))
		var as_: float = 1.0 - k
		draw_arc(Vector2.ZERO, rs, 0.0, TAU, 28, Color(color.r, color.g, color.b, as_), 1.0)
		draw_arc(Vector2.ZERO, rs * 0.7, 0.0, TAU, 20, Color(color.r, color.g, color.b, as_ * 0.55), 1.0)
	elif mode == &"bullet":   # пуля: короткий треск вдоль полёта, без звезды
		var ab: float = 1.0 - k
		var ln: float = radius_max * (0.7 + 0.5 * k)
		draw_line(-dir * 1.5, dir * ln * 0.85, Color(1.0, 1.0, 1.0, ab), 1.5)
		draw_line(-dir * 0.6, dir * ln * 0.55, Color(color.r, color.g, color.b, ab), 3.0)
		draw_circle(dir * ln * 0.2, 1.2, Color(1.0, 1.0, 0.85, ab))
	elif mode == &"pellet":   # дробинка: маленькая точка и чуть пыли
		var ap: float = 1.0 - k
		draw_circle(dir * radius_max * 0.25, 1.2, Color(1.0, 1.0, 0.9, ap))
		draw_line(-dir * 1.0, dir * radius_max * 0.5, Color(color.r, color.g, color.b, ap), 1.0)
	elif mode == &"pierce":   # болт/игла: тонкий прокол насквозь
		var api: float = 1.0 - k
		draw_line(-dir * radius_max * 0.8, dir * radius_max, Color(1.0, 1.0, 1.0, api), 1.0)
		draw_line(-dir * radius_max * 0.5, dir * radius_max * 0.7, Color(color.r, color.g, color.b, api), 2.0)
	elif mode == &"beam":   # луч: яркая линия с ореолом
		var abe: float = 1.0 - k
		draw_line(-dir * radius_max * 1.6, dir * radius_max * 1.6, Color(color.r, color.g, color.b, abe * 0.35), 5.0)
		draw_line(-dir * radius_max * 1.3, dir * radius_max * 1.3, Color(1.0, 1.0, 1.0, abe), 1.5)
	elif mode == &"slash":   # ближний бой: дуга взмаха, а не искра
		var asl: float = 1.0 - k
		var ang: float = dir.angle()
		draw_arc(Vector2.ZERO, radius_max * (0.8 + 0.35 * k), ang - 0.95, ang + 0.95, 12, Color(1.0, 1.0, 1.0, asl), 2.0)
		draw_arc(Vector2.ZERO, radius_max * (0.55 + 0.2 * k), ang - 0.7, ang + 0.7, 10, Color(color.r, color.g, color.b, asl * 0.9), 1.0)
	elif mode == &"stone":   # камень/бутылка: тупой удар и пыль
		var ast: float = 1.0 - k
		draw_circle(Vector2.ZERO, radius_max * 0.35 * (1.0 - k) + 1.0, Color(color.r, color.g, color.b, ast))
		draw_arc(Vector2.ZERO, radius_max * (0.5 + 0.5 * k), 0.0, TAU, 16, Color(0.75, 0.68, 0.55, ast * 0.7), 1.0)
	elif mode == &"electric":   # молния: рваная дуга
		var ae: float = 1.0 - k
		var side: Vector2 = dir.orthogonal()
		for j: int in 3:
			var off: float = float(j - 1) * 3.0
			var pts: PackedVector2Array = PackedVector2Array()
			for i: int in 5:
				var t: float = float(i) / 4.0
				pts.append(dir * (radius_max * t) + side * (off + sin(float(i) * 2.7 + k * 9.0) * 2.0))
			draw_polyline(pts, Color(0.7, 0.95, 1.0, ae), 1.0 + 0.5 * (1.0 - k))
	elif mode == &"stink":   # вонь: зелёные пузыри
		var av: float = 1.0 - k
		for j: int in 5:
			var p: Vector2 = Vector2.from_angle(float(j) * 1.3 + k * 2.0) * radius_max * (0.3 + 0.55 * k)
			draw_circle(p, 1.4 + (1.0 - k), Color(0.3, 0.95, 0.12, av * 0.8))
	elif mode == &"claw":   # когти питомца: три параллельные царапины
		var acl: float = 1.0 - k
		var s: Vector2 = dir.orthogonal()
		for j: int in 3:
			var pp: Vector2 = s * float(j - 1) * 2.2
			draw_line(pp - dir * radius_max * 0.4, pp + dir * radius_max * 0.6, Color(1.0, 0.95, 0.8, acl), 1.0)
	elif mode == &"fire":   # огонь: язык пламени в точке удара
		var af: float = 1.0 - k
		var tip: Vector2 = dir * radius_max * (0.8 + 0.4 * k)
		draw_colored_polygon(PackedVector2Array([-dir * 2.0 + dir.orthogonal() * 3.0, tip, -dir * 2.0 - dir.orthogonal() * 3.0]), Color(1.0, 0.25, 0.02, af))
		draw_colored_polygon(PackedVector2Array([-dir * 1.0 + dir.orthogonal() * 1.5, tip * 0.65, -dir * 1.0 - dir.orthogonal() * 1.5]), Color(1.0, 0.85, 0.2, af))
	elif mode == &"explosive":   # взрыв: толстая ударная волна
		var ax: float = 1.0 - k
		var rx: float = radius_max * (1.0 - pow(1.0 - k, 2.0))
		draw_arc(Vector2.ZERO, rx, 0.0, TAU, 22, Color(color.r, color.g, color.b, ax), 4.0)
		draw_circle(Vector2.ZERO, rx * 0.45, Color(1.0, 0.8, 0.25, ax * 0.45))
	else:
		var length: float = radius_max * (1.0 - k * 0.4)
		var side: Vector2 = dir.orthogonal()
		var pts: PackedVector2Array = PackedVector2Array([Vector2.ZERO + side * 2.5, dir * length, Vector2.ZERO - side * 2.5, -dir * 3.0])
		draw_colored_polygon(pts, Color(color.r, color.g, color.b, 1.0 - k))
		var inner: PackedVector2Array = PackedVector2Array([side * 1.2, dir * length * 0.6, -side * 1.2, -dir * 1.5])
		draw_colored_polygon(inner, Color(1.0, 1.0, 1.0, 1.0 - k))
