class_name HitFx
extends RefCounted
## Статичные помощники для эффектов попаданий: брызги пикселей и всплывающий текст.
## Всё создаётся в текущей сцене и само удаляется.

const FONT_THEME: Theme = preload("res://assets/ui/theme.tres")


## Уровень импакта: 0 - чистая картинка, 1 - обычный, 2 - максимум.
static func impact_level() -> int:
	return Settings.impact


## Общий бюджет частиц: больше PARTICLE_LIMIT живых частиц на экране не бывает.
static var _particles_alive: int = 0
static var _burst_nodes: int = 0
static var _shapes_alive: int = 0


static func _shape_allowed() -> bool:
	return _shapes_alive < Balance.SHAPE_FX_LIMIT


static func _shape_added(node: Node) -> void:
	_shapes_alive += 1
	node.tree_exited.connect(func() -> void: _shapes_alive = maxi(_shapes_alive - 1, 0))


static func _particle_budget(want: int) -> int:
	if want <= 0 or Settings.impact <= 0:
		return 0
	var free: int = maxi(Balance.PARTICLE_LIMIT - _particles_alive, 0)
	return mini(want, free)


static func _release_particles(n: int) -> void:
	_particles_alive = maxi(_particles_alive - n, 0)


## Взрыв квадратных пикселей из точки. raw - не перекрашивать под стиль (ошмётки врага, кровь, пыль).
static func burst(tree: SceneTree, at: Vector2, color: Color, count: int, speed: float, size: float = 2.0, lifetime: float = 0.35, upward: bool = false, raw: bool = false) -> void:
	if Settings.impact <= 0:
		return
	if tree.get_node_count_in_group(&"enemies") > Balance.PARTICLE_CROWD:   # толпа - брызг вдвое меньше, врагов видно
		count = maxi(count / 2, 1)
	if Settings.impact == 1:
		count = maxi(roundi(float(count) * 0.65), 1)
	var use: int = _particle_budget(count)
	if use <= 0 or _burst_nodes >= Balance.BURST_NODE_LIMIT:
		return
	_burst_nodes += 1
	_particles_alive += use
	var particles: CPUParticles2D = CPUParticles2D.new()
	particles.emitting = false
	particles.one_shot = true
	particles.explosiveness = 1.0
	particles.amount = use
	particles.lifetime = lifetime
	particles.direction = Vector2.UP if upward else Vector2.ZERO
	particles.spread = 60.0 if upward else 180.0
	particles.gravity = Vector2(0.0, -20.0) if upward else Vector2.ZERO
	particles.initial_velocity_min = speed * 0.4
	particles.initial_velocity_max = speed
	particles.damping_min = speed * 1.5
	particles.damping_max = speed * 2.5
	particles.scale_amount_min = size
	particles.scale_amount_max = size * 1.5
	particles.color = hd_color(color) if ArtStyle.is_hd() and not raw else color
	particles.z_index = 20
	particles.global_position = at
	tree.current_scene.add_child(particles)
	particles.finished.connect(particles.queue_free)
	particles.tree_exited.connect(_release_particles.bind(use))
	particles.tree_exited.connect(func() -> void: _burst_nodes = maxi(_burst_nodes - 1, 0))
	particles.emitting = true


## Пыль из-под ног/от удара: медленно оседает, не кислотная.
static func dust(tree: SceneTree, at: Vector2, count: int = 5, big: bool = false) -> void:
	if Settings.impact <= 0:
		return
	var n: int = maxi(count, 1) * (2 if big else 1)
	burst(tree, at, Color(0.62, 0.54, 0.42, 0.9), n, 34.0 if not big else 58.0, 2.0 if not big else 3.0, 0.55, true, true)


## Крит: золотое кольцо + короткие лучи. Кольцо - главный признак «попал по-крупному».
static func crit_ring(tree: SceneTree, at: Vector2, color: Color = Color(1.0, 0.86, 0.1)) -> void:
	if Settings.impact <= 0 or not _shape_allowed():
		return
	var ring: Node2D = SHAPE.new()
	ring.set(&"mode", &"crit")
	ring.set(&"radius_max", 12.0 if Settings.impact == 2 else 9.0)
	ring.set(&"color", color)
	ring.set(&"life", 0.24)
	ring.z_index = 21
	tree.current_scene.add_child(ring)
	_shape_added(ring)
	ring.global_position = at
	burst(tree, at, Color(1.0, 0.96, 0.55), 6 if Settings.impact == 1 else 10, 92.0, 2.0, 0.28, true, true)


## Мясные ошмётки для ближнего боя: летят в сторону удара и вверх.
static func meat(tree: SceneTree, at: Vector2, color: Color, direction: Vector2 = Vector2.RIGHT, count: int = 7) -> void:
	if Settings.impact <= 0:
		return
	burst(tree, at, color, count, 105.0, 3.0, 0.6, true, true)
	burst(tree, at + direction.normalized() * 5.0, color.darkened(0.25), maxi(count / 2, 2), 70.0, 2.0, 0.42, false, true)


static var _drop: GradientTexture2D = null


static func _hd_drop() -> Texture2D:
	if _drop == null:
		var grad: Gradient = Gradient.new()
		grad.offsets = PackedFloat32Array([0.0, 0.7, 1.0])
		grad.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
		_drop = GradientTexture2D.new()
		_drop.gradient = grad
		_drop.fill = GradientTexture2D.FILL_RADIAL
		_drop.fill_from = Vector2(0.5, 0.5)
		_drop.fill_to = Vector2(1.0, 0.5)
		_drop.width = 16
		_drop.height = 16
	return _drop


## Цвет эффекта в детальном стиле: огонь и искры остаются, кислотные розовый/зелёный уходят в кровь и гниль.
static func hd_color(c: Color) -> Color:
	if c.r > 0.85 and c.g > 0.35 and c.b < 0.5:
		return c                                        # огонь, искры, золото
	if c.g > c.r and c.g > c.b:
		return Color(0.55, 0.92, 0.12, c.a)             # блевотина: кислотно-зелёная, яркая
	if c.b > c.g and c.r > c.g * 1.3:
		return Color(0.80, 0.04, 0.08, c.a)             # кровь: ярко-красная, мокрая
	return Color(0.46, 0.25, 0.08, c.a)                 # дерьмо и грязь: глянцево-коричневые


const SHAPE: GDScript = preload("res://scripts/effects/shape_fx.gd")


## Взрыв: кольцо, огненные пиксели, дым.
static func explosion(tree: SceneTree, at: Vector2, radius: float, color: Color = Color(1.0, 0.55, 0.0)) -> void:
	if Settings.impact <= 0 or not _shape_allowed():
		return
	var ring: Node2D = SHAPE.new()
	ring.set(&"mode", &"ring")
	ring.set(&"radius_max", radius * (1.0 if Settings.impact == 2 else 0.75))
	ring.set(&"color", color)
	ring.set(&"life", 0.4)
	ring.z_index = 19
	tree.current_scene.add_child(ring)
	_shape_added(ring)
	ring.global_position = at
	burst(tree, at, Color(1.0, 0.85, 0.2), 10, radius * 2.4, 3.0, 0.45)
	burst(tree, at, Color(1.0, 0.3, 0.0), 12, radius * 1.8, 3.0, 0.55)
	burst(tree, at, Color(0.15, 0.1, 0.1), 6, radius * 1.0, 4.0, 0.7, true)
	if Settings.impact >= 2:
		dust(tree, at, 7, true)


## Удар в точке попадания. kind подбирается под оружие: пуля - треск, болт - прокол,
## швабра - дуга, огонь - вспышка пламени. Одна звезда на всё («сюрикен») больше не используется.
static func impact(tree: SceneTree, at: Vector2, direction: Vector2, big: bool = false, color: Color = Color(1.0, 0.95, 0.35), kind: StringName = &"bullet") -> void:
	if Settings.impact <= 0 or not _shape_allowed():
		return
	if Settings.impact == 1:
		big = false
	var modes: Array[StringName] = [&"bullet", &"pellet", &"pierce", &"beam", &"slash", &"stone", &"electric", &"stink", &"claw", &"fire", &"explosive"]
	var mode: StringName = kind if kind in modes else &"bullet"
	var sizes: Dictionary = {&"bullet": 8.0, &"pellet": 5.0, &"pierce": 8.0, &"beam": 14.0, &"slash": 11.0,
			&"stone": 8.0, &"electric": 12.0, &"stink": 9.0, &"claw": 8.0, &"fire": 9.0, &"explosive": 13.0}
	var star: Node2D = SHAPE.new()
	star.set(&"mode", mode)
	star.set(&"radius_max", float(sizes.get(mode, 9.0)) * (1.55 if big else 1.0))
	star.set(&"color", color)
	star.set(&"life", 0.15 if big else 0.1)
	star.set(&"dir", direction.normalized() if direction != Vector2.ZERO else Vector2.RIGHT)
	star.rotation = randf_range(-0.25, 0.25)
	star.z_index = 22
	tree.current_scene.add_child(star)
	_shape_added(star)
	star.global_position = at
	match mode:
		&"bullet":
			burst(tree, at, Color(1.0, 0.95, 0.65), 4 if not big else 7, 80.0, 1.5, 0.2, true, true)
			dust(tree, at, 2)
		&"pellet":
			burst(tree, at, Color(1.0, 0.85, 0.45), 2, 55.0, 1.5, 0.16, true, true)
		&"pierce":
			burst(tree, at, color, 3, 50.0, 1.5, 0.22, true, true)
		&"beam":
			burst(tree, at, color, 6, 110.0, 2.0, 0.22, true, true)
		&"slash":
			burst(tree, at, color, 2, 45.0, 2.0, 0.2, true, true)
		&"stone":
			dust(tree, at, 3)
		&"electric":
			burst(tree, at, Color(0.55, 0.9, 1.0), 6, 120.0, 2.0, 0.25, true, true)
		&"stink":
			burst(tree, at, Color(0.35, 0.9, 0.15), 6, 55.0, 3.0, 0.45, true, true)
		&"fire":
			burst(tree, at, Color(1.0, 0.45, 0.05), 7, 75.0, 3.0, 0.35, true, true)
			burst(tree, at, Color(1.0, 0.9, 0.3), 4, 55.0, 2.0, 0.28, true, true)
		&"explosive":
			dust(tree, at, 4, true)
		&"claw":
			burst(tree, at, color, 4, 60.0, 2.0, 0.22, true, true)


static var _stop_until_ms: int = 0


## Стоп-кадр: мир замирает на долю секунды - удар чувствуется рукой. Не чаще, чем раз в HITSTOP_GAP; боты и тесты без него.
static func hitstop(tree: SceneTree, sec: float) -> void:
	if Profile.sandbox or Settings.impact <= 0 or tree.paused or sec <= 0.0:
		return
	var now: int = Time.get_ticks_msec()
	if now < _stop_until_ms + int(Balance.HITSTOP_GAP_SEC * 1000.0) or Engine.time_scale < 0.2:
		return
	_stop_until_ms = now + int(sec * 1000.0)
	var prev: float = Engine.time_scale
	var frozen: float = prev * Balance.HITSTOP_TIME_SCALE
	Engine.time_scale = frozen
	await tree.create_timer(sec, true, false, true).timeout
	if is_equal_approx(Engine.time_scale, frozen):   # модификатор волны мог сменить скорость - тогда не трогаем
		Engine.time_scale = prev


## Вспышка выстрела на конце ствола. kind: gun (порох), fire (огонь), mech (рогатка/арбалет), needle (шприц).
static func muzzle(tree: SceneTree, at: Vector2, direction: Vector2, color: Color = Color(1.0, 0.9, 0.2), length: float = 11.0, kind: StringName = &"gun") -> void:
	if Settings.impact <= 0 or kind == &"none" or not _shape_allowed():
		return
	if kind == &"mech":
		dust(tree, at, 2)
		burst(tree, at, Color(0.65, 0.55, 0.4), 2, 34.0, 1.5, 0.2, true, true)
		return
	if kind == &"needle":
		burst(tree, at, Color(0.85, 1.0, 0.95), 2, 45.0, 1.2, 0.12, true, true)
		return
	if kind == &"fire":
		color = Color(1.0, 0.5, 0.05)
		length *= 0.7
	var flash: Node2D = SHAPE.new()
	flash.set(&"mode", &"flash")
	flash.set(&"radius_max", length)
	flash.set(&"color", color)
	flash.set(&"life", 0.09)
	flash.set(&"dir", direction)
	flash.z_index = 21
	tree.current_scene.add_child(flash)
	_shape_added(flash)
	flash.global_position = at
	if randf() < 0.35:
		burst(tree, at + direction * 4.0, color, 2, 60.0, 2.0, 0.18)


## Искры в точке попадания снаряда.
static func sparks(tree: SceneTree, at: Vector2, color: Color = Color(1.0, 0.9, 0.3)) -> void:
	if Settings.impact > 0 and randf() < 0.5:
		burst(tree, at, color, 4, 55.0, 2.0, 0.2)


## Удар по герою: красное кольцо, брызги и пыль из-под ног. Само здоровье и цифры считает игрок.
static func player_hit(tree: SceneTree, at: Vector2) -> void:
	if Settings.impact <= 0 or not _shape_allowed():
		return
	var ring: Node2D = SHAPE.new()
	ring.set(&"mode", &"shock")
	ring.set(&"radius_max", 22.0)
	ring.set(&"color", Color(1.0, 0.08, 0.1))
	ring.set(&"life", 0.3)
	ring.z_index = 21
	tree.current_scene.add_child(ring)
	_shape_added(ring)
	ring.global_position = at
	burst(tree, at, Color(0.85, 0.03, 0.05), 10, 90.0, 3.0, 0.5, true, true)
	dust(tree, at + Vector2(0.0, 6.0), 7, true)


## Хвост рывка: тающая полоса от прошлой точки к текущей. На земле, под героем.
static func dash_trail(tree: SceneTree, from: Vector2, to: Vector2, color: Color = Color(0.22, 1.0, 0.08)) -> void:
	if Settings.impact <= 0 or from.distance_squared_to(to) < 4.0:
		return
	var line: Line2D = Line2D.new()
	line.width = 3.0 if Settings.impact == 2 else 2.0
	line.default_color = color
	line.z_index = 1
	var grad: Gradient = Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
	grad.colors = PackedColorArray([Color(color.r, color.g, color.b, 0.0), Color(color.r, color.g, color.b, 0.55), Color(1.0, 1.0, 1.0, 0.95)])
	line.gradient = grad
	line.points = PackedVector2Array([from, to])
	tree.current_scene.add_child(line)
	var tw: Tween = line.create_tween()
	tw.tween_property(line, "modulate:a", 0.0, 0.22)
	tw.tween_callback(line.queue_free)


## Цепь от пикапа к герою на конце волны: дуга с искрой, быстро тает.
static func chain(tree: SceneTree, from: Vector2, to: Vector2, color: Color = Color(0.97, 1.0, 0.0)) -> void:
	if Settings.impact <= 0 or from.distance_squared_to(to) < 16.0:
		return
	var dist: float = from.distance_to(to)
	var side: Vector2 = (to - from).orthogonal().normalized() * minf(18.0, dist * 0.12)
	var mid: Vector2 = (from + to) * 0.5 + side
	var pts: PackedVector2Array = PackedVector2Array()
	for i: int in 9:
		var t: float = float(i) / 8.0
		var p: Vector2 = from.lerp(mid, t).lerp(mid.lerp(to, t), t)
		pts.append(p)
	var line: Line2D = Line2D.new()
	line.width = 1.0
	line.default_color = color
	line.z_index = 18
	var grad: Gradient = Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	grad.colors = PackedColorArray([Color(color.r, color.g, color.b, 0.0), Color(1.0, 1.0, 0.85, 0.9), Color(color.r, color.g, color.b, 0.0)])
	line.gradient = grad
	line.points = pts
	tree.current_scene.add_child(line)
	var tw: Tween = line.create_tween()
	tw.tween_property(line, "modulate:a", 0.0, 0.32)
	tw.tween_callback(line.queue_free)


## Фейерверк за элиту/босса: несколько разноцветных залпов по площади.
static func fireworks(tree: SceneTree, at: Vector2) -> void:
	if Settings.impact <= 0:
		return
	var colors: Array[Color] = [Color(1.0, 0.2, 0.2), Color(1.0, 0.85, 0.1), Color(0.2, 1.0, 0.3), Color(0.3, 0.7, 1.0), Color(1.0, 0.2, 0.9)]
	for i: int in 12:
		var p: Vector2 = at + Vector2.from_angle(float(i) * 0.53 + randf() * 0.4) * randf_range(18.0, 82.0)
		tree.create_timer(float(i) * 0.06).timeout.connect(_firework_burst.bind(tree, p, colors[i % colors.size()]))


static func _firework_burst(tree: SceneTree, at: Vector2, color: Color) -> void:
	if Settings.impact <= 0 or not is_instance_valid(tree.current_scene) or not _shape_allowed():
		return
	burst(tree, at, color, 22, 165.0, 3.0, 0.8, true, true)
	burst(tree, at, color.lightened(0.4), 10, 95.0, 2.0, 0.55, false, true)
	var ring: Node2D = SHAPE.new()
	ring.set(&"mode", &"shock")
	ring.set(&"radius_max", 16.0)
	ring.set(&"color", color)
	ring.set(&"life", 0.28)
	ring.z_index = 21
	tree.current_scene.add_child(ring)
	_shape_added(ring)
	ring.global_position = at


static var _last_chatter_ms: int = -100000


## Мелкая реплика (питомцы, «+1 ХП», «МИМО!», «ПНУЛ!»...): только когда на поле мало врагов и не чаще раза в CHATTER_GAP.
## В толпе молчит - читаемость важнее шуток (плейтест: экран тонул в надписях).
static func chatter(tree: SceneTree, at: Vector2, text: String, color: Color, rise: float = 14.0, duration: float = 0.55, big: bool = false) -> void:
	var now: int = Time.get_ticks_msec()
	if now - _last_chatter_ms < int(Balance.CHATTER_GAP_SEC * 1000.0) or tree.get_node_count_in_group(&"enemies") > Balance.CHATTER_MAX_ENEMIES:
		return
	_last_chatter_ms = now
	popup(tree, at, text, color, rise, duration, big)


## Всплывающая надпись: поднимается и тает.
static var _popups_alive: int = 0


static func popup(tree: SceneTree, at: Vector2, text: String, color: Color, rise: float = 14.0, duration: float = 0.55, big: bool = false) -> void:
	if _popups_alive >= Balance.POPUP_MAX_ALIVE and not big:
		return   # экран не должен превращаться в кашу из цифр
	_popups_alive += 1
	var label: Label = Label.new()
	label.theme = FONT_THEME
	label.text = text
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	label.z_index = 30
	if big:
		label.add_theme_color_override(&"font_outline_color", Color(0.7, 0.0, 0.0))
		label.add_theme_constant_override(&"outline_size", 3)
		label.scale = Vector2(2.0, 2.0)   # только целый масштаб: x1.5 рвёт пиксельный шрифт
		label.pivot_offset = label.size * 0.5
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tree.current_scene.add_child(label)
	label.reset_size()
	label.global_position = (at - label.size * 0.5).round()
	var tween: Tween = label.create_tween()
	tween.set_parallel(true)
	tween.tween_property(label, "global_position:y", label.global_position.y - rise, duration)
	tween.tween_property(label, "modulate:a", 0.0, duration).set_delay(duration * 0.4)
	tween.chain().tween_callback(label.queue_free)
	label.tree_exited.connect(func() -> void: _popups_alive = maxi(_popups_alive - 1, 0))
