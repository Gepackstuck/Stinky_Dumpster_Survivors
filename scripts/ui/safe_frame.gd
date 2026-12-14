class_name SafeFrame
extends RefCounted

static var _roots: Array[Control] = []
static var _connected: bool = false


static func rect(viewport: Viewport) -> Rect2:
	var size: Vector2 = viewport.get_visible_rect().size
	var safe: Vector2 = Balance.SAFE_BASE_SIZE
	return Rect2((size - safe) * 0.5, safe)


static func attach(root: Control) -> void:
	if _roots.has(root):
		return
	root.set_anchors_preset(Control.PRESET_TOP_LEFT)
	root.grow_horizontal = Control.GROW_DIRECTION_END
	root.grow_vertical = Control.GROW_DIRECTION_END
	apply(root)
	_roots.append(root)
	root.tree_exiting.connect(_detach.bind(root))
	if not _connected and root.is_inside_tree():
		root.get_viewport().size_changed.connect(_refresh_all)
		_connected = true


static func apply(root: Control) -> void:
	var r: Rect2 = rect(root.get_viewport())
	root.size = r.size
	root.position = r.position


static func _refresh_all() -> void:
	for root: Control in _roots:
		if root.is_inside_tree():
			apply(root)


static func _detach(root: Control) -> void:
	_roots.erase(root)
