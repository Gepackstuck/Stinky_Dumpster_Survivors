class_name TiltMood
extends Node

var _base: Dictionary = {}
var _from: Dictionary = {}
var _goal: Dictionary = {}
var _now: Dictionary = {}
var _blend: float = 1.0
var _environment: Environment = null
var _moon: DirectionalLight3D = null
var _grounds: Array[ShaderMaterial] = []
var _outer: Array[ShaderMaterial] = []
var _thicket: ShaderMaterial = null
var _motes: StandardMaterial3D = null
var _accents: Array[Dictionary] = []
var _air: HdAtmosphere = null


func pick() -> void:
	var index: int = absi(hash(GameState.seed_word)) if GameState.seed_word != "" else randi()
	var forced: String = OS.get_environment("MOOD")
	_base = Balance.TILT_MOODS.reduce(func(found: Dictionary, mood: Dictionary) -> Dictionary: return mood if mood["id"] == forced else found, Balance.TILT_MOODS[index % Balance.TILT_MOODS.size()])
	_now = _base.duplicate()
	_goal = _base
	_from = _base


func value(key: String) -> Color:
	return _now[key]


func bind(environment: Environment, moon: DirectionalLight3D, grounds: Array[ShaderMaterial], outer: Array[ShaderMaterial], thicket: ShaderMaterial, motes: StandardMaterial3D, accents: Array[Dictionary], air: HdAtmosphere) -> void:
	_environment = environment
	_moon = moon
	_grounds = grounds
	_outer = outer
	_thicket = thicket
	_motes = motes
	_accents = accents
	_air = air
	EventBus.wave_started.connect(_on_wave_started)
	EventBus.wave_ended.connect(_on_wave_ended)
	_apply()


func _process(delta: float) -> void:
	if _blend >= 1.0:
		return
	_blend = minf(_blend + delta / Balance.TILT_MOOD_BLEND_SEC, 1.0)
	for key: String in _goal:
		if _goal[key] is Color:
			var from: Color = _from[key]
			_now[key] = from.lerp(_goal[key], _blend)
	_apply()


func _on_wave_started(_wave: int) -> void:
	_shift(Balance.TILT_ALARM_MOOD if GameState.wave_kind == &"boss" or GameState.wave_kind == &"elite" else _base)


func _on_wave_ended(_wave: int) -> void:
	_shift(_base)


func _shift(goal: Dictionary) -> void:
	if goal == _goal:
		return
	_from = _now.duplicate()
	_goal = goal
	_blend = 0.0


func _apply() -> void:
	_environment.ambient_light_color = _now["ambient"]
	_environment.background_color = _now["sky"]
	_environment.fog_light_color = _now["sky"]
	_moon.light_color = _now["moon"]
	for material: ShaderMaterial in _grounds:
		_dress_ground(material, _now["ground"])
	for material: ShaderMaterial in _outer:
		_dress_ground(material, _now["outer"])
	for key: String in ["body", "rim", "eyes"]:
		_thicket.set_shader_parameter(key, _now[key])
	_motes.albedo_color = _now["mote"]
	for entry: Dictionary in _accents:
		var light: OmniLight3D = entry["light"]
		light.light_color = _now[entry["slot"]]
	if _air != null:
		_air.tint(_now["shade"], _now["shine"], _now["wash"])


func _dress_ground(material: ShaderMaterial, color: Color) -> void:
	material.set_shader_parameter(&"ground", Vector3(color.r, color.g, color.b))
	var patch: Color = _now["patch"]
	material.set_shader_parameter(&"patch_light", Vector3(patch.r, patch.g, patch.b))
