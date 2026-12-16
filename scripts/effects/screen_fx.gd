class_name ScreenFx
extends CanvasLayer
## Экранные эффекты под HUD: тёмные углы всегда и красная пульсация краёв при уроне по герою.

const SHADER: Shader = preload("res://shaders/screen_fx.gdshader")

var _rect: ColorRect
var _hurt: float = 0.0
var _alarm: float = 0.0
var _dirty: bool = true


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 3   # над миром, под фильтрами модификаторов (4) и HUD (5)
	_rect = ColorRect.new()   # холст под шейдер (сам не виден)
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat: ShaderMaterial = ShaderMaterial.new()
	mat.shader = SHADER
	_rect.material = mat
	add_child(_rect)
	EventBus.player_hit.connect(func(_d: float) -> void:
		_hurt = 1.0
		_dirty = true)
	EventBus.boss_spawned.connect(func(_id: StringName) -> void:
		_alarm = 1.0
		_dirty = true)


func _process(delta: float) -> void:
	var changed: bool = _dirty
	_dirty = false
	if _hurt > 0.0:
		_hurt = move_toward(_hurt, 0.0, delta * 3.0)
		changed = true
	if _alarm > 0.0:
		_alarm = move_toward(_alarm, 0.0, delta / Balance.BOSS_ALARM_SEC)
		changed = true
	if not changed:
		return
	var mat: ShaderMaterial = _rect.material as ShaderMaterial
	mat.set_shader_parameter(&"hurt", _hurt)
	mat.set_shader_parameter(&"alarm", _alarm)
	mat.set_shader_parameter(&"screen_px", get_viewport().get_visible_rect().size)
