class_name TiltFloor
extends SubViewport

const WORLD_BIT: int = 1 << 18
const FLOOR_BIT: int = 1 << 19
const GROUND_BIT: int = 1 << 17
const AIR_BIT: int = 1 << 16
const ALL_BITS: int = WORLD_BIT | FLOOR_BIT | GROUND_BIT | AIR_BIT

var _left: float = 0.0
var _born: int = 0


func setup(level: CanvasItem, ground: CanvasItem, border: ArenaBorder, graffiti: Array[CanvasItem]) -> void:
	var margin: float = Balance.ARENA_BORDER_THICKNESS
	var span: float = Balance.ARENA_SIZE + margin * 2.0
	size = Vector2i.ONE * int(span * Balance.TILT_FLOOR_SCALE)
	world_2d = level.get_viewport().find_world_2d()
	canvas_cull_mask = FLOOR_BIT
	canvas_transform = Transform2D.IDENTITY.scaled(Vector2.ONE * Balance.TILT_FLOOR_SCALE).translated_local(Vector2.ONE * margin)
	level.visibility_layer = ALL_BITS
	_born = Engine.get_process_frames()
	refresh()
	_mark(border)
	for item: CanvasItem in border.floor_items:
		_mark(item)
	_mark_deep(ground)
	for item: CanvasItem in graffiti:
		_mark_deep(item)
	EventBus.wave_started.connect(_on_wave)
	EventBus.wave_ended.connect(_on_wave)
	EventBus.bin_destroyed.connect(_on_bin)


func refresh() -> void:
	_left = Balance.TILT_FLOOR_SETTLE_SEC
	render_target_update_mode = SubViewport.UPDATE_ALWAYS


func _on_wave(_wave: int) -> void:
	refresh()


func _on_bin(_at: Vector2) -> void:
	refresh()


func _process(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	if _left <= 0.0:
		render_target_update_mode = SubViewport.UPDATE_ONCE


func _mark(item: CanvasItem) -> void:
	item.visibility_layer = FLOOR_BIT
	item.light_mask = 0


func _mark_deep(node: Node) -> void:
	if node is CanvasItem:
		var item: CanvasItem = node
		_mark(item)
	for child: Node in node.get_children():
		_mark_deep(child)
	if not node.child_entered_tree.is_connected(_on_late_child):
		node.child_entered_tree.connect(_on_late_child)


func _on_late_child(node: Node) -> void:
	if Engine.get_process_frames() <= _born + 2:
		_mark_deep(node)
