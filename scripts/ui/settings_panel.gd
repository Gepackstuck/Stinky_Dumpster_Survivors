class_name SettingsPanel
extends Control
## Настройки (из главного меню и паузы): ЗВУКИ / МУЗЫКА (громкость шагами), ПОЛНЫЙ ЭКРАН, ТРЯСКА ЭКРАНА, НАЗАД.
## W/S (крестовина) - строка, A/D - менять, пробел/A - переключить, Esc/B - назад. Сохраняет в Settings.

signal closed

const UI_BUTTONS: GDScript = preload("res://scripts/ui/ui_buttons.gd")
const STEP: float = 0.1

const BAR_X: float = 96.0
const BAR_W: float = 98.0

var _rows: Array[Button] = []
var _bars: Array[OsdBar] = []


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	process_mode = Node.PROCESS_MODE_ALWAYS
	z_index = 110
	var back: Panel = Panel.new()
	back.add_theme_stylebox_override(&"panel", OsdStyle.panel())
	back.position = Vector2(110.0, 26.0)
	back.size = Vector2(260.0, 218.0)
	add_child(back)
	OsdStyle.header(back, tr("SET_TITLE"), "CH 02", 2.0, back.size.x)
	for i: int in 11:
		var b: Button = Button.new()
		b.position = Vector2(140.0, 46.0 + i * 16.0)
		b.size = Vector2(200.0, 16.0)
		UI_BUTTONS.skin(b, i)
		b.pressed.connect(_on_press.bind(i))
		add_child(b)
		_rows.append(b)
	for i: int in 2:
		var bar: OsdBar = OsdBar.new()
		bar.position = Vector2(BAR_X, 3.0)
		bar.size = Vector2(BAR_W, 10.0)
		_rows[i].alignment = HORIZONTAL_ALIGNMENT_LEFT
		_rows[i].add_child(bar)
		_rows[i].gui_input.connect(_on_slider_input.bind(i))
		_bars.append(bar)
	UI_BUTTONS.add_focus_arrows(_rows)
	var hint: Label = Label.new()
	hint.text = InputMode.hint(tr("SET_HINT"), "СТРЕЛКИ - СТРОКА/МЕНЯТЬ   B - НАЗАД")
	hint.position = Vector2(110.0, 230.0)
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
	_rows[2].text = "%s: %s" % [tr("SET_FULLSCREEN"), tr("SET_YES") if Settings.fullscreen else tr("SET_NO")]
	_rows[3].text = "%s: %s" % [tr("SET_SHAKE"), tr("SET_YES") if Settings.screen_shake else tr("SET_NO")]
	_rows[4].text = "%s: %s" % [tr("SET_LANGUAGE"), Settings.language.to_upper()]
	_rows[5].text = "%s: %s" % [tr("SET_VICTORY"), tr("SET_YES") if Settings.victory_cutscene else tr("SET_NO")]
	_rows[6].text = "%s: %s" % [tr("SET_DMG_NUMBERS"), tr(["SET_NO", "SET_CRITS", "SET_ALL"][Settings.damage_numbers])]
	_rows[7].text = "%s: %s" % [tr("SET_ART"), tr("SET_ART_REAL") if Settings.art_style == "new" else tr("SET_ART_PIXEL")]
	_rows[8].text = "%s: %s" % [tr("SET_FX"), tr(["SET_FX_LOW", "SET_FX_MID", "SET_FX_HIGH"][Settings.fx_quality])]
	_rows[9].text = "%s: %s" % [tr("SET_IMPACT"), tr(["SET_IMPACT_OFF", "SET_IMPACT_MID", "SET_IMPACT_MAX"][Settings.impact])]
	_rows[10].text = tr("SET_BACK")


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
			Settings.art_style = "pixel" if Settings.art_style == "new" else "new"
			ArtStyle.apply_ui()
		8:
			Settings.fx_quality = posmod(Settings.fx_quality + (dir if dir != 0 else 1), 3)
		9:
			Settings.impact = posmod(Settings.impact + (dir if dir != 0 else 1), 3)
	Settings.save()
	_refresh()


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
	if row == 10:
		closed.emit()
	else:
		_change(row, 1 if row < 2 else 0)


func _input(event: InputEvent) -> void:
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
	elif (event.is_action_pressed(&"move_left") or event.is_action_pressed(&"ui_left")) and row < 10:
		get_viewport().set_input_as_handled()
		_change(row, -1)
	elif (event.is_action_pressed(&"move_right") or event.is_action_pressed(&"ui_right")) and row < 10:
		get_viewport().set_input_as_handled()
		_change(row, 1)
