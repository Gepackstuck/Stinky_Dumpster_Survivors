class_name MonitorBottom
extends Control
## Нижний малый монитор корпуса в бою (320x180): урон оружия, радар, телепрограмма, камера слежения. Рисуется в SubViewport и показывается шейдером.

const SCREEN_SIZE: Vector2 = Vector2(320.0, 180.0)


func _ready() -> void:
	size = SCREEN_SIZE
	var back: ColorRect = ColorRect.new()
	back.color = Color(0.02, 0.04, 0.2)
	back.size = SCREEN_SIZE
	add_child(back)
