extends "res://scripts/actors3d/companions/buddy_dog.gd"


func wear() -> void:
	for side: float in [-1.0, 1.0]:
		ball(_head, Color(1.0, 0.22, 0.68), Vector3(0.15 * side, 0.36, 0.04), Vector3(0.28, 0.19, 0.12))
	ball(_head, Color(0.8, 0.08, 0.5), Vector3(0.0, 0.36, 0.07), Vector3.ONE * 0.13)
