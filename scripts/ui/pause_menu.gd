class_name PauseMenu
extends CanvasLayer
## Простейшее меню паузы по Esc: продолжить / заново / выйти.

const BESTIARY: GDScript = preload("res://scripts/ui/bestiary.gd")
const UI_BUTTONS: GDScript = preload("res://scripts/ui/ui_buttons.gd")

@onready var _root: Control = $Root
@onready var _panel: Panel = $Root/Panel
@onready var _resume: Button = $Root/Resume
@onready var _inventory_button: Button = $Root/Inventory
@onready var _restart: Button = $Root/Restart
@onready var _quit: Button = $Root/Quit

var _menu_button: Button = null
var _confirm: Control = null
var _confirm_yes: Button = null
var _confirm_no: Button = null
var _confirm_text: Label = null
var _confirm_action: Callable = Callable()
var _confirm_return: Button = null
var _bestiary_button: Button = null
var _bestiary: Control = null
var _inventory: InventoryPanel = null
var _settings_button: Button = null
var _quick: Label = null
var _pause_icon: Control = null
var _pause_timer: Label = null
var _focus_lost: bool = false
var _settings: SettingsPanel = null   # активные наборы оружия (классы) справа от оружия


func _ready() -> void:
	SafeFrame.attach(_root)
	_root.hide()
	_root.visibility_changed.connect(_on_root_visibility)
	_resume.pressed.connect(_close)
	_restart.pressed.connect(func() -> void: _ask("НАЧАТЬ ЗАНОВО?\nВЕСЬ ПРОГРЕСС ЗАБЕГА\nПРОПАДЁТ.", "ДА, ЗАНОВО", _on_restart))
	_inventory_button.pressed.connect(_open_inventory)
	_build_inventory()
	_quit.pressed.connect(func() -> void: _ask("ТОЧНО ВЫЙТИ ИЗ ИГРЫ?\nВСЁ ЗАКРОЕТСЯ, ПРОГРЕСС ЗАБЕГА\nПРОПАДЁТ.", "ДА, ВАЛЮ ОТСЮДА", func() -> void: get_tree().quit()))
	_build_menu_button()
	_build_confirm()
	_panel.add_theme_stylebox_override(&"panel", OsdStyle.panel())
	OsdStyle.header(_panel, "", "", 2.0, _panel.size.x)
	_build_pause_header()
	_build_quick_pause()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_focus_lost = not Profile.sandbox
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN:
		_focus_lost = false


func _process(_delta: float) -> void:
	if _focus_lost and not get_tree().paused and GameState.wave > 0 and GameState.run_active:
		_open()


func _build_quick_pause() -> void:
	_quick = Label.new()
	_quick.text = tr("QUICK_PAUSE")
	_quick.set_anchors_preset(Control.PRESET_CENTER)
	_quick.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_quick.grow_vertical = Control.GROW_DIRECTION_BOTH
	_quick.add_theme_color_override(&"font_color", OsdStyle.HILITE)
	_quick.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_quick.add_theme_constant_override(&"shadow_offset_x", 1)
	_quick.add_theme_constant_override(&"shadow_offset_y", 1)
	_quick.add_theme_font_size_override(&"font_size", 20)
	_quick.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_quick.hide()
	add_child(_quick)
	var blink: Tween = _quick.create_tween().set_loops()
	blink.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	blink.tween_property(_quick, "modulate:a", 0.35, 0.6)
	blink.tween_property(_quick, "modulate:a", 1.0, 0.6)


func _build_pause_header() -> void:
	_pause_icon = Control.new()
	_pause_icon.position = Vector2(6.0, 8.0)
	_pause_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i: int in 2:
		var bar: Panel = Panel.new()
		bar.add_theme_stylebox_override(&"panel", OsdStyle.box(OsdStyle.HILITE, OsdStyle.HILITE, 0))
		bar.position = Vector2(i * 5.0, 0.0)
		bar.size = Vector2(3.0, 9.0)
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_pause_icon.add_child(bar)
	_panel.add_child(_pause_icon)
	var title: Label = Label.new()
	title.text = tr("PAUSE_TITLE")
	title.position = Vector2(20.0, 7.0)
	title.add_theme_color_override(&"font_color", OsdStyle.TEXT)
	title.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	title.add_theme_constant_override(&"shadow_offset_x", 1)
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(title)
	_pause_timer = Label.new()
	_pause_timer.position = Vector2(_panel.size.x - 60.0, 7.0)
	_pause_timer.size = Vector2(54.0, 12.0)
	_pause_timer.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_pause_timer.add_theme_color_override(&"font_color", OsdStyle.HILITE)
	_pause_timer.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_pause_timer.add_theme_constant_override(&"shadow_offset_x", 1)
	_pause_timer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(_pause_timer)
	var blink: Tween = _pause_icon.create_tween().set_loops()
	blink.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	blink.tween_property(_pause_icon, "modulate:a", 0.15, 0.5)
	blink.tween_property(_pause_icon, "modulate:a", 1.0, 0.5)


## Пятая кнопка «В главное меню» (с подтверждением) - кнопки сдвигаются теснее.
func _build_menu_button() -> void:
	var ys: Array[float] = [90.0, 107.0, 124.0, 141.0, 158.0, 199.0]   # перед «валить» большой отступ: кнопка опасная
	_bestiary_button = Button.new()
	_bestiary_button.text = "БЕСТИАРИЙ"
	_bestiary_button.size = _quit.size
	_root.add_child(_bestiary_button)
	_bestiary_button.pressed.connect(_open_bestiary)
	var order: Array[Button] = [_resume, _inventory_button, _bestiary_button, _restart, null, _quit]
	_menu_button = Button.new()
	_menu_button.text = tr("PAUSE_TO_MENU")
	_menu_button.size = _quit.size
	var skinned: Array[Button] = [_resume, _inventory_button, _bestiary_button, _restart, _menu_button, _quit]
	for i: int in skinned.size():
		UI_BUTTONS.skin(skinned[i], i)
	_root.add_child(_menu_button)
	order[4] = _menu_button
	for i: int in order.size():
		order[i].position = Vector2(order[i].position.x if i != 4 and i != 2 else _quit.position.x, ys[i])
		order[i].size.y = 16.0
	_menu_button.pressed.connect(func() -> void: _ask("ТОЧНО В МЕНЮ?\nВЕСЬ ПРОГРЕСС ЗАБЕГА\nПРОПАДЁТ.", "ДА, ПРОПАДАЙ", func() -> void: SceneFlow.go("res://scenes/ui/main_menu.tscn", Vector2.UP)))
	_quit.text = tr("PAUSE_QUIT")
	_resume.text = tr("PAUSE_RESUME")
	_inventory_button.text = tr("PAUSE_INVENTORY")
	_restart.text = tr("PAUSE_RESTART")
	_quit.add_theme_color_override(&"font_color", Color(1.0, 0.1, 0.2))
	_quit.add_theme_color_override(&"font_hover_color", Color(1.0, 0.1, 0.2))
	_quit.add_theme_color_override(&"font_focus_color", Color(1.0, 1.0, 1.0))
	UI_BUTTONS.skin_danger(_quit)
	_settings_button = Button.new()
	_settings_button.text = tr("MENU_SETTINGS")
	_settings_button.size = Vector2(_quit.size.x, 16.0)
	_settings_button.position = Vector2(_quit.position.x, 175.0)
	UI_BUTTONS.skin(_settings_button, 3)
	_root.add_child(_settings_button)
	_settings_button.pressed.connect(func() -> void:
		_settings = SettingsPanel.new()
		_settings.closed.connect(func() -> void:
			_settings.queue_free()
			_settings = null
			_settings_button.grab_focus())
		_root.add_child(_settings))
	UI_BUTTONS.add_focus_arrows([_resume, _inventory_button, _bestiary_button, _restart, _menu_button, _settings_button, _quit])


## Спросить подтверждение: текст, подпись «да» и действие.
func _ask(question: String, yes_text: String, action: Callable) -> void:
	_confirm_text.text = question
	_confirm_yes.text = yes_text
	_confirm_action = action
	_confirm_return = _restart if _restart.has_focus() else (_menu_button if _menu_button.has_focus() else _quit)
	_confirm.show()
	_confirm_no.grab_focus()


func _build_confirm() -> void:
	_confirm = Control.new()
	_confirm.set_anchors_preset(Control.PRESET_FULL_RECT)
	_confirm.hide()
	var back: ColorRect = ColorRect.new()
	back.color = Color(0.03, 0.02, 0.04, 0.96)
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	_confirm.add_child(back)
	var text: Label = Label.new()
	_confirm_text = text
	text.position = Vector2(0.0, 80.0)
	text.size = Vector2(480.0, 50.0)
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	text.add_theme_color_override(&"font_color", Color(0.968627, 1.0, 0.0))
	_confirm.add_child(text)
	_confirm_yes = Button.new()
	_confirm_yes.text = "ДА, ПРОПАДАЙ"
	_confirm_yes.position = Vector2(100.0, 150.0)
	_confirm_yes.size = Vector2(130.0, 22.0)
	UI_BUTTONS.skin(_confirm_yes, 4)
	_confirm.add_child(_confirm_yes)
	_confirm_no = Button.new()
	_confirm_no.text = "НЕТ, ЕЩЁ ПОЖИВУ"
	_confirm_no.position = Vector2(250.0, 150.0)
	_confirm_no.size = Vector2(130.0, 22.0)
	UI_BUTTONS.skin(_confirm_no, 0)
	_confirm.add_child(_confirm_no)
	_confirm.z_index = 100
	_root.add_child(_confirm)
	UI_BUTTONS.add_focus_arrows([_confirm_yes, _confirm_no])
	_confirm_yes.pressed.connect(func() -> void: _confirm_action.call())
	_confirm_no.pressed.connect(func() -> void:
		_confirm.hide()
		_confirm_return.grab_focus())


func _input(event: InputEvent) -> void:
	if not _root.visible:
		return
	if _confirm.visible:
		if event.is_action_pressed(&"move_left") or event.is_action_pressed(&"move_right") or event.is_action_pressed(&"ui_left") or event.is_action_pressed(&"ui_right"):
			get_viewport().set_input_as_handled()
			(_confirm_no if _confirm_yes.has_focus() else _confirm_yes).grab_focus()
		return
	if _bestiary != null or _settings != null:
		return
	if _inventory.visible:
		if event.is_action_pressed(&"ui_cancel"):
			get_viewport().set_input_as_handled()
			_inventory.hide()
			_inventory_button.grab_focus()
		return
	var step: int = 0
	if event.is_action_pressed(&"move_up"):
		step = -1
	elif event.is_action_pressed(&"move_down"):
		step = 1
	if step == 0:
		return
	get_viewport().set_input_as_handled()  # W/S и стрелки — между кнопками
	var buttons: Array[Button] = [_resume, _inventory_button, _bestiary_button, _restart, _menu_button, _settings_button, _quit]
	var current: int = 0
	for i: int in buttons.size():
		if buttons[i].has_focus():
			current = i
	buttons[posmod(current + step, buttons.size())].grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"quick_pause"):
		if _root.visible:
			return
		if _quick.visible:
			get_viewport().set_input_as_handled()
			_quick.hide()
			get_tree().paused = false
		elif not get_tree().paused and GameState.wave > 0 and GameState.run_active:
			get_viewport().set_input_as_handled()
			_quick.show()
			get_tree().paused = true
		return
	if _quick.visible and event.is_action_pressed(&"pause"):
		get_viewport().set_input_as_handled()
		_quick.hide()
		_open()
		return
	if not event.is_action_pressed(&"pause") and not (_root.visible and event.is_action_pressed(&"menu_back")):
		return
	get_viewport().set_input_as_handled()
	if _bestiary != null or _settings != null:
		return
	if _confirm.visible:
		_confirm.hide()
		_confirm_return.grab_focus()
	elif _inventory.visible:
		_inventory.hide()
		_inventory_button.grab_focus()
	elif _root.visible:
		_close()
	elif not get_tree().paused and GameState.wave > 0 and (GameState.run_active or get_tree().get_first_node_in_group(&"player") != null):   # после победы тоже (идёшь к воротам)
		_open()


func _on_root_visibility() -> void:
	if _root.visible:
		ArtStyle.dock_open(&"top")
	else:
		ArtStyle.dock_close()


func _open() -> void:
	var secs: int = GameState.hp_history.size()
	_pause_timer.text = "%02d:%02d" % [secs / 60, secs % 60]
	_root.show()
	get_tree().paused = true
	_resume.grab_focus()


func _open_bestiary() -> void:
	_bestiary = BESTIARY.new()
	_bestiary.closed.connect(func() -> void:
		_bestiary.queue_free()
		_bestiary = null
		_bestiary_button.grab_focus())
	_root.add_child(_bestiary)


func _close() -> void:
	_inventory.hide()
	_root.hide()
	get_tree().paused = false


func _on_restart() -> void:
	get_tree().paused = false
	get_tree().reload_current_scene()


## Экран «хлам и статы»: отдельная панель.
func _build_inventory() -> void:
	_inventory = InventoryPanel.new()
	_inventory.hide()
	_inventory.z_index = 100
	_root.add_child(_inventory)


func _open_inventory() -> void:
	_inventory.refresh()
	_inventory.show()
	_inventory.focus_first()
