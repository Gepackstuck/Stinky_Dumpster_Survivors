class_name GatePointer
extends Sprite2D

const ARROW: Texture2D = preload("res://assets/hd/ui/gate_arrow.png")

var gate: Node2D = null
var _time: float = 0.0


func _ready() -> void:
	texture = ARROW
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	hide()


func _process(delta: float) -> void:
	if not is_instance_valid(gate) or get_tree().paused:
		hide()
		return
	show()
	_time += delta
	var safe: Rect2 = SafeFrame.rect(get_viewport())
	var at: Vector2 = TiltView.to_screen(get_viewport(), gate.global_position) - safe.position
	var area: Rect2 = Rect2(Vector2.ZERO, safe.size).grow(-Balance.GATE_ARROW_INSET)
	var beat: float = absf(sin(_time * Balance.GATE_ARROW_BEAT))
	var dir: Vector2 = Vector2.DOWN
	if area.has_point(at):
		position = at - Vector2(0.0, Balance.GATE_ARROW_ABOVE + beat * Balance.GATE_ARROW_SWING)
	else:
		var center: Vector2 = safe.size * 0.5
		dir = (at - center).normalized()
		var half: Vector2 = area.size * 0.5
		var reach: float = minf(half.x / maxf(absf(dir.x), 0.001), half.y / maxf(absf(dir.y), 0.001))
		position = center + dir * (reach - beat * Balance.GATE_ARROW_SWING)
	rotation = dir.angle()
	flip_v = dir.x < 0.0
	scale = Vector2.ONE * Balance.GATE_ARROW_SCALE * (1.0 + 0.12 * beat)
