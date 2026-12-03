class_name TiltMirror
extends Node3D

const SHADER_CUT: Shader = preload("res://assets/shaders/tilt_sprite.gdshader")
const SHADER_TOP: Shader = preload("res://assets/shaders/tilt_sprite_top.gdshader")
const SHADER_ADD: Shader = preload("res://assets/shaders/tilt_sprite_add.gdshader")
const GROUND_SCRIPTS: Array[String] = ["telegraph.gd", "shape_fx.gd", "aura_weapon.gd"]
const SKIPPED_NAMES: Array[StringName] = [&"HdShadow", &"HeroAura"]
const CONTAINER_NAMES: Array[StringName] = [&"Enemies", &"Pickups", &"Ground"]

var _level: CanvasItem
var _player: Node2D
var _ground: Node
var _entries: Dictionary = {}
var _materials: Dictionary = {}
var _tracks: Dictionary = {}


func setup(level: CanvasItem, player: Node2D) -> void:
	process_physics_priority = 100
	_level = level
	_player = player
	_ground = level.get_node_or_null(^"Ground")
	for child: Node in level.get_children():
		_walk(child)
	get_tree().node_added.connect(_on_node_added)


func _process(_delta: float) -> void:
	for id: int in _entries.keys():
		var entry: Dictionary = _entries[id]
		if not is_instance_valid(entry["node"]) or not entry["node"].is_inside_tree():
			_drop(id)
			continue
		var node: CanvasItem = entry["node"]
		var shown: bool = node.is_visible_in_tree()
		entry["copy"].visible = shown
		if entry["shadow"] != null:
			entry["shadow"].visible = shown
		if not shown:
			continue
		if node is Sprite2D:
			_sync_sprite(entry)
		else:
			_sync_label(entry)


func _physics_process(_delta: float) -> void:
	for id: int in _tracks.keys():
		var track: Dictionary = _tracks[id]
		if not is_instance_valid(track["node"]) or not track["node"].is_inside_tree():
			_tracks.erase(id)
			continue
		var now: Vector2 = track["node"].global_position
		track["before"] = now if now.distance_to(track["now"]) > Balance.TILT_SNAP_DISTANCE else track["now"]
		track["now"] = now


func drift(node: Node2D) -> Vector2:
	if not node is CollisionObject2D:
		return Vector2.ZERO
	var id: int = node.get_instance_id()
	if not _tracks.has(id):
		_tracks[id] = {"node": node, "before": node.global_position, "now": node.global_position}
		return Vector2.ZERO
	var track: Dictionary = _tracks[id]
	if node.global_position.distance_to(track["now"]) > Balance.TILT_SNAP_DISTANCE:
		return Vector2.ZERO
	var before: Vector2 = track["before"]
	return before.lerp(track["now"], Engine.get_physics_interpolation_fraction()) - node.global_position


func _walk(node: Node) -> void:
	_take(node)
	for child: Node in node.get_children():
		_walk(child)


func _on_node_added(node: Node) -> void:
	if is_instance_valid(_level) and _level.is_ancestor_of(node):
		_take_late.call_deferred(weakref(node))


func _take_late(ref: WeakRef) -> void:
	var node: Node = ref.get_ref()
	if node != null and node.is_inside_tree():
		_take(node)


func _take(node: Node) -> void:
	if not node is CanvasItem or _is_foreign(node):
		return
	var item: CanvasItem = node
	if item.visibility_layer == TiltFloor.FLOOR_BIT:
		return
	if item is Sprite2D or item is Label:
		item.visibility_layer = TiltFloor.WORLD_BIT
		item.light_mask = 0
		if not item.name in SKIPPED_NAMES:
			_add(item)
	elif _draws(item):
		item.visibility_layer = TiltFloor.GROUND_BIT if _lies(item) else TiltFloor.AIR_BIT
		item.light_mask = 0
	else:
		item.visibility_layer = TiltFloor.WORLD_BIT | TiltFloor.GROUND_BIT | TiltFloor.AIR_BIT


func _is_foreign(node: Node) -> bool:
	var at: Node = node
	while at != null and at != _level:
		if at is CanvasLayer or at is Viewport or at is ArenaProps or at is ArenaBorder or at is Graffiti or at == self:
			return true
		at = at.get_parent()
	return false


func _draws(item: CanvasItem) -> bool:
	return item is CPUParticles2D or item is GPUParticles2D or item is Line2D or item is Polygon2D or item is ColorRect or item is TextureRect or item.has_method(&"_draw")


func _lies(item: CanvasItem) -> bool:
	var script: Script = item.get_script()
	if script != null and script.resource_path.get_file() in GROUND_SCRIPTS:
		return true
	return item is Node2D and item.z_index < 0


func _add(item: CanvasItem) -> void:
	var id: int = item.get_instance_id()
	if _entries.has(id):
		_drop(id)
	var copy: GeometryInstance3D
	if item is Label:
		var text: Label3D = Label3D.new()
		text.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		text.no_depth_test = true
		text.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		text.render_priority = 20
		text.outline_render_priority = 19
		copy = text
	else:
		copy = Sprite3D.new()
	copy.visible = false
	add_child(copy)
	_entries[id] = {"node": item, "copy": copy, "shadow": null, "root": null}


func _drop(id: int) -> void:
	var entry: Dictionary = _entries[id]
	entry["copy"].queue_free()
	if entry["shadow"] != null:
		entry["shadow"].queue_free()
	_entries.erase(id)


func _root_of(node: Node2D) -> Node2D:
	var at: Node2D = node
	while not at.top_level:
		var parent: Node = at.get_parent()
		if parent == _level or not parent is Node2D or parent.name in CONTAINER_NAMES:
			break
		var holder: Node2D = parent
		if holder.global_position.distance_to(at.global_position) > Balance.TILT_ENTITY_REACH:
			break
		at = holder
	return at


func _foot_of(root: Node2D, height: float) -> float:
	var shade: Sprite2D = root.get_node_or_null(^"HdShadow")
	if shade != null:
		return (shade.position.y + shade.scale.x * 64.0 / Balance.HD_SHADOW_WIDTH * 0.04) * absf(root.global_scale.y)
	if height >= Balance.TILT_BIG_SPRITE:
		return height * Balance.TILT_BIG_FOOT
	return Balance.TILT_AIR_FOOT


func _lies_flat(sprite: Sprite2D, root: Node2D) -> bool:
	if sprite.name == &"HeroRing" or sprite is SpawnMarker:
		return true
	if _ground != null and _ground.is_ancestor_of(sprite):
		return true
	if sprite.has_meta(&"tilt_stand"):
		return false
	var at: Node2D = sprite
	var depth: int = at.z_index
	while at != root and at.z_as_relative:
		at = at.get_parent()
		depth += at.z_index
	return depth < 0


func _order_of(node: Node2D, root: Node2D) -> float:
	var order: float = 0.0
	var depth: int = 0
	var at: Node = node
	while at != root:
		var item: Node2D = at
		order = order / 16.0 + float(item.get_index() + 1) * (-1.0 if item.show_behind_parent else 1.0) + float(item.z_index) * 8.0
		at = at.get_parent()
		depth += 1
	return order


func _tint_of(item: CanvasItem) -> Color:
	var tint: Color = item.self_modulate
	var at: Node = item
	while at != _level and at is CanvasItem:
		var part: CanvasItem = at
		tint *= part.modulate
		at = at.get_parent()
	return tint


func _sync_sprite(entry: Dictionary) -> void:
	var sprite: Sprite2D = entry["node"]
	var copy: Sprite3D = entry["copy"]
	if sprite.texture == null:
		copy.visible = false
		return
	if entry["root"] == null or not is_instance_valid(entry["root"]):
		entry["root"] = _root_of(sprite)
		entry["flat"] = _lies_flat(sprite, entry["root"])
		entry["order"] = 0.0 if entry["flat"] else _order_of(sprite, entry["root"]) * Balance.TILT_PART_DEPTH
	var root: Node2D = entry["root"]
	var flat: bool = entry["flat"]
	var texture: Texture2D = TiltSprite.plain(sprite.texture)
	var cell: Vector2 = sprite.region_rect.size if sprite.region_enabled else Vector2(float(texture.get_width()) / sprite.hframes, float(texture.get_height()) / sprite.vframes)
	var hero: bool = root == _player and (not flat or sprite.name == &"HeroRing")
	var added: bool = sprite.material is CanvasItemMaterial and sprite.material.blend_mode == CanvasItemMaterial.BLEND_MODE_ADD
	var anchor: Vector2 = sprite.global_position
	var up: Vector3 = Vector3(0.0, 0.0, -1.0)
	var normal: Vector3 = Vector3.UP
	var lift: float = Balance.TILT_GROUND_FX_HEIGHT
	var foot: float = 0.0
	var order: float = 0.0
	if not flat:
		var angle: float = deg_to_rad(Balance.TILT_PITCH_DEG)
		up = Vector3(0.0, cos(angle), -sin(angle))
		normal = Vector3(0.0, sin(angle), cos(angle))
		foot = _foot_of(root, cell.y * absf(sprite.global_scale.y))
		anchor = root.global_position + Vector2(0.0, foot)
		lift = 0.0
		order = _order_of(sprite, root) * Balance.TILT_PART_DEPTH if hero else entry["order"]
		if added and not hero:
			order = -Balance.TILT_GLOW_BACK
	var slide: Vector2 = drift(root)
	var tint: Color = _tint_of(sprite)
	if not hero and not added:
		tint *= Balance.TILT_ENTITY_TINT
	_fill(copy, sprite, texture, tint)
	_place(copy, sprite, cell, anchor, Vector3.RIGHT, up, normal * (lift + order) * Balance.TILT_UNIT + TiltSprite.ground_point(slide))
	var shader: Shader = SHADER_TOP if hero else (SHADER_ADD if added else SHADER_CUT)
	var material: ShaderMaterial = _material(texture, shader)
	if copy.material_override != material:
		copy.material_override = material
	var priority: int = (Balance.TILT_RING_PRIORITY if flat else clampi(int(order * 4.0), -60, 60)) if hero else 0
	if copy.render_priority != priority:
		copy.render_priority = priority
	_dress(entry, copy, sprite)
	var casts: bool = not flat and not added and _casts(sprite, root, cell)
	if casts and entry["shadow"] == null:
		var made: Sprite3D = Sprite3D.new()
		made.shaded = false
		made.double_sided = true
		made.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		add_child(made)
		entry["shadow"] = made
	if entry["shadow"] != null:
		var shadow: Sprite3D = entry["shadow"]
		shadow.visible = casts
		if casts:
			_fill(shadow, sprite, texture, Color(0.0, 0.0, 0.0, Balance.TILT_SHADOW_COLOR.a * copy.modulate.a))
			var cast: Vector3 = Vector3(Balance.TILT_SHADOW_DIR.x, 0.0, Balance.TILT_SHADOW_DIR.y)
			_place(shadow, sprite, cell, anchor, Vector3.RIGHT, cast, Vector3.UP * Balance.TILT_GROUND_FX_HEIGHT * Balance.TILT_UNIT + TiltSprite.ground_point(slide))


func _casts(sprite: Sprite2D, root: Node2D, cell: Vector2) -> bool:
	if sprite.has_meta(&"tilt_stand"):
		return false
	var body: Node = root.get_node_or_null(^"Sprite2D")
	if root.has_node(^"HdShadow"):
		return sprite == body or sprite == root
	return cell.y * absf(sprite.global_scale.y) >= Balance.TILT_BIG_SPRITE and (sprite == body or sprite == root)


func _fill(copy: Sprite3D, sprite: Sprite2D, texture: Texture2D, tint: Color) -> void:
	if copy.texture != texture:
		copy.texture = texture
	copy.region_enabled = sprite.region_enabled
	if sprite.region_enabled:
		copy.region_rect = sprite.region_rect
	else:
		copy.hframes = sprite.hframes
		copy.vframes = sprite.vframes
		copy.frame = sprite.frame
	copy.flip_h = sprite.flip_h
	copy.flip_v = sprite.flip_v
	copy.modulate = tint
	copy.pixel_size = Balance.TILT_UNIT


func _place(copy: Sprite3D, sprite: Sprite2D, cell: Vector2, anchor: Vector2, right: Vector3, up: Vector3, push: Vector3) -> void:
	var shape: Transform2D = sprite.global_transform
	var away: Vector2 = shape.origin - anchor
	var middle: Vector2 = sprite.offset + (Vector2.ZERO if sprite.centered else cell * 0.5)
	copy.offset = Vector2(middle.x, -middle.y)
	var basis_x: Vector3 = right * shape.x.x - up * shape.x.y
	var basis_y: Vector3 = up * shape.y.y - right * shape.y.x
	var basis_z: Vector3 = basis_x.cross(basis_y).normalized()
	var origin: Vector3 = TiltSprite.ground_point(anchor) + (right * away.x - up * away.y) * Balance.TILT_UNIT + push
	copy.transform = Transform3D(Basis(basis_x, basis_y, basis_z), origin)


func _material(texture: Texture2D, shader: Shader) -> ShaderMaterial:
	if not _materials.has(shader):
		_materials[shader] = {}
	var made: Dictionary = _materials[shader]
	if not made.has(texture):
		var material: ShaderMaterial = ShaderMaterial.new()
		material.shader = shader
		material.set_shader_parameter(&"sheet", texture)
		made[texture] = material
	return made[texture]


func _dress(entry: Dictionary, copy: Sprite3D, sprite: Sprite2D) -> void:
	var flash: Color = Color(0.0, 0.0, 0.0, 0.0)
	var outline: Color = Color(0.0, 0.0, 0.0, 0.0)
	var variant: Vector4 = Vector4(0.0, 1.0, 1.0, 0.0)
	if sprite.material is ShaderMaterial and sprite.material.shader == HitFlashComponent.FLASH_SHADER:
		var source: ShaderMaterial = sprite.material
		var color: Variant = source.get_shader_parameter(&"flash_color")
		var amount: Variant = source.get_shader_parameter(&"amount")
		var rim: Variant = source.get_shader_parameter(&"outline_color")
		if color != null and amount != null:
			flash = Color(color.r, color.g, color.b, amount)
		if rim != null:
			outline = rim
		var hue: Variant = sprite.get_instance_shader_parameter(&"hue_shift")
		var saturation: Variant = sprite.get_instance_shader_parameter(&"sat_mul")
		var value: Variant = sprite.get_instance_shader_parameter(&"val_mul")
		var volume: Variant = source.get_shader_parameter(&"volume")
		variant = Vector4(hue if hue != null else 0.0, saturation if saturation != null else 1.0, value if value != null else 1.0, volume if volume != null else 0.0)
	var look: Array = [Vector4(flash.r, flash.g, flash.b, flash.a), Vector4(outline.r, outline.g, outline.b, outline.a), variant]
	if entry.get("look") == look:
		return
	entry["look"] = look
	copy.set_instance_shader_parameter(&"flash", look[0])
	copy.set_instance_shader_parameter(&"outline", look[1])
	copy.set_instance_shader_parameter(&"variant", look[2])


func _sync_label(entry: Dictionary) -> void:
	var label: Label = entry["node"]
	var copy: Label3D = entry["copy"]
	var tint: Color = _tint_of(label)
	var size: float = absf(label.get_global_transform().get_scale().y)
	var middle: Vector2 = label.get_global_transform() * (label.size * 0.5)
	copy.text = label.text
	copy.font = label.get_theme_font(&"font")
	copy.font_size = label.get_theme_font_size(&"font_size")
	copy.modulate = label.get_theme_color(&"font_color") * tint
	var outline: int = label.get_theme_constant(&"outline_size")
	copy.outline_size = maxi(outline, 2)
	var edge: Color = label.get_theme_color(&"font_outline_color") if outline > 0 else Color.BLACK
	copy.outline_modulate = Color(edge, tint.a)
	copy.pixel_size = Balance.TILT_UNIT * size
	var angle: float = deg_to_rad(Balance.TILT_PITCH_DEG)
	var rise: Vector3 = Vector3(0.0, cos(angle), -sin(angle)) * Balance.TILT_AIR_FOOT * Balance.TILT_UNIT
	copy.position = TiltSprite.ground_point(middle + Vector2(0.0, Balance.TILT_AIR_FOOT)) + rise
