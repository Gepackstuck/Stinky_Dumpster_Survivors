extends "res://scripts/actors3d/companions/buddy_dog.gd"


func wear() -> void:
	ball(_head, Color(0.1, 0.24, 0.82), Vector3(0.0, 0.3, 0.0), Vector3(0.46, 0.24, 0.42))
	box(_head, Color(0.86, 0.12, 0.1), Vector3(0.0, 0.3, -0.28), Vector3(0.3, 0.05, 0.22), Vector3(-10.0, 0.0, 0.0))
