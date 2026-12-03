extends "res://scripts/actors3d/companions/pet_ghost_drunk.gd"

const SCARF: Color = Color(0.86, 0.16, 0.62)
const SOLE: Color = Color(0.24, 0.12, 0.2)


func skin() -> Color:
	return Color(0.84, 0.66, 0.95)


func nose() -> Color:
	return Color(0.62, 0.42, 0.7)


func gear(hand: Node3D) -> void:
	ball(hand, SCARF.darkened(0.2), Vector3(0.02, 0.06, 0.04), Vector3(0.18, 0.4, 0.09))
	ball(hand, SOLE, Vector3(0.02, 0.2, 0.06), Vector3(0.2, 0.14, 0.12))
	ball(_head, SCARF, Vector3(0.0, 0.1, -0.08), Vector3(0.68, 0.6, 0.54), {"dots": 17.0, "stripe": WHITE})
	tube(_head, SCARF, Vector3(0.0, -0.32, 0.16), 0.12, 0.0, 0.2)
	for side: float in [-1.0, 1.0]:
		ring(_head, paint(SOLE, {}, 0), Vector3(0.14 * side, 0.07, 0.29), 0.07, 0.095, Vector3(90.0, 0.0, 0.0))
