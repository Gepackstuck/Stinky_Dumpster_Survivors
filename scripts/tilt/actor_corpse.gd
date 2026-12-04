class_name ActorCorpse
extends Sprite2D

var _view: ActorView
var _yaw: float = 0.0
var _slide: Vector2 = Vector2.ZERO
var _time: float = 0.0


static func spawn(parent: Node, proxy: Sprite2D, at: Vector2, view: ActorView, yaw: float, slide: Vector2) -> void:
	var made: ActorCorpse = ActorCorpse.new()
	made._view = view
	made._yaw = yaw
	made._slide = slide
	made.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	made.scale = proxy.scale
	made.z_index = -1
	made.set_meta(&"tilt_stand", true)
	parent.add_child(made)
	made.global_position = at + proxy.position
	made._whiten()
	if view.stage != null:
		view.stage.reparent(made)
	view.show(made, "death", 0.0, yaw)


func _process(delta: float) -> void:
	_time += delta * Balance.CORPSE_PLAY_SPEED
	if _slide != Vector2.ZERO:
		global_position += _slide * delta
		_slide = _slide.move_toward(Vector2.ZERO, Balance.CORPSE_SLIDE_FRICTION * delta)
	var length: float = _view.length_of("death")
	_view.show(self, "death", minf(_time / length, Balance.ACTOR_LAST_SHARE), _yaw)
	var fade: float = (_time - length) / Balance.CORPSE_PLAY_SPEED / Balance.HD_CORPSE_FADE_SEC
	modulate.a = 1.0 - fade
	if fade >= 1.0:
		queue_free()


func _whiten() -> void:
	var white: ShaderMaterial = ShaderMaterial.new()
	white.shader = HitFlashComponent.FLASH_SHADER
	white.set_shader_parameter(&"flash_color", Color.WHITE)
	white.set_shader_parameter(&"outline_color", Color(0.0, 0.0, 0.0, 0.0))
	white.set_shader_parameter(&"amount", 1.0)
	material = white
	var tween: Tween = create_tween()
	tween.tween_interval(Balance.HIT_WHITE_SEC)
	tween.tween_property(white, "shader_parameter/amount", 0.0, Balance.HIT_WHITE_SEC)
