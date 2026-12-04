class_name ModDemo
extends Control

const FOES: Array[StringName] = [&"squid_gopnik", &"chaser", &"npc_bot"]
const HERO_HEIGHT: float = 34.0
const FOE_HEIGHT: float = 26.0
const FOE_SPEED: float = 26.0
const FOE_STOP: float = 26.0
const HERO_SPEED: float = 34.0
const BEAT_SEC: float = 0.9
const WARN_SHARE: float = 0.5
const SHOT_SEC: float = 0.35

var _fx: Dictionary = {}
var _under: Control
var _actors: Node2D
var _over: Control
var _hero: ActorPortrait
var _foes: Array[Dictionary] = []
var _movers: Array[Dictionary] = []
var _coins: Array[Dictionary] = []
var _puddles: Array[Vector2] = []
var _clock: float = 0.0
var _beat: float = 0.0
var _shot_clock: float = 0.0
var _shot_to: Vector2 = Vector2.ZERO
var _spot: Vector2 = Vector2.ZERO


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	process_mode = Node.PROCESS_MODE_ALWAYS
	_under = _layer(_draw_under)
	_actors = Node2D.new()
	_actors.y_sort_enabled = true
	add_child(_actors)
	_over = _layer(_draw_over)


func show_mod(mod: StringName) -> void:
	_fx = Balance.WAVE_MOD_DATA[mod]["fx"]
	for child: Node in _actors.get_children():
		child.queue_free()
	_foes.clear()
	_movers.clear()
	_coins.clear()
	_puddles.clear()
	_clock = 0.0
	_beat = BEAT_SEC * 0.3
	_spot = size * 0.5
	_hero = _actor(GameState.character, HERO_HEIGHT, size * 0.5)
	var count: int = clampi(roundi(4.0 * float(_fx.get("enemy_count", 1.0))), 2, 9)
	var grow: float = float(_fx.get("enemy_size", 1.0))
	for i: int in count:
		var foe: StringName = &"cockroach" if _fx.get("spawner", &"") == &"roaches" else FOES[i % FOES.size()]
		var actor: ActorPortrait = _actor(foe, FOE_HEIGHT * grow, _edge(i, count))
		_foes.append({"node": actor, "size": actor.scale, "dead": 0.0, "index": i, "count": count})


func _process(delta: float) -> void:
	if _fx.is_empty() or not is_visible_in_tree():
		return
	var step: float = delta * float(_fx.get("time_scale", 1.0))
	_clock += step
	_move_hero(step)
	_move_foes(step)
	_shoot(step)
	_beat -= step
	if _beat <= 0.0:
		_beat = BEAT_SEC
		_on_beat()
	_move_things(step)
	_under.queue_redraw()
	_over.queue_redraw()


func _layer(painter: Callable) -> Control:
	var made: Control = Control.new()
	made.size = size
	made.mouse_filter = Control.MOUSE_FILTER_IGNORE
	made.draw.connect(painter)
	add_child(made)
	return made


func _actor(id: StringName, height: float, at: Vector2) -> ActorPortrait:
	var made: ActorPortrait = ActorPortrait.create(id, height)
	made.position = at
	made.play("walk")
	made.stay()
	_actors.add_child(made)
	return made


func _edge(index: int, count: int) -> Vector2:
	var angle: float = TAU * index / count + 0.4
	var reach: float = 0.5 if _fx.has("spawn_near") else 1.0
	return size * 0.5 + Vector2(cos(angle) * size.x * 0.52, sin(angle) * size.y * 0.55) * reach


func _move_hero(step: float) -> void:
	var pace: float = HERO_SPEED * float(_fx.get("player_speed", 1.0))
	var goal: Vector2 = size * 0.5 + Vector2(sin(_clock * pace * 0.05) * 60.0, cos(_clock * pace * 0.033) * 18.0)
	if _fx.has("ice"):
		goal.x = size.x * 0.5 + sin(_clock * 1.7) * 110.0
	if _fx.has("wind"):
		goal.x += 40.0 + sin(_clock * 9.0) * 3.0
	var was: Vector2 = _hero.position
	_hero.position = was.lerp(goal, clampf(step * (1.2 if _fx.has("ice") else 6.0), 0.0, 1.0))
	_hero.yaw = 70.0 if _hero.position.x >= was.x else -70.0


func _move_foes(step: float) -> void:
	var pace: float = FOE_SPEED * float(_fx.get("enemy_speed", 1.0))
	for foe: Dictionary in _foes:
		var node: ActorPortrait = foe["node"]
		if foe["dead"] > 0.0:
			foe["dead"] -= step
			var rising: bool = _fx.get("on_death", &"") == &"revive" and foe["dead"] < 0.5
			node.rotation = lerpf(0.0, PI * 0.5, clampf(foe["dead"] * 2.0, 0.0, 1.0)) if rising else PI * 0.5
			node.modulate.a = 1.0 if rising else clampf(foe["dead"], 0.0, 0.7)
			if foe["dead"] <= 0.0:
				node.rotation = 0.0
				node.modulate.a = 1.0
				if not rising:
					node.position = _edge(foe["index"], foe["count"])
			continue
		var gap: Vector2 = _hero.position - node.position
		node.yaw = 70.0 if gap.x >= 0.0 else -70.0
		if gap.length() > FOE_STOP:
			node.position += gap.normalized() * pace * step
		if _fx.has("bounce"):
			node.offset.y = -absf(sin(_clock * 9.0 + foe["index"])) * 4.0 / node.scale.y


func _shoot(step: float) -> void:
	_shot_clock -= step * float(_fx.get("attack_speed", 1.0))
	if _shot_clock > 0.0:
		return
	_shot_clock = SHOT_SEC * 2.0
	var living: Array = _foes.reduce(func(found: Array, foe: Dictionary) -> Array:
		if foe["dead"] <= 0.0:
			found.append(foe)
		return found
	, [])
	if living.is_empty():
		return
	var target: Dictionary = living.pick_random()
	var node: ActorPortrait = target["node"]
	_shot_to = node.position + Vector2(0.0, -10.0)
	if _fx.has("spread"):
		_shot_to += Vector2(randf_range(-30.0, 30.0), randf_range(-30.0, 30.0))
		if randf() < 0.5:
			return
	if randf() < 0.55 * float(_fx.get("player_damage", 1.0)) / float(_fx.get("enemy_hp", 1.0)):
		_kill(target)


func _kill(foe: Dictionary) -> void:
	var at: Vector2 = (foe["node"] as ActorPortrait).position
	foe["dead"] = 1.2
	if float(_fx.get("coin", 1.0)) > 1.0:
		_burst(at, 4)
	match _fx.get("on_death", &""):
		&"puddle": _puddles.append(at)
		&"explode": _movers.append({"kind": &"boom", "at": at, "age": 0.0, "life": 0.4})
		&"jackpot": _burst(at, 18)


func _burst(at: Vector2, count: int) -> void:
	for i: int in count:
		_coins.append({"at": at, "speed": Vector2(randf_range(-40.0, 40.0), randf_range(-60.0, -10.0)), "age": 0.0})


func _on_beat() -> void:
	_spot = (_hero.position + Vector2(randf_range(-70.0, 70.0), randf_range(-30.0, 30.0))).clamp(Vector2(20.0, 30.0), size - Vector2(20.0, 10.0))
	match _fx.get("spawner", &""):
		&"acid": _movers.append({"kind": &"drop", "at": _spot, "age": 0.0, "life": BEAT_SEC})
		&"lightning": _movers.append({"kind": &"bolt", "at": _spot, "age": 0.0, "life": BEAT_SEC})
		&"crates": _movers.append({"kind": &"crate", "at": _spot, "age": 0.0, "life": BEAT_SEC * 2.0, "node": _prop("res://assets/sprites/airdrop_crate.png", 1, 22.0)})
		&"slippers": _fly("res://assets/sprites/proj_slipper_flat.png", 1, 28.0, _spot.y, 190.0, 12.0)
		&"pigeons": _fly("res://assets/sprites/pet_pigeon.png", 4, 22.0, _spot.y - 30.0, 120.0, 0.0)
		&"truck": _fly("res://assets/sprites/garbage_truck.png", 2, 70.0, _hero.position.y, 260.0, 0.0)
		&"smoke": _movers.append({"kind": &"smoke", "at": _spot, "age": 0.0, "life": BEAT_SEC * 3.0})
	if _fx.has("wind"):
		_fly("res://assets/sprites/proj_dung.png", 1, 8.0, randf() * size.y, 220.0, 9.0)
	if float(_fx.get("pickup", 1.0)) > 1.0 or float(_fx.get("coin", 1.0)) > 1.0:
		_burst(_spot, 5)


func _prop(path: String, frames: int, wide: float) -> Sprite2D:
	var made: Sprite2D = Sprite2D.new()
	made.hframes = frames
	made.texture = ArtStyle.tex(path)
	made.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	made.scale = Vector2.ONE * wide * made.hframes / maxf(float(made.texture.get_width()), 1.0)
	_actors.add_child(made)
	return made


func _fly(path: String, frames: int, wide: float, height: float, speed: float, spin: float) -> void:
	var node: Sprite2D = _prop(path, frames, wide)
	node.position = Vector2(-wide, height)
	_movers.append({"kind": &"fly", "at": node.position, "age": 0.0, "life": (size.x + wide * 2.0) / speed, "node": node, "speed": speed, "spin": spin, "dropped": 0.0})


func _move_things(step: float) -> void:
	for item: Dictionary in _movers.duplicate():
		item["age"] += step
		if item.has("node"):
			var node: Sprite2D = item["node"]
			if item["kind"] == &"crate":
				var fall: float = clampf(item["age"] / BEAT_SEC, 0.0, 1.0)
				node.position = (item["at"] as Vector2) + Vector2(0.0, -110.0 * (1.0 - fall * fall))
			else:
				node.position.x += float(item["speed"]) * step
				node.rotation += float(item["spin"]) * step
				if node.hframes > 1:
					node.frame = int(_clock * 10.0) % node.hframes
				if _fx.get("spawner", &"") == &"pigeons" and node.position.x > item["dropped"]:
					item["dropped"] = node.position.x + 46.0
					_puddles.append(node.position + Vector2(0.0, 36.0))
		if item["age"] >= item["life"]:
			if item["kind"] == &"drop":
				_puddles.append(item["at"])
			if item.has("node"):
				(item["node"] as Node).queue_free()
			_movers.erase(item)
	for coin: Dictionary in _coins.duplicate():
		coin["age"] += step
		var speed: Vector2 = coin["speed"]
		if float(_fx.get("pickup", 1.0)) > 1.0 and coin["age"] > 0.35:
			speed = ((_hero.position - (coin["at"] as Vector2)).normalized()) * 170.0
		else:
			speed.y += 130.0 * step
		coin["speed"] = speed
		coin["at"] += speed * step
		if coin["age"] > 1.2:
			_coins.erase(coin)
	if _puddles.size() > 9:
		_puddles.pop_front()


func _draw_under() -> void:
	_under.draw_rect(Rect2(Vector2.ZERO, size), Balance.DEMO_FLOOR)
	for i: int in 40:
		var at: Vector2 = Vector2(fmod(i * 97.0, size.x), fmod(i * 53.0, size.y))
		_under.draw_rect(Rect2(at, Vector2(3.0 + i % 4, 1.0)), Balance.DEMO_FLOOR.lightened(0.12))
	if _fx.has("ice"):
		for i: int in 12:
			var at: Vector2 = Vector2(fmod(i * 71.0, size.x), fmod(i * 41.0, size.y))
			_under.draw_line(at, at + Vector2(22.0, -6.0), Color(1.0, 0.95, 0.6, 0.35), 2.0)
	if _fx.has("spawn_near"):
		for foe: Dictionary in _foes:
			var hole: Vector2 = _edge(foe["index"], foe["count"])
			_under.draw_set_transform(hole, 0.0, Vector2(1.0, 0.45))
			_under.draw_circle(Vector2.ZERO, 14.0, Color.BLACK)
			_under.draw_arc(Vector2.ZERO, 14.0, 0.0, TAU, 20, Color(0.4, 0.35, 0.3), 3.0)
			_under.draw_set_transform(Vector2.ZERO)
	var puddle: Color = Color(0.45, 0.28, 0.1) if _fx.get("on_death", &"") == &"puddle" else (Color(0.8, 0.85, 0.7) if _fx.get("spawner", &"") == &"pigeons" else Color(0.45, 1.0, 0.2))
	for at: Vector2 in _puddles:
		_under.draw_set_transform(at, 0.0, Vector2(1.0, 0.45))
		_under.draw_circle(Vector2.ZERO, 12.0, Color(puddle, 0.75))
		_under.draw_set_transform(Vector2.ZERO)
	for item: Dictionary in _movers:
		if item["kind"] in [&"drop", &"bolt", &"crate"] and item["age"] < item["life"] * WARN_SHARE:
			_under.draw_set_transform(item["at"], 0.0, Vector2(1.0, 0.5))
			_under.draw_arc(Vector2.ZERO, 16.0, 0.0, TAU, 24, Color(1.0, 0.1, 0.15), 2.0)
			_under.draw_circle(Vector2.ZERO, 16.0 * item["age"] / (item["life"] * WARN_SHARE), Color(1.0, 0.1, 0.15, 0.35))
			_under.draw_set_transform(Vector2.ZERO)


func _draw_over() -> void:
	if _shot_clock > SHOT_SEC * 1.6:
		_over.draw_line(_hero.position + Vector2(0.0, -14.0), _shot_to, Color(1.0, 0.95, 0.4), 2.0)
	for item: Dictionary in _movers:
		var at: Vector2 = item["at"]
		var share: float = item["age"] / item["life"]
		match item["kind"]:
			&"drop":
				if share >= WARN_SHARE:
					var fall: float = (share - WARN_SHARE) / (1.0 - WARN_SHARE)
					_over.draw_circle(at + Vector2(0.0, -90.0 * (1.0 - fall)), 4.0, Color(0.45, 1.0, 0.2))
			&"bolt":
				if share >= WARN_SHARE and share < WARN_SHARE + 0.25:
					var points: PackedVector2Array = PackedVector2Array([Vector2(at.x - 8.0, 0.0)])
					for k: int in range(1, 6):
						points.append(Vector2(at.x + (8.0 if k % 2 == 0 else -7.0), at.y * k / 6.0))
					points.append(at)
					_over.draw_rect(Rect2(Vector2.ZERO, size), Color(1.0, 1.0, 0.9, 0.18))
					_over.draw_polyline(points, Color(1.0, 0.95, 0.2, 0.6), 7.0)
					_over.draw_polyline(points, Color.WHITE, 3.0)
			&"boom":
				_over.draw_circle(at, 30.0 * share, Color(1.0, 0.55, 0.05, 1.0 - share))
			&"smoke":
				for k: int in 5:
					_over.draw_circle(at + Vector2.from_angle(k * 1.3) * 14.0, 10.0 + 12.0 * minf(share * 3.0, 1.0), Color(0.55, 0.55, 0.5, 0.55 * (1.0 - share)))
	for coin: Dictionary in _coins:
		_over.draw_circle(coin["at"], 3.0, Color(0.55, 0.34, 0.12))
		_over.draw_circle((coin["at"] as Vector2) + Vector2(-1.0, -1.0), 1.0, Color(1.0, 0.84, 0.22))
	_draw_screen()


func _draw_screen() -> void:
	match _fx.get("overlay", &""):
		&"darkness":
			_over.draw_arc(_hero.position + Vector2(0.0, -14.0), 242.0, 0.0, TAU, 64, Color(0.0, 0.0, 0.0, 0.96), 400.0)
		&"disco":
			_over.draw_rect(Rect2(Vector2.ZERO, size), Color(Color.from_hsv(floorf(_clock * 5.0) * 0.21, 0.9, 1.0), 0.28))
		&"sewer":
			var level: float = size.y * (0.9 - minf(_clock * 0.5, 1.0) * 0.45)
			var wave: PackedVector2Array = PackedVector2Array([Vector2(0.0, size.y)])
			for k: int in 17:
				wave.append(Vector2(size.x * k / 16.0, level + sin(_clock * 4.0 + k) * 3.0))
			wave.append(size)
			_over.draw_colored_polygon(wave, Color(0.28, 0.4, 0.05, 0.62))
		&"hangover":
			var sway: Vector2 = Vector2(sin(_clock * 3.0) * 12.0, cos(_clock * 2.3) * 5.0)
			for foe: Dictionary in _foes:
				var node: ActorPortrait = foe["node"]
				_over.draw_set_transform(node.position + sway, 0.0, node.scale)
				if node.texture != null:
					var cell: Rect2 = node.region_rect if node.region_enabled else Rect2(Vector2.ZERO, node.texture.get_size())
					_over.draw_texture_rect_region(node.texture, Rect2(node.offset - cell.size * 0.5, cell.size), cell, Color(1.0, 0.6, 1.0, 0.45))
				_over.draw_set_transform(Vector2.ZERO)
			_over.draw_rect(Rect2(Vector2.ZERO, size), Color(0.5, 0.1, 0.4, 0.1))
