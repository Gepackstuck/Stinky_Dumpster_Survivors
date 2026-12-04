class_name Jelly
extends RefCounted

var offset: Vector2 = Vector2.ZERO

var _speed: Vector2 = Vector2.ZERO


func step(delta: float, goal: Vector2) -> Vector2:
	var left: float = minf(delta, Balance.JELLY_MAX_DELTA)
	while left > 0.0:
		var slice: float = minf(left, Balance.JELLY_SLICE)
		_speed += ((goal - offset) * Balance.JELLY_STIFFNESS - _speed * Balance.JELLY_DAMPING) * slice
		offset += _speed * slice
		left -= slice
	return offset
