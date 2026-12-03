class_name IconSpin
extends Node

const HOOKED: StringName = &"icon_spin"

var _focused: Dictionary = {}
var _swapped: Dictionary = {}
var _clock: float = 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().node_added.connect(_hook)


func _hook(node: Node) -> void:
	if node is Control and not node.has_meta(HOOKED):
		node.set_meta(HOOKED, true)
		var control: Control = node
		control.focus_entered.connect(_enter.bind(control))


func _enter(control: Control) -> void:
	_focused[control.get_instance_id()] = control
	_clock = 0.0


func _process(delta: float) -> void:
	_clock += delta
	for id: int in _focused.keys():
		if not is_instance_valid(_focused[id]) or not _focused[id].has_focus():
			_release(id)
			_focused.erase(id)
			continue
		var control: Control = _focused[id]
		if not _swapped.has(id):
			_swapped[id] = {}
		_spin(_swapped[id], control)
		for child: Node in control.find_children("*", "TextureRect", true, false):
			var rect: TextureRect = child
			_spin(_swapped[id], rect)


func _spin(record: Dictionary, holder: Control) -> void:
	var slot: StringName = &"icon" if holder is Button else &"texture"
	if not holder is Button and not holder is TextureRect:
		return
	var texture: Texture2D = holder.get(slot)
	if not texture is AtlasTexture or not texture.has_meta(IconBook.NAMED):
		return
	var atlas: AtlasTexture = texture
	if not atlas.has_meta(IconBook.LIVE):
		var made: AtlasTexture = IconBook.live(atlas)
		record[holder.get_instance_id()] = [holder, slot, atlas, made]
		holder.set(slot, made)
		atlas = made
	IconBook.turn(atlas, int(_clock * Balance.ICON_TURN_FPS))


func _release(id: int) -> void:
	for entry: Array in _swapped.get(id, {}).values():
		if is_instance_valid(entry[0]) and entry[0].get(entry[1]) == entry[3]:
			entry[0].set(entry[1], entry[2])
	_swapped.erase(id)
