class_name DangerSelect
extends Control

const GAME_SCENE: String = "res://scenes/levels/main.tscn"
const CASSETTES: String = "res://scenes/ui/cassette_select.tscn"
const NOISE: Shader = preload("res://assets/shaders/tune_static.gdshader")

var _danger: int = 0
var _roll: SkullRoll = null
var _screen: DangerScreen = null
var _noise: ColorRect = null
var _time: float = 0.0
var _leaving: bool = false


func _ready() -> void:
	SafeFrame.attach(self)
	ResourceLoader.load_threaded_request(GAME_SCENE)
	_danger = clampi(Profile.last_danger, 0, Profile.danger_unlocked)
	var back: ColorRect = ColorRect.new()
	back.color = Balance.OSD_SCREEN_COLOR
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(back)
	var grain: ColorRect = _static(Balance.OSD_GRAIN)
	add_child(grain)
	_roll = SkullRoll.new()
	_roll.build(Profile.danger_unlocked)
	add_child(_roll)
	var picture: TextureRect = TextureRect.new()
	picture.texture = _roll.get_texture()
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_SCALE
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.size = Balance.SAFE_BASE_SIZE
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(picture)
	_screen = DangerScreen.new()
	add_child(_screen)
	_screen.build(Rect2(Vector2.ZERO, Balance.SAFE_BASE_SIZE))
	_screen.stepped.connect(_turn)
	_screen.accepted.connect(_play)
	_screen.cancelled.connect(_back)
	_noise = _static(0.0)
	add_child(_noise)
	_show()


func _static(alpha: float) -> ColorRect:
	var made: ColorRect = ColorRect.new()
	made.set_anchors_preset(Control.PRESET_FULL_RECT)
	made.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = NOISE
	made.material = material
	made.modulate.a = alpha
	return made


func _show() -> void:
	_roll.show_level(_danger)
	_screen.show_level(_danger, Profile.danger_unlocked)


func _process(delta: float) -> void:
	_time += delta
	if not _leaving:
		_noise.modulate.a = maxf(1.0 - _time / Balance.SKULL_ZAP_SEC, 0.0)


func _input(event: InputEvent) -> void:
	if _leaving or SceneFlow.busy():
		return
	if event.is_action_pressed(&"menu_back"):
		get_viewport().set_input_as_handled()
		_back()
	elif event.is_action_pressed(&"ui_accept"):
		get_viewport().set_input_as_handled()
		_play()
	elif event.is_action_pressed(&"move_left") or event.is_action_pressed(&"ui_left"):
		get_viewport().set_input_as_handled()
		_turn(-1)
	elif event.is_action_pressed(&"move_right") or event.is_action_pressed(&"ui_right"):
		get_viewport().set_input_as_handled()
		_turn(1)


func _turn(by: int) -> void:
	var next: int = clampi(_danger + by, 0, Balance.DANGER_LEVELS.size() - 1)
	if next == _danger or _leaving:
		return
	_danger = next
	_time = 0.0
	_noise.modulate.a = 1.0
	AudioManager.play_sfx(&"tape_rattle", 0.0)
	_show()


func _play() -> void:
	if _leaving or SceneFlow.busy():
		return
	if _danger > Profile.danger_unlocked:
		AudioManager.play_sfx(&"tape_stop", 0.0)
		return
	_leaving = true
	GameState.danger = _danger
	GameState.daily = false
	Profile.last_danger = _danger
	Profile.save()
	AudioManager.play_sfx(&"tape_load", 0.0)
	var fade: Tween = create_tween()
	fade.tween_property(_noise, "modulate:a", 1.0, Balance.PICK_DIVE_SEC * 0.5)
	await ArtStyle.dive_into_screen(Balance.PICK_DIVE_SEC)
	SceneFlow.from_tape = true
	SceneFlow.held = ResourceLoader.load_threaded_get(GAME_SCENE)
	SceneFlow.go(GAME_SCENE, Vector2.ZERO)


func _back() -> void:
	if _leaving or SceneFlow.busy():
		return
	_leaving = true
	SceneFlow.from_arena = true
	SceneFlow.return_kind = &"back"
	SceneFlow.go(CASSETTES, Vector2.ZERO)
