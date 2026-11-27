extends Node
## Прячет слой-фильтр, пока игра на паузе: экраны интерфейса остаются чёткими.

var target: CanvasLayer = null


func _process(_delta: float) -> void:
	if target != null:
		target.visible = not get_tree().paused
