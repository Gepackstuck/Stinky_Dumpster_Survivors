class_name TiltMirror
extends Node3D

const SHADER_CUT: Shader = preload("res://assets/shaders/tilt_sprite.gdshader")
const SHADER_TOP: Shader = preload("res://assets/shaders/tilt_sprite_top.gdshader")
const SHADER_ADD: Shader = preload("res://assets/shaders/tilt_sprite_add.gdshader")
const SHADER_SOFT: Shader = preload("res://assets/shaders/tilt_sprite_soft.gdshader")
const GROUND_SCRIPTS: Array[String] = ["telegraph.gd", "shape_fx.gd", "aura_weapon.gd", "stash_dumpster.gd", "mod_pile.gd"]
const PICKUP_OUTLINE: Vector4 = Vector4(1.0, 0.84, 0.22, 0.95)
const BRIGHT: StringName = &"tilt_bright"
const TOP: StringName = &"tilt_top"
const SKIPPED_NAMES: Array[StringName] = [&"HdShadow", &"HeroAura"]
const CONTAINER_NAMES: Array[StringName] = [&"Enemies", &"Pickups", &"Ground"]

var _behind: bool = false
var _level: CanvasItem
var _player: Node2D
var _ground: Node
var _entries: Dictionary[int, TiltEntry] = {}
var _materials: Dictionary = {}
var _quad: QuadMesh = QuadMesh.new()
var _tracks: Dictionary[int, MotionTrack] = {}
var _expired: Array[int] = []
var _up: Vector3 = Vector3.UP
var _normal: Vector3 = Vector3.BACK
var _cast: Vector3 = Vector3.RIGHT
var focus: Vector2 = Vector2.ZERO


class MotionTrack:
	var node: Node2D
	var before: Vector2
	var now: Vector2
	var frame: int = -1
	var slide: Vector2


func setup(level: CanvasItem, player: Node2D) -> void:
	process_physics_priority = 100
	var angle: float = deg_to_rad(Balance.TILT_PITCH_DEG)
	_up = Vector3(0.0, cos(angle), -sin(angle))
	_normal = Vector3(0.0, sin(angle), cos(angle))
	_cast = Vector3(Balance.TILT_SHADOW_DIR.x, 0.0, Balance.TILT_SHADOW_DIR.y)
	_level = level
	_player = player
	_ground = level.get_node_or_null(^"Ground")
	for child: Node in level.get_children():
		_walk(child)
	get_tree().node_added.connect(_on_node_added)


func _process(_delta: float) -> void:
	if _behind != (TiltIntro.active != null):
		_behind = not _behind
		for entry: TiltEntry in _entries.values():
			entry.fresh = true
	var view: Rect2 = Rect2(focus + Vector2(0.0, Balance.TILT_FX_SHIFT) - Balance.TILT_FX_SPAN * 0.5, Balance.TILT_FX_SPAN)
	var label_view: Rect2 = view.grow(Balance.TILT_LABEL_CULL_MARGIN)
	for id: int in _entries:
		var entry: TiltEntry = _entries[id]
		if entry.replaced:
			_drop(id)
			continue
		if entry.sprite != null:
			var sprite: Sprite2D = entry.sprite
			if sprite.has_meta(ActorBody.SKIP):
				_drop(id)
				continue
			if sprite.texture == null:
				_show(entry, false)
				continue
			_show(entry, view.has_point(sprite.global_position) and sprite.is_visible_in_tree())
			if entry.shown:
				_sync_sprite(entry)
		else:
			_show(entry, label_view.has_point(entry.node.global_position) and entry.node.is_visible_in_tree())
			if entry.shown:
				_sync_label(entry)


func _show(entry: TiltEntry, on: bool) -> void:
	if entry.shown == on:
		return
	entry.shown = on
	entry.fresh = true
	entry.copy.visible = on
	if entry.shadow != null:
		entry.shadow.visible = on and entry.casts


func _physics_process(_delta: float) -> void:
	for id: int in _tracks:
		var track: MotionTrack = _tracks[id]
		if not is_instance_valid(track.node) or not track.node.is_inside_tree():
			_expired.append(id)
			continue
		var now: Vector2 = track.node.global_position
		track.before = now if now.distance_to(track.now) > Balance.TILT_SNAP_DISTANCE else track.now
		track.now = now
		track.frame = -1
	for id: int in _expired:
		_tracks.erase(id)
	_expired.clear()


func drift(node: Node2D) -> Vector2:
	if not node is CollisionObject2D:
		return Vector2.ZERO
	var id: int = node.get_instance_id()
	var track: MotionTrack = _tracks.get(id)
	if track == null:
		track = MotionTrack.new()
		track.node = node
		track.before = node.global_position
		track.now = track.before
		_tracks[id] = track
		return Vector2.ZERO
	var frame: int = Engine.get_process_frames()
	if track.frame != frame:
		track.frame = frame
		var at: Vector2 = node.global_position
		track.slide = Vector2.ZERO if at.distance_to(track.now) > Balance.TILT_SNAP_DISTANCE else track.before.lerp(track.now, Engine.get_physics_interpolation_fraction()) - at
	return track.slide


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
	var entry: TiltEntry = TiltEntry.new()
	entry.node = item
	entry.age = _entries.size() % Balance.TILT_REFRESH_FRAMES
	if item is Label:
		var text: Label3D = Label3D.new()
		text.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		text.no_depth_test = true
		text.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		text.render_priority = 20
		text.outline_render_priority = 19
		entry.copy = text
		if item is DamageNumber:
			entry.backing = _make_backing()
			text.add_child(entry.backing)
	else:
		entry.sprite = item
		entry.body = _make_quad()
		entry.copy = entry.body
	entry.copy.visible = false
	if entry.copy.get_parent() == null:
		add_child(entry.copy)
	_entries[id] = entry
	item.tree_exited.connect(_on_item_exited.bind(id), CONNECT_ONE_SHOT)


func _make_backing() -> Sprite3D:
	var made: Sprite3D = Sprite3D.new()
	made.texture = DamageNumber.BURST
	made.hframes = Balance.DMG_NUMBER_BURST_GRID.x
	made.vframes = Balance.DMG_NUMBER_BURST_GRID.y
	made.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	made.no_depth_test = true
	made.render_priority = Balance.DMG_NUMBER_BURST_PRIORITY
	made.visible = false
	return made


func _on_item_exited(id: int) -> void:
	if _entries.has(id):
		_drop(id)


func _drop(id: int) -> void:
	var entry: TiltEntry = _entries[id]
	entry.copy.queue_free()
	if entry.shadow != null:
		entry.shadow.queue_free()
	_entries.erase(id)


func _make_quad() -> MeshInstance3D:
	var made: MeshInstance3D = MeshInstance3D.new()
	made.mesh = _quad
	made.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(made)
	return made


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


func _foot_of(entry: TiltEntry) -> float:
	if entry.sprite.has_meta(ActorBody.FOOT):
		return float(entry.sprite.get_meta(ActorBody.FOOT)) * absf(entry.root.global_scale.y)
	if entry.root is XpPickup:
		return Balance.TILT_PICKUP_FOOT
	if entry.shade != null:
		return (entry.shade.position.y + entry.shade.scale.x * 64.0 / Balance.HD_SHADOW_WIDTH * 0.04) * absf(entry.root.global_scale.y)
	var height: float = entry.cell.y * absf(entry.sprite.global_scale.y)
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


func _tint_of_entry(entry: TiltEntry) -> Color:
	var tint: Color = entry.sprite.self_modulate
	var nodes: Array = entry.tint_nodes
	if nodes.is_empty():
		var at: Node = entry.sprite
		while at != _level and at is CanvasItem:
			var part: CanvasItem = at
			nodes.append(part)
			at = at.get_parent()
	for part: CanvasItem in nodes:
		tint *= part.modulate
	return tint


func _sync_sprite(entry: TiltEntry) -> void:
	var sprite: Sprite2D = entry.sprite
	if entry.root == null or not is_instance_valid(entry.root):
		_settle(entry)
	if entry.replaced:
		_show(entry, false)
		return
	entry.age += 1
	var refresh: bool = entry.fresh
	if not refresh and entry.age >= Balance.TILT_REFRESH_FRAMES:
		entry.age = 0
		refresh = true
	var changed: bool = entry.fresh
	var old_casts: bool = entry.casts
	var old_foot: float = entry.foot
	var old_order: float = entry.order
	var swapped: bool = sprite.texture != entry.texture
	if swapped or sprite.region_rect != entry.region:
		entry.texture = sprite.texture
		entry.region = sprite.region_rect
		entry.plain = TiltSprite.plain(sprite.texture)
		entry.cell = sprite.region_rect.size if sprite.region_enabled else Vector2(float(entry.plain.get_width()) / sprite.hframes, float(entry.plain.get_height()) / sprite.vframes)
		changed = true
		entry.place_valid = false
		entry.mid = sprite.offset + (Vector2.ZERO if sprite.centered else entry.cell * 0.5)
		refresh = refresh or swapped or entry.shade == null
	if refresh:
		entry.shade = entry.root.get_node_or_null(^"HdShadow")
		entry.foot = 0.0 if entry.flat else _foot_of(entry)
		entry.casts = not entry.flat and not entry.added and _casts(sprite, entry.root, entry.cell)
		entry.flash_source = sprite.material if sprite.material is ShaderMaterial and sprite.material.shader == HitFlashComponent.FLASH_SHADER else null
		if entry.hero and not entry.flat:
			entry.order = _order_of(sprite, entry.root) * Balance.TILT_PART_DEPTH
		changed = changed or old_casts != entry.casts or old_foot != entry.foot or old_order != entry.order or sprite.flip_v != entry.flip_v
		entry.flip_v = sprite.flip_v
	var tint: Color = _tint_of_entry(entry)
	if not entry.hero and not entry.added and not entry.bright:
		tint *= Balance.TILT_ENTITY_TINT
	var shape: Transform2D = sprite.global_transform
	if entry.shrink != 1.0:
		shape = Transform2D(shape.x * entry.shrink, shape.y * entry.shrink, shape.origin)
	var slide: Vector2 = drift(entry.root)
	if sprite.frame != entry.frame or sprite.flip_h != entry.flip or tint != entry.tint:
		entry.frame = sprite.frame
		entry.flip = sprite.flip_h
		entry.tint = tint
		changed = true
	_dress(entry, refresh)
	if not changed and shape == entry.shape and slide == entry.slide:
		return
	entry.shape = shape
	entry.slide = slide
	entry.fresh = false
	var anchor: Vector2 = shape.origin
	var up: Vector3 = Vector3(0.0, 0.0, -1.0)
	var normal: Vector3 = Vector3.UP
	var lift: float = Balance.TILT_GROUND_FX_HEIGHT
	var order: float = 0.0
	if not entry.flat:
		up = _up
		normal = _normal
		anchor = entry.root.global_position + Vector2(0.0, entry.foot)
		lift = 0.0
		order = entry.order
	var push: Vector3 = TiltSprite.ground_point(slide)
	var copy: MeshInstance3D = entry.body
	if changed:
		var on_top: bool = (entry.hero or entry.top) and not _behind
		var shader: Shader = SHADER_TOP if on_top else (SHADER_ADD if entry.added else SHADER_CUT)
		entry.uv_rect = _frame_uv(sprite, entry)
		_fill(copy, entry, shader, tint)
		var sorting: float = (Balance.TILT_RING_SORTING if entry.flat else order * Balance.TILT_SORT_STEP) if on_top else 0.0
		if entry.top:
			sorting += Balance.TILT_TOP_SORTING
		if copy.sorting_offset != sorting:
			copy.sorting_offset = sorting
	if entry.casts and entry.shadow == null:
		entry.shadow = _make_quad()
		entry.shadow.visible = false
		changed = true
	if entry.shadow != null:
		var shadow: MeshInstance3D = entry.shadow
		if shadow.visible != entry.casts:
			shadow.visible = entry.casts
		if changed and entry.casts:
			_fill(shadow, entry, SHADER_SOFT, Color(0.0, 0.0, 0.0, Balance.TILT_SHADOW_COLOR.a * tint.a))
	_place(entry, shape, anchor, up, normal * (lift + order) * Balance.TILT_UNIT, push)


func _settle(entry: TiltEntry) -> void:
	var sprite: Sprite2D = entry.sprite
	entry.place_valid = false
	entry.root = _root_of(sprite)
	entry.tint_nodes.clear()
	var tint_at: Node = sprite
	while tint_at != _level and tint_at is CanvasItem:
		entry.tint_nodes.append(tint_at)
		tint_at = tint_at.get_parent()
	entry.mid = sprite.offset + (Vector2.ZERO if sprite.centered else entry.cell * 0.5)
	entry.replaced = TiltStandins.replaces(entry.root, sprite)
	entry.flat = _lies_flat(sprite, entry.root)
	entry.hero = entry.root == _player and (not entry.flat or sprite.name == &"HeroRing")
	entry.added = sprite.material is CanvasItemMaterial and sprite.material.blend_mode == CanvasItemMaterial.BLEND_MODE_ADD
	entry.bright = sprite.has_meta(BRIGHT)
	entry.top = sprite.has_meta(TOP)
	entry.shrink = 1.0
	if entry.added and not entry.hero and sprite.texture != null:
		var reach: float = float(sprite.texture.get_width()) * absf(sprite.global_scale.x)
		if reach > Balance.TILT_GLOW_MAX:
			entry.flat = true
			entry.shrink = Balance.TILT_GLOW_MAX / reach
	if not entry.flat:
		entry.order = _order_of(sprite, entry.root) * Balance.TILT_PART_DEPTH
		if entry.added and not entry.hero:
			entry.order = -Balance.TILT_GLOW_BACK
	entry.fresh = true


func _casts(sprite: Sprite2D, root: Node2D, cell: Vector2) -> bool:
	if sprite.has_meta(&"tilt_stand"):
		return false
	if sprite.has_meta(ActorBody.FOOT):
		return true
	var body: Node = root.get_meta(ActorBody.BODY) if root.has_meta(ActorBody.BODY) else root.get_node_or_null(^"Sprite2D")
	if root.has_node(^"HdShadow"):
		return sprite == body or sprite == root
	return cell.y * absf(sprite.global_scale.y) >= Balance.TILT_BIG_SPRITE and (sprite == body or sprite == root)


func _frame_uv(sprite: Sprite2D, entry: TiltEntry) -> Vector4:
	var size: Vector2 = Vector2(entry.plain.get_size())
	var from: Vector2 = sprite.region_rect.position if sprite.region_enabled else Vector2(sprite.frame_coords) * entry.cell
	var span: Vector2 = entry.cell
	if sprite.flip_h:
		from.x += span.x
		span.x = -span.x
	if sprite.flip_v:
		from.y += span.y
		span.y = -span.y
	return Vector4(from.x / size.x, from.y / size.y, span.x / size.x, span.y / size.y)


func _fill(copy: MeshInstance3D, entry: TiltEntry, shader: Shader, tint: Color) -> void:
	var material: ShaderMaterial = _material(entry.plain, shader)
	if copy.material_override != material:
		copy.material_override = material
	copy.set_instance_shader_parameter(&"uv_rect", entry.uv_rect)
	copy.set_instance_shader_parameter(&"tint", Vector4(tint.r, tint.g, tint.b, tint.a))


func _place(entry: TiltEntry, shape: Transform2D, anchor: Vector2, up: Vector3, lift: Vector3, push: Vector3) -> void:
	var key: Vector4 = Vector4(shape.x.x, shape.x.y, shape.y.x, shape.y.y)
	if not entry.place_valid or entry.place_key != key:
		entry.place_valid = true
		entry.place_key = key
		var bx: Vector3 = Vector3.RIGHT * shape.x.x - up * shape.x.y
		var by: Vector3 = up * shape.y.y - Vector3.RIGHT * shape.y.x
		entry.place_offset = bx * entry.mid.x - by * entry.mid.y
		entry.place_basis = Basis(bx * entry.cell.x * Balance.TILT_UNIT, by * entry.cell.y * Balance.TILT_UNIT, bx.cross(by).normalized())
	# The original shadow shares the body's basis and pivot, only the projection differs.
	var away: Vector2 = shape.origin - anchor
	var ground: Vector3 = TiltSprite.ground_point(anchor)
	var origin: Vector3 = ground + (Vector3.RIGHT * away.x - up * away.y + entry.place_offset) * Balance.TILT_UNIT
	entry.body.transform = Transform3D(entry.place_basis, origin + (lift + push))
	if entry.casts:
		var shadow: Vector3 = ground + (Vector3.RIGHT * away.x - _cast * away.y + entry.place_offset) * Balance.TILT_UNIT
		entry.shadow.transform = Transform3D(entry.place_basis, shadow + (Vector3.UP * Balance.TILT_GROUND_FX_HEIGHT * Balance.TILT_UNIT + push))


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


func _dress(entry: TiltEntry, refresh: bool) -> void:
	var source: ShaderMaterial = entry.flash_source
	if source == null:
		var gem: bool = entry.root is XpPickup and not entry.added
		if refresh and (gem or not entry.look.is_empty()):
			_apply_look(entry, [Vector4.ZERO, PICKUP_OUTLINE if gem else Vector4.ZERO, Vector4(0.0, 1.0, 1.0, 0.0)])
		return
	var amount: Variant = source.get_shader_parameter(&"amount")
	var flash: Vector4 = Vector4.ZERO
	if amount != null and amount > 0.0:
		var color: Color = source.get_shader_parameter(&"flash_color")
		flash = Vector4(color.r, color.g, color.b, amount)
	if not refresh and flash == entry.flash:
		return
	entry.flash = flash
	var rim: Variant = source.get_shader_parameter(&"outline_color")
	var outline: Color = rim if rim != null else Color(0.0, 0.0, 0.0, 0.0)
	var hue: Variant = entry.sprite.get_instance_shader_parameter(&"hue_shift")
	var saturation: Variant = entry.sprite.get_instance_shader_parameter(&"sat_mul")
	var value: Variant = entry.sprite.get_instance_shader_parameter(&"val_mul")
	var volume: Variant = source.get_shader_parameter(&"volume")
	var variant: Vector4 = Vector4(hue if hue != null else 0.0, saturation if saturation != null else 1.0, value if value != null else 1.0, volume if volume != null else 0.0)
	_apply_look(entry, [flash, Vector4(outline.r, outline.g, outline.b, outline.a), variant])


func _apply_look(entry: TiltEntry, look: Array) -> void:
	if entry.look == look:
		return
	entry.look = look
	entry.body.set_instance_shader_parameter(&"flash", look[0])
	entry.body.set_instance_shader_parameter(&"outline", look[1])
	entry.body.set_instance_shader_parameter(&"variant", look[2])


func _sync_backing(entry: TiltEntry, pixel: float, alpha: float) -> void:
	var number: DamageNumber = entry.node
	entry.backing.visible = number.is_crit()
	entry.backing.frame = number.backdrop
	entry.backing.pixel_size = pixel * number.size.y * Balance.DMG_NUMBER_BURST_HEIGHT * Balance.DMG_NUMBER_BURST_GRID.y / DamageNumber.BURST.get_height()
	entry.backing.modulate = Color(1.0, 1.0, 1.0, alpha * Balance.DMG_NUMBER_BURST_ALPHA)


func _sync_label(entry: TiltEntry) -> void:
	var label: Label = entry.node
	var copy: Label3D = entry.copy
	var tint: Color = _tint_of(label)
	var shape: Transform2D = label.get_global_transform()
	var middle: Vector2 = shape * (label.size * 0.5)
	if entry.fresh or copy.text != label.text:
		entry.fresh = false
		copy.text = label.text
		copy.font = label.get_theme_font(&"font")
		copy.font_size = label.get_theme_font_size(&"font_size")
		var outline: int = label.get_theme_constant(&"outline_size")
		copy.outline_size = maxi(outline, 2)
		entry.flash_source = null
		entry.look = [label.get_theme_color(&"font_color"), label.get_theme_color(&"font_outline_color") if outline > 0 else Color.BLACK]
	tint.a = snappedf(tint.a, Balance.TILT_LABEL_ALPHA_STEP)
	copy.modulate = entry.look[0] * tint
	var edge: Color = entry.look[1]
	copy.outline_modulate = Color(edge, tint.a * (Balance.DMG_NUMBER_EDGE_FADE if label is DamageNumber else 1.0))
	copy.pixel_size = Balance.TILT_UNIT * snappedf(absf(shape.get_scale().y), Balance.TILT_LABEL_SIZE_STEP)
	var rise: Vector3 = _up * Balance.TILT_AIR_FOOT * Balance.TILT_UNIT
	copy.position = TiltSprite.ground_point(middle + Vector2(0.0, Balance.TILT_AIR_FOOT)) + rise
	if entry.backing != null:
		_sync_backing(entry, copy.pixel_size, tint.a)
