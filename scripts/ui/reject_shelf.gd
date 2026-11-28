class_name RejectShelf
extends Control

signal closed

const UI_BUTTONS: GDScript = preload("res://scripts/ui/ui_buttons.gd")
const SCRAP: Texture2D = preload("res://assets/hd/ui/cassettes/cassette_scrap.png")
const MUSHROOM: Texture2D = preload("res://assets/ui/grave_mushroom.png")
const MONUMENT: Texture2D = preload("res://assets/ui/grave_monument.png")
const FLY: Texture2D = preload("res://assets/sprites/fx_fly.png")

const GREEN: Color = Color(0.2235, 1.0, 0.0784)
const YELLOW: Color = Color(0.968627, 1.0, 0.0)
const GREY: Color = Color(0.55, 0.55, 0.6)

const PANEL_POS: Vector2 = Vector2(40.0, 24.0)
const PANEL_SIZE: Vector2 = Vector2(400.0, 222.0)
const COLS: int = 5
const CELL_W: float = 72.0
const CELL_H: float = 40.0
const SCRAP_SCALE: float = 0.45
const MUSHROOM_SPOTS: Array[Vector2] = [Vector2(12.0, 21.0), Vector2(48.0, 20.0), Vector2(16.0, 24.0), Vector2(44.0, 24.0)]

var _entries: Array[StringName] = []


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	z_index = 120
	var backdrop: Button = Button.new()
	backdrop.flat = true
	backdrop.set_anchors_preset(Control.PRESET_FULL_RECT)
	backdrop.focus_mode = Control.FOCUS_NONE
	backdrop.pressed.connect(func() -> void: closed.emit())
	add_child(backdrop)
	var panel: Panel = Panel.new()
	panel.position = PANEL_POS
	panel.size = PANEL_SIZE
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	var box: StyleBoxFlat = StyleBoxFlat.new()
	box.bg_color = Color(0.02, 0.02, 0.03, 0.97)
	box.border_color = GREEN
	box.set_border_width_all(2)
	panel.add_theme_stylebox_override(&"panel", box)
	add_child(panel)
	_label(tr("REJECT_TITLE"), Vector2(PANEL_POS.x, PANEL_POS.y + 6.0), PANEL_SIZE.x, YELLOW, HORIZONTAL_ALIGNMENT_CENTER)
	_entries = _rejected()
	if _entries.is_empty():
		_label(tr("REJECT_EMPTY"), Vector2(PANEL_POS.x, PANEL_POS.y + 92.0), PANEL_SIZE.x, GREY, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		_build_entries()
	var back: Button = Button.new()
	back.text = tr("SET_BACK")
	back.position = Vector2(PANEL_POS.x + PANEL_SIZE.x * 0.5 - 40.0, PANEL_POS.y + PANEL_SIZE.y - 26.0)
	back.size = Vector2(80.0, 18.0)
	back.focus_mode = Control.FOCUS_NONE
	back.pressed.connect(func() -> void: closed.emit())
	UI_BUTTONS.skin(back, 1)
	add_child(back)
	back.grab_focus()


func _rejected() -> Array[StringName]:
	var out: Array[StringName] = []
	for id: StringName in CharacterLibrary.ids():
		if Profile.is_unlocked(id) and Profile.stat(StringName("deaths_" + String(id))) >= 1:
			out.append(id)
	return out


func _build_entries() -> void:
	var most_dead: StringName = &""
	var most_n: int = 0
	for id: StringName in _entries:
		var n: int = Profile.stat(StringName("deaths_" + String(id)))
		if n > most_n:
			most_n = n
			most_dead = id
	var grid_x: float = PANEL_POS.x + (PANEL_SIZE.x - COLS * CELL_W) * 0.5
	for i: int in _entries.size():
		var id: StringName = _entries[i]
		var deaths: int = Profile.stat(StringName("deaths_" + String(id)))
		var at: Vector2 = Vector2(grid_x + (i % COLS) * CELL_W, PANEL_POS.y + 30.0 + floorf(float(i) / COLS) * CELL_H)
		_add_entry(id, deaths, at, id == most_dead and deaths >= Balance.GRAVE_MONUMENT_MIN)


func _add_entry(id: StringName, deaths: int, at: Vector2, monument: bool) -> void:
	var root: Control = Control.new()
	root.position = at
	root.size = Vector2(CELL_W, CELL_H)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	var scrap: TextureRect = TextureRect.new()
	scrap.texture = SCRAP
	scrap.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	scrap.scale = Vector2.ONE * SCRAP_SCALE
	scrap.position = Vector2((CELL_W - SCRAP.get_width() * SCRAP_SCALE) * 0.5, 0.0)
	scrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(scrap)
	var caption: Label = Label.new()
	caption.text = "%s %d" % [CharacterLibrary.short_title(id), deaths]
	caption.position = Vector2(0.0, 27.0)
	caption.size = Vector2(CELL_W, 10.0)
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.mouse_filter = Control.MOUSE_FILTER_IGNORE
	caption.add_theme_color_override(&"font_color", Color.WHITE)
	caption.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	caption.add_theme_constant_override(&"shadow_offset_x", 1)
	caption.add_theme_constant_override(&"shadow_offset_y", 1)
	root.add_child(caption)
	_decor(root, id, deaths, monument)


func _decor(root: Control, id: StringName, deaths: int, monument: bool) -> void:
	for k: int in Balance.GRAVE_MUSHROOM_DEATHS.size():
		if deaths < Balance.GRAVE_MUSHROOM_DEATHS[k]:
			break
		var shroom: Sprite2D = Sprite2D.new()
		shroom.texture = MUSHROOM
		shroom.hframes = 3
		shroom.frame = (k + id.hash()) % 3
		shroom.centered = false
		shroom.position = MUSHROOM_SPOTS[k]
		shroom.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		shroom.z_index = 2
		root.add_child(shroom)
	for k: int in Balance.GRAVE_FLY_DEATHS.size():
		if deaths < Balance.GRAVE_FLY_DEATHS[k]:
			break
		var fly: Sprite2D = Sprite2D.new()
		fly.texture = FLY
		fly.hframes = 2
		fly.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		fly.modulate = Color(0.75, 1.0, 0.45)
		fly.z_index = 3
		root.add_child(fly)
		var center: Vector2 = Vector2(22.0 + k * 16.0, 4.0 + k * 2.0)
		fly.position = center
		var tw: Tween = fly.create_tween().set_loops()
		for j: int in 4:
			tw.tween_property(fly, ^"position", center + Vector2(randf_range(-7.0, 7.0), randf_range(-4.0, 4.0)), randf_range(0.2, 0.4))
			tw.tween_callback(func() -> void: fly.frame = 1 - fly.frame)
	if monument:
		var mon: Sprite2D = Sprite2D.new()
		mon.texture = MONUMENT
		mon.hframes = 2
		mon.centered = false
		mon.position = Vector2(56.0, 2.0)
		mon.scale = Vector2.ONE * 0.7
		mon.z_index = 2
		mon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		root.add_child(mon)
		var tw2: Tween = mon.create_tween().set_loops()
		tw2.tween_interval(0.4)
		tw2.tween_callback(func() -> void: mon.frame = 1 - mon.frame)


func _input(event: InputEvent) -> void:
	if event.is_action_pressed(&"menu_back") or event.is_action_pressed(&"ui_cancel"):
		get_viewport().set_input_as_handled()
		closed.emit()


func _label(text: String, pos: Vector2, width: float, color: Color, align: HorizontalAlignment) -> Label:
	var l: Label = Label.new()
	l.text = text
	l.position = pos
	l.size = Vector2(width, 10.0)
	l.horizontal_alignment = align
	l.autowrap_mode = TextServer.AUTOWRAP_WORD
	l.add_theme_color_override(&"font_color", color)
	l.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	l.add_theme_constant_override(&"shadow_offset_x", 1)
	l.add_theme_constant_override(&"shadow_offset_y", 1)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)
	return l
