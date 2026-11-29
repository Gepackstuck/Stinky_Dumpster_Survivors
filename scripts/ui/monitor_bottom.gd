class_name MonitorBottom
extends Control

const SCREEN_SIZE: Vector2 = Vector2(320.0, 180.0)
const MODE_COUNT: int = 3
const MODE_SEC: float = 10.0
const GLITCH_SEC: float = 0.2
const REFRESH_SEC: float = 0.25
const BLINK_SEC: float = 0.8
const BLINK_ON_SEC: float = 0.5
const HEADER_LINE_Y: float = 15.5
const BODY_TOP: float = 20.0
const FONT_SMALL: int = 6
const WEAPON_ROWS: int = 6
const WAVE_ROWS: int = 5
const ROW_DAMAGE_H: float = 22.0
const ROW_WAVE_H: float = 26.0
const ICON_X: float = 3.0
const ICON_SIZE: float = 18.0
const NAME_X: float = 24.0
const NAME_W: float = 84.0
const BAR_X: float = 112.0
const BAR_W: float = 150.0
const BAR_H: float = 8.0
const VALUE_X: float = 264.0
const VALUE_W: float = 52.0
const RADAR_CENTER: Vector2 = Vector2(160.0, 98.0)
const RADAR_R: float = 70.0
const RADAR_RANGE: float = 420.0
const SWEEP_SEC: float = 3.0
const SWEEP_SECTOR: float = 40.0
const SWEEP_SLICES: int = 8
const GLITCH_LINES: int = 7
const GLITCH_LINE_H: float = 2.0
const MODE_TITLES: Array[StringName] = [&"MON_MODE_DAMAGE", &"MON_MODE_RADAR", &"MON_MODE_SCHEDULE"]
const PICKUP_GROUPS: Array[StringName] = [&"xp_pickups", &"pickups"]
const BLIP_PINK: Color = Color(1.0, 0.3, 0.8)
const BOSS: Color = Color(1.0, 0.2, 0.2)
const HORDE: Color = Color(1.0, 0.55, 0.05)
const PICKUP_GREEN: Color = Color(0.3, 1.0, 0.4)

var _title: Label = null
var _channel: Label = null
var _empty: Label = null
var _labels: Array[Label] = []
var _names: Array[Label] = []
var _values: Array[Label] = []
var _times: Array[Label] = []
var _rows: Array[Dictionary] = []
var _mode: int = 0
var _mode_t: float = 0.0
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
	_mode_t += delta
	_glitch_t = maxf(_glitch_t - delta, 0.0)
	if _mode_t >= MODE_SEC:
		_mode_t = fmod(_mode_t, MODE_SEC)
		_mode = (_mode + 1) % MODE_COUNT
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
	else:
		match _mode:
			0:
				_draw_damage()
			1:
				_draw_radar()
			_:
				_draw_schedule()
	draw_line(Vector2(0.0, HEADER_LINE_Y), Vector2(SCREEN_SIZE.x, HEADER_LINE_Y), OsdStyle.LINE, 1.0)
	draw_rect(Rect2(Vector2(0.5, 0.5), SCREEN_SIZE - Vector2.ONE), OsdStyle.LINE, false, 1.0)


func _build() -> void:
	_clear_labels()
	_title = _make_label(Vector2(4.0, 3.0), Vector2(210.0, 10.0), OsdStyle.TEXT, HORIZONTAL_ALIGNMENT_LEFT)
	_channel = _make_label(Vector2(240.0, 3.0), Vector2(76.0, 10.0), OsdStyle.HILITE, HORIZONTAL_ALIGNMENT_RIGHT)
	_title.text = tr(MODE_TITLES[_mode])
	_channel.text = "K%d" % (_mode + 1)
	match _mode:
		0:
			for i: int in WEAPON_ROWS:
				var y: float = BODY_TOP + float(i) * ROW_DAMAGE_H
				_names.append(_make_label(Vector2(NAME_X, y + 3.0), Vector2(NAME_W, 16.0), OsdStyle.TEXT, HORIZONTAL_ALIGNMENT_LEFT))
				_values.append(_make_label(Vector2(VALUE_X, y + 3.0), Vector2(VALUE_W, 16.0), OsdStyle.TEXT, HORIZONTAL_ALIGNMENT_RIGHT))
			_empty = _make_label(Vector2(0.0, 84.0), Vector2(SCREEN_SIZE.x, 12.0), OsdStyle.LINE, HORIZONTAL_ALIGNMENT_CENTER)
			_empty.text = tr("MON_NO_WEAPONS")
		1:
			_empty = _make_label(Vector2(0.0, 84.0), Vector2(SCREEN_SIZE.x, 12.0), OsdStyle.LINE, HORIZONTAL_ALIGNMENT_CENTER)
			_empty.text = tr("MON_NO_SIGNAL")
		_:
			for i: int in WAVE_ROWS:
				var y: float = BODY_TOP + float(i) * ROW_WAVE_H
				_names.append(_make_label(Vector2(4.0, y + 5.0), Vector2(96.0, 16.0), OsdStyle.TEXT, HORIZONTAL_ALIGNMENT_LEFT))
				_times.append(_make_label(Vector2(104.0, y + 5.0), Vector2(70.0, 16.0), OsdStyle.LINE, HORIZONTAL_ALIGNMENT_CENTER))
				_values.append(_make_label(Vector2(178.0, y + 5.0), Vector2(138.0, 16.0), OsdStyle.TEXT, HORIZONTAL_ALIGNMENT_RIGHT))
			_empty = _make_label(Vector2(0.0, 84.0), Vector2(SCREEN_SIZE.x, 12.0), OsdStyle.LINE, HORIZONTAL_ALIGNMENT_CENTER)
			_empty.text = tr("MON_END_OF_TAPE")


func _make_label(pos: Vector2, label_size: Vector2, color: Color, align: HorizontalAlignment) -> Label:
	var label: Label = Label.new()
	label.position = pos
	label.size = label_size
	label.add_theme_font_size_override(&"font_size", FONT_SMALL)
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
	_names.clear()
	_values.clear()
	_times.clear()
	_empty = null
	_title = null
	_channel = null


func _sync() -> void:
	if _mode == 0:
		_rows = _damage_rows()
		_fill_damage()
	elif _mode == 1:
		_rows = []
	else:
		_rows = _schedule_rows()
		_fill_schedule()


func _apply_visibility() -> void:
	if _title == null:
		return
	var loud: bool = _glitch_t <= 0.0
	_title.visible = loud
	_channel.visible = loud
	if _empty != null:
		if _mode == 1:
			_empty.visible = loud and _player_node() == null
		else:
			_empty.visible = loud and _rows.is_empty()
	for i: int in _names.size():
		var has: bool = loud and i < _rows.size()
		_names[i].visible = has
		_values[i].visible = has
		if i < _times.size():
			_times[i].visible = has


func _damage_rows() -> Array[Dictionary]:
	var total: float = GameState.damage_by_source.values().reduce(func(sum: float, value: Variant) -> float: return sum + float(value), 0.0)
	var rows: Array[Dictionary] = []
	for entry: Dictionary in GameState.weapons:
		var weapon_id: StringName = entry["id"]
		var perk_id: StringName = ShopLibrary.perk_id_of(weapon_id)
		var dealt: float = float(GameState.damage_by_source.get(weapon_id, 0.0))
		var share: float = 0.0
		if total > 0.0:
			share = dealt / total
		rows.append({"icon": PerkLibrary.icon_ui(perk_id), "title": PerkLibrary.title(perk_id), "dmg": dealt, "share": share})
	rows.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["dmg"]) > float(b["dmg"]))
	return rows


func _fill_damage() -> void:
	for i: int in _names.size():
		if i >= _rows.size():
			break
		var row: Dictionary = _rows[i]
		_names[i].text = String(row["title"])
		_values[i].text = "%d" % roundi(float(row["dmg"]))
		_values[i].add_theme_color_override(&"font_color", OsdStyle.HILITE if i == 0 else OsdStyle.TEXT)


func _schedule_rows() -> Array[Dictionary]:
	var rows: Array[Dictionary] = []
	for i: int in WAVE_ROWS:
		var wave_no: int = GameState.wave + 1 + i
		if wave_no > Balance.WAVE_COUNT:
			break
		var kind: StringName = GameState.special_waves.get(wave_no, &"normal")
		var color: Color = OsdStyle.TEXT
		var kind_text: String = tr("MON_KIND_NORMAL")
		match kind:
			&"elite":
				color = OsdStyle.HILITE
				kind_text = tr("MON_KIND_ELITE")
			&"horde":
				color = HORDE
				kind_text = tr("MON_KIND_HORDE")
			&"boss":
				color = BOSS
				kind_text = tr("MON_KIND_BOSS")
		var hour: int = 18 + int(wave_no / 4.0)
		var minute: int = (wave_no * 15) % 60
		rows.append({"wave": wave_no, "kind": kind, "color": color, "time": "%02d:%02d" % [hour, minute], "kind_text": kind_text})
	return rows


func _fill_schedule() -> void:
	for i: int in _names.size():
		if i >= _rows.size():
			break
		var row: Dictionary = _rows[i]
		var col: Color = row["color"]
		_names[i].text = "%s %d" % [tr("MON_WAVE_WORD"), int(row["wave"])]
		_times[i].text = String(row["time"])
		_values[i].text = String(row["kind_text"])
		for label: Label in [_names[i], _times[i], _values[i]]:
			label.add_theme_color_override(&"font_color", col)


func _draw_glitch() -> void:
	for i: int in GLITCH_LINES:
		var y: float = randf_range(0.0, SCREEN_SIZE.y - GLITCH_LINE_H)
		var x: float = randf_range(0.0, SCREEN_SIZE.x * 0.5)
		var w: float = randf_range(SCREEN_SIZE.x * 0.25, SCREEN_SIZE.x - x)
		draw_rect(Rect2(x, y, w, GLITCH_LINE_H), Color(1.0, 1.0, 1.0, randf_range(0.35, 0.9)))


func _draw_damage() -> void:
	for i: int in _rows.size():
		var y: float = BODY_TOP + float(i) * ROW_DAMAGE_H
		draw_rect(Rect2(1.0, y, SCREEN_SIZE.x - 2.0, ROW_DAMAGE_H - 1.0), OsdStyle.BG if i % 2 == 0 else OsdStyle.BG_DARK)
		var row: Dictionary = _rows[i]
		var icon: Texture2D = row["icon"]
		var icon_rect: Rect2 = Rect2(ICON_X, y + 2.0, ICON_SIZE, ICON_SIZE)
		if icon != null:
			draw_texture_rect(icon, icon_rect, false)
		else:
			draw_rect(icon_rect, _alpha(OsdStyle.LINE, 0.4), false, 1.0)
		var bar_rect: Rect2 = Rect2(BAR_X, y + 6.0, BAR_W, BAR_H)
		draw_rect(bar_rect, OsdStyle.BG_DARK)
		var fill: float = BAR_W * float(row["share"])
		if fill > 0.0:
			draw_rect(Rect2(BAR_X, y + 6.0, fill, BAR_H), OsdStyle.HILITE if i == 0 else OsdStyle.LINE)
		draw_rect(bar_rect, _alpha(OsdStyle.LINE, 0.6), false, 1.0)


func _draw_radar() -> void:
	var player: Node = _player_node()
	if player == null:
		return
	var ring: Color = _alpha(OsdStyle.LINE, 0.5)
	draw_arc(RADAR_CENTER, RADAR_R, 0.0, TAU, 64, ring, 1.0)
	draw_arc(RADAR_CENTER, RADAR_R * 0.5, 0.0, TAU, 48, ring, 1.0)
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


func _draw_schedule() -> void:
	for i: int in _rows.size():
		var y: float = BODY_TOP + float(i) * ROW_WAVE_H
		var row_rect: Rect2 = Rect2(1.0, y, SCREEN_SIZE.x - 2.0, ROW_WAVE_H - 1.0)
		draw_rect(row_rect, OsdStyle.BG if i % 2 == 0 else OsdStyle.BG_DARK)
		draw_line(Vector2(4.0, y + ROW_WAVE_H - 1.0), Vector2(SCREEN_SIZE.x - 4.0, y + ROW_WAVE_H - 1.0), _alpha(OsdStyle.LINE, 0.35), 1.0)
		var kind: StringName = _rows[i]["kind"]
		if kind == &"boss" and _blink():
			draw_rect(row_rect, BOSS, false, 1.0)


func _player_node() -> Node:
	return get_tree().get_first_node_in_group(&"player")


func _blink() -> bool:
	return fmod(_clock, BLINK_SEC) < BLINK_ON_SEC


func _alpha(color: Color, a: float) -> Color:
	return Color(color.r, color.g, color.b, a)
