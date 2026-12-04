class_name CassetteSelect
extends Control

const TEX: GDScript = preload("res://scripts/systems/tex.gd")
const MENU_SCENE: String = "res://scenes/ui/main_menu.tscn"
const GAME_SCENE: String = "res://scenes/levels/main.tscn"
const SCREEN: Vector2 = Vector2(480.0, 270.0)
const BOOK: GDScript = preload("res://scripts/ui/weapon_book.gd")

const YELLOW: Color = Color(0.45, 0.04, 0.08)
const PINK: Color = Color(0.42, 0.03, 0.36)
const GREEN: Color = Color(0.04, 0.32, 0.06)
const RED: Color = Color(0.68, 0.05, 0.04)
const WHITE: Color = ShelfStyle.INK
const GREY: Color = ShelfStyle.INK
const CYAN: Color = Color(0.04, 0.16, 0.46)

const CARD_X: float = 278.0
const CARD_Y: float = 20.0
const CARD_W: float = 198.0
const CARD_H: float = 190.0
const HERO_AT: Vector2 = Vector2(253.0, 204.0)
const HERO_BOX: Vector2 = Vector2(42.0, 66.0)
const SIGN: Rect2 = Rect2(222.0, 2.0, 104.0, 15.0)
const HINT_TAPE: Rect2 = Rect2(3.0, 248.0, 372.0, 22.0)

var selected_index: int = 0
var _ids: Array[StringName] = []
var _fresh: Array[StringName] = []
var _cassettes: Array[Control] = []
var _cassette_pics: Array[TextureRect] = []
var _danger: int = 0
var _asking: bool = false
var _confirmed: bool = false
var _ask_ui: Control = null
var _danger_view: DangerScreen = null
var _time: float = 0.0
var _inserting: bool = false
var _shaking: bool = false
var _returning: bool = false
var _notes: NotesPanel = null
var _kennel: KennelPanel = null
var _book: Control = null
var _shelf: RejectShelf = null
var _marks: Array[TextureRect] = []
var _host: CanvasLayer
var _ui: Control
var _room: CassetteStage
var _starting: float = -1.0
var _launched: bool = false

var _title: Label
var _tagline: Label
var _plus: Label
var _minus: Label
var _weapon: Label
var _dash: Label
var _trait: Label
var _locked: Label
var _status: Label
var _portrait: ActorPortrait = null
var _pointer: Sprite2D = null
var _hint: Label
var _hint2: Label


func _ready() -> void:
	SafeFrame.attach(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	AudioManager.play_music(&"menu")
	ResourceLoader.load_threaded_request(GAME_SCENE)
	if Balance.CHARACTER_ORDER.all(func(h: StringName) -> bool: return Profile.is_unlocked(h)):
		Achievements.unlock(&"heroes_all")
	_ids = CharacterLibrary.ids().duplicate()
	_fresh = Profile.fresh_unlocks()
	selected_index = maxi(_ids.find(Profile.selected), 0)
	if not Profile.is_unlocked(_ids[selected_index]):
		selected_index = 0
	_danger = clampi(Profile.last_danger, 0, Profile.danger_unlocked)
	_build_stage()
	_build_header()
	_build_grid()
	_build_card()
	_build_hint()
	_build_insert_button()
	_build_top_buttons()
	_build_marks()
	_build_ask()
	_room.unlocked = Profile.danger_unlocked
	_refresh()
	Profile.announce(_fresh)
	var kind: StringName = SceneFlow.return_kind if SceneFlow.from_arena else &""
	SceneFlow.from_arena = false
	SceneFlow.return_kind = &""
	_start_return(kind)


func _build_stage() -> void:
	_host = CanvasLayer.new()
	_host.layer = Balance.LAUNCH_LAYER
	add_child(_host)
	_room = CassetteStage.new()
	add_child(_room)
	_room.build(_host)
	_ui = Control.new()
	_ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_host.add_child(_ui)
	SafeFrame.attach(_ui)


func _cell_size() -> Vector2:
	return CassetteShelf.cell_size()


func _build_header() -> void:
	_ui.add_child(ShelfStyle.panel(ShelfStyle.PLANK, SIGN.position, SIGN.size, Vector2(8.0, 4.0)))
	_label(tr("CASSETTE_TITLE"), SIGN.position + Vector2(0.0, 3.0), SIGN.size.x, ShelfStyle.CHALK, HORIZONTAL_ALIGNMENT_CENTER)


func _build_grid() -> void:
	for i: int in _ids.size():
		var id: StringName = _ids[i]
		var root: Control = Control.new()
		root.position = _cell_pos(i)
		root.size = _cell_size()
		root.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_ui.add_child(root)
		_cassettes.append(root)
		var pic: TextureRect = TextureRect.new()
		pic.size = Vector2(86.0, 56.0)
		pic.scale = Vector2.ONE * Balance.CASSETTE_SCALE
		pic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pic.self_modulate = Color.TRANSPARENT
		root.add_child(pic)
		_cassette_pics.append(pic)
		if id in _fresh:
			var dot: TextureRect = TextureRect.new()
			dot.texture = _dot_tex()
			dot.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			dot.position = Vector2(1.0, 1.0)
			dot.z_index = 2
			dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
			root.add_child(dot)
		var click: Button = Button.new()
		click.flat = true
		click.focus_mode = Control.FOCUS_NONE
		click.size = _cell_size()
		click.pressed.connect(_on_cassette_clicked.bind(i))
		click.mouse_entered.connect(_select.bind(i))
		root.add_child(click)


func _build_card() -> void:
	_ui.add_child(ShelfStyle.panel(ShelfStyle.CARD, Vector2(CARD_X, CARD_Y), Vector2(CARD_W, CARD_H), Vector2(12.0, 12.0)))
	_title = _label("", Vector2(CARD_X + 11.0, CARD_Y + 11.0), CARD_W - 22.0, YELLOW)
	_tagline = _label("", Vector2(CARD_X + 11.0, 0.0), CARD_W - 22.0, WHITE)
	_plus = _label("", Vector2(CARD_X + 11.0, 0.0), CARD_W - 22.0, GREEN)
	_minus = _label("", Vector2(CARD_X + 11.0, 0.0), CARD_W - 22.0, RED)
	_weapon = _label("", Vector2(CARD_X + 11.0, 0.0), CARD_W - 22.0, YELLOW)
	_dash = _label("", Vector2(CARD_X + 11.0, 0.0), CARD_W - 22.0, CYAN)
	_trait = _label("", Vector2(CARD_X + 11.0, 0.0), CARD_W - 22.0, PINK)
	_locked = _label("", Vector2(CARD_X + 11.0, 0.0), CARD_W - 22.0, RED)
	_locked.add_theme_font_size_override(&"font_size", 16)
	_status = _label("", Vector2(CARD_X + 11.0, 0.0), CARD_W - 22.0, WHITE)


func _build_ask() -> void:
	_ask_ui = Control.new()
	_ask_ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ask_ui.visible = false
	_host.add_child(_ask_ui)
	SafeFrame.attach(_ask_ui)
	_danger_view = DangerScreen.new()
	_ask_ui.add_child(_danger_view)
	_danger_view.build(_room.screen_area())
	_danger_view.stepped.connect(_set_danger)
	_danger_view.accepted.connect(_choose)


func _drive_ask(delta: float) -> void:
	_room.ask = move_toward(_room.ask, 1.0 if _asking else 0.0, delta / Balance.PICK_ASK_SEC)
	var leaving: float = clampf((_starting - Balance.PICK_DIVE_AT) / Balance.PICK_FADE_SEC, 0.0, 1.0) if _confirmed else 0.0
	_ask_ui.modulate.a = clampf(_room.ask * 3.0 - 2.0, 0.0, 1.0) * (1.0 - leaving)
	_ask_ui.visible = _ask_ui.modulate.a > 0.0
	if not _inserting and not _returning:
		_ui.modulate.a = 1.0 - clampf(maxf(_room.ask * 3.0, _room.seated * 8.0), 0.0, 1.0)
	_ui.visible = _ui.modulate.a > 0.01


func _ask(on: bool) -> void:
	_asking = on
	if on:
		_danger_view.show_level(_danger, Profile.danger_unlocked)
		AudioManager.play_sfx(&"tape_load", 0.0)


func _back() -> void:
	_returning = true
	_ask(false)
	_danger = mini(_danger, Profile.danger_unlocked)
	await _eject()


func _build_hint() -> void:
	_ui.add_child(ShelfStyle.panel(ShelfStyle.TAPE, HINT_TAPE.position, HINT_TAPE.size, Vector2(6.0, 4.0)))
	_hint2 = _label("", HINT_TAPE.position + Vector2(8.0, 2.0), HINT_TAPE.size.x - 12.0, ShelfStyle.INK)
	_hint = _label("", HINT_TAPE.position + Vector2(8.0, 11.0), HINT_TAPE.size.x - 12.0, ShelfStyle.INK)
	_update_hint()
	InputMode.changed.connect(func(_pad: bool) -> void: _update_hint())


func _top_button(text: String, pos: Vector2, width: float, action: Callable) -> void:
	var button: Button = Button.new()
	button.text = text
	button.position = pos
	button.size = Vector2(width, 16.0)
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(action)
	ShelfStyle.skin_button(button)
	_ui.add_child(button)


func _build_top_buttons() -> void:
	_top_button(tr("БРАК (B)"), Vector2(164.0, 1.0), 54.0, _toggle_shelf)
	_top_button(tr("МЕНЮ (ESC)"), Vector2(4.0, 1.0), 80.0, _to_menu)
	_top_button(tr("ЗАПИСКИ (N)"), Vector2(88.0, 1.0), 72.0, _toggle_notes)
	_top_button(tr("ОРУЖИЕ (TAB)"), Vector2(SCREEN.x - 84.0, 1.0), 80.0, _toggle_book)
	if Profile.dog_owned:
		_top_button(tr("ПЁС (P)"), Vector2(SCREEN.x - 150.0, 1.0), 62.0, _toggle_kennel)
		if Profile.dog_pending_name:
			_toggle_kennel.call_deferred()
	if Profile.last_quest_note != "":
		var done: Label = _label(Profile.last_quest_note, Vector2(0.0, 26.0), SCREEN.x, YELLOW, HORIZONTAL_ALIGNMENT_CENTER)
		done.z_index = 50
		var tw: Tween = done.create_tween()
		tw.tween_interval(3.0)
		tw.tween_property(done, ^"modulate:a", 0.0, 0.8)
		tw.tween_callback(done.queue_free)
		Profile.last_quest_note = ""


func _build_marks() -> void:
	for d: int in Balance.DANGER_LEVELS.size():
		var mark: TextureRect = TextureRect.new()
		mark.texture = TEX.load_tex("res://assets/ui/mark_empty.png")
		mark.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
		mark.position = Vector2(CARD_X + 11.0 + d * 8.0, CARD_Y + CARD_H - 13.0)
		_ui.add_child(mark)
		_marks.append(mark)


func _refresh_marks(id: StringName, unlocked: bool) -> void:
	var won: Array = Profile.hero_wins.get(id, [])
	for d: int in _marks.size():
		_marks[d].visible = unlocked
		_marks[d].texture = TEX.load_tex("res://assets/ui/mark_%d.png" % d if d in won else "res://assets/ui/mark_empty.png")


func _build_insert_button() -> void:
	var button: Button = Button.new()
	button.text = tr("CASSETTE_INSERT")
	button.position = Vector2(382.0, 244.0)
	button.size = Vector2(90.0, 18.0)
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(_choose)
	ShelfStyle.skin_button(button)
	_ui.add_child(button)


func _cell_pos(i: int) -> Vector2:
	return CassetteShelf.cell(i)


func _cassette_tex(id: StringName, suffix: String) -> Texture2D:
	return TEX.load_tex("res://assets/hd/ui/cassettes/cassette_%s%s.png" % [id, suffix])


func _dot_tex() -> Texture2D:
	var img: Image = Image.create(6, 6, false, Image.FORMAT_RGBA8)
	for y: int in 6:
		for x: int in 6:
			var d: float = Vector2(x - 2.5, y - 2.5).length()
			img.set_pixel(x, y, Color(1.0, 0.85, 0.0, 1.0 if d <= 2.2 else 0.0))
	return ImageTexture.create_from_image(img)


func _label(text: String, pos: Vector2, width: float, color: Color, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var label: Label = Label.new()
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.custom_minimum_size = Vector2(width, 0.0)
	label.position = pos
	label.size = Vector2(width, 10.0)
	label.horizontal_alignment = align
	label.text = text
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_shadow_color", Color.BLACK if color == ShelfStyle.CHALK else Color.TRANSPARENT)
	label.add_theme_constant_override(&"shadow_offset_x", 1)
	label.add_theme_constant_override(&"shadow_offset_y", 1)
	_ui.add_child(label)
	return label


func _label_h(l: Label) -> float:
	if not l.visible or l.text.strip_edges() == "":
		return 0.0
	var lines: int = 1 if l.autowrap_mode == TextServer.AUTOWRAP_OFF else l.get_line_count()
	return lines * (l.get_line_height() + l.get_theme_constant(&"line_spacing")) + 1.0


func _refresh() -> void:
	var id: StringName = _ids[selected_index]
	var unlocked: bool = Profile.is_unlocked(id)
	_title.text = CharacterLibrary.title(id)
	if unlocked:
		_tagline.visible = true
		_plus.visible = true
		_minus.visible = true
		_weapon.visible = true
		_dash.visible = true
		_trait.visible = true
		_locked.visible = false
		_status.visible = false
		_tagline.text = CharacterLibrary.tagline(id)
		var plus: PackedStringArray = PackedStringArray()
		var minus: PackedStringArray = PackedStringArray()
		for line: String in CharacterLibrary.stat_lines(id):
			if line.begins_with("-"):
				minus.append(line)
			else:
				plus.append(line)
		_plus.text = "\n".join(plus)
		_minus.text = "\n".join(minus)
		_weapon.text = CharacterLibrary.weapon_line(id)
		_dash.text = CharacterLibrary.dash_line(id)
		_trait.text = CharacterLibrary.trait_line(id)
		_show_portrait(id)
	else:
		if _portrait != null:
			_portrait.visible = false
		_tagline.visible = false
		_plus.visible = false
		_minus.visible = false
		_weapon.visible = false
		_dash.visible = false
		_trait.visible = false
		_locked.visible = true
		_status.visible = true
		_locked.text = tr("CASSETTE_ERASED")
		var info: String = CharacterLibrary.unlock_text(id)
		var prog: String = CharacterLibrary.progress_text(id)
		_status.text = info + (" " + prog if prog != "" else "")
	for i: int in _cassette_pics.size():
		_set_cassette_state(i)
	_layout_card()


func _show_portrait(id: StringName) -> void:
	if _portrait != null:
		_portrait.queue_free()
	_portrait = ActorPortrait.create(id, HERO_BOX.y, true, HERO_BOX.x)
	_portrait.position = HERO_AT
	_ui.add_child(_portrait)


func _set_cassette_state(i: int) -> void:
	var id: StringName = _ids[i]
	var unlocked: bool = Profile.is_unlocked(id)
	var pic: TextureRect = _cassette_pics[i]
	if not unlocked:
		pic.texture = _cassette_tex(id, "_lock")
	elif i == selected_index:
		pic.texture = _cassette_tex(id, "_sel")
	else:
		pic.texture = _cassette_tex(id, "")
	pic.z_index = 10 if i == selected_index else 0
	pic.modulate = Color.WHITE if (i == selected_index or unlocked) else Color(0.7, 0.7, 0.75)


func _layout_card() -> void:
	var unlocked: bool = Profile.is_unlocked(_ids[selected_index])
	_refresh_marks(_ids[selected_index], unlocked)
	var x: float = CARD_X + 11.0
	var y: float = CARD_Y + 11.0
	_title.position = Vector2(x, y)
	y += _label_h(_title)
	if unlocked:
		for l: Label in [_tagline, _plus, _minus, _weapon, _dash, _trait]:
			l.position = Vector2(x, y)
			y += _label_h(l)
	else:
		_locked.position = Vector2(x, y)
		y += _label_h(_locked)
		_status.position = Vector2(x, y)


func _hurry() -> void:
	if _confirmed:
		_launch()
	else:
		_starting = maxf(_starting, Balance.PICK_SEAT_SEC)


func _set_danger(by: int) -> void:
	var next: int = clampi(_danger + by, 0, Balance.DANGER_LEVELS.size() - 1)
	if next == _danger or _inserting:
		return
	_danger = next
	AudioManager.play_sfx(&"tape_rattle", 0.0)
	_danger_view.show_level(_danger, Profile.danger_unlocked)


func _update_hint() -> void:
	if _hint != null:
		_hint.text = InputMode.hint(tr("CASSETTE_HINT_KB"), tr("CASSETTE_HINT_PAD"))
		_hint2.text = InputMode.hint(tr("CASSETTE_HINT_KB2"), tr("CASSETTE_HINT_PAD2"))


func _input(event: InputEvent) -> void:
	if _inserting and not _launched and _starting >= Balance.LAUNCH_ARM_SEC and event.is_pressed() and not event.is_echo() and not event is InputEventJoypadMotion:
		get_viewport().set_input_as_handled()
		_hurry()
		return
	if _inserting or _returning:
		return
	if _notes != null or _kennel != null or _shelf != null:
		return
	if _asking:
		if event.is_action_pressed(&"menu_back"):
			get_viewport().set_input_as_handled()
			_back()
		elif event.is_action_pressed(&"ui_accept"):
			get_viewport().set_input_as_handled()
			_choose()
		elif event.is_action_pressed(&"move_left") or event.is_action_pressed(&"ui_left"):
			get_viewport().set_input_as_handled()
			_set_danger(-1)
		elif event.is_action_pressed(&"move_right") or event.is_action_pressed(&"ui_right"):
			get_viewport().set_input_as_handled()
			_set_danger(1)
		return
	if event.is_action_pressed(&"menu_back"):
		get_viewport().set_input_as_handled()
		if _book != null:
			_toggle_book()
		else:
			_to_menu()
		return
	if event is InputEventKey and event.pressed and not event.echo and _book == null:
		if event.physical_keycode == KEY_N:
			get_viewport().set_input_as_handled()
			_toggle_notes()
			return
		if event.physical_keycode == KEY_P and Profile.dog_owned:
			get_viewport().set_input_as_handled()
			_toggle_kennel()
			return
		if event.physical_keycode == KEY_B:
			get_viewport().set_input_as_handled()
			_toggle_shelf()
			return
	if event.is_action_pressed(&"open_book"):
		get_viewport().set_input_as_handled()
		_toggle_book()
		return
	if _book != null:
		return
	if event.is_action_pressed(&"ui_accept"):
		get_viewport().set_input_as_handled()
		_choose()
		return
	if event.is_action_pressed(&"move_left") or event.is_action_pressed(&"ui_left"):
		get_viewport().set_input_as_handled()
		_select(posmod(selected_index - 1, _ids.size()))
	elif event.is_action_pressed(&"move_right") or event.is_action_pressed(&"ui_right"):
		get_viewport().set_input_as_handled()
		_select(posmod(selected_index + 1, _ids.size()))
	elif event.is_action_pressed(&"move_up") or event.is_action_pressed(&"ui_up"):
		get_viewport().set_input_as_handled()
		_select(posmod(selected_index - Balance.CASSETTE_GRID_COLS, _ids.size()))
	elif event.is_action_pressed(&"move_down") or event.is_action_pressed(&"ui_down"):
		get_viewport().set_input_as_handled()
		_select(posmod(selected_index + Balance.CASSETTE_GRID_COLS, _ids.size()))


func _toggle_notes() -> void:
	if _notes != null:
		_notes.queue_free()
		_notes = null
		return
	_notes = NotesPanel.new()
	_notes.closed.connect(_toggle_notes)
	_ui.add_child(_notes)


func _toggle_kennel() -> void:
	if _kennel != null:
		_kennel.queue_free()
		_kennel = null
		return
	_kennel = KennelPanel.new()
	_kennel.closed.connect(_toggle_kennel)
	_ui.add_child(_kennel)


func _toggle_shelf() -> void:
	if _shelf != null:
		_shelf.queue_free()
		_shelf = null
		return
	_shelf = RejectShelf.new()
	_shelf.closed.connect(_toggle_shelf)
	_ui.add_child(_shelf)


func _toggle_book() -> void:
	if _book != null:
		_book.queue_free()
		_book = null
		return
	_book = BOOK.new()
	_ui.add_child(_book)


func _select(i: int) -> void:
	if _returning or _inserting or _asking or i == selected_index:
		return
	selected_index = i
	AudioManager.play_sfx(&"tape_rattle", 0.0)
	_refresh()


func _on_cassette_clicked(i: int) -> void:
	_select(i)
	_choose()


func _choose() -> void:
	if _inserting or _returning:
		return
	if _asking and _danger > Profile.danger_unlocked:
		AudioManager.play_sfx(&"tape_stop", 0.0)
		return
	AudioManager.play_sfx(&"console_grab", 0.0)
	var id: StringName = _ids[selected_index]
	if not Profile.is_unlocked(id):
		_shake()
		return
	if _asking:
		_confirm()
		return
	_insert(id)


func _insert(id: StringName) -> void:
	_inserting = true
	_confirmed = Profile.danger_unlocked <= 0
	AudioManager.play_sfx(&"tape_insert", 0.0)
	Profile.selected = id
	GameState.character = id
	_starting = 0.0


func _confirm() -> void:
	_inserting = true
	_confirmed = true
	_starting = Balance.PICK_DIVE_AT


func _drive_start(delta: float) -> void:
	if _starting < 0.0 or _launched:
		return
	var before: float = _starting
	_starting += minf(delta, Balance.LAUNCH_MAX_DELTA)
	var shut: float = Balance.PICK_SEAT_SEC * Balance.PICK_DOOR.w
	_room.seated = clampf(_starting / Balance.PICK_SEAT_SEC, 0.0, 1.0)
	_ui.modulate.a = minf(_ui.modulate.a, 1.0 - clampf(_starting / Balance.PICK_FADE_SEC, 0.0, 1.0))
	_room.blinking = _starting >= shut
	if before < shut and _starting >= shut:
		AudioManager.play_sfx(&"console_grab", 0.0)
	if not _confirmed:
		if _starting >= Balance.PICK_SEAT_SEC:
			_inserting = false
			_starting = -1.0
			_ask(true)
		return
	var dive: float = clampf((_starting - Balance.PICK_DIVE_AT) / Balance.PICK_DIVE_SEC, 0.0, 1.0)
	if before <= Balance.PICK_DIVE_AT and _starting > Balance.PICK_DIVE_AT:
		AudioManager.play_sfx(&"tape_load", 0.0)
	_room.push = dive
	if dive >= 1.0:
		_launch()


func _launch() -> void:
	_launched = true
	GameState.danger = _danger
	GameState.daily = false
	Profile.last_danger = _danger
	Profile.save()
	SceneFlow.from_tape = true
	SceneFlow.held = ResourceLoader.load_threaded_get(GAME_SCENE)
	SceneFlow.go(GAME_SCENE, Vector2.ZERO)


func _shake() -> void:
	var root: Control = _cassettes[selected_index]
	var base: Vector2 = _cell_pos(selected_index)
	_shaking = true
	var tw: Tween = create_tween()
	tw.tween_property(root, "position:x", base.x - 3.0, 0.05)
	tw.tween_property(root, "position:x", base.x + 3.0, 0.05)
	tw.tween_property(root, "position:x", base.x - 2.0, 0.04)
	tw.tween_property(root, "position:x", base.x + 2.0, 0.04)
	tw.tween_property(root, "position:x", base.x, 0.04)
	tw.tween_callback(func() -> void: _shaking = false)


func _to_menu() -> void:
	if _returning or _inserting:
		return
	_returning = true
	_ui.modulate.a = 0.0
	var away: Tween = create_tween()
	away.tween_property(_room, "pan", 0.0, Balance.PICK_PAN_SEC)
	await away.finished
	SceneFlow.go(MENU_SCENE, Vector2.ZERO)


func _arrive() -> void:
	_returning = true
	_ui.modulate.a = 0.0
	var turn: Tween = create_tween()
	turn.tween_interval(Balance.PICK_LOOK_SEC)
	turn.tween_property(_room, "pan", 1.0, Balance.PICK_PAN_SEC)
	await turn.finished
	await _show_words()


func _show_words() -> void:
	var back: Tween = create_tween()
	back.tween_property(_ui, "modulate:a", 1.0, Balance.PICK_FADE_SEC)
	await back.finished
	_returning = false


func _start_return(kind: StringName) -> void:
	match kind:
		&"death":
			_return_death()
		&"win":
			_return_win()
		_:
			_arrive()


func _return_death() -> void:
	await _surface()
	_room.jammed = true
	AudioManager.play_sfx(&"tape_chew", 0.0)
	await get_tree().create_timer(Balance.CASSETTE_RETURN_DEATH_SEC).timeout
	_room.jammed = false
	await _eject()


func _return_win() -> void:
	await _surface()
	AudioManager.play_sfx(&"tape_rewind", 0.0)
	await get_tree().create_timer(Balance.CASSETTE_RETURN_WIN_SEC).timeout
	AudioManager.play_sfx(&"tape_stop", 0.0)
	await _eject()


func _surface() -> void:
	_returning = true
	_room.pan = 1.0
	_room.seated = 1.0
	_room.push = 1.0
	_ui.modulate.a = 0.0
	var out: Tween = create_tween()
	out.tween_property(_room, "push", 0.0, Balance.PICK_SURFACE_SEC)
	await out.finished


func _eject() -> void:
	AudioManager.play_sfx(&"tape_eject", 0.0)
	var out: Tween = create_tween()
	out.tween_property(_room, "seated", 0.0, Balance.PICK_EJECT_SEC)
	await out.finished
	await _show_words()


func _process(delta: float) -> void:
	_time += delta
	if not _inserting and not _shaking and not _returning:
		for i: int in _cassettes.size():
			var base: Vector2 = _cell_pos(i)
			if i == selected_index:
				base.y += sin(TAU * _time / Balance.CASSETTE_BOB_PERIOD) * Balance.CASSETTE_BOB_PX
			_cassettes[i].position = base
	_drive_start(delta)
	_drive_ask(delta)
	if _launched:
		return
	_room.danger = _danger
	for i: int in _cassettes.size():
		var root: Control = _cassettes[i]
		var pic: TextureRect = _cassette_pics[i]
		var chosen: bool = i == selected_index
		_room.put_tape(i, root.position - _cell_pos(i), pic.texture, chosen, root.modulate * pic.modulate)
