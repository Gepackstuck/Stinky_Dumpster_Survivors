extends Node

const Figure: GDScript = preload("res://tools/tilt_probe/tilt_figure.gd")
const GROUND_SCRIPT: GDScript = preload("res://scripts/levels/ground.gd")
const ENEMIES: Array[StringName] = [&"chaser", &"cockroach", &"spitter", &"chaser", &"microbe", &"bruiser", &"squid_gopnik", &"charger", &"looter", &"chaser", &"thief", &"mamka"]
const HERO_PATH: String = "res://assets/sprites/player_guard.png"
const BAKE_SCALE: float = 2.0
const HERO_SPEED: float = 130.0
const ENEMY_SPEED: float = 26.0
const ENEMY_STOP: float = 46.0
const ENEMY_GAP: float = 30.0
const GROUND_LIFT: Color = Color(1.55, 1.5, 1.45)
const SEED_WORD: String = "tilt"
const SET_PIECES: Array[Array] = [["dumpster_0", Vector2(-190, -120)], ["lamp_0", Vector2(-90, -165)], ["fence_0", Vector2(30, -190)], ["fence_1", Vector2(95, -190)], ["drum_stack_0", Vector2(185, -130)], ["barrel_fire_0", Vector2(215, 20)], ["crate_0", Vector2(-230, 40)], ["dumpster_1", Vector2(-170, 160)], ["lamp_1", Vector2(160, 165)], ["bush_dead_0", Vector2(-40, 215)], ["car_wreck", Vector2(330, -110)], ["container", Vector2(-360, -70)]]

var ground_texture: Texture2D
var props: Array[RefCounted] = []
var enemies: Array[RefCounted] = []
var hero: RefCounted
var _bake: SubViewport
var _time: float = 0.0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func build() -> void:
	_rng.seed = hash(SEED_WORD)
	seed(hash(SEED_WORD))
	GameState.seed_word = SEED_WORD
	var arena: float = Balance.ARENA_SIZE
	_bake = SubViewport.new()
	_bake.size = Vector2i.ONE * int(arena * BAKE_SCALE)
	_bake.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_bake)
	_bake.canvas_transform = Transform2D.IDENTITY.scaled(Vector2.ONE * BAKE_SCALE)
	var world: Node2D = Node2D.new()
	_bake.add_child(world)
	var ground: Sprite2D = Sprite2D.new()
	ground.name = "Ground"
	ground.set_script(GROUND_SCRIPT)
	ground.texture = load("res://assets/sprites/ground_tile.png")
	ground.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	ground.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	ground.centered = false
	ground.region_enabled = true
	world.add_child(ground)
	var arena_props: ArenaProps = ArenaProps.new()
	world.add_child(arena_props)
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ArenaProps.META))
	var placed: Array[Vector3] = []
	var center: Vector2 = Vector2(arena, arena) * 0.5
	var own: int = arena_props.get_child_count()
	for piece: Array in SET_PIECES:
		if meta.has(piece[0]):
			arena_props._place(meta, piece[0], center + piece[1], placed, _rng, false)
	print("SET PIECES %d" % (arena_props.get_child_count() - own))
	for child: Node in arena_props.get_children():
		_read_prop(child)
	arena_props.queue_free()
	hero = _make_sheet(HERO_PATH, 1.0)
	hero.hero = true
	hero.pos = Vector2(arena, arena) * 0.5
	ground_texture = _bake.get_texture()


func freeze_ground() -> void:
	_bake.render_target_update_mode = SubViewport.UPDATE_ONCE


func set_crowd(count: int) -> void:
	_rng.seed = hash(SEED_WORD) + count
	enemies.clear()
	for i: int in count:
		var id: StringName = ENEMIES[i % ENEMIES.size()]
		var figure: RefCounted = _make_sheet("res://assets/sprites/enemy_%s.png" % id, Balance.ENEMY_VISUAL_SCALE * _rng.randf_range(0.9, 1.1))
		var angle: float = _rng.randf() * TAU
		figure.pos = hero.pos + Vector2.from_angle(angle) * _rng.randf_range(70.0, 150.0 + float(count) * 1.4)
		figure.phase = _rng.randf() * 8.0
		figure.speed = ENEMY_SPEED * _rng.randf_range(0.7, 1.3)
		enemies.append(figure)


func step(delta: float, input: Vector2) -> void:
	_time += delta
	var arena: float = Balance.ARENA_SIZE
	hero.pos = (hero.pos + input * HERO_SPEED * delta).clamp(Vector2.ONE * 40.0, Vector2.ONE * (arena - 40.0))
	var moving: bool = input != Vector2.ZERO
	hero.row = 0 if moving else 5
	if moving and absf(input.x) > 0.01:
		hero.flip = input.x > 0.0
	elif moving:
		hero.row = 1 if input.y < 0.0 else 2
	hero.frame = hero.row * hero.hframes + int(_time * hero.fps) % hero.hframes
	for figure: RefCounted in enemies:
		var to_hero: Vector2 = hero.pos - figure.pos
		var push: Vector2 = enemies.reduce(func(sum: Vector2, other: RefCounted) -> Vector2:
			var away: Vector2 = figure.pos - other.pos
			var distance: float = away.length()
			return sum + away / distance * (ENEMY_GAP - distance) if other != figure and distance > 0.01 and distance < ENEMY_GAP else sum
		, Vector2.ZERO)
		var walk: Vector2 = to_hero.normalized() * figure.speed if to_hero.length() > ENEMY_STOP else Vector2.ZERO
		figure.pos += (walk + push * 4.0) * delta
		figure.flip = to_hero.x > 0.0
		figure.frame = int(_time * figure.fps + figure.phase) % figure.row_frames


func _make_sheet(path: String, visual: float) -> RefCounted:
	var info: Dictionary = ArtStyle.info(path)
	var figure: RefCounted = Figure.new()
	figure.texture = _flat_texture(ArtStyle.tex(path))
	figure.hframes = int(info.get("h", 1))
	figure.vframes = int(info.get("v", 1))
	figure.scale = visual * float(info.get("scale", 1.0))
	figure.foot = visual * float(info.get("foot", 12.0))
	figure.width = visual * float(info.get("body_w", 16.0))
	figure.fps = float(info.get("fps", 12))
	var rows: Dictionary = info.get("rows", {})
	figure.row_frames = int(rows.get("walk", [0, figure.hframes])[1])
	return figure


func _flat_texture(texture: Texture2D) -> Texture2D:
	if texture is CanvasTexture:
		var canvas: CanvasTexture = texture
		return canvas.diffuse_texture
	return texture


func _read_prop(node: Node) -> void:
	var figure: RefCounted = Figure.new()
	for part: Node in node.get_children():
		if part is PointLight2D:
			var light: PointLight2D = part
			figure.has_light = true
			figure.light_color = light.color
			figure.light_energy = light.energy
			figure.light_radius = light.texture_scale * 128.0
			figure.light_height = -light.position.y
		elif part is Sprite2D and part.name != &"HdShadow":
			var sprite: Sprite2D = part
			figure.texture = _flat_texture(sprite.texture)
			figure.scale = sprite.scale.x
			figure.flip = sprite.flip_h
			figure.foot = float(sprite.texture.get_height()) * sprite.scale.y * 0.5
			figure.width = float(sprite.texture.get_width()) * sprite.scale.x * 0.8
	if node is Node2D and figure.texture != null:
		var holder: Node2D = node
		figure.pos = holder.position
		figure.tint = holder.modulate
		props.append(figure)
