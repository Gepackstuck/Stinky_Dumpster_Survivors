class_name CassetteSelect
extends Control

const UI_BUTTONS: GDScript = preload("res://scripts/ui/ui_buttons.gd")
const TEX: GDScript = preload("res://scripts/systems/tex.gd")
const MENU_SCENE: String = "res://scenes/ui/main_menu.tscn"
const GAME_SCENE: String = "res://scenes/levels/main.tscn"
const SCREEN: Vector2 = Vector2(480.0, 270.0)
const GROUND: Texture2D = preload("res://assets/sprites/ground_tile.png")
const PLAYER_TEX: Texture2D = preload("res://assets/sprites/player.png")
const BOOK: GDScript = preload("res://scripts/ui/weapon_book.gd")

const YELLOW: Color = OsdStyle.HILITE
const PINK: Color = OsdStyle.LINE
const GREEN: Color = Color(0.2235, 1.0, 0.0784)
const RED: Color = Color(1.0, 0.1, 0.2)
const WHITE: Color = OsdStyle.TEXT
const GREY: Color = OsdStyle.LINE
const CYAN: Color = OsdStyle.LINE

const BOX_X: float = 4.0
const BOX_Y: float = 22.0
const BOX_W: float = 268.0
const BOX_H: float = 186.0
const GRID_X: float = 6.0
const GRID_Y: float = 38.0
const GRID_COL_STEP: float = 52.0
const GRID_ROW_STEP: float = 44.0
const CARD_X: float = 278.0
const CARD_Y: float = 22.0
const CARD_W: float = 198.0
const CARD_H: float = 186.0
const PORTRAIT_SCALE: float = 1.5
const PORTRAIT_ROW_H: float = 36.0
const PORTRAIT_PAD: float = 3.0

var selected_index: int = 0
var _ids: Array[StringName] = []
var _fresh: Array[StringName] = []
var _cassettes: Array[Control] = []
var _cassette_pics: Array[TextureRect] = []
var _danger: int = 0
var _zone: int = 0
var _danger_step: bool = false
var _time: float = 0.0
var _inserting: bool = false
var _shaking: bool = false
var _returning: bool = false
var _notes: NotesPanel = null
var _kennel: KennelPanel = null
var _book: Control = null
var _panel_docked: bool = false
var _shelf: RejectShelf = null
var _marks: Array[TextureRect] = []

var _title: Label
var _tagline: Label
var _plus: Label
var _minus: Label
var _weapon: Label
var _dash: Label
var _trait: Label
var _locked: Label
var _status: Label
var _preview: Sprite2D
var _portrait: ActorPortrait = null
var _play: Node2D
var _danger_nodes: Array[TextureRect] = []
var _danger_label: Label
var _hint: Label
var _hint2: Label


func _ready() -> void:
	SafeFrame.attach(self)
	AudioManager.play_music(&"menu")
	if Balance.CHARACTER_ORDER.all(func(h: StringName) -> bool: return Profile.is_unlocked(h)):
		Achievements.unlock(&"heroes_all")
	_ids = CharacterLibrary.ids().duplicate()
	_fresh = Profile.fresh_unlocks()
	selected_index = maxi(_ids.find(Profile.selected), 0)
	if not Profile.is_unlocked(_ids[selected_index]):
		selected_index = 0
	_danger = clampi(Profile.last_danger, 0, Profile.danger_unlocked)
	_build_background()
	_build_header()
	_build_box()
	_build_grid()
	_build_card()
	_build_danger()
	_build_hint()
	_build_shelf_button()
	_build_insert_button()
	_build_top_buttons()
	_build_marks()
	_build_play()
	_refresh()
	_refresh_danger()
	Profile.announce(_fresh)
	if SceneFlow.from_arena:
		SceneFlow.from_arena = false
		var kind: StringName = SceneFlow.return_kind
		SceneFlow.return_kind = &""
		_start_return(kind)


func _build_background() -> void:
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
	ground.position = Vector2.ZERO
	ground.size = SCREEN
	ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ground)


func _build_header() -> void:
	OsdStyle.header(self, "", "", 0.0, SCREEN.x)
	var title: Label = _label(tr("CASSETTE_TITLE"), Vector2(0.0, 6.0), SCREEN.x, OsdStyle.HILITE, HORIZONTAL_ALIGNMENT_CENTER)
	title.add_theme_color_override(&"font_shadow_color", Color.BLACK)


func _build_box() -> void:
	var panel: Panel = Panel.new()
	panel.position = Vector2(BOX_X, BOX_Y)
	panel.size = Vector2(BOX_W, BOX_H)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_theme_stylebox_override(&"panel", OsdStyle.panel())
	add_child(panel)


func _build_grid() -> void:
	for i: int in _ids.size():
		var id: StringName = _ids[i]
		var root: Control = Control.new()
		root.position = _cell_pos(i)
		root.size = Vector2(86.0, 56.0) * Balance.CASSETTE_SCALE
		root.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(root)
		_cassettes.append(root)
		var pic: TextureRect = TextureRect.new()
		pic.size = Vector2(86.0, 56.0)
		pic.scale = Vector2.ONE * Balance.CASSETTE_SCALE
		pic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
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
		click.size = Vector2(86.0, 56.0) * Balance.CASSETTE_SCALE
		click.pressed.connect(_on_cassette_clicked.bind(i))
		click.mouse_entered.connect(_select.bind(i))
		root.add_child(click)


func _build_card() -> void:
	var panel: Panel = Panel.new()
	panel.position = Vector2(CARD_X, CARD_Y)
	panel.size = Vector2(CARD_W, CARD_H)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var style: StyleBoxFlat = OsdStyle.panel()
	style.border_color = GREEN
	panel.add_theme_stylebox_override(&"panel", style)
	add_child(panel)
	_title = _label("", Vector2(CARD_X + 8.0, CARD_Y + 8.0), CARD_W - 16.0, YELLOW)
	_title.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_preview = Sprite2D.new()
	_preview.centered = false
	_preview.hframes = 4
	_preview.vframes = 3
	_preview.frame = 8
	_preview.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_preview.visible = false
	add_child(_preview)
	_tagline = _label("", Vector2(CARD_X + 8.0, 0.0), CARD_W - 16.0, WHITE)
	_plus = _label("", Vector2(CARD_X + 8.0, 0.0), CARD_W - 16.0, GREEN)
	_minus = _label("", Vector2(CARD_X + 8.0, 0.0), CARD_W - 16.0, RED)
	_weapon = _label("", Vector2(CARD_X + 8.0, 0.0), CARD_W - 16.0, YELLOW)
	_dash = _label("", Vector2(CARD_X + 8.0, 0.0), CARD_W - 16.0, CYAN)
	_trait = _label("", Vector2(CARD_X + 8.0, 0.0), CARD_W - 16.0, PINK)
	_locked = _label("", Vector2(CARD_X + 8.0, 0.0), CARD_W - 16.0, RED)
	_locked.add_theme_font_size_override(&"font_size", 16)
	_status = _label("", Vector2(CARD_X + 8.0, 0.0), CARD_W - 16.0, WHITE)


func _build_danger() -> void:
	if Profile.danger_unlocked <= 0:
		return
	_danger_label = _label("", Vector2(0.0, 210.0), SCREEN.x, YELLOW)
	_danger_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for d: int in Balance.DANGER_LEVELS.size():
		var icon: TextureRect = TextureRect.new()
		icon.texture = TEX.load_tex("res://assets/ui/danger_%d.png" % d)
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		icon.scale = Vector2.ONE * 1.25
		icon.position = Vector2(163.0 + d * 26.0, 222.0)
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(icon)
		_danger_nodes.append(icon)


func _build_hint() -> void:
	_hint2 = _label("", Vector2(8.0, 246.0), 370.0, GREY)
	_hint = _label("", Vector2(8.0, 258.0), 370.0, GREY)
	_update_hint()
	InputMode.changed.connect(func(_pad: bool) -> void: _update_hint())


func _build_shelf_button() -> void:
	var button: Button = Button.new()
	button.text = tr("CASSETTE_SHELF")
	button.position = Vector2(8.0, 226.0)
	button.size = Vector2(56.0, 14.0)
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(_toggle_shelf)
	UI_BUTTONS.skin(button, 3)
	add_child(button)


func _top_button(text: String, pos: Vector2, width: float, variant: int, action: Callable) -> void:
	var button: Button = Button.new()
	button.text = text
	button.position = pos
	button.size = Vector2(width, 16.0)
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(action)
	UI_BUTTONS.skin(button, variant)
	add_child(button)


func _build_top_buttons() -> void:
	_top_button(tr("МЕНЮ (ESC)"), Vector2(6.0, 4.0), 80.0, 3, _to_menu)
	_top_button(tr("ЗАПИСКИ (N)"), Vector2(90.0, 4.0), 72.0, 3, _toggle_notes)
	_top_button(tr("ОРУЖИЕ (TAB)"), Vector2(SCREEN.x - 86.0, 4.0), 80.0, 5, _toggle_book)
	if Profile.dog_owned:
		_top_button(tr("ПЁС (P)"), Vector2(SCREEN.x - 152.0, 4.0), 62.0, 2, _toggle_kennel)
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
		mark.position = Vector2(CARD_X + 8.0 + d * 8.0, CARD_Y + CARD_H - 9.0)
		add_child(mark)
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
	UI_BUTTONS.skin(button, 4)
	add_child(button)


func _build_play() -> void:
	_play = Node2D.new()
	_play.position = Vector2(SCREEN.x * 0.5 - 15.0, 126.0)
	_play.visible = false
	var outline: Polygon2D = Polygon2D.new()
	outline.polygon = PackedVector2Array([Vector2(-1.0, -1.0), Vector2(-1.0, 31.0), Vector2(31.0, 15.0)])
	outline.color = Color(0.0, 0.0, 0.0)
	_play.add_child(outline)
	var fill: Polygon2D = Polygon2D.new()
	fill.polygon = PackedVector2Array([Vector2.ZERO, Vector2(0.0, 29.0), Vector2(29.0, 14.5)])
	fill.color = GREEN
	_play.add_child(fill)
	add_child(_play)


func _cell_pos(i: int) -> Vector2:
	var row: int = i / Balance.CASSETTE_GRID_COLS
	var col: int = i % Balance.CASSETTE_GRID_COLS
	return Vector2(GRID_X + col * GRID_COL_STEP, GRID_Y + row * GRID_ROW_STEP)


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
	label.add_theme_color_override(&"font_shadow_color", Color(0.0, 0.0, 0.0))
	label.add_theme_constant_override(&"shadow_offset_x", 1)
	label.add_theme_constant_override(&"shadow_offset_y", 1)
	add_child(label)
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
		var sheet: Texture2D = CharacterLibrary.sprite_sheet(id)
		_preview.texture = sheet if sheet != null else PLAYER_TEX
		if ArtStyle.is_hd():
			_preview.hframes = 4
			_preview.vframes = 3
			ArtStyle.show_hero(_preview, id, PORTRAIT_SCALE)
		_preview.visible = false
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
		_preview.visible = false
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
	_portrait = ActorPortrait.create(id, PORTRAIT_ROW_H - PORTRAIT_PAD * 2.0, true, CARD_W - 16.0)
	add_child(_portrait)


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
	var x: float = CARD_X + 8.0
	var y: float = CARD_Y + 8.0
	_title.position = Vector2(x, y)
	y += _label_h(_title)
	if unlocked:
		if _portrait != null:
			_portrait.position = Vector2(CARD_X + CARD_W * 0.5, y + PORTRAIT_ROW_H - PORTRAIT_PAD)
		y += PORTRAIT_ROW_H
		for l: Label in [_tagline, _plus, _minus, _weapon, _dash, _trait]:
			l.position = Vector2(x, y)
			y += _label_h(l)
	else:
		_locked.position = Vector2(x, y)
		y += _label_h(_locked)
		_status.position = Vector2(x, y)


func _set_danger(value: int) -> void:
	var next: int = clampi(value, 0, Profile.danger_unlocked)
	if next == _danger:
		return
	_danger = next
	AudioManager.play_sfx(&"tape_rattle", 0.0)
	_refresh_danger()


func _refresh_danger() -> void:
	if _danger_nodes.is_empty():
		return
	for d: int in _danger_nodes.size():
		var open: bool = d <= Profile.danger_unlocked
		var chosen: bool = d == _danger
		_danger_nodes[d].modulate = Color.WHITE if chosen else Color(0.65, 0.65, 0.68)
		if not open:
			_danger_nodes[d].modulate = Color(0.16, 0.16, 0.2)
		_danger_nodes[d].position.y = 219.0 if chosen else 222.0
	var data: Dictionary = Balance.DANGER_LEVELS[_danger]
	var text: String = tr("CASSETTE_DANGER") % [_danger, data["name"]]
	_danger_label.text = ("< " + text + " >") if _zone == 1 else text
	_danger_label.modulate = Color.WHITE if _zone == 1 else Color(1.0, 1.0, 1.0, 0.8)


func _update_hint() -> void:
	if _hint != null:
		_hint.text = InputMode.hint(tr("CASSETTE_HINT_KB"), tr("CASSETTE_HINT_PAD"))
		_hint2.text = InputMode.hint(tr("CASSETTE_HINT_KB2"), tr("CASSETTE_HINT_PAD2"))


func _input(event: InputEvent) -> void:
	if _inserting or _returning:
		return
	if _notes != null or _kennel != null or _shelf != null:
		return
	if event.is_action_pressed(&"menu_back"):
		get_viewport().set_input_as_handled()
		if _danger_step and _book == null:
			_danger_step = false
			_zone = 0
			_refresh_danger()
		elif _book != null:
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
	if Profile.danger_unlocked > 0 and event is InputEventKey and event.pressed and not event.echo and (event.physical_keycode == KEY_Q or event.physical_keycode == KEY_E):
		get_viewport().set_input_as_handled()
		_set_danger(_danger + (1 if event.physical_keycode == KEY_E else -1))
		return
	if Profile.danger_unlocked > 0 and event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		for d: int in _danger_nodes.size():
			var icon: TextureRect = _danger_nodes[d]
			if Rect2(icon.position, icon.texture.get_size() * icon.scale).has_point(event.position):
				get_viewport().set_input_as_handled()
				_set_danger(d)
				return
	if event.is_action_pressed(&"ui_accept"):
		get_viewport().set_input_as_handled()
		_choose()
		return
	var up: bool = event.is_action_pressed(&"move_up") or event.is_action_pressed(&"ui_up")
	var down: bool = event.is_action_pressed(&"move_down") or event.is_action_pressed(&"ui_down")
	if Profile.danger_unlocked > 0 and (up or down):
		get_viewport().set_input_as_handled()
		var cols: int = Balance.CASSETTE_GRID_COLS
		if _zone == 1:
			_zone = 0
		elif down and selected_index + cols >= _ids.size():
			_zone = 1
		elif up and selected_index < cols:
			_zone = 1
		else:
			_select(selected_index + cols if down else selected_index - cols)
			return
		_danger_step = _zone == 1
		_refresh_danger()
		AudioManager.play_sfx(&"tape_rattle", 0.0)
		return
	if _zone == 1:
		if event.is_action_pressed(&"move_left") or event.is_action_pressed(&"ui_left"):
			get_viewport().set_input_as_handled()
			_danger = maxi(_danger - 1, 0)
			AudioManager.play_sfx(&"tape_rattle", 0.0)
			_refresh_danger()
		elif event.is_action_pressed(&"move_right") or event.is_action_pressed(&"ui_right"):
			get_viewport().set_input_as_handled()
			_danger = mini(_danger + 1, Profile.danger_unlocked)
			AudioManager.play_sfx(&"tape_rattle", 0.0)
			_refresh_danger()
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
	add_child(_notes)


func _toggle_kennel() -> void:
	if _kennel != null:
		_kennel.queue_free()
		_kennel = null
		return
	_kennel = KennelPanel.new()
	_kennel.closed.connect(_toggle_kennel)
	add_child(_kennel)


func _toggle_shelf() -> void:
	if _shelf != null:
		_shelf.queue_free()
		_shelf = null
		return
	_shelf = RejectShelf.new()
	_shelf.closed.connect(_toggle_shelf)
	add_child(_shelf)


func _toggle_book() -> void:
	if _book != null:
		_book.queue_free()
		_book = null
		return
	_book = BOOK.new()
	add_child(_book)


func _select(i: int) -> void:
	if _returning or i == selected_index:
		return
	selected_index = i
	_danger_step = false
	_zone = 0
	AudioManager.play_sfx(&"tape_rattle", 0.0)
	_refresh()
	_refresh_danger()


func _on_cassette_clicked(i: int) -> void:
	_select(i)
	_choose()


func _choose() -> void:
	if _inserting or _returning:
		return
	AudioManager.play_sfx(&"console_grab", 0.0)
	var id: StringName = _ids[selected_index]
	if not Profile.is_unlocked(id):
		_shake()
		return
	if Profile.danger_unlocked > 0 and not _danger_step:
		_danger_step = true
		_zone = 1
		_refresh_danger()
		return
	_insert(id)


func _insert(id: StringName) -> void:
	_inserting = true
	AudioManager.play_sfx(&"tape_insert", 0.0)
	Profile.selected = id
	Profile.save()
	GameState.character = id
	GameState.danger = _danger
	GameState.daily = false
	Profile.last_danger = _danger
	var props: RoomProps = ArtStyle.room_props()
	if props != null:
		props.set_console_state(&"loading")
	_slide_out()
	_show_play()
	await get_tree().create_timer(Balance.CASSETTE_INSERT_SEC).timeout
	SceneFlow.go(GAME_SCENE, Vector2.DOWN)


func _slide_out() -> void:
	var root: Control = _cassettes[selected_index]
	root.z_index = 50
	var tw: Tween = create_tween()
	tw.tween_property(root, "position:y", root.position.y + SCREEN.y, Balance.CASSETTE_INSERT_SEC)


func _show_play() -> void:
	_play.visible = true
	_play.modulate.a = 0.0
	var tw: Tween = create_tween()
	tw.tween_property(_play, "modulate:a", 1.0, 0.15)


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
	SceneFlow.go(MENU_SCENE, Vector2.UP)


func _start_return(kind: StringName) -> void:
	match kind:
		&"death":
			_return_death()
		&"win":
			_return_win()


func _return_death() -> void:
	_returning = true
	var props: RoomProps = ArtStyle.room_props()
	if props != null:
		props.set_console_state(&"chew")
	var root: Control = _cassettes[selected_index]
	var base: Vector2 = _cell_pos(selected_index)
	var shake: Tween = create_tween().set_loops()
	shake.tween_property(root, "position:x", base.x - 2.0, 0.06)
	shake.tween_property(root, "position:x", base.x + 2.0, 0.06)
	await get_tree().create_timer(Balance.CASSETTE_RETURN_DEATH_SEC).timeout
	shake.kill()
	if props != null:
		props.set_console_state(&"idle")
	AudioManager.play_sfx(&"tape_eject", 0.0)
	root.position = Vector2(base.x, -60.0)
	var drop: Tween = create_tween()
	drop.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	drop.tween_property(root, "position", base, Balance.CASSETTE_EJECT_SEC)
	await drop.finished
	_returning = false


func _return_win() -> void:
	_returning = true
	AudioManager.play_sfx(&"tape_rewind", 0.0)
	var root: Control = _cassettes[selected_index]
	var base: Vector2 = _cell_pos(selected_index)
	var blink: Tween = create_tween().set_loops()
	blink.tween_property(root, "modulate:a", 0.55, 0.18)
	blink.tween_property(root, "modulate:a", 1.0, 0.18)
	await get_tree().create_timer(Balance.CASSETTE_RETURN_WIN_SEC).timeout
	blink.kill()
	root.modulate.a = 1.0
	AudioManager.play_sfx(&"tape_stop", 0.0)
	var bounce: Tween = create_tween()
	bounce.tween_property(root, "position:y", base.y - 3.0, 0.08)
	bounce.tween_property(root, "position:y", base.y, 0.08)
	await bounce.finished
	_returning = false


func _process(delta: float) -> void:
	_time += delta
	var panel_open: bool = _notes != null or _kennel != null or _shelf != null or _book != null
	if panel_open != _panel_docked:
		_panel_docked = panel_open
		if panel_open:
			ArtStyle.dock_open(&"top")
		else:
			ArtStyle.dock_close()
	if not _inserting and not _shaking and not _returning:
		for i: int in _cassettes.size():
			var base: Vector2 = _cell_pos(i)
			if i == selected_index:
				base.y += sin(TAU * _time / Balance.CASSETTE_BOB_PERIOD) * Balance.CASSETTE_BOB_PX
			_cassettes[i].position = base
	if _preview != null and _preview.visible:
		_preview.frame = ArtStyle.hero_frame(_preview, 2, int(_time * 7.0))
