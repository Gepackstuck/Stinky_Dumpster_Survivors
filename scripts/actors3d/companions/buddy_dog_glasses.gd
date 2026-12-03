extends "res://scripts/actors3d/companions/buddy_dog.gd"


func wear() -> void:
	for side: float in [-1.0, 1.0]:
		box(_head, BLACK, Vector3(0.13 * side, 0.18, 0.28), Vector3(0.2, 0.13, 0.05))
	box(_head, BLACK, Vector3(0.0, 0.21, 0.29), Vector3(0.1, 0.03, 0.03))
