class_name TiltDressing
extends Node3D

var accents: Array[Dictionary] = []
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func setup(props: ArenaProps, lights: TiltLights) -> void:
	_rng.seed = hash(GameState.seed_word) if GameState.seed_word != "" else randi()
	_memorial()
	_scatter_new(props)
	_scatter_debris()
	_ring_torches()
	_ring_accents(lights)


func _memorial() -> void:
	var at: Vector2 = Graffiti.spot()
	if at == Vector2.INF:
		return
	TiltSolid.prop(self, Balance.GRAVE_MODEL, at + Balance.GRAVE_AT, Balance.GRAVE_WIDTH, false, Color(Balance.TILT_SOLID_TINT, 1.0))
	for index: int in Balance.GRAVE_CANDLES.size():
		var name: String = "candle_cluster_%d" % index
		TiltSolid.prop(self, name, at + Balance.GRAVE_CANDLES[index], TiltSolid.model_width(name) * Balance.GRAVE_CANDLE_SCALE, false, Color(Balance.TILT_SOLID_TINT, 1.0))
	var epitaph: TiltEpitaph = TiltEpitaph.new()
	add_child(epitaph)
	epitaph.setup(at + Balance.EPITAPH_AT, Graffiti.words(), Graffiti.ink())


func _scatter_new(props: ArenaProps) -> void:
	var taken: Array[Vector2] = []
	for child: Node in props.get_children():
		if child is Node2D:
			var holder: Node2D = child
			taken.append(holder.position)
	var arena: float = Balance.ARENA_SIZE
	var center: Vector2 = Vector2.ONE * arena * 0.5
	var placed: int = 0
	for attempt: int in Balance.TILT_NEW_EXTRA * 6:
		if placed >= Balance.TILT_NEW_EXTRA:
			break
		var at: Vector2 = Vector2(_rng.randf_range(14.0, arena - 14.0), _rng.randf_range(14.0, arena - 14.0))
		var edge: bool = minf(minf(at.x, arena - at.x), minf(at.y, arena - at.y)) < Balance.TILT_NEW_EDGE_BAND
		if not edge and (_rng.randf() < 0.5 or at.distance_to(center) < Balance.HD_PROPS_CLEAR_RADIUS):
			continue
		if Graffiti.keeps(at) or taken.any(func(other: Vector2) -> bool: return other.distance_to(at) < Balance.TILT_NEW_GAP):
			continue
		taken.append(at)
		placed += 1
		var kinds: Array = TiltSolid.new_kinds(INF if edge else Balance.TILT_NEW_INNER_WIDTH)
		var kind: String = kinds[_rng.randi() % kinds.size()]
		var name: String = "%s_%d" % [kind, _rng.randi() % 3]
		TiltSolid.prop(self, name, at, TiltSolid.model_width(name) * _rng.randf_range(Balance.TILT_NEW_SIZE.x, Balance.TILT_NEW_SIZE.y), _rng.randf() < 0.5, Color(Balance.TILT_SOLID_TINT, 1.0))


func _scatter_debris() -> void:
	var kinds: Array = TiltSolid.debris_kinds()
	var cell: float = Balance.TILT_DEBRIS_CELL
	var count: int = int(Balance.ARENA_SIZE / cell)
	for row: int in count:
		for column: int in count:
			if _rng.randf() > Balance.TILT_DEBRIS_FILL:
				continue
			var at: Vector2 = Vector2(column + _rng.randf(), row + _rng.randf()) * cell
			if Graffiti.keeps(at):
				continue
			var name: String = "%s_%d" % [kinds[_rng.randi() % kinds.size()], _rng.randi() % 3]
			TiltSolid.prop(self, name, at, TiltSolid.model_width(name) * _rng.randf_range(Balance.TILT_DEBRIS_SCALE.x, Balance.TILT_DEBRIS_SCALE.y), _rng.randf() < 0.5, Color(Balance.TILT_DEBRIS_TINT, 1.0), false)


func _ring_torches() -> void:
	var arena: float = Balance.ARENA_SIZE
	var step: float = Balance.TILT_TORCH_STEP
	for index: int in int(arena / step) + 1:
		for side: int in 4:
			var along: float = clampf(float(index) * step + _rng.randf_range(-step, step) * 0.2, 0.0, arena)
			var depth: float = _rng.randf_range(Balance.TILT_TORCH_DEPTH.x, Balance.TILT_TORCH_DEPTH.y)
			var at: Vector2 = [Vector2(along, -depth), Vector2(along, arena + depth), Vector2(-depth, along), Vector2(arena + depth, along)][side]
			var kind: String = "candle_cluster" if _rng.randf() < 0.45 else "tiki_torch"
			var name: String = "%s_%d" % [kind, _rng.randi() % 3]
			TiltSolid.prop(self, name, at, TiltSolid.model_width(name) * _rng.randf_range(1.0, 1.3), false, Color(Balance.TILT_SOLID_TINT, 1.0))


func _ring_accents(lights: TiltLights) -> void:
	var arena: float = Balance.ARENA_SIZE
	var step: float = Balance.TILT_ACCENT_STEP
	for index: int in int(arena / step) + 1:
		for side: int in 4:
			var along: float = float(index) * step + _rng.randf_range(-step, step) * 0.3
			var depth: float = _rng.randf_range(Balance.TILT_ACCENT_DEPTH.x, Balance.TILT_ACCENT_DEPTH.y)
			var at: Vector2 = [Vector2(along, -depth), Vector2(along, arena + depth), Vector2(-depth, along), Vector2(arena + depth, along)][side]
			accents.append({"light": lights.add_accent(at, Color.WHITE)})
