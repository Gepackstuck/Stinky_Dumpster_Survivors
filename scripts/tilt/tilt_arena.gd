class_name TiltArena
extends Node3D

const FENCE: Texture2D = preload("res://assets/hd/sprites/arena_fence.png")

var _border: ArenaBorder
var _player: Node2D
var _taken: int = 0
var _live: Array[Dictionary] = []
var _front: Array[Dictionary] = []
var _tall: Array[Dictionary] = []
var _lamps: Array[Dictionary] = []


func setup(props: ArenaProps, border: ArenaBorder, player: Node2D) -> void:
	_border = border
	_player = player
	for child: Node in props.get_children():
		if child is Node2D:
			var holder: Node2D = child
			_add_prop(holder)
	_take_uprights()


func _process(delta: float) -> void:
	_take_uprights()
	for i: int in range(_live.size() - 1, -1, -1):
		var entry: Dictionary = _live[i]
		if not is_instance_valid(entry["source"]):
			if entry["fence"]:
				entry["plane"].free_parts()
			else:
				entry["solid"].free_parts()
			_live.remove_at(i)
			continue
		var source: Sprite2D = entry["source"]
		if source.region_rect != entry["region"] or source.global_position != entry["at"]:
			_copy_upright(entry)
	for entry: Dictionary in _tall:
		var prop: Node2D = entry["holder"]
		if prop.modulate.a != entry["alpha"]:
			entry["alpha"] = prop.modulate.a
			var made: TiltSolid = entry["copy"]
			made.paint(Color(Balance.TILT_SOLID_TINT, prop.modulate.a))
	for entry: Dictionary in _lamps:
		var source_light: PointLight2D = entry["source"]
		var light: OmniLight3D = entry["light"]
		light.visible = source_light.visible
		light.light_energy = source_light.energy * Balance.TILT_LAMP_ENERGY
	_fade_front(delta)


func _add_prop(holder: Node2D) -> void:
	var sprite: Sprite2D = null
	var lamp: PointLight2D = null
	for part: Node in holder.get_children():
		if part is PointLight2D:
			lamp = part
		elif part is Sprite2D and part.name != &"HdShadow":
			sprite = part
	if sprite == null:
		return
	var name: String = sprite.texture.resource_path.get_file().get_basename()
	var world_w: float = float(sprite.texture.get_width()) * absf(sprite.global_scale.x)
	if lamp == null and TiltSolid.swappable(name) and randf() < Balance.TILT_NEW_SHARE:
		var at: Vector2 = holder.global_position
		var edge: bool = minf(minf(at.x, Balance.ARENA_SIZE - at.x), minf(at.y, Balance.ARENA_SIZE - at.y)) < Balance.TILT_NEW_EDGE_BAND
		var kinds: Array = TiltSolid.new_kinds(INF if edge else Balance.TILT_NEW_INNER_WIDTH)
		name = "%s_%d" % [kinds.pick_random(), randi() % 3]
		world_w = TiltSolid.model_width(name) * randf_range(Balance.TILT_NEW_SIZE.x, Balance.TILT_NEW_SIZE.y)
	var made: TiltSolid = TiltSolid.prop(self, name, holder.global_position, world_w, sprite.flip_h, Color(Balance.TILT_SOLID_TINT, 1.0))
	if float(sprite.texture.get_height()) * absf(sprite.global_scale.y) >= Balance.HD_PROPS_FADE_MIN_H:
		_tall.append({"holder": holder, "copy": made, "alpha": 1.0})
	if lamp != null and not TiltSolid.burns(name):
		var light: OmniLight3D = OmniLight3D.new()
		light.light_color = lamp.color
		light.light_specular = 0.0
		light.omni_range = lamp.texture_scale * 128.0 * Balance.TILT_UNIT
		light.omni_attenuation = Balance.TILT_LIGHT_ATTENUATION
		light.position = TiltSprite.ground_point(holder.global_position) + Vector3(0.0, maxf(-lamp.position.y, Balance.TILT_LIGHT_MIN_HEIGHT) * Balance.TILT_UNIT, 0.0)
		add_child(light)
		_lamps.append({"source": lamp, "light": light})


func _take_uprights() -> void:
	while _taken < _border.uprights.size():
		var info: Dictionary = _border.uprights[_taken]
		_taken += 1
		if not is_instance_valid(info["sprite"]):
			continue
		var source: Sprite2D = info["sprite"]
		var wall: bool = info["shape"] == &"wall"
		var fence: bool = info.get("fence", false)
		var entry: Dictionary = {"source": source, "wall": wall, "fence": fence, "region": source.region_rect, "base": source.region_rect, "at": Vector2.INF, "alpha": 1.0}
		var region: Rect2 = source.region_rect if source.region_enabled else Rect2(Vector2.ZERO, source.texture.get_size())
		var size: float = absf(source.global_scale.x)
		if fence:
			entry["plane"] = TiltSprite.wall(self, info["yaw"], 0.0)
		elif wall:
			entry["solid"] = TiltSolid.slab(self, source.texture, region, source.global_position, size, Balance.TILT_CAR_DEPTH, info["yaw"], source.flip_h, Color.WHITE)
		else:
			var depth: float = clampf(region.size.x * size * Balance.TILT_BORDER_DEPTH_SHARE, Balance.TILT_BORDER_DEPTH.x, Balance.TILT_BORDER_DEPTH.y)
			var yaw: float = deg_to_rad(float(absi(hash(Vector2i(source.global_position))) % 100) / 100.0 - 0.5) * Balance.TILT_PROP_YAW_DEG
			entry["solid"] = TiltSolid.slab(self, source.texture, region, _sole(source), size, depth, yaw, source.flip_h, Balance.TILT_OUTSKIRTS_TINT)
		_copy_upright(entry)
		_live.append(entry)
		if not wall and source.global_position.y > Balance.ARENA_SIZE:
			_front.append(entry)


func _sole(source: Sprite2D) -> Vector2:
	var cell: Vector2 = _cell(source) * absf(source.global_scale.x)
	var sole: Vector2 = source.global_position
	if sole.y > 0.0 and sole.y < Balance.ARENA_SIZE:
		if sole.x < 0.0:
			sole.x = minf(sole.x, -cell.x * 0.5)
		elif sole.x > Balance.ARENA_SIZE:
			sole.x = maxf(sole.x, Balance.ARENA_SIZE + cell.x * 0.5)
	sole.y += cell.y * 0.5
	return sole


func _copy_upright(entry: Dictionary) -> void:
	var source: Sprite2D = entry["source"]
	entry["region"] = source.region_rect
	entry["at"] = source.global_position
	if entry["fence"]:
		var plane: TiltSprite = entry["plane"]
		plane.copy(source, source.global_position, _cell(source).y * absf(source.global_scale.y) * 0.5, source.modulate)
		plane.dress(FENCE, Rect2(source.region_rect.position.x, 0.0, source.region_rect.size.x, FENCE.get_height()), absf(source.global_scale.x))
		return
	var solid: TiltSolid = entry["solid"]
	var base: Rect2 = entry["base"]
	solid.slide_frame((source.region_rect.position.x - base.position.x) / float(source.texture.get_width()))
	solid.move_to(source.global_position if entry["wall"] else _sole(source))
	solid.paint(source.modulate * Color(Color.WHITE if entry["wall"] else Balance.TILT_OUTSKIRTS_TINT, entry["alpha"]))


func _fade_front(delta: float) -> void:
	var hero: Vector2 = _player.global_position
	for entry: Dictionary in _front:
		if not is_instance_valid(entry["source"]):
			continue
		var source: Sprite2D = entry["source"]
		var cell: Vector2 = _cell(source) * absf(source.global_scale.x)
		var offset: Vector2 = hero - source.global_position - Vector2(0.0, cell.y * 0.5)
		var covered: bool = absf(offset.x) < cell.x * 0.5 and offset.y < 0.0 and offset.y > -cell.y - Balance.HD_PROPS_FADE_BELOW * 6.0
		var alpha: float = move_toward(entry["alpha"], Balance.TILT_FADE_ALPHA if covered else 1.0, delta * Balance.TILT_FADE_SPEED)
		if alpha != entry["alpha"]:
			entry["alpha"] = alpha
			_copy_upright(entry)


func _cell(source: Sprite2D) -> Vector2:
	if source.region_enabled:
		return source.region_rect.size
	return Vector2(float(source.texture.get_width()) / source.hframes, float(source.texture.get_height()) / source.vframes)
