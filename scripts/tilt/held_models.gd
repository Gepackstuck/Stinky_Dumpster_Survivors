class_name HeldModels
extends RefCounted

const AURA: Array[StringName] = [&"sock", &"rotten_cheese"]
const MELEE: Array[StringName] = [&"mop", &"frying_pan", &"rolling_pin", &"plunger", &"shiv", &"shovel"]

var _stage: ActorStage
var _per_unit: float
var _props: Dictionary = {}
var _clock: float = 0.0


func _init(stage: ActorStage, page: Dictionary) -> void:
	_stage = stage
	_per_unit = float(page["ppu"]) * float(page["world"])


func sync(delta: float, player: Node2D, foot: float, shown: bool) -> void:
	_clock += delta
	var seen: Dictionary = {}
	for node: Node in player.get_tree().get_nodes_in_group(&"weapon_nodes"):
		if node.is_queued_for_deletion() or node.get_parent() != player:
			continue
		for child: Node in node.get_children():
			if child is HeldWeapon:
				var held: HeldWeapon = child
				var key: int = held.get_instance_id()
				seen[key] = true
				if not _props.has(key):
					_props[key] = _build(held)
				if _props[key] != null:
					_place(_props[key], held, foot, shown)
	for key: int in _props.keys():
		if not seen.has(key):
			if _props[key] != null:
				_props[key].queue_free()
			_props.erase(key)


func _build(held: HeldWeapon) -> Node3D:
	var prop: Node3D = PropBook.make(StringName("held_%s" % held.weapon_id()))
	if prop == null:
		return null
	_stage.add_child(prop)
	var rim: Color = OutlineFx.TIER_COLORS[clampi(held.tier() - 1, 0, OutlineFx.TIER_COLORS.size() - 1)]
	for skin: MeshInstance3D in prop.skins:
		skin.set_instance_shader_parameter(&"rim", rim)
	return prop


func _place(prop: Node3D, held: HeldWeapon, foot: float, shown: bool) -> void:
	prop.visible = shown
	var id: StringName = held.weapon_id()
	var aim: Vector2 = held.facing()
	var kick: float = held.kick()
	var offset: Vector2 = held.ground_offset()
	var grow: float = 1.0
	var tip: float = 0.0
	if id in AURA:
		grow = 1.0 + 0.4 * kick
	elif id in MELEE:
		offset += aim * Balance.HELD_MODEL_LUNGE * sin(kick * PI)
	else:
		tip = -kick * kick * Balance.HELD_MODEL_KICK
	var angle: float = deg_to_rad(Balance.TILT_PITCH_DEG)
	var height: float = (Balance.TILT_AIR_FOOT - (Balance.TILT_AIR_FOOT - foot) * sin(angle)) / cos(angle)
	prop.position = Vector3(offset.x, height, offset.y) / _per_unit
	prop.basis = Basis(Vector3.UP, atan2(aim.x, aim.y)) * Basis(Vector3.RIGHT, tip) * Basis.from_scale(Vector3.ONE * grow * Balance.HELD_MODEL_LENGTH / _per_unit)
	prop.tick(_clock)
