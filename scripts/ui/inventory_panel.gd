class_name InventoryPanel
extends Control
## Экран «Хлам и статы»: слева статы забега, справа сетка предметов, под ней описание выбранного, ниже оружие и классы.

const COLUMNS: int = 10
const CELL: Vector2 = Vector2(30.0, 24.0)
const PANEL_POS: Vector2 = Vector2(6.0, 6.0)
const PANEL_SIZE: Vector2 = Vector2(468.0, 258.0)

var _stats: Label = null
var _grid: GridContainer = null
var _weapons: HBoxContainer = null
var _classes: HBoxContainer = null
var _detail_title: Label = null
var _detail_text: Label = null
var _empty: Label = null
var _buttons: Array[Button] = []


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var back: Panel = Panel.new()
	back.add_theme_stylebox_override(&"panel", OsdStyle.panel())
	back.position = PANEL_POS
	back.size = PANEL_SIZE
	add_child(back)
	OsdStyle.header(back, tr("INV_TITLE"), "P104", 2.0, PANEL_SIZE.x)
	_stats = _label(Vector2(14.0, 30.0), Vector2(118.0, 130.0), OsdStyle.TEXT)
	_stats.add_theme_constant_override(&"line_spacing", 0)
	_empty = _label(Vector2(140.0, 36.0), Vector2(320.0, 12.0), OsdStyle.LINE)
	_empty.text = tr("INV_EMPTY")
	_grid = GridContainer.new()
	_grid.columns = COLUMNS
	_grid.position = Vector2(140.0, 30.0)
	_grid.add_theme_constant_override(&"h_separation", 2)
	_grid.add_theme_constant_override(&"v_separation", 2)
	add_child(_grid)
	var detail: Panel = Panel.new()
	detail.add_theme_stylebox_override(&"panel", OsdStyle.box(OsdStyle.BG_DARK, OsdStyle.LINE, 1))
	detail.position = Vector2(140.0, 148.0)
	detail.size = Vector2(326.0, 56.0)
	add_child(detail)
	_detail_title = _label(Vector2(146.0, 151.0), Vector2(314.0, 10.0), OsdStyle.HILITE)
	_detail_text = _label(Vector2(146.0, 163.0), Vector2(314.0, 40.0), OsdStyle.TEXT)
	_detail_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_detail_text.max_lines_visible = 4
	var weapons_title: Label = _label(Vector2(14.0, 170.0), Vector2(110.0, 10.0), OsdStyle.LINE)
	weapons_title.text = tr("INV_WEAPONS")
	_weapons = HBoxContainer.new()
	_weapons.position = Vector2(14.0, 182.0)
	_weapons.add_theme_constant_override(&"separation", 3)
	add_child(_weapons)
	var classes_title: Label = _label(Vector2(14.0, 214.0), Vector2(110.0, 10.0), OsdStyle.LINE)
	classes_title.text = tr("INV_CLASSES")
	_classes = HBoxContainer.new()
	_classes.position = Vector2(14.0, 226.0)
	_classes.add_theme_constant_override(&"separation", 10)
	add_child(_classes)
	var hint: Label = _label(Vector2(6.0, 250.0), Vector2(468.0, 10.0), OsdStyle.LINE)
	hint.text = tr("INV_HINT")
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER


func _label(pos: Vector2, label_size: Vector2, color: Color) -> Label:
	var label: Label = Label.new()
	label.position = pos
	label.size = label_size
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	label.add_theme_constant_override(&"shadow_offset_x", 1)
	label.add_theme_constant_override(&"shadow_offset_y", 1)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(label)
	return label


func refresh() -> void:
	_fill_stats()
	_fill_items()
	_fill_weapons()
	_fill_classes()


func focus_first() -> void:
	if not _buttons.is_empty():
		_buttons[0].grab_focus()


func _fill_stats() -> void:
	var lines: Array[String] = []
	lines.append("%s: %d/%d" % [tr("INV_HP"), roundi(GameState.hp), roundi(GameState.max_hp)])
	lines.append("%s: %+d%%" % [tr("INV_DAMAGE"), roundi((GameState.damage_mult - 1.0) * 100.0)])
	lines.append("%s: %+d%%" % [tr("INV_ATTACK_SPEED"), roundi((GameState.attack_speed_mult - 1.0) * 100.0)])
	lines.append("%s: %d%%" % [tr("INV_CRIT"), roundi(GameState.crit_percent)])
	lines.append("%s: %d" % [tr("INV_ARMOR"), roundi(GameState.armor)])
	lines.append("%s: %d%%" % [tr("INV_DODGE"), roundi(GameState.dodge_percent)])
	lines.append("%s: %+d%%" % [tr("INV_SPEED"), roundi((GameState.move_speed_mult - 1.0) * 100.0)])
	lines.append("%s: %.1f" % [tr("INV_REGEN"), GameState.regen_hp])
	lines.append("%s: %+d%%" % [tr("INV_PICKUP"), roundi((GameState.pickup_radius_mult - 1.0) * 100.0)])
	lines.append("")
	lines.append("%s: %d" % [tr("INV_LEVEL"), GameState.level])
	lines.append("%s: %d/%d" % [tr("INV_WAVE"), GameState.wave, Balance.WAVE_COUNT])
	lines.append("%s: %d" % [tr("INV_KILLS"), GameState.kills])
	lines.append("%s: %d" % [tr("INV_COINS"), GameState.coins])
	_stats.text = "\n".join(lines)


func _fill_items() -> void:
	for child: Node in _grid.get_children():
		child.queue_free()
	_buttons.clear()
	_empty.visible = GameState.items.is_empty()
	_detail_title.text = ""
	_detail_text.text = ""
	for item_id: StringName in GameState.items:
		var button: Button = Button.new()
		button.custom_minimum_size = CELL
		button.icon = ItemLibrary.icon_ui(item_id)
		button.expand_icon = true
		button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		var count: int = GameState.items[item_id]
		button.text = ("x%d" % count) if count > 1 else ""
		button.add_theme_font_size_override(&"font_size", 6)
		button.add_theme_color_override(&"font_color", OsdStyle.HILITE)
		var tier_col: Color = StatLibrary.tier_color(ItemLibrary.tier(item_id))
		button.add_theme_stylebox_override(&"normal", OsdStyle.box(OsdStyle.BG_DARK, tier_col, 1))
		for state: StringName in [&"hover", &"focus", &"pressed"]:
			button.add_theme_stylebox_override(state, OsdStyle.box(OsdStyle.BG, OsdStyle.HILITE, 2))
		button.focus_entered.connect(_show_detail.bind(item_id))
		button.mouse_entered.connect(_show_detail.bind(item_id))
		_grid.add_child(button)
		_buttons.append(button)


func _show_detail(item_id: StringName) -> void:
	var count: int = GameState.items[item_id]
	_detail_title.text = ItemLibrary.title(item_id) + ("  x%d" % count if count > 1 else "")
	_detail_title.add_theme_color_override(&"font_color", StatLibrary.tier_color(ItemLibrary.tier(item_id)))
	_detail_text.text = ItemLibrary.description(item_id).replace("\n", "  /  ")


func _fill_weapons() -> void:
	for child: Node in _weapons.get_children():
		child.queue_free()
	var total: float = 0.0
	for v: Variant in GameState.damage_by_source.values():
		total += float(v)
	for entry: Dictionary in GameState.weapons:
		var box: VBoxContainer = VBoxContainer.new()
		box.add_theme_constant_override(&"separation", 0)
		var icon: TextureRect = TextureRect.new()
		icon.texture = PerkLibrary.icon_ui(ShopLibrary.perk_id_of(entry["id"]))
		icon.custom_minimum_size = Vector2(24.0, 22.0)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		icon.modulate = Color.WHITE.lerp(StatLibrary.tier_color(entry["tier"]), 0.4)
		box.add_child(icon)
		var dealt: float = float(GameState.damage_by_source.get(entry["id"], 0.0))
		var share: Label = Label.new()
		share.text = "%d%%" % roundi(100.0 * dealt / maxf(total, 1.0))
		share.add_theme_font_size_override(&"font_size", 6)
		share.add_theme_color_override(&"font_color", Color(0.4, 1.0, 0.4) if dealt / maxf(total, 1.0) > 0.12 else Color(1.0, 0.4, 0.3))
		share.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		box.add_child(share)
		_weapons.add_child(box)


func _fill_classes() -> void:
	for child: Node in _classes.get_children():
		child.queue_free()
	var counts: Dictionary = WeaponLibrary.class_counts(GameState.weapons, true)
	for class_id: StringName in WeaponLibrary.CLASS_TITLES:
		var count: int = int(counts.get(class_id, 0))
		if count <= 0:
			continue
		var label: Label = Label.new()
		var bonus: String = WeaponLibrary.set_bonus_text(class_id, count) if count >= WeaponLibrary.MIN_SET else ""
		label.text = "%s %d%s" % [WeaponLibrary.CLASS_SHORT[class_id], count, (": " + bonus) if bonus != "" else ""]
		label.add_theme_color_override(&"font_color", WeaponLibrary.CLASS_COLORS[class_id] if bonus != "" else OsdStyle.LINE)
		_classes.add_child(label)
