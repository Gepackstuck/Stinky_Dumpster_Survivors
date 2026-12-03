extends "res://scripts/actors3d/companions/buddy_dog.gd"


func wear() -> void:
	band(Color(0.96, 0.82, 0.1))
	box(_body, Color(0.82, 0.06, 0.12), Vector3(0.0, 0.9, -0.3), Vector3(0.54, 0.06, 0.66), Vector3(8.0, 0.0, 0.0))
	box(_body, Color(0.62, 0.03, 0.1), Vector3(0.0, 0.8, -0.72), Vector3(0.62, 0.05, 0.28), Vector3(-38.0, 0.0, 0.0))
