class_name WaveStatsPanel
extends Control

signal closed

const UI_BUTTONS: GDScript = preload("res://scripts/ui/ui_buttons.gd")
const PANEL_POS: Vector2 = Vector2(30.0, 8.0)
const PANEL_SIZE: Vector2 = Vector2(420.0, 254.0)
const ROW_TOP: float = 26.0
const ROW_H: float = 27.0
const ROWS_MAX: int = 7
const ICON_SIZE: float = 24.0
const NAME_X: float = 42.0
const NAME_W: float = 230.0
const BAR_X: float = 42.0
const BAR_W: float = 230.0
const BAR_H: float = 6.0
const VALUE_X: float = 276.0
const VALUE_W: float = 84.0
const SHARE_X: float = 364.0
const SHARE_W: float = 46.0
const VALUE_FONT: int = 16
const FOOT_Y: float = 217.0
const BACK_RECT: Rect2 = Rect2(160.0, 232.0, 100.0, 16.0)
const DIM: Color = Color(0.0, 0.0, 0.0, 0.75)

var _board: Panel
var _back: Button


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	z_index = 40
	var shade: ColorRect = ColorRect.new()
	shade.color = DIM
	shade.position = Vector2(-200.0, -100.0)
	shade.size = Vector2(880.0, 470.0)
	add_child(shade)
	_board = Panel.new()
	_board.add_theme_stylebox_override(&"panel", OsdStyle.panel())
	_board.position = PANEL_POS
	_board.size = PANEL_SIZE
	add_child(_board)
	OsdStyle.header(_board, tr("STATS_TITLE") % GameState.wave, "P105", 2.0, PANEL_SIZE.x)
	_fill()
	_back = Button.new()
	_back.text = tr("SET_BACK")
	_back.position = BACK_RECT.position
	_back.size = BACK_RECT.size
	UI_BUTTONS.skin(_back, 0)
	_back.pressed.connect(func() -> void: closed.emit())
	_board.add_child(_back)
	_back.grab_focus()


func _input(event: InputEvent) -> void:
	if event is InputEventMouse:
		return
	get_viewport().set_input_as_handled()
	if event.is_action_pressed(&"menu_back") or event.is_action_pressed(&"pause") or event.is_action_pressed(&"ui_cancel") or event.is_action_pressed(&"ui_accept"):
		closed.emit()


static func rows() -> Array[Dictionary]:
	var dealt: Dictionary = GameState.damage_this_wave
	var owned: Dictionary = GameState.weapons.reduce(func(found: Dictionary, entry: Dictionary) -> Dictionary:
		var id: StringName = entry["id"]
		var have: Dictionary = found.get(id, {"tier": 1, "count": 0})
		found[id] = {"tier": maxi(have["tier"], entry["tier"]), "count": have["count"] + 1}
		return found
	, {})
	var ids: Array = dealt.keys().reduce(func(found: Array, id: StringName) -> Array:
		if not found.has(id):
			found.append(id)
		return found
	, owned.keys())
	var weapons: Array[Dictionary] = []
	var other: float = 0.0
	for id: StringName in ids:
		var damage: float = dealt.get(id, 0.0)
		var perk: StringName = ShopLibrary.perk_id_of(id)
		if not PerkLibrary.has_icon(perk):
			other += damage
			continue
		var title: String = PerkLibrary.title(perk)
		if owned.has(id):
			var have: Dictionary = owned[id]
			title = "%s %s%s" % [WeaponLibrary.display_name(id, have["tier"]), StatLibrary.TIER_NAMES[have["tier"] - 1], " x%d" % have["count"] if have["count"] > 1 else ""]
		weapons.append({"icon": PerkLibrary.icon_ui(perk), "title": title, "damage": damage})
	weapons.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["damage"] > b["damage"])
	if other > 0.0:
		weapons.append({"icon": null, "title": TranslationServer.translate(&"STATS_OTHER"), "damage": other})
	return weapons


func _fill() -> void:
	var list: Array[Dictionary] = rows()
	var total: float = list.reduce(func(sum: float, row: Dictionary) -> float: return sum + row["damage"], 0.0)
	var best: float = list.reduce(func(top: float, row: Dictionary) -> float: return maxf(top, row["damage"]), 0.0)
	if total <= 0.0:
		_label(Vector2(0.0, 110.0), PANEL_SIZE.x, tr("STATS_EMPTY"), OsdStyle.LINE, HORIZONTAL_ALIGNMENT_CENTER, 8)
		return
	for i: int in mini(list.size(), ROWS_MAX):
		var row: Dictionary = list[i]
		var y: float = ROW_TOP + float(i) * ROW_H
		var color: Color = OsdStyle.HILITE if i == 0 else OsdStyle.TEXT
		_box(Rect2(6.0, y, PANEL_SIZE.x - 12.0, ROW_H - 2.0), OsdStyle.BG_DARK)
		if row["icon"] != null:
			var icon: TextureRect = TextureRect.new()
			icon.texture = row["icon"]
			icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			icon.position = Vector2(12.0, y + 0.5)
			icon.size = Vector2(ICON_SIZE, ICON_SIZE)
			_board.add_child(icon)
		_label(Vector2(NAME_X, y + 2.0), NAME_W, row["title"], color, HORIZONTAL_ALIGNMENT_LEFT, 8)
		_box(Rect2(BAR_X, y + 15.0, BAR_W, BAR_H), OsdStyle.BG)
		var fill: float = roundf(BAR_W * row["damage"] / best)
		if fill > 0.0:
			_box(Rect2(BAR_X, y + 15.0, fill, BAR_H), color if i == 0 else OsdStyle.LINE)
		_label(Vector2(VALUE_X, y + 3.0), VALUE_W, str(roundi(row["damage"])), color, HORIZONTAL_ALIGNMENT_RIGHT, VALUE_FONT)
		_label(Vector2(SHARE_X, y + 8.0), SHARE_W, "%d%%" % roundi(100.0 * row["damage"] / total), OsdStyle.LINE, HORIZONTAL_ALIGNMENT_RIGHT, 8)
	_label(Vector2(0.0, FOOT_Y), PANEL_SIZE.x, tr("STATS_TOTAL") % roundi(total), OsdStyle.HILITE, HORIZONTAL_ALIGNMENT_CENTER, 8)


func _box(rect: Rect2, color: Color) -> void:
	var box: ColorRect = ColorRect.new()
	box.color = color
	box.position = rect.position
	box.size = rect.size
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_board.add_child(box)


func _label(at: Vector2, width: float, text: String, color: Color, align: HorizontalAlignment, font_size: int) -> void:
	var label: Label = Label.new()
	label.text = text
	label.position = at
	label.size = Vector2(width, float(font_size) + 4.0)
	label.horizontal_alignment = align
	label.clip_text = true
	label.add_theme_font_size_override(&"font_size", font_size)
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	label.add_theme_constant_override(&"shadow_offset_x", 1)
	label.add_theme_constant_override(&"shadow_offset_y", 1)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_board.add_child(label)
