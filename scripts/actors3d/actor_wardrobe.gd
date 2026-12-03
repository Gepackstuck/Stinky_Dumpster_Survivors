class_name ActorWardrobe
extends RefCounted

const MOUTH_ITEMS: Array[StringName] = [&"cigarette", &"gum", &"gold_tooth", &"dried_fish", &"combo_smoke"]

var _actor: Node3D
var _props: Array[Node3D] = []
var _hidden: Array[Node3D] = []
var _worn: Array[StringName] = [&"", &""]


func _init(actor: Node3D) -> void:
	_actor = actor


static func chosen() -> Array[StringName]:
	var found: Array[StringName] = [&"", &""]
	var newest: Array = GameState.items.keys()
	newest.reverse()
	for item_id: StringName in newest:
		var slot: StringName = ItemLibrary.slot(item_id)
		if GameState.items[item_id] <= 0 or not PropBook.has(item_id):
			continue
		if slot == &"head" and found[0] == &"":
			found[0] = item_id
		elif slot == &"face" and found[1] == &"":
			found[1] = item_id
	if found[0] == &"":
		var won: int = CharacterLibrary.trophy_rank(GameState.character)
		if won >= 0:
			found[0] = StringName("trophy_hat_%d" % won)
	return found


func wear(head_id: StringName, face_id: StringName) -> void:
	if _worn[0] == head_id and _worn[1] == face_id:
		return
	_worn = [head_id, face_id]
	for prop: Node3D in _props:
		prop.free()
	_props.clear()
	for part: Node3D in _hidden:
		part.visible = true
	_hidden.clear()
	var head: Node3D = _actor.get(&"_head") if _actor.get(&"_head") != null else _actor.get(&"_mass")
	if head == null:
		return
	var hat: Node3D = _actor.get(&"_hat") if _actor.get(&"_hat") != null else _actor.get(&"_beret")
	var removable: bool = hat != null and _actor.get(&"_hat_flies") != false
	var skull: AABB = _largest(head)
	if head_id != &"":
		var top: float = skull.end.y
		if hat != null and not removable:
			var hair: AABB = _largest(hat)
			top = maxf(top, hat.position.y + hair.end.y)
		var width: float = minf(skull.size.x, Balance.ACTOR_HEAD_MAX)
		var seat: Vector3 = Vector3(skull.get_center().x, top - width * Balance.ACTOR_HAT_SINK, skull.get_center().z)
		var holder: Node3D = head
		if removable:
			for child: Node in hat.get_children():
				if child is Node3D and child.visible:
					var part: Node3D = child
					part.visible = false
					_hidden.append(part)
			holder = hat
			seat = hat.transform.affine_inverse() * seat
		_attach(holder, head_id, seat, width * Balance.ACTOR_HAT_WIDTH)
	if face_id != &"":
		var eyes: Array = _actor.get(&"_eyes")
		var at: Vector3 = Vector3.ZERO
		var size: float = 0.0
		for entry: Dictionary in eyes:
			var open: Node3D = entry["open"]
			at += head.global_transform.affine_inverse() * open.global_position
			size = maxf(size, entry["size"])
		at /= maxi(eyes.size(), 1)
		var drop: float = size if face_id in MOUTH_ITEMS else 0.0
		_attach(head, face_id, Vector3(skull.get_center().x, at.y - drop, at.z + size * 0.3), minf(skull.size.x, Balance.ACTOR_HEAD_MAX) * Balance.ACTOR_FACE_WIDTH)


func _attach(holder: Node3D, id: StringName, at: Vector3, width: float) -> void:
	var prop: Node3D = PropBook.make(id)
	if prop == null:
		return
	holder.add_child(prop)
	prop.position = at
	prop.scale = Vector3.ONE * width
	_props.append(prop)


func _largest(under: Node3D) -> AABB:
	var best: AABB = AABB(Vector3(-0.25, 0.0, -0.25), Vector3(0.5, 0.45, 0.5))
	var volume: float = 0.0
	for child: Node in under.get_children():
		if child is MeshInstance3D:
			var mesh: MeshInstance3D = child
			var bounds: AABB = mesh.transform * mesh.mesh.get_aabb()
			if bounds.get_volume() > volume:
				volume = bounds.get_volume()
				best = bounds
	return best
