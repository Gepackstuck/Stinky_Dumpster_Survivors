class_name DeathBurst
extends Node2D

static var _alive: int = 0

var _big: bool = false
var _radius: float = 0.0
var _life: float = 0.0
var _time: float = 0.0
var _needles: Array[Vector3] = []
var _chunks: Array[Vector4] = []


static func spawn(tree: SceneTree, at: Vector2, big: bool = false) -> void:
	if Settings.impact <= 0 or (_alive >= Balance.DEATH_BURST_LIMIT and not big):
		return
	var made: DeathBurst = DeathBurst.new()
	made._big = big
	made.z_index = 22
	tree.current_scene.add_child(made)
	made.global_position = at


func _ready() -> void:
	_alive += 1
	var grow: float = Balance.DEATH_BURST_BIG_SCALE if _big else 1.0
	_radius = Balance.DEATH_BURST_RADIUS * grow
	_life = Balance.DEATH_BURST_BIG_SEC if _big else Balance.DEATH_BURST_SEC
	var more: int = 2 if _big else 1
	var needles: int = Balance.DEATH_BURST_NEEDLES * more
	for i: int in needles:
		_needles.append(Vector3(TAU * (i + randf_range(-0.35, 0.35)) / needles, randf_range(0.65, 1.15), randf_range(0.8, 1.3) * grow))
	for i: int in Balance.DEATH_BURST_CHUNKS * more:
		_chunks.append(Vector4(randf() * TAU, randf_range(0.25, 1.0), randf_range(2.4, 4.4) * grow, randf() * TAU))


func _exit_tree() -> void:
	_alive -= 1


func _process(delta: float) -> void:
	_time += delta
	if _time >= _life:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var share: float = clampf(_time / _life, 0.0, 1.0)
	var out: float = 1.0 - pow(1.0 - share, 3.0)
	var fade: float = 1.0 - share * share
	for chunk: Vector4 in _chunks:
		var at: Vector2 = Vector2.from_angle(chunk.x) * _radius * chunk.y * (0.2 + 0.8 * out)
		var size: float = chunk.z * (1.0 - 0.55 * share)
		var corner: Vector2 = Vector2.from_angle(chunk.w + share * 3.0) * size
		draw_colored_polygon(PackedVector2Array([at + corner, at + corner.orthogonal() * 0.7, at - corner * 0.9, at - corner.orthogonal()]), Color(Balance.DEATH_CHUNK_COLOR, fade))
	for needle: Vector3 in _needles:
		var way: Vector2 = Vector2.from_angle(needle.x)
		var reach: float = _radius * needle.y
		var tip: Vector2 = way * reach * (0.55 + 0.9 * out)
		var tail: Vector2 = way * reach * (0.05 + 0.8 * out * out)
		var middle: Vector2 = tail.lerp(tip, 0.4)
		var side: Vector2 = way.orthogonal() * needle.z * (1.0 - share) * 2.2
		if tip.distance_squared_to(tail) < 1.0 or side.length_squared() < 0.01:
			continue
		draw_colored_polygon(PackedVector2Array([tail, middle + side, tip, middle - side]), Color(1.0, 1.0, 1.0, fade))
	if share < Balance.DEATH_BURST_CORE_SHARE:
		draw_circle(Vector2.ZERO, _radius * 0.3 * (1.0 - share / Balance.DEATH_BURST_CORE_SHARE) + 0.5, Color(1.0, 1.0, 1.0, 1.0))
