class_name MonitorTop
extends Control

const SCREEN_SIZE: Vector2 = Vector2(320.0, 180.0)
const EDGE: float = 10.0
const AREA_RIGHT: float = 310.0
const AREA_BOTTOM: float = 170.0

const FONT_SMALL: int = 8
const FONT_NONE: int = 8
const FONT_BROKEN: int = 10
const FONT_HP: int = 10
const FONT_SCORE: int = 12
const FONT_KILLS: int = 14

const HEADER_TOP: float = 10.0
const HEADER_H: float = 18.0
const HEADER_TEXT_Y: float = 13.0
const HEADER_TEXT_H: float = 12.0
const REC_DOT: Vector2 = Vector2(14.0, HEADER_TOP + HEADER_H * 0.5)
const REC_RADIUS: float = 4.0
const REC_BLINK_SEC: float = 0.5
const REC_LABEL_X: float = 21.0
const REC_LABEL_W: float = 40.0
const WAVE_LABEL_X: float = 65.0
const WAVE_LABEL_W: float = 180.0
const TIME_LABEL_W: float = 50.0
const REC_COLOR: Color = Color(1.0, 0.15, 0.2)

const GRAPH_LEFT: float = 14.0
const GRAPH_RIGHT: float = 306.0
const GRAPH_TOP: float = 36.0
const GRAPH_BOTTOM: float = 110.0
const GRAPH_LINE_W: float = 2.0
const GRAPH_GRID_ALPHA: float = 0.25
const GRAPH_MAX_POINTS: int = 60
const GRAPH_GRID_STEPS: Array[float] = [0.25, 0.5, 0.75]
const GRAPH_HP_Y: float = 38.0
const GRAPH_HP_W: float = 70.0
const GRAPH_HP_PAD: float = 2.0
const GRAPH_HP_H: float = 12.0
const HP_LOW: float = 0.25
const HP_MID: float = 0.5
const HP_RED: Color = Color(1.0, 0.2, 0.2)
const HP_YELLOW: Color = Color(1.0, 0.92, 0.12)
const HP_GREEN: Color = Color(0.3, 1.0, 0.4)

const KILLS_X: float = 10.0
const KILLS_W: float = 150.0
const KILLS_CAPTION_Y: float = 118.0
const KILLS_VALUE_Y: float = 134.0
const KILLS_VALUE_H: float = 18.0

const CHAIN_TOP: float = 118.0
const CHAIN_BOTTOM: float = 169.0
const CHAIN_X: float = 170.0
const CHAIN_RIGHT: float = 306.0
const CHAIN_SCORE_X: float = 170.0
const CHAIN_SCORE_Y: float = 117.0
const CHAIN_SCORE_W: float = 86.0
const CHAIN_SCORE_H: float = 14.0
const CHAIN_BAR_X: float = 170.0
const CHAIN_BAR_Y: float = 165.0
const CHAIN_BAR_W: float = 136.0
const CHAIN_BAR_H: float = 4.0
const CHAIN_BONUS_X: float = 170.0
const CHAIN_BONUS_Y: float = 132.0
const CHAIN_BONUS_STEP: float = 11.0
const CHAIN_BONUS_W: float = 136.0
const CHAIN_BONUS_H: float = 10.0
const CHAIN_BROKEN_Y: float = 117.0
const CHAIN_BROKEN_W: float = 86.0
const CHAIN_BROKEN_H: float = 12.0
const CHAIN_PREV_Y: float = 120.0
const CHAIN_PREV_X: float = 256.0
const CHAIN_PREV_W: float = 50.0
const CHAIN_PREV_H: float = 10.0
const CHAIN_BROKEN_SEC: float = 2.0
const CHAIN_FLASH_SEC: float = 0.5
const CHAIN_FLASH_ALPHA: float = 0.5
const CHAIN_BAR_ALPHA: float = 0.25
const CHAIN_MIN_COUNT: int = 5
const CHAIN_COLORS: Array[Color] = [Color(0.97, 1.0, 0.0), Color(1.0, 0.55, 0.05), Color(1.0, 0.08, 0.1), Color(1.0, 0.2, 0.9)]
const BROKEN_COLOR: Color = Color(0.6, 0.85, 1.0)
const NONE_ALPHA: float = 0.6
const MILESTONES: Array[int] = [10, 25, 50, 100]

var _blink_clock: float = 0.0
var _flash_left: float = 0.0
var _broken_left: float = 0.0
var _broken_count: int = 0
var _rec_label: Label
var _wave_label: Label
var _time_label: Label
var _no_data_label: Label
var _hp_label: Label
var _kills_caption: Label
var _kills_label: Label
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
	_build_labels()
	EventBus.kill_chain.connect(_on_kill_chain)
	EventBus.kill_chain_broken.connect(_on_kill_chain_broken)


func _process(delta: float) -> void:
	_blink_clock = fmod(_blink_clock + delta, REC_BLINK_SEC * 2.0)
	_flash_left = maxf(_flash_left - delta, 0.0)
	_broken_left = maxf(_broken_left - delta, 0.0)
	_update_labels()
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, SCREEN_SIZE), OsdStyle.BG_DARK)
	if _blink_clock < REC_BLINK_SEC:
		draw_circle(REC_DOT, REC_RADIUS, REC_COLOR)
	_draw_graph()
	_draw_chain()
	draw_rect(Rect2(Vector2(0.5, 0.5), SCREEN_SIZE - Vector2.ONE), OsdStyle.LINE, false, 1.0)


func _draw_graph() -> void:
	var grid: Color = Color(OsdStyle.LINE.r, OsdStyle.LINE.g, OsdStyle.LINE.b, GRAPH_GRID_ALPHA)
	for step: float in GRAPH_GRID_STEPS:
		var gy: float = lerpf(GRAPH_BOTTOM, GRAPH_TOP, step)
		draw_line(Vector2(GRAPH_LEFT, gy), Vector2(GRAPH_RIGHT, gy), grid, 1.0)
	draw_rect(Rect2(Vector2(GRAPH_LEFT, GRAPH_TOP), Vector2(GRAPH_RIGHT - GRAPH_LEFT, GRAPH_BOTTOM - GRAPH_TOP)), grid, false, 1.0)
	var samples: Array[float] = _wave_samples()
	if samples.size() < 2:
		return
	var n: int = samples.size()
	var span: float = GRAPH_RIGHT - GRAPH_LEFT
	var points: PackedVector2Array = PackedVector2Array()
	for i: int in n:
		var px: float = GRAPH_LEFT + span * float(i) / float(n - 1)
		var py: float = lerpf(GRAPH_BOTTOM, GRAPH_TOP, clampf(samples[i], 0.0, 1.0))
		points.append(Vector2(px, py))
	draw_polyline(points, _hp_color(samples.back()), GRAPH_LINE_W, false)


func _wave_samples() -> Array[float]:
	var total: int = GameState.hp_history.size()
	var start: int = 0
	if not GameState.hp_wave_marks.is_empty():
		start = clampi(GameState.hp_wave_marks.back(), 0, total)
	start = maxi(start, total - GRAPH_MAX_POINTS)
	var samples: Array[float] = []
	for i: int in range(start, total):
		samples.append(GameState.hp_history[i])
	return samples


func _draw_chain() -> void:
	if _flash_left > 0.0:
		var lit: Color = _chain_color()
		var block: Rect2 = Rect2(Vector2(CHAIN_X, CHAIN_TOP), Vector2(CHAIN_RIGHT - CHAIN_X, CHAIN_BOTTOM - CHAIN_TOP))
		draw_rect(block, Color(lit.r, lit.g, lit.b, CHAIN_FLASH_ALPHA * _flash_left / CHAIN_FLASH_SEC))
	var bar: Rect2 = Rect2(Vector2(CHAIN_BAR_X, CHAIN_BAR_Y), Vector2(CHAIN_BAR_W, CHAIN_BAR_H))
	draw_rect(bar, Color(OsdStyle.LINE.r, OsdStyle.LINE.g, OsdStyle.LINE.b, CHAIN_BAR_ALPHA))
	var fill: float = clampf(GameState.kill_chain_left / maxf(Balance.KILL_CHAIN_WINDOW, 0.001), 0.0, 1.0)
	if fill > 0.0:
		draw_rect(Rect2(bar.position, Vector2(CHAIN_BAR_W * fill, CHAIN_BAR_H)), _chain_color())


func _build_labels() -> void:
	_rec_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(REC_LABEL_X, HEADER_TEXT_Y), Vector2(REC_LABEL_W, HEADER_TEXT_H))
	_rec_label.text = tr("MON_REC")
	_wave_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(WAVE_LABEL_X, HEADER_TEXT_Y), Vector2(WAVE_LABEL_W, HEADER_TEXT_H))
	_wave_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_time_label = _make_label(FONT_SMALL, OsdStyle.HILITE, Vector2(AREA_RIGHT - TIME_LABEL_W, HEADER_TEXT_Y), Vector2(TIME_LABEL_W, HEADER_TEXT_H))
	_time_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_hp_label = _make_label(FONT_HP, OsdStyle.TEXT, Vector2(GRAPH_RIGHT - GRAPH_HP_W - GRAPH_HP_PAD, GRAPH_HP_Y), Vector2(GRAPH_HP_W, GRAPH_HP_H))
	_hp_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_no_data_label = _make_label(FONT_NONE, Color(OsdStyle.LINE.r, OsdStyle.LINE.g, OsdStyle.LINE.b, NONE_ALPHA), Vector2(GRAPH_LEFT, (GRAPH_TOP + GRAPH_BOTTOM) * 0.5 - CHAIN_BONUS_H * 0.5), Vector2(GRAPH_RIGHT - GRAPH_LEFT, CHAIN_BONUS_H))
	_no_data_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_no_data_label.text = tr("MON_NO_DATA")
	_kills_caption = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(KILLS_X, KILLS_CAPTION_Y), Vector2(KILLS_W, CHAIN_BONUS_H))
	_kills_caption.text = tr("MON_KILLS")
	_kills_label = _make_label(FONT_KILLS, OsdStyle.HILITE, Vector2(KILLS_X, KILLS_VALUE_Y), Vector2(KILLS_W, KILLS_VALUE_H))
	_score_label = _make_label(FONT_SCORE, CHAIN_COLORS[0], Vector2(CHAIN_SCORE_X, CHAIN_SCORE_Y), Vector2(CHAIN_SCORE_W, CHAIN_SCORE_H))
	_none_label = _make_label(FONT_NONE, Color(OsdStyle.LINE.r, OsdStyle.LINE.g, OsdStyle.LINE.b, NONE_ALPHA), Vector2(CHAIN_SCORE_X, CHAIN_PREV_Y), Vector2(CHAIN_BONUS_W, CHAIN_PREV_H))
	_none_label.text = tr("MON_CHAIN_NONE")
	_broken_label = _make_label(FONT_BROKEN, BROKEN_COLOR, Vector2(CHAIN_SCORE_X, CHAIN_BROKEN_Y), Vector2(CHAIN_BROKEN_W, CHAIN_BROKEN_H))
	_prev_label = _make_label(FONT_SMALL, Color(OsdStyle.LINE.r, OsdStyle.LINE.g, OsdStyle.LINE.b, NONE_ALPHA), Vector2(CHAIN_PREV_X, CHAIN_PREV_Y), Vector2(CHAIN_PREV_W, CHAIN_PREV_H))
	_prev_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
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
	var samples: Array[float] = _wave_samples()
	var last: float = samples.back() if not samples.is_empty() else 0.0
	var line: Color = _hp_color(last)
	_hp_label.text = "%d/%d" % [ceili(GameState.hp), ceili(GameState.max_hp)]
	_hp_label.add_theme_color_override(&"font_color", line)
	_no_data_label.visible = samples.size() < 2
	_kills_label.text = "%d" % GameState.kills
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


func _hp_color(ratio: float) -> Color:
	if ratio < HP_LOW:
		return HP_RED
	if ratio <= HP_MID:
		return HP_YELLOW
	return HP_GREEN


func _chain_color() -> Color:
	return CHAIN_COLORS[clampi(GameState.chain_tier(), 0, CHAIN_COLORS.size() - 1)]


func _on_kill_chain(count: int, _position: Vector2) -> void:
	if count in MILESTONES:
		_flash_left = CHAIN_FLASH_SEC


func _on_kill_chain_broken(count: int) -> void:
	_broken_left = CHAIN_BROKEN_SEC
	_broken_count = count
