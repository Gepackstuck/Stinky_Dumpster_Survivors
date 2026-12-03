extends "res://scripts/actors3d/companions/pet_dog.gd"

const COAT: Color = Color(0.78, 0.55, 0.26)
const PATCH: Color = Color(0.94, 0.9, 0.8)


func coat() -> Color:
	return COAT


func extras() -> void:
	ball(_head, PATCH, Vector3(-0.12, 0.17, 0.19), Vector3(0.22, 0.23, 0.08))
	ball(_body, PATCH, Vector3(0.0, 0.6, 0.32), Vector3(0.38, 0.38, 0.16))
	wear()


func wear() -> void:
	pass


func band(color: Color) -> void:
	tube(_body, color, Vector3(0.0, 0.8, 0.3), 0.22, 0.24, 0.1, {}, Vector3(34.0, 0.0, 0.0))
