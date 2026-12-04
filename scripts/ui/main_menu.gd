class_name MainMenu
extends Control
## Главное меню: «Погнали» ведёт на кладбище, «Я ливаю» закрывает игру.

const CASSETTE_SCENE: String = "res://scenes/ui/cassette_select.tscn"
const BESTIARY: GDScript = preload("res://scripts/ui/bestiary.gd")
const UI_BUTTONS: GDScript = preload("res://scripts/ui/ui_buttons.gd")
const SCREEN: Vector2 = Vector2(480.0, 270.0)
const GROUND: Texture2D = preload("res://assets/sprites/ground_tile.png")
const COL_X: float = 22.0
const COL_W: float = 170.0
const COL_TOP: float = 26.0
const COL_H: float = 224.0
const SHOWCASE: Rect2 = Rect2(204.0, 24.0, 264.0, 226.0)

var _continue: Button
var _start: Button
var _quit: Button
var _bestiary_button: Button
var _bestiary: Control = null


var _settings_button: Button = null
var _daily_button: Button = null
var _seed_button: Button = null
var _seed_panel: SeedPanel = null
var _modes_panel: ModesPanel = null
var _settings: SettingsPanel = null
var _showcase: MenuShowcase = null
var _hint: Label = null


func _ready() -> void:
	SafeFrame.attach(self)
	if LaunchScene.wanted():
		LaunchScene.play(get_tree())
	AudioManager.play_music(&"menu")
	var back: ColorRect = ColorRect.new()
	back.color = Color(0.05, 0.07, 0.05)
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(back)
	var ground: TextureRect = TextureRect.new()
	ground.texture = GROUND
	ground.stretch_mode = TextureRect.STRETCH_TILE
	ground.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	ground.modulate = Color(0.32, 0.4, 0.3)
	ground.size = SCREEN
	ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ground)
	OsdStyle.header(self, tr("MENU_TAGLINE"), "CH 01", 0.0, SCREEN.x)
	_showcase = MenuShowcase.new()
	add_child(_showcase)
	_showcase.setup(SHOWCASE)
	var has_save: bool = GameState.has_saved_run()
	var count: int = 7 if has_save else 6
	var top: float = COL_TOP
	var step: float = minf(floorf(COL_H / count), 34.0)
	var slot: int = 0
	var focus_order: Array[Button] = []
	if has_save:
		_continue = _button(tr("MENU_CONTINUE"), top)
		slot = 1
		focus_order.append(_continue)
	_start = _button(tr("MENU_PLAY"), top + step * slot)
	_daily_button = _button(tr("MENU_DAILY"), top + step * (slot + 1))
	_seed_button = _button(tr("РЕЖИМЫ"), top + step * (slot + 2))
	_bestiary_button = _button(tr("MENU_BESTIARY"), top + step * (slot + 3))
	_settings_button = _button(tr("MENU_SETTINGS"), top + step * (slot + 4))
	_quit = _button(tr("MENU_QUIT"), top + step * (slot + 5))
	focus_order.append_array([_start, _daily_button, _seed_button, _bestiary_button, _settings_button, _quit])
	for b: Button in focus_order:
		b.size.y = minf(step - 4.0, 28.0)
	if has_save:
		UI_BUTTONS.skin(_continue, 1)
		_continue.pressed.connect(func() -> void:
			if GameState.begin_resume():
				SceneFlow.go("res://scenes/levels/main.tscn", Vector2.DOWN))
	UI_BUTTONS.skin(_seed_button, 5)
	_seed_button.pressed.connect(_open_modes)
	UI_BUTTONS.skin(_daily_button, 1)
	_daily_button.pressed.connect(_start_daily)
	var best: int = int(Profile.daily_best.get(str(GameState.today_seed()), 0))
	_daily_button.text = tr("MENU_DAILY") + (" (%d)" % best if best > 0 else "")
	UI_BUTTONS.skin(_start, 0)
	UI_BUTTONS.skin(_bestiary_button, 2)
	UI_BUTTONS.skin(_settings_button, 3)
	UI_BUTTONS.skin(_quit, 4)
	_settings_button.pressed.connect(_open_settings)
	_bestiary_button.pressed.connect(_open_bestiary)
	_start.pressed.connect(func() -> void:
		GameState.daily = false
		GameState.seed_word = ""
		GameState.mode = &""
		AudioManager.play_sfx(&"console_grab", 0.0)
		SceneFlow.go(CASSETTE_SCENE, Vector2.DOWN))
	_quit.pressed.connect(func() -> void: get_tree().quit())
	UI_BUTTONS.add_focus_arrows(focus_order)
	focus_order[0].grab_focus()
	_hint = _title(tr("MENU_HINT"), 254.0, OsdStyle.TEXT, Color.BLACK)


func _show_menu(on: bool) -> void:
	if on:
		ArtStyle.dock_close()
	else:
		ArtStyle.dock_open(&"top")
	_showcase.visible = on
	_hint.visible = on
	for child: Node in get_children():
		if child is Button or (child is TextureRect and child.z_index == 50):
			child.visible = on


func _title(text: String, y: float, color: Color, shadow: Color) -> Label:
	var label: Label = Label.new()
	label.text = text
	label.position = Vector2(0.0, y)
	label.size = Vector2(SCREEN.x, 12.0)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_shadow_color", shadow)
	label.add_theme_constant_override(&"shadow_offset_x", 1)
	label.add_theme_constant_override(&"shadow_offset_y", 1)
	add_child(label)
	return label


func _button(text: String, y: float) -> Button:
	var button: Button = Button.new()
	button.text = text
	button.position = Vector2(COL_X, y)
	button.size = Vector2(COL_W, 28.0)
	add_child(button)
	return button


## Ежедневка: герой дня, опасность ГНИЛЬ, один сид на всех - сразу на арену.
func _start_daily() -> void:
	GameState.seed_word = ""
	GameState.mode = &""
	GameState.daily = true
	GameState.daily_seed = GameState.today_seed()
	GameState.character = Balance.CHARACTER_ORDER[GameState.daily_seed % Balance.CHARACTER_ORDER.size()]
	GameState.danger = Balance.DAILY_DANGER
	SceneFlow.go("res://scenes/levels/main.tscn", Vector2.DOWN)


func _open_modes() -> void:
	_show_menu(false)
	_modes_panel = ModesPanel.new()
	_modes_panel.closed.connect(_close_modes)
	_modes_panel.chosen.connect(func(mode: StringName) -> void:
		_close_modes()
		if mode == &"seed":
			_open_seed()
			return
		GameState.daily = false
		GameState.seed_word = ""
		GameState.mode = mode   # героя и опасность - на кладбище, режим включится в reset_run
		if mode == &"duel":   # Н31: общий сид на оба раунда
			GameState.duel_scores = []
			GameState.seed_word = SeedPanel.RANDOM_WORDS[randi() % SeedPanel.RANDOM_WORDS.size()] + str(randi() % 100)
		SceneFlow.go(CASSETTE_SCENE, Vector2.DOWN))
	add_child(_modes_panel)


func _close_modes() -> void:
	if _modes_panel != null:
		_modes_panel.queue_free()
		_modes_panel = null
	_show_menu(true)
	_seed_button.grab_focus()


func _open_seed() -> void:
	_show_menu(false)
	_seed_panel = SeedPanel.new()
	_seed_panel.closed.connect(func() -> void:
		_seed_panel.queue_free()
		_seed_panel = null
		_show_menu(true)
		_seed_button.grab_focus())
	_seed_panel.chosen.connect(func(word: String) -> void:
		GameState.daily = false
		GameState.mode = &""
		GameState.seed_word = word   # сид сработает в reset_run; героя и опасность выбираешь на кладбище
		SceneFlow.go(CASSETTE_SCENE, Vector2.DOWN))
	add_child(_seed_panel)


func _open_settings() -> void:
	_show_menu(false)
	_settings = SettingsPanel.new()
	_settings.closed.connect(func() -> void:
		_settings.queue_free()
		_settings = null
		_show_menu(true)
		_settings_button.grab_focus())
	add_child(_settings)


func _open_bestiary() -> void:
	_show_menu(false)
	_bestiary = BESTIARY.new()
	_bestiary.closed.connect(func() -> void:
		_bestiary.queue_free()
		_bestiary = null
		_show_menu(true)
		_bestiary_button.grab_focus())
	add_child(_bestiary)


func _input(event: InputEvent) -> void:
	if _bestiary != null or _settings != null or _seed_panel != null or _modes_panel != null:
		return
	var step: int = 0
	if event.is_action_pressed(&"move_up") or event.is_action_pressed(&"ui_up"):
		step = -1
	elif event.is_action_pressed(&"move_down") or event.is_action_pressed(&"ui_down"):
		step = 1
	if step != 0:
		get_viewport().set_input_as_handled()
		var order: Array[Button] = [_start, _daily_button, _seed_button, _bestiary_button, _settings_button, _quit]
		if _continue != null:
			order.push_front(_continue)
		var at: int = 0
		for i: int in order.size():
			if order[i].has_focus():
				at = i
		order[posmod(at + step, order.size())].grab_focus()
