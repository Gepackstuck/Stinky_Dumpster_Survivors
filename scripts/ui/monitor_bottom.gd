class_name MonitorBottom
extends Control

const SCREEN_SIZE: Vector2 = Vector2(192.0, 108.0)
const EDGE: float = 8.0
const CONTENT_W: float = 176.0
const MODE_COUNT: int = 2
const GLITCH_SEC: float = 0.2
const REFRESH_SEC: float = 0.25
const BLINK_SEC: float = 0.8
const BLINK_ON_SEC: float = 0.5
const HEADER_TOP: float = 5.0
const HEADER_H: float = 14.0
const HEADER_LINE_Y: float = 20.0
const BODY_TOP: float = 22.0
const BODY_BOTTOM: float = 104.0
const FONT_TEXT: int = 8
const FONT_VALUE: int = 16
const HEADER_GAP: float = 4.0
const PAGER_RIGHT: float = 180.0
const PAGER_Y: float = 12.0
const PAGER_R: float = 2.0
const PAGER_STEP: float = 7.0
const PAGER_KEY_GAP: float = 3.0
const KEY_BOX: float = 11.0
const PAGER_KEY_TEXT: String = "T"
const SCOPE_KEY_TEXT: String = "Y"
const SCOPE_TITLES: Array[StringName] = [&"MON_DMG_WAVE", &"MON_DMG_RUN"]
const WEAPON_SLOTS: int = 6
const COLUMNS: int = 2
const CELL: Vector2 = Vector2(88.0, 27.0)
const CELL_LEFT: float = 8.0
const ICON_SIZE: float = 24.0
const VALUE_X: float = 26.0
const VALUE_W: float = 60.0
const VALUE_H: float = 18.0
const BAR_Y: float = 20.0
const BAR_H: float = 4.0
const BIG_NUMBER: int = 100000
const RADAR_CENTER: Vector2 = Vector2(96.0, 63.0)
const RADAR_R: float = 40.0
const RADAR_MID_R: float = 20.0
const RADAR_RANGE: float = 420.0
const SWEEP_SEC: float = 3.0
const SWEEP_SECTOR: float = 40.0
const SWEEP_SLICES: int = 8
const GLITCH_LINES: int = 7
const GLITCH_LINE_H: float = 2.0
const MODE_TITLES: Array[StringName] = [&"MON_MODE_DAMAGE", &"MON_MODE_RADAR"]
const PICKUP_GROUPS: Array[StringName] = [&"xp_pickups", &"pickups"]
const BLIP_PINK: Color = Color(1.0, 0.3, 0.8)
const BOSS: Color = Color(1.0, 0.2, 0.2)
const PICKUP_GREEN: Color = Color(0.3, 1.0, 0.4)

var _title: Label = null
var _key_label: Label = null
var _scope_label: Label = null
var _scope_box: Rect2 = Rect2()
var _whole_run: bool = false
var _empty: Label = null
var _labels: Array[Label] = []
var _values: Array[Label] = []
var _rows: Array[Dictionary] = []
var _pager_box: Rect2 = Rect2()
var _mode: int = 0
var _clock: float = 0.0
var _glitch_t: float = 0.0
var _refresh_t: float = 0.0


func _ready() -> void:
	size = SCREEN_SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_build()
	_sync()


func _process(delta: float) -> void:
	_clock += delta
	_glitch_t = maxf(_glitch_t - delta, 0.0)
	if Input.is_action_just_pressed(&"monitor_next"):
		_cycle_mode()
	if _mode == 0 and Input.is_action_just_pressed(&"damage_scope"):
		_whole_run = not _whole_run
		_glitch_t = GLITCH_SEC
		_build()
		_sync()
	_refresh_t += delta
	if _refresh_t >= REFRESH_SEC:
		_refresh_t = 0.0
		_sync()
	_apply_visibility()
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, SCREEN_SIZE), OsdStyle.BG_DARK)
	if _glitch_t > 0.0:
		_draw_glitch()
	elif _mode == 0:
		_draw_damage()
	else:
		_draw_radar()
	draw_line(Vector2(EDGE, HEADER_LINE_Y), Vector2(SCREEN_SIZE.x - EDGE, HEADER_LINE_Y), OsdStyle.LINE, 1.0)
	if _glitch_t <= 0.0:
		_draw_pager()


func _draw_pager() -> void:
	for i: int in MODE_COUNT:
		var at: Vector2 = _dot_center(i)
		if i == _mode:
			draw_circle(at, PAGER_R, OsdStyle.HILITE)
		else:
			draw_circle(at, PAGER_R, OsdStyle.LINE, false, 1.0)
	draw_rect(_pager_box, OsdStyle.LINE, false, 1.0)
	if _mode == 0:
		draw_rect(_scope_box, OsdStyle.HILITE, false, 1.0)


func _build() -> void:
	_clear_labels()
	_pager_box = _key_box_rect()
	_scope_box = Rect2(_pager_box.position - Vector2(KEY_BOX + PAGER_KEY_GAP, 0.0), _pager_box.size)
	var title_w: float = (_scope_box.position.x if _mode == 0 else _pager_box.position.x) - EDGE - HEADER_GAP
	_title = _make_label(Vector2(EDGE, HEADER_TOP), Vector2(title_w, HEADER_H), OsdStyle.TEXT, HORIZONTAL_ALIGNMENT_LEFT, FONT_TEXT)
	_title.text = tr(SCOPE_TITLES[int(_whole_run)] if _mode == 0 else MODE_TITLES[_mode])
	_key_label = _make_label(_pager_box.position, _pager_box.size, OsdStyle.TEXT, HORIZONTAL_ALIGNMENT_CENTER, FONT_TEXT)
	_key_label.text = PAGER_KEY_TEXT
	_scope_label = _make_label(_scope_box.position, _scope_box.size, OsdStyle.HILITE, HORIZONTAL_ALIGNMENT_CENTER, FONT_TEXT)
	_scope_label.text = SCOPE_KEY_TEXT
	_scope_label.visible = _mode == 0
	_empty = _make_label(Vector2(EDGE, BODY_TOP), Vector2(CONTENT_W, BODY_BOTTOM - BODY_TOP), OsdStyle.LINE, HORIZONTAL_ALIGNMENT_CENTER, FONT_TEXT)
	_empty.text = tr("MON_NO_WEAPONS") if _mode == 0 else tr("MON_NO_SIGNAL")
	if _mode == 0:
		for i: int in WEAPON_SLOTS:
			_values.append(_make_label(_cell_at(i) + Vector2(VALUE_X, 1.0), Vector2(VALUE_W, VALUE_H), OsdStyle.TEXT, HORIZONTAL_ALIGNMENT_RIGHT, FONT_VALUE))


func _cell_at(index: int) -> Vector2:
	return Vector2(CELL_LEFT + float(index % COLUMNS) * CELL.x, BODY_TOP + float(index / COLUMNS) * CELL.y)


func _cycle_mode() -> void:
	_mode = (_mode + 1) % MODE_COUNT
	_glitch_t = GLITCH_SEC
	_build()
	_sync()


func _dot_center(index: int) -> Vector2:
	return Vector2(PAGER_RIGHT - PAGER_STEP * float(MODE_COUNT - 1 - index), PAGER_Y)


func _key_box_rect() -> Rect2:
	var right: float = _dot_center(0).x - PAGER_R - PAGER_KEY_GAP
	return Rect2(Vector2(right - KEY_BOX, PAGER_Y - KEY_BOX * 0.5), Vector2(KEY_BOX, KEY_BOX))


func _make_label(pos: Vector2, label_size: Vector2, color: Color, align: HorizontalAlignment, font_size: int) -> Label:
	var label: Label = Label.new()
	label.position = pos
	label.size = label_size
	label.add_theme_font_size_override(&"font_size", font_size)
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	label.add_theme_constant_override(&"shadow_offset_x", 1)
	label.add_theme_constant_override(&"shadow_offset_y", 1)
	label.horizontal_alignment = align
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.clip_text = true
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(label)
	_labels.append(label)
	return label


func _clear_labels() -> void:
	for label: Label in _labels:
		remove_child(label)
		label.queue_free()
	_labels.clear()
	_values.clear()
	_empty = null
	_title = null
	_key_label = null
	_scope_label = null


func _sync() -> void:
	if _mode == 0:
		_rows = _damage_rows()
		_fill_damage()
	else:
		_rows = []


func _apply_visibility() -> void:
	if _title == null:
		return
	var loud: bool = _glitch_t <= 0.0
	_title.visible = loud
	_key_label.visible = loud
	_scope_label.visible = loud and _mode == 0
	if _empty != null:
		_empty.visible = loud and (_rows.is_empty() if _mode == 0 else _player_node() == null)
	for i: int in _values.size():
		_values[i].visible = loud and i < _rows.size()


func _damage_rows() -> Array[Dictionary]:
	var dealt_by: Dictionary = GameState.damage_by_source if _whole_run else GameState.damage_this_wave
	var total: float = dealt_by.values().reduce(func(sum: float, value: Variant) -> float: return sum + float(value), 0.0)
	var rows: Array[Dictionary] = []
	for entry: Dictionary in GameState.weapons:
		var weapon_id: StringName = entry["id"]
		var perk_id: StringName = ShopLibrary.perk_id_of(weapon_id)
		var dealt: float = float(dealt_by.get(weapon_id, 0.0))
		var share: float = 0.0
		if total > 0.0:
			share = dealt / total
		rows.append({"icon": PerkLibrary.icon_ui(perk_id), "title": PerkLibrary.title(perk_id), "dmg": dealt, "share": share})
	rows.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["dmg"]) > float(b["dmg"]))
	return rows


func _fill_damage() -> void:
	for i: int in mini(_values.size(), _rows.size()):
		var dealt: int = roundi(float(_rows[i]["dmg"]))
		_values[i].text = "%dK" % (dealt / 1000) if dealt >= BIG_NUMBER else str(dealt)
		_values[i].add_theme_color_override(&"font_color", OsdStyle.HILITE if i == 0 else OsdStyle.TEXT)


func _draw_glitch() -> void:
	var span: float = SCREEN_SIZE.x - EDGE * 2.0
	for _i: int in GLITCH_LINES:
		var y: float = randf_range(EDGE, SCREEN_SIZE.y - EDGE - GLITCH_LINE_H)
		var x: float = randf_range(EDGE, EDGE + span * 0.5)
		var w: float = randf_range(span * 0.25, EDGE + span - x)
		draw_rect(Rect2(x, y, w, GLITCH_LINE_H), Color(1.0, 1.0, 1.0, randf_range(0.35, 0.9)))


func _draw_damage() -> void:
	for i: int in mini(_rows.size(), WEAPON_SLOTS):
		var at: Vector2 = _cell_at(i)
		var row: Dictionary = _rows[i]
		draw_rect(Rect2(at, CELL - Vector2(2.0, 2.0)), OsdStyle.BG)
		var icon: Texture2D = row["icon"]
		var icon_rect: Rect2 = Rect2(at + Vector2(1.0, 0.0), Vector2(ICON_SIZE, ICON_SIZE))
		if icon != null:
			draw_texture_rect(icon, icon_rect, false)
		else:
			draw_rect(icon_rect, _alpha(OsdStyle.LINE, 0.4), false, 1.0)
		var bar_rect: Rect2 = Rect2(at + Vector2(VALUE_X, BAR_Y), Vector2(VALUE_W, BAR_H))
		draw_rect(bar_rect, OsdStyle.BG_DARK)
		var fill: float = roundf(VALUE_W * float(row["share"]))
		if fill > 0.0:
			draw_rect(Rect2(bar_rect.position, Vector2(fill, BAR_H)), OsdStyle.HILITE if i == 0 else OsdStyle.LINE)


func _draw_radar() -> void:
	var player: Node = _player_node()
	if player == null:
		return
	var ring: Color = _alpha(OsdStyle.LINE, 0.5)
	draw_arc(RADAR_CENTER, RADAR_R, 0.0, TAU, 64, ring, 1.0)
	draw_arc(RADAR_CENTER, RADAR_MID_R, 0.0, TAU, 48, ring, 1.0)
	draw_line(RADAR_CENTER - Vector2(RADAR_R, 0.0), RADAR_CENTER + Vector2(RADAR_R, 0.0), _alpha(OsdStyle.LINE, 0.3), 1.0)
	draw_line(RADAR_CENTER - Vector2(0.0, RADAR_R), RADAR_CENTER + Vector2(0.0, RADAR_R), _alpha(OsdStyle.LINE, 0.3), 1.0)
	_draw_sweep()
	_draw_blips(player)
	draw_rect(Rect2(RADAR_CENTER - Vector2(1.0, 1.0), Vector2(2.0, 2.0)), OsdStyle.HILITE)


func _draw_sweep() -> void:
	var sweep: float = fmod(_clock / SWEEP_SEC, 1.0) * TAU
	var sector: float = deg_to_rad(SWEEP_SECTOR)
	for i: int in SWEEP_SLICES:
		var a0: float = sweep - sector * float(i + 1) / float(SWEEP_SLICES)
		var a1: float = sweep - sector * float(i) / float(SWEEP_SLICES)
		var trail: Color = _alpha(OsdStyle.LINE, 0.28 * (1.0 - float(i) / float(SWEEP_SLICES)))
		draw_colored_polygon(PackedVector2Array([RADAR_CENTER, RADAR_CENTER + Vector2(cos(a0), sin(a0)) * RADAR_R, RADAR_CENTER + Vector2(cos(a1), sin(a1)) * RADAR_R]), trail)
	draw_line(RADAR_CENTER, RADAR_CENTER + Vector2(cos(sweep), sin(sweep)) * RADAR_R, OsdStyle.LINE, 1.0)


func _draw_blips(player: Node) -> void:
	var origin: Vector2 = player.get(&"global_position")
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var offset: Vector2 = _blip_offset(node.get(&"global_position"), origin)
		if offset.length() > RADAR_R:
			continue
		var at: Vector2 = RADAR_CENTER + offset
		var enemy_id: StringName = StringName(node.get(&"enemy_id"))
		if Balance.BOSS_NAMES.has(enemy_id):
			if _blink():
				draw_rect(Rect2(at - Vector2(2.0, 2.0), Vector2(4.0, 4.0)), BOSS)
			continue
		draw_rect(Rect2(at - Vector2(1.0, 1.0), Vector2(2.0, 2.0)), BLIP_PINK)
	for group: StringName in PICKUP_GROUPS:
		for node: Node in get_tree().get_nodes_in_group(group):
			var offset: Vector2 = _blip_offset(node.get(&"global_position"), origin)
			if offset.length() > RADAR_R:
				continue
			var at: Vector2 = RADAR_CENTER + offset
			draw_rect(Rect2(at - Vector2(1.0, 1.0), Vector2(2.0, 2.0)), PICKUP_GREEN)


func _blip_offset(world: Vector2, origin: Vector2) -> Vector2:
	return (world - origin) / RADAR_RANGE * RADAR_R


func _player_node() -> Node:
	return get_tree().get_first_node_in_group(&"player")


func _blink() -> bool:
	return fmod(_clock, BLINK_SEC) < BLINK_ON_SEC


func _alpha(color: Color, a: float) -> Color:
	return Color(color.r, color.g, color.b, a)
