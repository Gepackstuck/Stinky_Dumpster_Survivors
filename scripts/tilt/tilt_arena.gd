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
			for made: TiltSprite in entry["copies"]:
				made.free_parts()
			_live.remove_at(i)
			continue
		var source: Sprite2D = entry["source"]
		if source.region_rect != entry["region"] or source.global_position != entry["at"]:
			_copy_upright(entry)
	for entry: Dictionary in _tall:
		var prop: Node2D = entry["holder"]
		var made: TiltSprite = entry["copy"]
		made.body.modulate.a = prop.modulate.a
		made.shadow.modulate.a = Balance.TILT_SHADOW_COLOR.a * prop.modulate.a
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
	var made: TiltSprite = TiltSprite.standing(self)
	var height: float = float(sprite.texture.get_height()) * absf(sprite.global_scale.y)
	made.copy(sprite, holder.global_position, height * 0.5, holder.modulate)
	if height >= Balance.HD_PROPS_FADE_MIN_H:
		made.let_fade()
		_tall.append({"holder": holder, "copy": made})
	if lamp != null:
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
		var copies: Array[TiltSprite] = []
		var source: Sprite2D = info["sprite"]
		if info["shape"] == &"wall":
			copies.append(TiltSprite.wall(self, info["yaw"], 0.0))
		else:
			var made: TiltSprite = TiltSprite.standing(self)
			if source.global_position.y > Balance.ARENA_SIZE:
				made.let_fade()
			copies.append(made)
		var entry: Dictionary = {"source": source, "copies": copies, "wall": info["shape"] == &"wall", "fence": info.get("fence", false), "region": Rect2(), "at": Vector2.INF, "alpha": 1.0}
		_copy_upright(entry)
		_live.append(entry)
		if not entry["wall"] and source.global_position.y > Balance.ARENA_SIZE:
			_front.append(entry)


func _copy_upright(entry: Dictionary) -> void:
	var source: Sprite2D = entry["source"]
	var height: float = _cell(source).y * absf(source.global_scale.y)
	var sole: Vector2 = source.global_position
	var foot: float = height * 0.5
	if not entry["wall"]:
		var half: float = _cell(source).x * absf(source.global_scale.x) * 0.5
		if sole.x < 0.0 and sole.y > 0.0 and sole.y < Balance.ARENA_SIZE:
			sole.x = minf(sole.x, -half)
		elif sole.x > Balance.ARENA_SIZE and sole.y > 0.0 and sole.y < Balance.ARENA_SIZE:
			sole.x = maxf(sole.x, Balance.ARENA_SIZE + half)
		sole.y += foot
	var tint: Color = source.modulate * Color(1.0, 1.0, 1.0, entry["alpha"])
	if not entry["wall"]:
		tint *= Balance.TILT_OUTSKIRTS_TINT
	for made: TiltSprite in entry["copies"]:
		made.copy(source, sole, foot, tint)
		if entry["fence"]:
			made.dress(FENCE, Rect2(source.region_rect.position.x, 0.0, source.region_rect.size.x, FENCE.get_height()), absf(source.global_scale.x))
	entry["region"] = source.region_rect
	entry["at"] = source.global_position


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
