extends "res://scripts/actors3d/companions/buddy_dog.gd"


func wear() -> void:
	band(Color(0.86, 0.08, 0.1))
	tube(_body, Color(0.86, 0.08, 0.1), Vector3(0.0, 0.62, 0.45), 0.2, 0.0, 0.3, {"dots": 18.0, "stripe": WHITE}, Vector3(-18.0, 0.0, 0.0))
