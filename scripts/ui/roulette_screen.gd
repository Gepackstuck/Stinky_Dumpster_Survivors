class_name RouletteScreen
extends CanvasLayer
## Рулетка модификатора (после Ларька, если вступил в кучу): телевизор щёлкает каналы и застревает на выпавшем,
## потом сценка показывает, что ждёт на волне. Сама доигрывает и отдаёт результат (EventBus.roulette_done),
## после паузы показ можно пропустить кнопкой.

const SCREEN: Rect2 = Rect2(80.0, 34.0, 320.0, 140.0)

var _root: Control
var _channels: TvChannels
var _demo: ModDemo = null
var _title: Label
var _line: Label
var _facts: Label
var _hint: Label
var _skippable: bool = false
var _skipped: bool = false


func _ready() -> void:
	layer = 30
	process_mode = Node.PROCESS_MODE_ALWAYS
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.visible = false
	add_child(_root)
	SafeFrame.attach(_root)
	var solid: Panel = Panel.new()   # плотная подложка: мир под рулеткой не просвечивает
	var box: StyleBoxFlat = StyleBoxFlat.new()
	box.bg_color = Color(0.05, 0.02, 0.05, 0.96)
	solid.add_theme_stylebox_override(&"panel", box)
	solid.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.add_child(solid)
	_channels = TvChannels.new()
	_channels.position = SCREEN.position
	_channels.size = SCREEN.size
	_channels.flipped.connect(func() -> void: AudioManager.play_sfx(&"roulette_tick", 0.05))
	_root.add_child(_channels)
	_title = _label(Vector2(0.0, 12.0), Color(0.97, 1.0, 0.0), 1.5)
	_line = _label(Vector2(0.0, 180.0), Color.WHITE, 1.0)
	_facts = _label(Vector2(0.0, 194.0), Balance.RUSH_COLOR, 1.0)
	_hint = _label(Vector2(0.0, 254.0), Color(0.6, 0.6, 0.65), 1.0)
	EventBus.roulette_requested.connect(_spin)


func _label(pos: Vector2, color: Color, s: float) -> Label:
	var l: Label = Label.new()
	l.position = pos
	l.size = Vector2(480.0 / s, 12.0)
	l.scale = Vector2.ONE * s
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_color_override(&"font_color", color)
	l.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	l.add_theme_constant_override(&"shadow_offset_x", 1)
	l.add_theme_constant_override(&"shadow_offset_y", 1)
	_root.add_child(l)
	return l


func _input(event: InputEvent) -> void:
	if not _skippable or not event.is_pressed() or event.is_echo():
		return
	if event.is_action(&"ui_accept") or event.is_action(&"dash") or event is InputEventMouseButton:
		_skipped = true
		get_viewport().set_input_as_handled()


func _spin() -> void:
	var result: StringName = Profile.next_mod()
	var others: Array = Balance.WAVE_MODS.duplicate()
	others.erase(result)
	others.shuffle()
	if _demo != null:
		_demo.queue_free()
		_demo = null
	_skipped = false
	_title.text = "ЩЁЛКАЕМ КАНАЛЫ..."
	_line.text = ""
	_facts.text = ""
	_hint.text = ""
	_channels.visible = true
	_root.visible = true
	get_tree().paused = true
	var gap: float = Balance.ROULETTE_FLIP_FIRST_SEC
	var spent: float = 0.0
	var at: int = 0
	while spent < Balance.ROULETTE_SPIN_SEC:
		_channels.tune(others[at % others.size()])
		await get_tree().create_timer(gap, true).timeout
		spent += gap
		gap *= Balance.ROULETTE_FLIP_SLOWDOWN
		at += 1
	_channels.tune(result)
	await get_tree().create_timer(Balance.ROULETTE_LAND_SEC, true).timeout
	AudioManager.play_sfx(&"roulette_win", 0.0)
	_reveal(result)
	await _hold()
	_skippable = false
	_root.visible = false
	get_tree().paused = false
	EventBus.roulette_done.emit(result)


func _reveal(result: StringName) -> void:
	var data: Dictionary = Balance.WAVE_MOD_DATA[result]
	_channels.visible = false
	_demo = ModDemo.new()
	_demo.position = SCREEN.position
	_demo.size = SCREEN.size
	_root.add_child(_demo)
	_demo.show_mod(result)
	_title.text = tr("ВЫПАЛО: %s!") % tr(data["title"])
	_line.text = data["line"]
	_facts.text = "\n".join(ModFacts.lines(result, GameState.wave + 1))


func _hold() -> void:
	var left: float = Balance.ROULETTE_SHOW_SEC
	while left > 0.0 and not _skipped:
		await get_tree().process_frame
		var delta: float = get_process_delta_time()
		left -= delta
		if not _skippable and Balance.ROULETTE_SHOW_SEC - left >= Balance.ROULETTE_SKIP_AFTER_SEC:
			_skippable = true
			_hint.text = "ПРОБЕЛ - ДАЛЬШЕ"
