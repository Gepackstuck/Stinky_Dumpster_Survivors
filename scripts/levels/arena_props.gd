class_name ArenaProps
extends Node2D
## Новая рисовка: арена - это место, а не пустое поле. Декорации (баки, контейнеры, остовы машин, покрышки, заборы, обломки стен, надгробья)
## по периметру плотнее, внутри редко; всё сортируется по высоте экрана вместе с существами (вид 3/4), у каждого - тень.
## Источники света (фонарь, бочка с огнём) - тёплые пятна на земле, мерцают. Без коллизий: ходить можно, но тут не очень красиво.
## Файлы: assets/hd/props/<имя>.png, описание - assets/hd/props.json. Числа - Balance.HD_PROPS_*.

const META: String = "res://assets/hd/props.json"
const DIR: String = "res://assets/hd/props/"

var _lights: Array[PointLight2D] = []
var _cull_timer: float = 0.0
var _t: float = 0.0
var _flick: Array[float] = []
var _bases: Array[float] = []
var _tall: Array[Dictionary] = []   # высокие декорации: становятся полупрозрачными, когда герой стоит за ними


func _ready() -> void:
	y_sort_enabled = true
	if not FileAccess.file_exists(META):
		return
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(META))
	var names: Array = meta.keys()
	if names.is_empty():
		return
	var arena: float = Balance.ARENA_SIZE
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = hash(GameState.seed_word) if GameState.seed_word != "" else randi()
	var solid: Array = names.filter(func(n: String) -> bool: return not meta[n].has("light") and not meta[n].has("junk") and not meta[n].has("flat") and not (_base(n) in Balance.HD_PROPS_BIG))
	var junk: Array = names.filter(func(n: String) -> bool: return meta[n].has("junk"))
	var flat: Array = names.filter(func(n: String) -> bool: return meta[n].has("flat") and not meta[n].has("zone"))
	var zones: Array = names.filter(func(n: String) -> bool: return meta[n].has("zone"))
	var lamps: Array = names.filter(func(n: String) -> bool: return meta[n].has("light"))
	var placed: Array[Vector3] = []
	if not zones.is_empty():
		for zp: Vector2 in _grid_points(rng, arena, Balance.HD_ZONE_GRID, 0.0):
			_place_flat(meta, zones[rng.randi() % zones.size()], zp, rng, true)
	if not flat.is_empty():
		for fp: Vector2 in _grid_points(rng, arena, Balance.HD_FLAT_GRID, 10.0):
			_place_flat(meta, flat[rng.randi() % flat.size()], fp, rng)
	for i: int in Balance.HD_PROPS_EDGE:
		var side: int = i % 4
		var per_side: int = maxi(Balance.HD_PROPS_EDGE / 4, 1)
		var along: float = 20.0 + (float(i / 4) + rng.randf()) / float(per_side) * (arena - 40.0)
		var inset: float = rng.randf_range(4.0, Balance.HD_PROPS_EDGE_DEPTH)
		var p: Vector2 = [Vector2(along, inset), Vector2(along, arena - inset), Vector2(inset, along), Vector2(arena - inset, along)][side]
		_place(meta, (junk[rng.randi() % junk.size()] if (rng.randf() < Balance.HD_PROPS_JUNK_SHARE and not junk.is_empty()) else solid[rng.randi() % solid.size()]), p, placed, rng, false)
	for p2: Vector2 in _grid_points(rng, arena, Balance.HD_PROPS_INNER_GRID, 60.0):
		if p2.distance_to(Vector2(arena, arena) * 0.5) < Balance.HD_PROPS_CLEAR_RADIUS:
			continue
		var pick: String = junk[rng.randi() % junk.size()] if (rng.randf() < Balance.HD_PROPS_JUNK_SHARE and not junk.is_empty()) else solid[rng.randi() % solid.size()]
		_place(meta, pick, p2, placed, rng, false)
	if not lamps.is_empty():
		for i: int in Balance.HD_PROPS_LIGHTS:
			var p3: Vector2 = Vector2(rng.randf_range(50.0, arena - 50.0), rng.randf_range(50.0, arena - 50.0))
			if p3.distance_to(Vector2(arena, arena) * 0.5) < 50.0:
				continue
			_place(meta, lamps[rng.randi() % lamps.size()], p3, placed, rng, false)


func _grid_points(rng: RandomNumberGenerator, arena: float, cells: int, margin: float) -> Array[Vector2]:
	var points: Array[Vector2] = []
	var cell: float = (arena - margin * 2.0) / float(cells)
	for gy: int in cells:
		for gx: int in cells:
			points.append(Vector2(margin + (float(gx) + rng.randf_range(0.1, 0.9)) * cell, margin + (float(gy) + rng.randf_range(0.1, 0.9)) * cell))
	for i: int in range(points.size() - 1, 0, -1):
		var j: int = rng.randi_range(0, i)
		var tmp: Vector2 = points[i]
		points[i] = points[j]
		points[j] = tmp
	return points


func _place_flat(meta: Dictionary, name: String, at: Vector2, rng: RandomNumberGenerator, zone: bool = false) -> void:
	if not zone and Graffiti.keeps(at):
		return
	var info: Dictionary = meta[name]
	var sp: Sprite2D = Sprite2D.new()
	sp.texture = load(DIR + name + ".png") as Texture2D
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var world_w: float = float(info["world_w"]) * (rng.randf_range(Balance.HD_ZONE_SIZE_MIN, Balance.HD_ZONE_SIZE_MAX) if zone else rng.randf_range(Balance.HD_FLAT_SIZE_MIN, Balance.HD_FLAT_SIZE_MAX))
	var final_scale: float = world_w / float(info["w"])
	sp.rotation = rng.randf() * TAU
	sp.flip_h = rng.randf() < 0.5
	sp.modulate = Color(1.0, 1.0, 1.0, 1.0 if zone else Balance.HD_FLAT_ALPHA)
	var ground: Node = get_parent().get_node_or_null(^"Ground")
	if ground is Node2D:
		var ground_2d: Node2D = ground
		(func() -> void:
			ground_2d.add_child(sp)
			sp.global_scale = Vector2.ONE * final_scale
			sp.global_position = ground_2d.global_position + at).call_deferred()
	else:
		sp.scale = Vector2.ONE * final_scale
		sp.position = at
		sp.z_index = -1
		add_child(sp)


static func _base(name: String) -> String:
	var parts: PackedStringArray = name.rsplit("_", true, 1)
	if parts.size() == 2 and parts[1].is_valid_int():
		return parts[0]
	return name


func _place(meta: Dictionary, name: String, at: Vector2, placed: Array[Vector3], rng: RandomNumberGenerator, solid: bool) -> void:
	if Graffiti.keeps(at):
		return
	var info: Dictionary = meta[name]
	var size_mult: float = rng.randf_range(Balance.HD_PROPS_SIZE_MIN, Balance.HD_PROPS_SIZE_MAX)
	var world_w: float = float(info["world_w"]) * size_mult
	var radius: float = world_w * 0.5
	for q: Vector3 in placed:
		if Vector2(q.x, q.y).distance_to(at) < maxf(Balance.HD_PROPS_MIN_GAP, (q.z + radius) * 0.85):
			return
	placed.append(Vector3(at.x, at.y, radius))
	var node: Node2D = Node2D.new()
	node.position = at
	var sp: Sprite2D = Sprite2D.new()
	sp.texture = load(DIR + name + ".png") as Texture2D
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var k: float = world_w / float(info["w"])   # реальный размер: ширина в мировых единицах относительно роста героя (46)
	sp.scale = Vector2.ONE * k
	sp.centered = true
	sp.offset = Vector2(0.0, -float(info["h"]) * 0.5)
	node.modulate = Balance.HD_PROPS_TINT    # подошва на точке узла: сортировка по низу
	sp.flip_h = rng.randf() < 0.5
	node.add_child(sp)
	var h_world: float = float(info["h"]) * k
	if h_world >= Balance.HD_PROPS_FADE_MIN_H:
		_tall.append({"node": node, "half_w": world_w * 0.5, "h": h_world})
	if solid:
		_add_collider(node, _base(name), world_w)
	ArtStyle.shadow(node, world_w * 0.9, 0.0)
	if info.has("light"):
		var l: Dictionary = info["light"]
		var light: PointLight2D = PointLight2D.new()
		light.texture = HdAtmosphere.light_texture()
		var c: Array = l["color"]
		light.color = Color(c[0], c[1], c[2])
		light.energy = float(l["energy"])
		light.texture_scale = float(l["radius"]) * 2.0 / 256.0
		light.position = Vector2(0.0, -float(info["h"]) * 0.35 * k)
		node.add_child(light)
		_lights.append(light)
		_flick.append(rng.randf() * TAU)
		_bases.append(float(l["energy"]))
	add_child(node)


## Твёрдые декорации: основание (след на земле) не пускает героя и наземных врагов, ходить по машине и матрасу нельзя.
## Лежащие тела и кости - не преграда (это пол).
func _add_collider(node: Node2D, name: String, world_w: float) -> void:
	if name in Balance.HD_PROPS_WALKABLE:
		return
	var depth: float = Balance.HD_PROPS_DEPTH.get(name, Balance.HD_PROPS_DEPTH_DEFAULT)
	var width: float = world_w * Balance.HD_PROPS_FOOT_WIDTH
	if name == "lamp":
		width = Balance.HD_PROPS_LAMP_POLE
	var body: StaticBody2D = StaticBody2D.new()
	body.collision_layer = Balance.PROP_BODY_LAYER
	body.collision_mask = 0
	var shape: RectangleShape2D = RectangleShape2D.new()
	shape.size = Vector2(width, depth)
	var collision: CollisionShape2D = CollisionShape2D.new()
	collision.shape = shape
	collision.position = Vector2(0.0, -depth * 0.5)
	body.add_child(collision)
	node.add_child(body)


func _process(delta: float) -> void:
	_t += delta
	var player: Node2D = get_tree().get_first_node_in_group(&"player") as Node2D
	if player != null:
		for entry: Dictionary in _tall:
			var prop: Node2D = entry["node"]
			var d: Vector2 = player.global_position - prop.global_position
			var behind: bool = absf(d.x) < float(entry["half_w"]) and d.y < Balance.HD_PROPS_FADE_BELOW and d.y > -float(entry["h"]) - 6.0
			prop.modulate.a = move_toward(prop.modulate.a, Balance.HD_PROPS_FADE_ALPHA if behind else 1.0, delta * 5.0)
	_cull_timer -= delta
	if _cull_timer <= 0.0 and player != null:   # свет считается только у фонарей рядом с героем: остальные на экран не попадают
		_cull_timer = 0.3
		for i: int in _lights.size():
			_lights[i].visible = _lights[i].global_position.distance_to(player.global_position) < Balance.HD_LIGHT_CULL_DIST
	for i: int in _lights.size():
		if not _lights[i].visible:
			continue
		var f: float = 1.0 + 0.12 * sin(_t * 9.0 + _flick[i]) + 0.08 * sin(_t * 23.0 + _flick[i] * 2.0)   # огонь живой, лампа с перебоями
		_lights[i].energy = _bases[i] * f
