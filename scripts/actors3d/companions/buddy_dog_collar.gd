extends "res://scripts/actors3d/companions/buddy_dog.gd"


func wear() -> void:
	band(Color(0.35, 0.08, 0.08))
	for i: int in 7:
		var angle: float = i / 6.0 * PI - PI * 0.5
		tube(_body, Color(0.85, 0.86, 0.9), Vector3(sin(angle) * 0.28, 0.8, 0.3 + cos(angle) * 0.24), 0.0, 0.04, 0.15, {}, Vector3(cos(angle) * 90.0, 0.0, -sin(angle) * 90.0))
