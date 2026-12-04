extends Node

const CASSETTES: String = "res://scenes/ui/cassette_select.tscn"
const REPLAY: Shader = preload("res://assets/shaders/tv_replay.gdshader")
const WATCHER: Shader = preload("res://assets/shaders/window_watcher.gdshader")
const THEME: Theme = preload("res://assets/ui/theme.tres")

var _time: float = 0.0
var _view: RoomView = null
var _screen: ShaderMaterial = ShaderMaterial.new()
var _outside: ShaderMaterial = ShaderMaterial.new()
var _frames: Array[Texture2D] = []
var _tape: TapeModel = null
var _lines: Array[Label] = []
var _osd: Label = null
var _veil: ColorRect = null
var _sounded: int = 0
var _leaving: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_frames = TiltExit.frames
	var layer: CanvasLayer = CanvasLayer.new()
	layer.layer = Balance.LAUNCH_LAYER
	add_child(layer)
	_view = RoomView.new()
	_view.build(Vector2(get_window().size))
	layer.add_child(_view)
	_build_screen()
	_build_window()
	_build_tape()
	_build_words(layer)
	_apply()


func _process(delta: float) -> void:
	if _leaving:
		return
	_time += minf(delta, Balance.LAUNCH_MAX_DELTA)
	while _sounded < Balance.ENDING_SOUNDS.size() and _time >= Balance.ENDING_SOUNDS[_sounded][0]:
		AudioManager.play_sfx(Balance.ENDING_SOUNDS[_sounded][1], 0.0)
		_sounded += 1
	_apply()
	if _time >= Balance.ENDING_END_AT:
		_leave()


func _input(event: InputEvent) -> void:
	if _leaving or event is InputEventMouseMotion or event is InputEventJoypadMotion:
		return
	get_viewport().set_input_as_handled()
	if event.is_pressed() and not event.is_echo() and _time >= Balance.LAUNCH_ARM_SEC:
		_leave()


func _apply() -> void:
	_aim()
	_play_screen()
	_play_tape()
	_outside.set_shader_parameter(&"clock", _time)
	_outside.set_shader_parameter(&"rise", smoothstep(0.0, 1.0, _share(Balance.ENDING_WINDOW_AT + 0.4, 1.6)))
	var shut: float = 1.0 - smoothstep(0.0, 0.08, absf(_time - Balance.ENDING_GRIN_AT + 0.35))
	_outside.set_shader_parameter(&"open", smoothstep(0.0, 1.0, _share(Balance.ENDING_EYES_AT, 0.25)) * (1.0 - shut))
	_outside.set_shader_parameter(&"grin", smoothstep(0.0, 1.0, _share(Balance.ENDING_GRIN_AT, 0.7)))
	for index: int in _lines.size():
		var from: float = Balance.ENDING_LINES_AT[index]
		var until: float = Balance.ENDING_LINES_AT[index + 1] if index + 1 < _lines.size() else Balance.ENDING_END_AT
		_lines[index].modulate.a = _share(from, 0.4) * (1.0 - _share(until - 0.3, 0.3))
	_osd.text = "" if _time < Balance.ENDING_REWIND_AT or _time >= Balance.ENDING_DECK_AT else ("REW" if _time < Balance.ENDING_STOP_AT else "СТОП")
	_veil.visible = _time >= Balance.ENDING_CUT_AT


func _share(from: float, long: float) -> float:
	return clampf((_time - from) / long, 0.0, 1.0)


func _aim() -> void:
	var room: RoomStage = _view.room
	var deck: Vector3 = TvSet.deck_at()
	var keys: Array = Balance.ENDING_SHOTS.reduce(func(found: Array, shot: Array) -> Array:
		var spot: Vector3 = shot[1]
		found.append([shot[0], Vector3(spot.x, spot.y, spot.z * _view.fit), shot[2]])
		return found
	, [])
	keys.append([Balance.ENDING_DECK_AT, deck + Balance.ENDING_DECK_EYE, deck + Balance.ENDING_DECK_LOOK])
	keys.append([Balance.ENDING_WINDOW_AT, deck + Balance.ENDING_DECK_EYE, deck + Balance.ENDING_DECK_LOOK])
	keys.append([Balance.ENDING_WINDOW_AT + 1.3, room.window_at + Balance.ENDING_WINDOW_EYE, room.window_at])
	keys.append([Balance.ENDING_CUT_AT, room.window_at + Balance.ENDING_WINDOW_CLOSE, room.window_at])
	var next: int = 0
	while next < keys.size() - 1 and _time > keys[next][0]:
		next += 1
	var last: int = maxi(next - 1, 0)
	var span: float = maxf(keys[next][0] - keys[last][0], 0.001)
	var share: float = smoothstep(0.0, 1.0, clampf((_time - keys[last][0]) / span, 0.0, 1.0))
	var from: Vector3 = keys[last][1]
	var aim: Vector3 = keys[last][2]
	_view.camera.position = from.lerp(keys[next][1], share)
	_view.camera.look_at(aim.lerp(keys[next][2], share))
	room.dim(lerpf(1.0, Balance.ENDING_ROOM_DIM, _share(Balance.ENDING_PULL_AT, 2.0)))


func _build_screen() -> void:
	_screen.shader = REPLAY
	_screen.set_shader_parameter(&"cover", Vector2.ONE * Balance.TV_BODY_SIZE.y / Balance.TV_MAIN_RECT.size)
	if not _frames.is_empty():
		_screen.set_shader_parameter(&"picture", _frames.back())
	_view.room.tv.glass(0, -0.3, _screen)


func _play_screen() -> void:
	var back: float = _share(Balance.ENDING_REWIND_AT, Balance.ENDING_STOP_AT - Balance.ENDING_REWIND_AT)
	if not _frames.is_empty():
		var index: int = roundi((1.0 - back) * (_frames.size() - 1))
		_screen.set_shader_parameter(&"picture", _frames[index])
	_screen.set_shader_parameter(&"clock", _time)
	_screen.set_shader_parameter(&"tear", 1.0 if _time >= Balance.ENDING_REWIND_AT else 0.08 * _share(Balance.ENDING_PULL_AT, 1.0))
	_screen.set_shader_parameter(&"dead", 1.0 if _time >= Balance.ENDING_STOP_AT or _frames.is_empty() else 0.0)


func _build_window() -> void:
	_outside.shader = WATCHER
	_outside.set_shader_parameter(&"sheet", TiltThicket.SHEET)
	_outside.set_shader_parameter(&"cells", float(TiltThicket.CELLS))
	_view.room.watch(_outside)


func _build_tape() -> void:
	_tape = TapeModel.create(Vector2(Balance.PICK_DECK_WIDE, Balance.PICK_DECK_WIDE * 56.0 / 86.0))
	_view.room.add_child(_tape)
	_tape.paint(load("res://assets/hd/ui/cassettes/cassette_%s.png" % GameState.character), Color.WHITE)


func _play_tape() -> void:
	var out: bool = _time >= Balance.ENDING_EJECT_AT
	_view.room.tv.deck.visible = not out
	_view.room.tv.door(smoothstep(0.0, 1.0, _share(Balance.ENDING_EJECT_AT - 0.35, 0.3)))
	_tape.visible = out
	var inside: Vector3 = TvSet.deck_at() + Vector3(0.0, 0.0, Balance.PICK_INSIDE)
	var from: Vector3 = TvSet.deck_at() + Vector3(0.0, 0.0, Balance.PICK_MOUTH)
	var slide: float = _share(Balance.ENDING_EJECT_AT, Balance.ENDING_SLIDE_SEC)
	var floor_y: float = Balance.LAUNCH_FLOOR_Y + 0.9
	var landed: float = (Balance.ENDING_TAPE_PUSH.y + sqrt(Balance.ENDING_TAPE_PUSH.y ** 2 + 2.0 * Balance.ENDING_TAPE_FALL * (from.y - floor_y))) / Balance.ENDING_TAPE_FALL
	var flown: float = clampf(_time - Balance.ENDING_EJECT_AT - Balance.ENDING_SLIDE_SEC, 0.0, landed)
	var flying: Vector3 = from + Balance.ENDING_TAPE_PUSH * flown + Vector3(0.0, -Balance.ENDING_TAPE_FALL * flown * flown * 0.5, 0.0)
	_tape.position = inside.lerp(from, slide) if slide < 1.0 else flying
	var tumble: Vector3 = Vector3(-90.0, 0.0, 0.0) + Balance.ENDING_TAPE_SPIN * flown
	_tape.rotation_degrees = Vector3(0.0, 25.0, 4.0) if flown >= landed else tumble


func _build_words(layer: CanvasLayer) -> void:
	var root: Control = Control.new()
	root.theme = THEME
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root)
	SafeFrame.attach(root)
	var texts: Array[String] = ["ТЫ ВЫБРАЛСЯ...", "...КАССЕТА ПЕРЕМОТАНА.", "А ЗА ОКНОМ КТО-ТО ЖДЁТ СЛЕДУЮЩУЮ КАССЕТУ."]
	var colors: Array[Color] = [OsdStyle.HILITE, OsdStyle.TEXT, OsdStyle.LINE]
	for index: int in texts.size():
		_lines.append(_word(root, texts[index], Vector2(0.0, 232.0), 480.0, colors[index]))
	_osd = _word(root, "", Vector2(22.0, 18.0), 120.0, OsdStyle.HILITE)
	_osd.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_osd.scale = Vector2.ONE * 2.0
	var skip: Label = _word(root, "ЛЮБАЯ КНОПКА - ПРОПУСТИТЬ", Vector2(0.0, 255.0), 472.0, Color(0.6, 0.6, 0.66))
	skip.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_veil = ColorRect.new()
	_veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	_veil.color = Color.BLACK
	_veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_veil.visible = false
	layer.add_child(_veil)


func _word(root: Control, text: String, at: Vector2, wide: float, color: Color) -> Label:
	var label: Label = Label.new()
	label.text = text
	label.position = at
	label.size = Vector2(wide, 12.0)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_outline_color", Color.BLACK)
	label.add_theme_constant_override(&"outline_size", 3)
	root.add_child(label)
	return label


func _leave() -> void:
	_leaving = true
	TiltExit.frames = []
	SceneFlow.from_arena = true
	SceneFlow.return_kind = &"win"
	SceneFlow.go(CASSETTES, Vector2.ZERO)
