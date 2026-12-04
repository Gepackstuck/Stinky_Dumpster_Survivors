class_name HitFlashComponent
extends Node
## Мигание спрайта цветом при попадании (шейдер hit_flash). Создаёт материал сам.

const FLASH_SHADER: Shader = preload("res://assets/shaders/hit_flash.gdshader")
const FLASH_SEC: float = 0.09

@export var sprite: Sprite2D

var white_gap_sec: float = Balance.HIT_WHITE_GAP_SEC

var _material: ShaderMaterial = ShaderMaterial.new()
var _tween: Tween = null
var _white_ms: int = 0


func _ready() -> void:
	_material.shader = FLASH_SHADER
	sprite.material = _material
	_material.set_shader_parameter(&"volume", 1.0 if ArtStyle.is_hd() else 0.0)


## Цвет внешней обводки (игрок и враги разные, чтобы читались на земле).
func set_outline(color: Color) -> void:
	if ArtStyle.is_hd():
		if get_parent().is_in_group(&"enemies"):
			color.a = 0.0   # у врагов своя тёмная обводка
		else:
			color = Balance.HD_PLAYER_RIM_COLOR   # герою - яркая кислотная обводка, чтобы не потеряться в толпе
	_material.set_shader_parameter(&"outline_color", color)


## Обводка по доле здоровья: мало — моча, много — красный, полупрозрачная.
func set_outline_by_health(fraction: float) -> void:
	var c: Color = Balance.OUTLINE_LOW_HP_COLOR.lerp(Balance.OUTLINE_FULL_HP_COLOR, pow(clampf(fraction, 0.0, 1.0), Balance.OUTLINE_HP_CURVE))
	c.a = Balance.OUTLINE_ALPHA
	set_outline(c)


func flash(color: Color) -> void:
	if _tween != null and _tween.is_valid():
		_tween.kill()
	_material.set_shader_parameter(&"flash_color", color)
	_material.set_shader_parameter(&"amount", Balance.HD_FLASH_AMOUNT if ArtStyle.is_hd() else 1.0)   # новый стиль: вспышка тонирует, а не заливает силуэт
	_tween = create_tween()
	_tween.tween_property(_material, "shader_parameter/amount", 0.0, FLASH_SEC)


func burn_white() -> void:
	var now: int = Time.get_ticks_msec()
	if now - _white_ms < int(white_gap_sec * 1000.0):
		return
	_white_ms = now
	if _tween != null and _tween.is_valid():
		_tween.kill()
	_material.set_shader_parameter(&"flash_color", Color.WHITE)
	_material.set_shader_parameter(&"amount", 1.0)
	_tween = create_tween()
	_tween.tween_interval(Balance.HIT_WHITE_SEC)
	_tween.tween_callback(_material.set_shader_parameter.bind(&"amount", 0.0))
