class_name SettingsPanel
extends Control
## Настройки (из главного меню и паузы): ЗВУКИ / МУЗЫКА (громкость шагами), ПОЛНЫЙ ЭКРАН, ТРЯСКА ЭКРАНА, НАЗАД.
## W/S (крестовина) - строка, A/D - менять, пробел/A - переключить, Esc/B - назад. Сохраняет в Settings.

signal closed

const UI_BUTTONS: GDScript = preload("res://scripts/ui/ui_buttons.gd")
const STEP: float = 0.1

const BAR_X: float = 78.0
const BAR_W: float = 94.0
const BAR_ROWS: Array[int] = [0, 1, 7, 8, 9]
const ZOOM_ROW: int = 9
const JELLY_ROW: int = 10
const FPS_ROW: int = 11
const BACK_ROW: int = 12
const ROW_STEP: float = 13.0

var _rows: Array[Button] = []
var _bars: Dictionary = {}
var _nums: Dictionary = {}
var _zoom: TiltZoomScreen = null


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	process_mode = Node.PROCESS_MODE_ALWAYS
	z_index = 110
	var back: Panel = Panel.new()
	back.add_theme_stylebox_override(&"panel", OsdStyle.panel())
	back.position = Vector2(110.0, 26.0)
	back.size = Vector2(260.0, 202.0)
	add_child(back)
	OsdStyle.header(back, tr("SET_TITLE"), "CH 02", 2.0, back.size.x)
	for i: int in BACK_ROW + 1:
		var b: Button = Button.new()
		b.position = Vector2(140.0, 43.0 + i * ROW_STEP)
		b.size = Vector2(200.0, ROW_STEP)
		UI_BUTTONS.skin(b, i)
		b.pressed.connect(_on_press.bind(i))
		add_child(b)
		_rows.append(b)
	for i: int in BAR_ROWS:
		var bar: OsdBar = OsdBar.new()
		bar.position = Vector2(BAR_X, 3.0)
		bar.size = Vector2(BAR_W, 10.0)
		_rows[i].alignment = HORIZONTAL_ALIGNMENT_LEFT
		_rows[i].add_child(bar)
		var num: Label = Label.new()
		num.position = Vector2(BAR_X + BAR_W + 3.0, 2.0)
		num.size = Vector2(24.0, 12.0)
		num.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		num.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_rows[i].add_child(num)
		if i < 2:
			_rows[i].gui_input.connect(_on_slider_input.bind(i))
		_bars[i] = bar
		_nums[i] = num
	UI_BUTTONS.add_focus_arrows(_rows)
	var hint: Label = Label.new()
	hint.text = InputMode.hint(tr("SET_HINT"), "СТРЕЛКИ - СТРОКА/МЕНЯТЬ   B - НАЗАД")
	hint.position = Vector2(110.0, 214.0)
	hint.size = Vector2(260.0, 10.0)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.add_theme_color_override(&"font_color", OsdStyle.LINE)
	add_child(hint)
	_refresh()
	_rows[0].grab_focus()


func _refresh() -> void:
	_rows[0].text = tr("SET_SFX")
	_rows[1].text = tr("SET_MUSIC")
	_bars[0].set_value(roundi(Settings.sfx_volume * 10.0), 10)
	_bars[1].set_value(roundi(Settings.music_volume * 10.0), 10)
	_nums[0].text = str(roundi(Settings.sfx_volume * 100.0))
	_nums[1].text = str(roundi(Settings.music_volume * 100.0))
	_bars[7].set_value(Settings.fx_quality + 1, 3)
	_bars[8].set_value(Settings.impact + 1, 3)
	_nums[7].text = str(Settings.fx_quality + 1)
	_nums[8].text = str(Settings.impact + 1)
	_rows[2].text = "%s: %s" % [tr("SET_FULLSCREEN"), tr("SET_YES") if Settings.fullscreen else tr("SET_NO")]
	_rows[3].text = "%s: %s" % [tr("SET_SHAKE"), tr("SET_YES") if Settings.screen_shake else tr("SET_NO")]
	_rows[4].text = "%s: %s" % [tr("SET_LANGUAGE"), Settings.language.to_upper()]
	_rows[5].text = "%s: %s" % [tr("SET_VICTORY"), tr("SET_YES") if Settings.victory_cutscene else tr("SET_NO")]
	_rows[6].text = "%s: %s" % [tr("SET_DMG_NUMBERS"), tr(["SET_NO", "SET_CRITS", "SET_ALL"][Settings.damage_numbers])]
	_rows[7].text = tr("SET_FX")
	_rows[8].text = tr("SET_IMPACT")
	_rows[ZOOM_ROW].text = tr("SET_ZOOM")
	_bars[ZOOM_ROW].set_value(TiltZoomScreen.level(), TiltZoomScreen.steps())
	_nums[ZOOM_ROW].text = "%.2f" % Settings.tilt_zoom
	_rows[JELLY_ROW].text = "%s: %s" % [tr("SET_JELLY"), tr("SET_YES") if Settings.jelly else tr("SET_NO")]
	_rows[FPS_ROW].text = "%s: %s" % [tr("SET_FPS_LIMIT"), str(Settings.fps_limit) if Settings.fps_limit > 0 else tr("SET_FPS_FREE")]
	_rows[BACK_ROW].text = tr("SET_BACK")


func _focused() -> int:
	for i: int in _rows.size():
		if _rows[i].has_focus():
			return i
	return 0


func _change(row: int, dir: int) -> void:
	match row:
		0:
			Settings.sfx_volume = clampf(snappedf(Settings.sfx_volume + STEP * dir, STEP), 0.0, 1.0)
			AudioManager.play_sfx(&"pickup", 0.0)
		1:
			Settings.music_volume = clampf(snappedf(Settings.music_volume + STEP * dir, STEP), 0.0, 1.0)
		2:
			Settings.fullscreen = not Settings.fullscreen
		3:
			Settings.screen_shake = not Settings.screen_shake
		4:
			var at: int = Settings.LANGUAGES.find(Settings.language)
			Settings.language = Settings.LANGUAGES[posmod(at + (dir if dir != 0 else 1), Settings.LANGUAGES.size())]
		5:
			Settings.victory_cutscene = not Settings.victory_cutscene
		6:
			Settings.damage_numbers = posmod(Settings.damage_numbers + (dir if dir != 0 else 1), 3)
		7:
			Settings.fx_quality = posmod(Settings.fx_quality + (dir if dir != 0 else 1), 3)
		8:
			Settings.impact = posmod(Settings.impact + (dir if dir != 0 else 1), 3)
		JELLY_ROW:
			Settings.jelly = not Settings.jelly
		FPS_ROW:
			var picked: int = Settings.FPS_LIMITS.find(Settings.fps_limit)
			Settings.fps_limit = Settings.FPS_LIMITS[posmod(picked + (dir if dir != 0 else 1), Settings.FPS_LIMITS.size())]
		ZOOM_ROW:
			_open_zoom()
			return
	Settings.save()
	_refresh()


func _open_zoom() -> void:
	_zoom = TiltZoomScreen.new()
	_zoom.closed.connect(func() -> void:
		_zoom.queue_free()
		_zoom = null
		_refresh()
		_rows[ZOOM_ROW].grab_focus())
	add_child(_zoom)


func _on_slider_input(event: InputEvent, row: int) -> void:
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		return
	var bar: OsdBar = _bars[row]
	var local_x: float = event.position.x - BAR_X
	if local_x < -2.0 or local_x > BAR_W + 2.0:
		return
	_rows[row].accept_event()
	var level: float = bar.step_at(local_x) / 10.0
	if row == 0:
		Settings.sfx_volume = level
		AudioManager.play_sfx(&"pickup", 0.0)
	else:
		Settings.music_volume = level
	Settings.save()
	_refresh()


func _on_press(row: int) -> void:
	if row == BACK_ROW:
		closed.emit()
	else:
		_change(row, 1 if row < 2 else 0)


func _input(event: InputEvent) -> void:
	if _zoom != null:
		return
	var row: int = _focused()
	if event.is_action_pressed(&"menu_back") or event.is_action_pressed(&"pause"):
		get_viewport().set_input_as_handled()
		closed.emit()
	elif event.is_action_pressed(&"move_up") or event.is_action_pressed(&"ui_up"):
		get_viewport().set_input_as_handled()
		_rows[posmod(row - 1, _rows.size())].grab_focus()
	elif event.is_action_pressed(&"move_down") or event.is_action_pressed(&"ui_down"):
		get_viewport().set_input_as_handled()
		_rows[posmod(row + 1, _rows.size())].grab_focus()
	elif (event.is_action_pressed(&"move_left") or event.is_action_pressed(&"ui_left")) and row < BACK_ROW:
		get_viewport().set_input_as_handled()
		_change(row, -1)
	elif (event.is_action_pressed(&"move_right") or event.is_action_pressed(&"ui_right")) and row < BACK_ROW:
		get_viewport().set_input_as_handled()
		_change(row, 1)
