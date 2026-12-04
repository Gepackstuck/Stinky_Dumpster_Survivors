class_name TiltEpitaph
extends Node3D

const FONT_THEME: Theme = preload("res://assets/ui/theme.tres")

var _face: Label3D = null
var _under: Array[Label3D] = []
var _color: Color = Color.WHITE
var _time: float = 0.0
var _alpha: float = Balance.EPITAPH_FADE


func setup(at: Vector2, text: String, color: Color) -> void:
	_color = color.darkened(Balance.EPITAPH_DIM)
	position = TiltSprite.ground_point(at) + Vector3(0.0, Balance.EPITAPH_LIFT * Balance.TILT_UNIT, 0.0)
	for depth: int in range(Balance.EPITAPH_DEPTH, -1, -1):
		var made: Label3D = Label3D.new()
		made.text = text
		made.font = FONT_THEME.default_font
		made.font_size = Balance.EPITAPH_FONT
		made.pixel_size = Balance.TILT_UNIT * Balance.EPITAPH_SCALE
		made.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		made.outline_size = Balance.EPITAPH_OUTLINE if depth == Balance.EPITAPH_DEPTH else 0
		made.outline_modulate = Color.BLACK
		made.modulate = _color.darkened(0.55 + 0.07 * depth) if depth > 0 else _color
		made.rotation_degrees.x = -90.0
		made.scale = Vector3(1.0, Balance.EPITAPH_STRETCH, 1.0)
		made.position = Vector3(depth * Balance.EPITAPH_SKEW.x, (Balance.EPITAPH_DEPTH - depth) * Balance.EPITAPH_LAYER, depth * Balance.EPITAPH_SKEW.y) * Balance.TILT_UNIT
		made.render_priority = Balance.EPITAPH_PRIORITY + Balance.EPITAPH_DEPTH - depth
		made.outline_render_priority = Balance.EPITAPH_PRIORITY - 1
		add_child(made)
		if depth == 0:
			_face = made
		else:
			_under.append(made)
	EventBus.wave_started.connect(_on_wave_started)


func _process(delta: float) -> void:
	_time += delta
	var beat: float = 0.5 + 0.5 * sin(_time * Balance.EPITAPH_BEAT)
	var dropped: bool = fposmod(_time, Balance.EPITAPH_STUTTER_EVERY) < Balance.EPITAPH_STUTTER_SEC and int(_time * 18.0) % 2 == 0
	var lit: Color = _color.lerp(Color.WHITE, beat * Balance.EPITAPH_GLARE)
	_face.modulate = Color(lit.darkened(0.4) if dropped else lit, _alpha)
	for layer: Label3D in _under:
		layer.modulate.a = _alpha
		layer.outline_modulate.a = _alpha


func _on_wave_started(wave: int) -> void:
	if wave <= 1:
		return
	var fade: Tween = create_tween()
	fade.tween_property(self, "_alpha", 0.0, 1.0)
	fade.tween_callback(queue_free)
