class_name TiltDemo
extends TextureRect

const GROUND_TILE: Texture2D = preload("res://assets/sprites/ground_tile.png")
const GROUND_SCRIPT: GDScript = preload("res://scripts/levels/ground.gd")
const ENEMIES: Array[StringName] = [&"chaser", &"cockroach", &"spitter", &"microbe", &"bruiser", &"squid_gopnik", &"charger", &"looter"]
const FALLBACK_HERO: String = "res://assets/sprites/player_guard.png"

var _walkers: Array[Dictionary] = []
var _time: float = 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_SCALE
	var view: SubViewport = SubViewport.new()
	view.size = get_tree().root.size
	view.own_world_3d = true
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(view)
	texture = view.get_texture()
	var world: ColorRect = ColorRect.new()
	world.size = Vector2.ONE * Balance.ARENA_SIZE
	world.self_modulate = Color(1.0, 1.0, 1.0, 0.0)
	view.add_child(world)
	var ground: Sprite2D = Sprite2D.new()
	ground.name = "Ground"
	ground.set_script(GROUND_SCRIPT)
	ground.texture = GROUND_TILE
	ground.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	ground.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	ground.centered = false
	ground.region_enabled = true
	ground.z_index = -10
	world.add_child(ground)
	var border: ArenaBorder = ArenaBorder.new()
	border.name = "ArenaBorder"
	world.add_child(border)
	var enemies: Node2D = Node2D.new()
	enemies.name = "Enemies"
	world.add_child(enemies)
	var middle: Vector2 = Vector2.ONE * Balance.ARENA_SIZE * 0.5
	var hero_path: String = "res://assets/sprites/player_%s.png" % GameState.character
	var hero: Node2D = _figure(world, hero_path if ArtStyle.has_hd(hero_path) else FALLBACK_HERO, 1.0, middle)
	var hero_info: Dictionary = ArtStyle.info(hero_path if ArtStyle.has_hd(hero_path) else FALLBACK_HERO)
	ArtStyle.add_hero_ring(hero, float(hero_info.get("foot", 20.0)), Balance.HD_HERO_RING_WIDTH)
	var hero_sprite: Sprite2D = hero.get_node(^"Sprite2D")
	hero_sprite.frame = ArtStyle.hero_frame(hero_sprite, 2, 0)
	for i: int in Balance.TILT_DEMO_ENEMIES:
		var angle: float = TAU * float(i) / float(Balance.TILT_DEMO_ENEMIES) + randf() * 0.3
		var radius: float = randf_range(Balance.TILT_DEMO_RING.x, Balance.TILT_DEMO_RING.y)
		var walker: Node2D = _figure(enemies, "res://assets/sprites/enemy_%s.png" % ENEMIES[i % ENEMIES.size()], Balance.ENEMY_VISUAL_SCALE, middle + Vector2.from_angle(angle) * radius)
		_walkers.append({"node": walker, "angle": angle, "radius": radius, "phase": randf() * 8.0, "turn": randf_range(0.5, 1.5) * (1.0 if i % 2 == 0 else -1.0)})
	var props: ArenaProps = ArenaProps.new()
	world.add_child(props)
	var tilt: TiltView = TiltView.new()
	world.add_child(tilt)
	tilt.setup(world, hero, props)


func _process(delta: float) -> void:
	_time += delta
	var middle: Vector2 = Vector2.ONE * Balance.ARENA_SIZE * 0.5
	for entry: Dictionary in _walkers:
		var walker: Node2D = entry["node"]
		entry["angle"] += delta * entry["turn"] * Balance.TILT_DEMO_SPEED / entry["radius"]
		walker.position = middle + Vector2.from_angle(entry["angle"]) * entry["radius"]
		var sprite: Sprite2D = walker.get_node(^"Sprite2D")
		sprite.frame = int(_time * 12.0 + entry["phase"]) % sprite.hframes
		sprite.flip_h = sin(entry["angle"]) * entry["turn"] < 0.0


func _figure(parent: Node, path: String, visual: float, at: Vector2) -> Node2D:
	var node: Node2D = Node2D.new()
	node.position = at
	parent.add_child(node)
	var sprite: Sprite2D = Sprite2D.new()
	sprite.name = "Sprite2D"
	node.add_child(sprite)
	var info: Dictionary = ArtStyle.info(path)
	var texel: float = ArtStyle.apply(sprite, path)
	sprite.scale = Vector2.ONE * texel * visual
	ArtStyle.shadow(node, float(info.get("body_w", 16.0)) * visual, float(info.get("foot", 12.0)) * visual)
	return node
