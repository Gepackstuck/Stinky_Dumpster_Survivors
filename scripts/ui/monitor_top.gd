class_name MonitorTop
extends Control

const SCREEN_SIZE: Vector2 = Vector2(320.0, 180.0)
const EDGE: float = 6.0
const FONT_SMALL: int = 6
const FONT_NONE: int = 8
const FONT_BROKEN: int = 10
const FONT_SCORE: int = 14

const HEADER_H: float = 22.0
const HEADER_TEXT_Y: float = 4.0
const HEADER_TEXT_H: float = 12.0
const REC_DOT: Vector2 = Vector2(10.0, HEADER_H * 0.5)
const REC_RADIUS: float = 4.0
const REC_BLINK_SEC: float = 0.5
const REC_LABEL_X: float = 18.0
const REC_LABEL_W: float = 46.0
const WAVE_LABEL_X: float = 60.0
const WAVE_LABEL_W: float = 200.0
const TIME_LABEL_W: float = 52.0
const REC_COLOR: Color = Color(1.0, 0.15, 0.2)

const ECG_TOP: float = HEADER_H + 6.0
const ECG_BOTTOM: float = 100.0
const ECG_GRID: float = 16.0
const ECG_GRID_ALPHA: float = 0.2
const ECG_SAMPLES: int = 160
const ECG_LINE_W: float = 2.0
const ECG_SPIKE: float = 26.0
const ECG_DIP: float = 14.0
const ECG_BLIP: float = 6.0
const ECG_PRE: float = 2.0
const ECG_PERIOD_MIN: float = 0.4
const ECG_PERIOD_MAX: float = 1.1
const ECG_HP_W: float = 76.0
const ECG_HP_H: float = 10.0
const HP_LABEL_Y: float = HEADER_H + 4.0
const ECG_LOW: float = 0.25
const ECG_MID: float = 0.5
const ECG_COLORS: Array[Color] = [Color(1.0, 0.15, 0.2), Color(1.0, 0.9, 0.1), Color(0.2, 1.0, 0.3)]

const CHAIN_TOP: float = 108.0
const CHAIN_BOTTOM: float = 176.0
const CHAIN_X: float = 4.0
const CHAIN_SCORE_X: float = 8.0
const CHAIN_SCORE_Y: float = 103.0
const CHAIN_SCORE_W: float = 130.0
const CHAIN_SCORE_H: float = 22.0
const CHAIN_BAR_X: float = 8.0
const CHAIN_BAR_Y: float = 132.0
const CHAIN_BAR_W: float = 140.0
const CHAIN_BAR_H: float = 5.0
const CHAIN_BONUS_X: float = 156.0
const CHAIN_BONUS_Y: float = 110.0
const CHAIN_BONUS_STEP: float = 10.0
const CHAIN_BONUS_W: float = 158.0
const CHAIN_BONUS_H: float = 10.0
const CHAIN_BROKEN_Y: float = 104.0
const CHAIN_BROKEN_W: float = 210.0
const CHAIN_PREV_Y: float = 122.0
const CHAIN_PREV_W: float = 140.0
const CHAIN_BROKEN_SEC: float = 2.0
const CHAIN_FLASH_SEC: float = 0.5
const CHAIN_FLASH_ALPHA: float = 0.5
const CHAIN_MIN_COUNT: int = 5
const CHAIN_COLORS: Array[Color] = [Color(0.97, 1.0, 0.0), Color(1.0, 0.55, 0.05), Color(1.0, 0.08, 0.1), Color(1.0, 0.2, 0.9)]
const BROKEN_COLOR: Color = Color(0.6, 0.85, 1.0)
const NONE_ALPHA: float = 0.6
const MILESTONES: Array[int] = [10, 25, 50, 100]

var _ecg: PackedFloat32Array = PackedFloat32Array()
var _pulse_clock: float = 0.0
var _blink_clock: float = 0.0
var _flash_left: float = 0.0
var _broken_left: float = 0.0
var _broken_count: int = 0
var _rec_label: Label
var _wave_label: Label
var _time_label: Label
var _hp_label: Label
var _score_label: Label
var _none_label: Label
var _broken_label: Label
var _prev_label: Label
var _damage_label: Label
var _loot_label: Label
var _enemies_label: Label


func _ready() -> void:
	size = SCREEN_SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for _i: int in ECG_SAMPLES:
		_ecg.append(0.0)
	_build_labels()
	EventBus.kill_chain.connect(_on_kill_chain)
	EventBus.kill_chain_broken.connect(_on_kill_chain_broken)


func _process(delta: float) -> void:
	_blink_clock = fmod(_blink_clock + delta, REC_BLINK_SEC * 2.0)
	_flash_left = maxf(_flash_left - delta, 0.0)
	_broken_left = maxf(_broken_left - delta, 0.0)
	var period: float = lerpf(ECG_PERIOD_MIN, ECG_PERIOD_MAX, _hp_ratio())
	_pulse_clock = fmod(_pulse_clock + delta, period)
	_ecg.remove_at(0)
	_ecg.append(0.0 if GameState.hp <= 0.0 else _pulse(_pulse_clock / period))
	_update_labels()
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, SCREEN_SIZE), OsdStyle.BG_DARK)
	if _blink_clock < REC_BLINK_SEC:
		draw_circle(REC_DOT, REC_RADIUS, REC_COLOR)
	_draw_ecg()
	_draw_chain()
	draw_rect(Rect2(Vector2(0.5, 0.5), SCREEN_SIZE - Vector2.ONE), OsdStyle.LINE, false, 1.0)


func _draw_ecg() -> void:
	var grid: Color = Color(OsdStyle.LINE.r, OsdStyle.LINE.g, OsdStyle.LINE.b, ECG_GRID_ALPHA)
	var gx: float = EDGE
	while gx <= SCREEN_SIZE.x - EDGE:
		draw_line(Vector2(gx, ECG_TOP), Vector2(gx, ECG_BOTTOM), grid, 1.0)
		gx += ECG_GRID
	var gy: float = ECG_TOP
	while gy <= ECG_BOTTOM:
		draw_line(Vector2(EDGE, gy), Vector2(SCREEN_SIZE.x - EDGE, gy), grid, 1.0)
		gy += ECG_GRID
	var mid: float = (ECG_TOP + ECG_BOTTOM) * 0.5
	var span: float = SCREEN_SIZE.x - EDGE * 2.0
	var points: PackedVector2Array = PackedVector2Array()
	for i: int in _ecg.size():
		var px: float = EDGE + span * float(i) / float(ECG_SAMPLES - 1)
		var py: float = clampf(mid + _ecg[i], ECG_TOP + ECG_LINE_W, ECG_BOTTOM - ECG_LINE_W)
		points.append(Vector2(px, py))
	draw_polyline(points, _ecg_color(_hp_ratio()), ECG_LINE_W)


func _draw_chain() -> void:
	if _flash_left > 0.0:
		var lit: Color = _chain_color()
		var block: Rect2 = Rect2(Vector2(CHAIN_X, CHAIN_TOP), Vector2(SCREEN_SIZE.x - CHAIN_X * 2.0, CHAIN_BOTTOM - CHAIN_TOP))
		draw_rect(block, Color(lit.r, lit.g, lit.b, CHAIN_FLASH_ALPHA * _flash_left / CHAIN_FLASH_SEC))
	var bar: Rect2 = Rect2(Vector2(CHAIN_BAR_X, CHAIN_BAR_Y), Vector2(CHAIN_BAR_W, CHAIN_BAR_H))
	draw_rect(bar, Color(OsdStyle.LINE.r, OsdStyle.LINE.g, OsdStyle.LINE.b, ECG_GRID_ALPHA))
	var fill: float = clampf(GameState.kill_chain_left / maxf(Balance.KILL_CHAIN_WINDOW, 0.001), 0.0, 1.0)
	if fill > 0.0:
		draw_rect(Rect2(bar.position, Vector2(CHAIN_BAR_W * fill, CHAIN_BAR_H)), _chain_color())


func _build_labels() -> void:
	_rec_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(REC_LABEL_X, HEADER_TEXT_Y), Vector2(REC_LABEL_W, HEADER_TEXT_H))
	_rec_label.text = tr("MON_REC")
	_wave_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(WAVE_LABEL_X, HEADER_TEXT_Y), Vector2(WAVE_LABEL_W, HEADER_TEXT_H))
	_wave_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_time_label = _make_label(FONT_SMALL, OsdStyle.HILITE, Vector2(SCREEN_SIZE.x - EDGE - TIME_LABEL_W, HEADER_TEXT_Y), Vector2(TIME_LABEL_W, HEADER_TEXT_H))
	_time_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_hp_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(SCREEN_SIZE.x - EDGE - ECG_HP_W, HP_LABEL_Y), Vector2(ECG_HP_W, ECG_HP_H))
	_hp_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_score_label = _make_label(FONT_SCORE, CHAIN_COLORS[0], Vector2(CHAIN_SCORE_X, CHAIN_SCORE_Y), Vector2(CHAIN_SCORE_W, CHAIN_SCORE_H))
	_none_label = _make_label(FONT_NONE, Color(OsdStyle.LINE.r, OsdStyle.LINE.g, OsdStyle.LINE.b, NONE_ALPHA), Vector2(CHAIN_SCORE_X, CHAIN_BONUS_Y), Vector2(CHAIN_SCORE_W, CHAIN_SCORE_H))
	_none_label.text = tr("MON_CHAIN_NONE")
	_broken_label = _make_label(FONT_BROKEN, BROKEN_COLOR, Vector2(CHAIN_SCORE_X, CHAIN_BROKEN_Y), Vector2(CHAIN_BROKEN_W, CHAIN_SCORE_H))
	_prev_label = _make_label(FONT_SMALL, Color(OsdStyle.LINE.r, OsdStyle.LINE.g, OsdStyle.LINE.b, NONE_ALPHA), Vector2(CHAIN_SCORE_X, CHAIN_PREV_Y), Vector2(CHAIN_PREV_W, CHAIN_BONUS_H))
	_damage_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(CHAIN_BONUS_X, CHAIN_BONUS_Y), Vector2(CHAIN_BONUS_W, CHAIN_BONUS_H))
	_loot_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(CHAIN_BONUS_X, CHAIN_BONUS_Y + CHAIN_BONUS_STEP), Vector2(CHAIN_BONUS_W, CHAIN_BONUS_H))
	_enemies_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(CHAIN_BONUS_X, CHAIN_BONUS_Y + CHAIN_BONUS_STEP * 2.0), Vector2(CHAIN_BONUS_W, CHAIN_BONUS_H))


func _make_label(font_size: int, color: Color, at: Vector2, box: Vector2) -> Label:
	var label: Label = Label.new()
	label.position = at
	label.size = box
	label.add_theme_font_size_override(&"font_size", font_size)
	label.add_theme_color_override(&"font_color", color)
	label.add_theme_color_override(&"font_shadow_color", Color(0.0, 0.0, 0.0, 0.8))
	label.add_theme_constant_override(&"shadow_offset_x", 1)
	label.add_theme_constant_override(&"shadow_offset_y", 1)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(label)
	return label


func _update_labels() -> void:
	var secs: int = GameState.hp_history.size()
	_time_label.text = "%02d:%02d" % [secs / 60, secs % 60]
	_wave_label.text = _fmt("MON_WAVE", [GameState.wave, Balance.WAVE_COUNT])
	_hp_label.text = _fmt("MON_HP", [ceili(GameState.hp), ceili(GameState.max_hp)])
	var active: bool = GameState.kill_chain >= CHAIN_MIN_COUNT and GameState.kill_chain_left > 0.0
	var broken: bool = _broken_left > 0.0
	_score_label.visible = active and not broken
	_score_label.text = _fmt("MON_CHAIN_SCORE", [GameState.kill_chain])
	_score_label.add_theme_color_override(&"font_color", _chain_color())
	_none_label.visible = not active and not broken
	_broken_label.visible = broken
	_broken_label.text = tr("MON_CHAIN_BROKEN")
	_prev_label.visible = broken and _broken_count > 0
	_prev_label.text = _fmt("MON_CHAIN_SCORE", [_broken_count])
	_damage_label.text = _fmt("MON_CHAIN_DAMAGE", [_chain_bonus(1)])
	_loot_label.text = _fmt("MON_CHAIN_LOOT", [_chain_bonus(2)])
	_enemies_label.text = _fmt("MON_CHAIN_ENEMIES", [_chain_bonus(3)])


func _fmt(key: String, args: Array) -> String:
	var template: String = tr(key)
	return template % args if template != key else key


func _chain_bonus(column: int) -> String:
	if GameState.chain_tier() <= 0:
		return "-"
	return "+%d%%" % roundi(GameState.chain_value(column) * 100.0)


func _hp_ratio() -> float:
	return clampf(GameState.hp / maxf(GameState.max_hp, 1.0), 0.0, 1.0)


func _ecg_color(ratio: float) -> Color:
	if ratio < ECG_LOW:
		return ECG_COLORS[0]
	if ratio <= ECG_MID:
		return ECG_COLORS[1]
	return ECG_COLORS[2]


func _chain_color() -> Color:
	return CHAIN_COLORS[clampi(GameState.chain_tier(), 0, CHAIN_COLORS.size() - 1)]


func _pulse(t: float) -> float:
	var value: float = 0.0
	value -= ECG_PRE * _bump(t, 0.12, 0.03)
	value -= ECG_SPIKE * _bump(t, 0.2, 0.02)
	value += ECG_DIP * _bump(t, 0.26, 0.025)
	value -= ECG_BLIP * _bump(t, 0.36, 0.05)
	return value


func _bump(t: float, at: float, width: float) -> float:
	var d: float = (t - at) / width
	return exp(-d * d)


func _on_kill_chain(count: int, _position: Vector2) -> void:
	if count in MILESTONES:
		_flash_left = CHAIN_FLASH_SEC


func _on_kill_chain_broken(count: int) -> void:
	_broken_left = CHAIN_BROKEN_SEC
	_broken_count = count
