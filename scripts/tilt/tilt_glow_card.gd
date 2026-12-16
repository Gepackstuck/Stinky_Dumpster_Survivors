extends RefCounted

var _card: MultiMesh = null
var _index: int = 0
var _basis: Basis = Basis.IDENTITY
var _origin: Vector3 = Vector3.ZERO
var _color: Color = Color.WHITE
var _shown: bool = true


func setup(card: MultiMesh, index: int, origin: Vector3, basis: Basis, color: Color) -> void:
	_card = card
	_index = index
	_origin = origin
	_basis = basis
	_color = color
	_push_transform()
	_push_color()


var position: Vector3:
	get:
		return _origin
	set(value):
		if _origin == value:
			return
		_origin = value
		_push_transform()


var visible: bool:
	get:
		return _shown
	set(value):
		if _shown == value:
			return
		_shown = value
		_push_color()


func set_tint(color: Color) -> void:
	_color = color
	_push_color()


func _push_transform() -> void:
	if _card != null:
		_card.set_instance_transform(_index, Transform3D(_basis, _origin))


func _push_color() -> void:
	if _card == null:
		return
	var written: Color = _color if _shown else Color(_color.r, _color.g, _color.b, 0.0)
	_card.set_instance_custom_data(_index, written)
