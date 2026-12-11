class_name MonitorTop
extends Control

const SCREEN_SIZE: Vector2 = Vector2(192.0, 108.0)
const EDGE: float = 8.0
const AREA_RIGHT: float = 184.0

const FONT_SMALL: int = 8
const FONT_BIG: int = 16

const HEADER_TEXT_Y: float = 6.0
const HEADER_TEXT_H: float = 10.0
const REC_DOT: Vector2 = Vector2(12.0, 11.0)
const REC_RADIUS: float = 3.0
const REC_BLINK_SEC: float = 0.5
const WAVE_LABEL_X: float = 20.0
const WAVE_LABEL_W: float = 110.0
const TIME_LABEL_W: float = 48.0
const REC_COLOR: Color = Color(1.0, 0.15, 0.2)

const HP_Y: float = 19.0
const HP_H: float = 20.0
const HP_LABEL_W: float = 82.0
const HP_LABEL_X: float = 30.0
const HEART_RECT: Rect2 = Rect2(8.0, 19.0, 19.0, 19.0)
const HEART_PULSE: float = 0.14
const HEART_BEAT_SEC: float = 0.9
const HP_BAR: Rect2 = Rect2(8.0, 40.0, 176.0, 7.0)

const GRAPH_LEFT: float = 112.0
const GRAPH_RIGHT: float = 184.0
const GRAPH_TOP: float = 21.0
const GRAPH_BOTTOM: float = 36.0
const GRAPH_LINE_W: float = 1.0
const GRAPH_GRID_ALPHA: float = 0.25
const GRAPH_MAX_POINTS: int = 60
const HP_LOW: float = 0.25
const HP_MID: float = 0.5
const HP_RED: Color = Color(1.0, 0.2, 0.2)
const HP_YELLOW: Color = Color(1.0, 0.92, 0.12)
const HP_GREEN: Color = Color(0.3, 1.0, 0.4)

const KILLS_X: float = 8.0
const KILLS_W: float = 72.0
const KILLS_CAPTION_Y: float = 54.0
const KILLS_VALUE_Y: float = 68.0
const KILLS_VALUE_H: float = 20.0

const CHAIN_TOP: float = 52.0
const CHAIN_BOTTOM: float = 101.0
const CHAIN_X: float = 82.0
const CHAIN_RIGHT: float = 184.0
const CHAIN_W: float = 102.0
const CHAIN_SCORE_Y: float = 54.0
const CHAIN_LINE_H: float = 10.0
const CHAIN_BONUS_Y: float = 65.0
const CHAIN_BONUS_STEP: float = 10.0
const CHAIN_BAR_Y: float = 97.0
const CHAIN_BAR_H: float = 4.0
const CHAIN_BROKEN_SEC: float = 2.0
const CHAIN_FLASH_SEC: float = 0.5
const CHAIN_FLASH_ALPHA: float = 0.5
const CHAIN_BAR_ALPHA: float = 0.25
const CHAIN_MIN_COUNT: int = 5
const CHAIN_COLORS: Array[Color] = [Color(0.97, 1.0, 0.0), Color(1.0, 0.55, 0.05), Color(1.0, 0.08, 0.1), Color(1.0, 0.2, 0.9)]
const BROKEN_COLOR: Color = Color(0.6, 0.85, 1.0)
const MILESTONES: Array[int] = [10, 25, 50, 100]

var _blink_clock: float = 0.0
var _beat_clock: float = 0.0
var _draw_left: float = 0.0
var _heart: Texture2D = null
var _flash_left: float = 0.0
var _broken_left: float = 0.0
var _wave_label: Label
var _time_label: Label
var _hp_label: Label
var _kills_caption: Label
var _kills_label: Label
var _score_label: Label
var _broken_label: Label
var _damage_label: Label
var _loot_label: Label
var _enemies_label: Label


func _ready() -> void:
	size = SCREEN_SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_heart = Hud.hires_tex("hud_heart")
	_build_labels()
	EventBus.kill_chain.connect(_on_kill_chain)
	EventBus.kill_chain_broken.connect(_on_kill_chain_broken)


func _process(delta: float) -> void:
	_blink_clock = fmod(_blink_clock + delta, REC_BLINK_SEC * 2.0)
	_beat_clock = fmod(_beat_clock + delta, HEART_BEAT_SEC)
	_flash_left = maxf(_flash_left - delta, 0.0)
	_broken_left = maxf(_broken_left - delta, 0.0)
	_draw_left -= delta
	if _draw_left <= 0.0:
		_draw_left = 1.0 / 30.0
		_update_labels()
		queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, SCREEN_SIZE), OsdStyle.BG_DARK)
	if _blink_clock < REC_BLINK_SEC:
		draw_circle(REC_DOT, REC_RADIUS, REC_COLOR)
	_draw_health()
	_draw_heart()
	_draw_graph()
	_draw_chain()
	draw_rect(Rect2(Vector2(0.5, 0.5), SCREEN_SIZE - Vector2.ONE), OsdStyle.LINE, false, 1.0)


func _draw_health() -> void:
	var ratio: float = clampf(GameState.hp / maxf(GameState.max_hp, 1.0), 0.0, 1.0)
	draw_rect(HP_BAR, Color(OsdStyle.LINE, CHAIN_BAR_ALPHA))
	draw_rect(Rect2(HP_BAR.position, Vector2(roundf(HP_BAR.size.x * ratio), HP_BAR.size.y)), _hp_color(ratio))
	draw_rect(HP_BAR, OsdStyle.LINE, false, 1.0)


func _draw_heart() -> void:
	if _heart == null:
		return
	var beat: float = maxf(1.0 - _beat_clock / HEART_BEAT_SEC * 4.0, 0.0) * HEART_PULSE
	var size: Vector2 = HEART_RECT.size * (1.0 + beat)
	draw_texture_rect(_heart, Rect2(HEART_RECT.get_center() - size * 0.5, size), false)


func _draw_graph() -> void:
	var grid: Color = Color(OsdStyle.LINE, GRAPH_GRID_ALPHA)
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
		var block: Rect2 = Rect2(Vector2(CHAIN_X, CHAIN_TOP), Vector2(CHAIN_RIGHT - CHAIN_X, CHAIN_BOTTOM - CHAIN_TOP))
		draw_rect(block, Color(_chain_color(), CHAIN_FLASH_ALPHA * _flash_left / CHAIN_FLASH_SEC))
	var fill: float = clampf(GameState.kill_chain_left / maxf(Balance.KILL_CHAIN_WINDOW, 0.001), 0.0, 1.0)
	if _chain_active():
		draw_rect(Rect2(CHAIN_X, CHAIN_BAR_Y, CHAIN_W, CHAIN_BAR_H), Color(OsdStyle.LINE, CHAIN_BAR_ALPHA))
		draw_rect(Rect2(CHAIN_X, CHAIN_BAR_Y, roundf(CHAIN_W * fill), CHAIN_BAR_H), _chain_color())


func _build_labels() -> void:
	_wave_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(WAVE_LABEL_X, HEADER_TEXT_Y), Vector2(WAVE_LABEL_W, HEADER_TEXT_H))
	_time_label = _make_label(FONT_SMALL, OsdStyle.HILITE, Vector2(AREA_RIGHT - TIME_LABEL_W, HEADER_TEXT_Y), Vector2(TIME_LABEL_W, HEADER_TEXT_H))
	_time_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_hp_label = _make_label(FONT_BIG, OsdStyle.TEXT, Vector2(HP_LABEL_X, HP_Y), Vector2(HP_LABEL_W, HP_H))
	_kills_caption = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(KILLS_X, KILLS_CAPTION_Y), Vector2(KILLS_W, CHAIN_LINE_H))
	_kills_caption.text = tr("MON_KILLS")
	_kills_label = _make_label(FONT_BIG, OsdStyle.HILITE, Vector2(KILLS_X, KILLS_VALUE_Y), Vector2(KILLS_W, KILLS_VALUE_H))
	_score_label = _make_label(FONT_SMALL, CHAIN_COLORS[0], Vector2(CHAIN_X, CHAIN_SCORE_Y), Vector2(CHAIN_W, CHAIN_LINE_H))
	_broken_label = _make_label(FONT_SMALL, BROKEN_COLOR, Vector2(CHAIN_X, CHAIN_SCORE_Y), Vector2(CHAIN_W, CHAIN_LINE_H))
	_damage_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(CHAIN_X, CHAIN_BONUS_Y), Vector2(CHAIN_W, CHAIN_LINE_H))
	_loot_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(CHAIN_X, CHAIN_BONUS_Y + CHAIN_BONUS_STEP), Vector2(CHAIN_W, CHAIN_LINE_H))
	_enemies_label = _make_label(FONT_SMALL, OsdStyle.TEXT, Vector2(CHAIN_X, CHAIN_BONUS_Y + CHAIN_BONUS_STEP * 2.0), Vector2(CHAIN_W, CHAIN_LINE_H))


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
	var line: Color = _hp_color(clampf(GameState.hp / maxf(GameState.max_hp, 1.0), 0.0, 1.0))
	_hp_label.text = "%d/%d" % [ceili(GameState.hp), ceili(GameState.max_hp)]
	_hp_label.add_theme_color_override(&"font_color", line)
	_kills_label.text = "%d" % GameState.kills
	var broken: bool = _broken_left > 0.0
	var active: bool = _chain_active() and not broken
	_score_label.visible = active
	_score_label.text = _fmt("MON_CHAIN_SCORE", [GameState.kill_chain])
	_score_label.add_theme_color_override(&"font_color", _chain_color())
	_broken_label.visible = broken
	_broken_label.text = tr("MON_CHAIN_BROKEN")
	var bonuses: bool = active and GameState.chain_tier() > 0
	for pair: Array in [[_damage_label, "MON_CHAIN_DAMAGE", 1], [_loot_label, "MON_CHAIN_LOOT", 2], [_enemies_label, "MON_CHAIN_ENEMIES", 3]]:
		var label: Label = pair[0]
		label.visible = bonuses
		label.text = _fmt(pair[1], [_chain_bonus(pair[2])])


func _chain_active() -> bool:
	return GameState.kill_chain >= CHAIN_MIN_COUNT and GameState.kill_chain_left > 0.0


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


func _on_kill_chain_broken(_count: int) -> void:
	_broken_left = CHAIN_BROKEN_SEC
