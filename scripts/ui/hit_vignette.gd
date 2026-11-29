class_name HitVignette
extends CanvasLayer
## Красная кайма по краям экрана: вспышка при ударе по герою (сильнее от тяжёлого удара) и пульс при малом ХП.

var _rect: TextureRect = null
var _flash: float = 0.0
var _time: float = 0.0


func _ready() -> void:
	layer = Balance.HIT_VIGNETTE_LAYER
	process_mode = Node.PROCESS_MODE_ALWAYS
	var gradient: Gradient = Gradient.new()
	gradient.offsets = PackedFloat32Array([0.5, 1.0])
	gradient.colors = PackedColorArray([Color(1.0, 0.0, 0.1, 0.0), Color(1.0, 0.0, 0.1, 1.0)])
	var tex: GradientTexture2D = GradientTexture2D.new()
	tex.gradient = gradient
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	tex.width = 256
	tex.height = 256
	_rect = TextureRect.new()
	_rect.texture = tex
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_rect.stretch_mode = TextureRect.STRETCH_SCALE
	_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rect.modulate.a = 0.0
	add_child(_rect)
	add_to_group(&"hit_vignette")
	EventBus.player_hit.connect(_on_hit)


func _on_hit(damage: float) -> void:
	var fraction: float = damage / maxf(GameState.max_hp, 1.0)
	_flash = clampf(fraction * Balance.HIT_VIGNETTE_GAIN, Balance.HIT_VIGNETTE_MIN, 0.85)


func _process(delta: float) -> void:
	_time += delta
	_flash = move_toward(_flash, 0.0, delta * Balance.HIT_VIGNETTE_FADE)
	var base: float = 0.0
	if GameState.run_active and GameState.max_hp > 0.0:
		var fraction: float = GameState.hp / GameState.max_hp
		if fraction < Balance.LOW_HP_WARN_FRACTION:
			var depth: float = (Balance.LOW_HP_WARN_FRACTION - fraction) / Balance.LOW_HP_WARN_FRACTION
			base = depth * Balance.LOW_HP_VIGNETTE_MAX * (0.65 + 0.35 * sin(_time * 6.0))
	_rect.modulate.a = maxf(_flash, base)
