extends Node2D

const SHADOW_DIR: Vector2 = Vector2(0.95, 0.42)
const SHADOW_COLOR: Color = Color(0.0, 0.0, 0.0, 0.78)

var squash: float = 1.0
var silhouettes: bool = false
var anchor: Node2D
var _hero_node: Node2D
var _stage: Node
var _ground: Sprite2D
var _shadows: Node2D
var _bodies: Node2D
var _camera: Camera2D
var _prop_nodes: Array[Node2D] = []
var _enemy_nodes: Array[Node2D] = []
var _shadow_nodes: Dictionary = {}


func setup(stage: Node) -> void:
	_stage = stage
	_ground = Sprite2D.new()
	_ground.texture = stage.ground_texture
	_ground.centered = false
	_ground.z_index = -10
	_ground.self_modulate = stage.GROUND_LIFT
	add_child(_ground)
	_shadows = Node2D.new()
	_shadows.z_index = -5
	add_child(_shadows)
	_bodies = Node2D.new()
	_bodies.y_sort_enabled = true
	add_child(_bodies)
	anchor = Node2D.new()
	add_child(anchor)
	_hero_node = _make_node(stage.hero)
	_camera = Camera2D.new()
	add_child(_camera)
	_camera.make_current()


func rebuild(new_squash: float, new_silhouettes: bool) -> void:
	squash = new_squash
	silhouettes = new_silhouettes
	for node: Node2D in _prop_nodes + _enemy_nodes:
		_drop(node)
	_prop_nodes.clear()
	_enemy_nodes.clear()
	_drop(_hero_node)
	_hero_node = _make_node(_stage.hero)
	ArtStyle.add_hero_ring(_hero_node, 0.0, Balance.HD_HERO_RING_WIDTH)
	for figure: RefCounted in _stage.props:
		_prop_nodes.append(_make_node(figure))
	for figure: RefCounted in _stage.enemies:
		_enemy_nodes.append(_make_node(figure))
	_ground.scale = Vector2(1.0, squash) / _stage.BAKE_SCALE


func sync(zoom: float) -> void:
	_place(_hero_node, _stage.hero)
	anchor.position = _hero_node.position
	for i: int in _enemy_nodes.size():
		_place(_enemy_nodes[i], _stage.enemies[i])
	_camera.zoom = Vector2.ONE * zoom
	_camera.position = _stage.hero.pos * Vector2(1.0, squash)


func _drop(node: Node2D) -> void:
	if _shadow_nodes.has(node):
		_shadow_nodes[node].queue_free()
		_shadow_nodes.erase(node)
	node.get_parent().remove_child(node)
	node.queue_free()


func _make_node(figure: RefCounted) -> Node2D:
	var node: Node2D = Node2D.new()
	var sprite: Sprite2D = _make_sprite(figure)
	sprite.name = "Body"
	sprite.position = Vector2(0.0, -figure.foot)
	node.add_child(sprite)
	node.modulate = figure.tint
	if figure.hero:
		node.z_index = 1
	if silhouettes:
		var shadow: Sprite2D = _make_sprite(figure)
		shadow.self_modulate = SHADOW_COLOR
		_shadows.add_child(shadow)
		_shadow_nodes[node] = shadow
		var contact: Sprite2D = ArtStyle.shadow(node, figure.width * 0.7, 0.0)
		contact.modulate.a = 0.8
	else:
		ArtStyle.shadow(node, figure.width, 0.0)
	if figure.has_light:
		var light: PointLight2D = PointLight2D.new()
		light.texture = HdAtmosphere.light_texture()
		light.color = figure.light_color
		light.energy = figure.light_energy
		light.scale = Vector2(1.0, squash)
		light.texture_scale = figure.light_radius / 128.0
		light.position = Vector2(0.0, -figure.light_height)
		node.add_child(light)
	_bodies.add_child(node)
	_place(node, figure)
	return node


func _make_sprite(figure: RefCounted) -> Sprite2D:
	var sprite: Sprite2D = Sprite2D.new()
	sprite.texture = figure.texture
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sprite.hframes = figure.hframes
	sprite.vframes = figure.vframes
	sprite.frame = figure.frame
	sprite.flip_h = figure.flip
	sprite.scale = Vector2.ONE * figure.scale
	return sprite


func _place(node: Node2D, figure: RefCounted) -> void:
	node.position = figure.pos * Vector2(1.0, squash)
	var sprite: Sprite2D = node.get_node(^"Body")
	sprite.frame = figure.frame
	sprite.flip_h = figure.flip
	if _shadow_nodes.has(node):
		var shadow: Sprite2D = _shadow_nodes[node]
		var cast: Vector2 = SHADOW_DIR * Vector2(1.0, squash)
		shadow.frame = figure.frame
		shadow.flip_h = figure.flip
		shadow.transform = Transform2D(Vector2(figure.scale, 0.0), -cast * figure.scale, node.position + cast * figure.foot)
