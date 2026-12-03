class_name HdAtmosphere
extends Node2D
## Свет и воздух реалистичного стиля: ночная помойка. Тьма вокруг (CanvasModulate), тёплый свет от героя,
## вспышки от выстрелов и взрывов, поверх - виньетка, зерно и ползущий туман. Интерфейс не затрагивается.
## Добавляется в уровень только при ArtStyle.is_hd(). Все числа - Balance.HD_*.

const OVERLAY: Shader = preload("res://assets/shaders/post_valheim.gdshader")

var _player: Node2D
var _dark: CanvasModulate
var _light: PointLight2D
var _flash: PointLight2D
var _flash_left: float = 0.0
var _t: float = 0.0
var _post: ShaderMaterial = null
static var _noise_tex: Texture2D = null


func setup(player: Node2D) -> void:
	_player = player
	_dark = CanvasModulate.new()
	_dark.color = Balance.HD_AMBIENT
	add_child(_dark)
	var moon: DirectionalLight2D = DirectionalLight2D.new()
	moon.color = Balance.HD_MOON_COLOR
	moon.energy = Balance.HD_MOON_ENERGY
	moon.height = Balance.HD_MOON_HEIGHT
	moon.rotation_degrees = Balance.HD_MOON_ANGLE_DEG
	add_child(moon)
	_light = _make_light(Balance.HD_PLAYER_LIGHT_RADIUS, Balance.HD_PLAYER_LIGHT_COLOR, Balance.HD_PLAYER_LIGHT_ENERGY)
	_flash = _make_light(Balance.HD_FLASH_RADIUS, Balance.HD_FLASH_COLOR, 0.0)
	var layer: CanvasLayer = CanvasLayer.new()
	layer.layer = 0   # над миром, под HUD (у HUD слой выше)
	add_child(layer)
	var rect: ColorRect = ColorRect.new()
	rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat: ShaderMaterial = ShaderMaterial.new()
	mat.shader = OVERLAY
	mat.set_shader_parameter(&"vignette", Balance.HD_VIGNETTE)
	mat.set_shader_parameter(&"grain", Balance.HD_GRAIN)
	mat.set_shader_parameter(&"fog", Balance.HD_FOG)
	mat.set_shader_parameter(&"aspect", float(get_viewport().get_visible_rect().size.aspect()))
	mat.set_shader_parameter(&"noise_tex", noise_texture())
	_post = mat
	_apply_quality()
	Settings.changed.connect(_apply_quality)
	rect.material = mat
	layer.add_child(rect)
	EventBus.weapon_fired.connect(func(_k: StringName, _w: StringName) -> void: _flash_left = Balance.HD_FLASH_SEC)


func drop_flat_ambient() -> void:
	_dark.visible = false


func tint(shade: Color, shine: Color, wash: Color) -> void:
	_post.set_shader_parameter(&"shadow_tint", Vector3(shade.r, shade.g, shade.b))
	_post.set_shader_parameter(&"light_tint", Vector3(shine.r, shine.g, shine.b))
	_post.set_shader_parameter(&"toxic_tint", Vector3(wash.r, wash.g, wash.b))


## Качество эффектов из настроек: 0 низкое, 1 среднее, 2 высокое.
func _apply_quality() -> void:
	if _post != null:
		_post.set_shader_parameter(&"quality", Settings.fx_quality)


## Бесшовный шум для тумана, лучей и зерна: выборка текстуры дешевле синусов в каждом пикселе кадра.
static func noise_texture() -> Texture2D:
	if _noise_tex == null:
		var fnl: FastNoiseLite = FastNoiseLite.new()
		fnl.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		fnl.frequency = 0.035
		fnl.fractal_type = FastNoiseLite.FRACTAL_FBM
		fnl.fractal_octaves = 3
		var nt: NoiseTexture2D = NoiseTexture2D.new()
		nt.width = 256
		nt.height = 256
		nt.seamless = true
		nt.noise = fnl
		nt.generate_mipmaps = false
		_noise_tex = nt
	return _noise_tex


static var _light_tex: GradientTexture2D = null


## Общая радиальная текстура света (декорации, фонари).
static func light_texture() -> Texture2D:
	if _light_tex == null:
		var grad: Gradient = Gradient.new()
		grad.offsets = PackedFloat32Array([0.0, 0.35, 0.7, 1.0])
		grad.colors = PackedColorArray([Color(1, 1, 1, 1), Color(0.75, 0.75, 0.75, 1), Color(0.25, 0.25, 0.25, 1), Color(0, 0, 0, 1)])
		_light_tex = GradientTexture2D.new()
		_light_tex.gradient = grad
		_light_tex.fill = GradientTexture2D.FILL_RADIAL
		_light_tex.fill_from = Vector2(0.5, 0.5)
		_light_tex.fill_to = Vector2(1.0, 0.5)
		_light_tex.width = 256
		_light_tex.height = 256
	return _light_tex


func _make_light(radius: float, color: Color, energy: float) -> PointLight2D:
	var grad: Gradient = Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.35, 0.7, 1.0])
	grad.colors = PackedColorArray([Color(1, 1, 1, 1), Color(0.75, 0.75, 0.75, 1), Color(0.25, 0.25, 0.25, 1), Color(0, 0, 0, 1)])
	var tex: GradientTexture2D = GradientTexture2D.new()
	tex.gradient = grad
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	tex.width = 256
	tex.height = 256
	var light: PointLight2D = PointLight2D.new()
	light.texture = tex
	light.texture_scale = radius * 2.0 / 256.0
	light.color = color
	light.energy = energy
	light.height = Balance.HD_PLAYER_LIGHT_HEIGHT
	add_child(light)
	return light


func _process(delta: float) -> void:
	if not is_instance_valid(_player):
		return
	_t += delta
	_light.global_position = _player.global_position
	_flash.global_position = _player.global_position
	# свет героя чуть дрожит, как фонарь на севших батарейках
	_light.energy = Balance.HD_PLAYER_LIGHT_ENERGY * (1.0 + 0.07 * sin(_t * 7.0) + 0.05 * sin(_t * 23.0) + 0.10 * maxf(sin(_t * 1.3) * sin(_t * 0.37) - 0.6, 0.0) * -4.0)
	_flash_left = maxf(_flash_left - delta, 0.0)
	_flash.energy = Balance.HD_FLASH_ENERGY * _flash_left / Balance.HD_FLASH_SEC
	_flash.visible = _flash_left > 0.0   # вспышка выстрела: свет считается только пока горит
