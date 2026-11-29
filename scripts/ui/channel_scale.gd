class_name ChannelScale
extends Control

const SIZE: Vector2 = Vector2(292.0, 20.0)
const PAD: float = 16.0
const INNER_W: float = 260.0
const BASELINE_Y: float = 11.0
const BASELINE_H: float = 1.0
const TICK_H: float = 3.0
const TICK_MAJOR_H: float = 5.0
const MAJOR_EVERY: int = 5
const PASSED_DIM: float = 0.45
const POINTER_W: float = 2.0
const POINTER_TOP: float = 1.0
const POINTER_BOTTOM: float = 12.0
const POINTER_UP: float = -1.0
const ARROW_HALF: float = 2.5
const ARROW_H: float = 2.0
const PASSED_Y: float = 12.0
const PASSED_H: float = 1.0
const SKULL_TOP: float = 0.0
const LABEL_SIZE: int = 8
const LABEL_Y: float = 19.5
const LABEL_W: float = 24.0
const END_PAD: float = 2.0
const BADGE_Y: float = 12.0
const BADGE_H: float = 8.0
const BADGE_W_BASE: float = 3.0
const BADGE_W_DIGIT: float = 5.0
const BOSS_SCALE: int = 2
const BOSS_TOP: float = 0.0
const SKULL_ROWS: Array[String] = [
	"0111110",
	"1111111",
	"1011101",
	"1111111",
	"0111110",
	"0101010",
	"0000000",
]
const BG: Color = Color(0.03, 0.03, 0.05)
const BASELINE: Color = Color(0.35, 0.34, 0.34)
const TICK: Color = Color(0.62, 0.6, 0.55)
const TICK_MAJOR: Color = Color(0.9, 0.88, 0.8)
const POINTER: Color = Color(1.0, 0.24, 0.2)
const PASSED: Color = Color(1.0, 0.24, 0.2, 0.55)
const SKULL_ELITE: Color = Color(0.95, 0.93, 0.8)
const SKULL_HORDE: Color = Color(1.0, 0.6, 0.1)
const SKULL_BOSS: Color = Color(1.0, 0.2, 0.2)
const SKULL_PASSED: Color = Color(0.35, 0.35, 0.35)


func _init() -> void:
	custom_minimum_size = SIZE
	size = SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	var ticks: int = Time.get_ticks_msec()
	var total: int = Balance.WAVE_COUNT
	var current: int = GameState.wave
	var frac: float = _wave_fraction(current)
	var pos: float = 0.0
	if current > 0:
		pos = clampf((float(mini(current, total)) - 0.5) / float(total), 0.0, 1.0)
	var ptr_x: int = roundi(PAD + pos * INNER_W) - 1
	draw_rect(Rect2(Vector2.ZERO, SIZE), BG)
	draw_rect(Rect2(PAD, BASELINE_Y, INNER_W, BASELINE_H), BASELINE)
	var passed_w: float = maxf(float(ptr_x) - PAD, 0.0)
	if passed_w > 0.0:
		draw_rect(Rect2(PAD, PASSED_Y, passed_w, PASSED_H), PASSED)
	for n: int in range(1, total + 1):
		var x: float = floorf(PAD + (float(n) - 0.5) / float(total) * INNER_W)
		var passed: bool = n < current
		var major: bool = n % MAJOR_EVERY == 0
		var h: float = TICK_MAJOR_H if major else TICK_H
		var color: Color = TICK_MAJOR if major else TICK
		if passed:
			color = Color(color.r * PASSED_DIM, color.g * PASSED_DIM, color.b * PASSED_DIM, color.a)
		draw_rect(Rect2(x, BASELINE_Y - h, 1.0, h), color)
		var kind: StringName = _wave_kind(n)
		if kind != &"":
			_draw_skull(x + 0.5, kind, passed, ticks)
	var glow: float = 0.85 + 0.15 * sin(ticks * 0.008)
	var lit: Color = Color(POINTER.r * glow, POINTER.g * glow, POINTER.b * glow)
	draw_rect(Rect2(float(ptr_x), POINTER_TOP, POINTER_W, POINTER_BOTTOM - POINTER_TOP), lit)
	var cx: float = float(ptr_x) + POINTER_W * 0.5
	var font: Font = get_theme_default_font()
	var label_color: Color = Color(0.7, 0.68, 0.64)
	draw_string(font, Vector2(END_PAD, LABEL_Y), "0", HORIZONTAL_ALIGNMENT_LEFT, -1.0, LABEL_SIZE, label_color)
	draw_string(font, Vector2(SIZE.x - END_PAD - LABEL_W, LABEL_Y), str(total), HORIZONTAL_ALIGNMENT_RIGHT, LABEL_W, LABEL_SIZE, label_color)
	if current > 0:
		var badge_w: float = BADGE_W_BASE + BADGE_W_DIGIT * float(str(mini(current, total)).length())
		draw_rect(Rect2(floorf(cx - badge_w * 0.5), BADGE_Y, badge_w, BADGE_H), lit)
		draw_string(font, Vector2(floorf(cx - badge_w * 0.5), BADGE_Y + BADGE_H - 1.0), str(mini(current, total)), HORIZONTAL_ALIGNMENT_CENTER, badge_w, LABEL_SIZE, BG)
	draw_colored_polygon(PackedVector2Array([
		Vector2(cx - ARROW_HALF, 0.0),
		Vector2(cx + ARROW_HALF, 0.0),
		Vector2(cx, ARROW_H),
	]), lit)


func _wave_fraction(wave: int) -> float:
	if wave <= 0:
		return 0.0
	var duration: float = WaveRules.duration_sec(wave)
	if duration <= 0.0:
		return 0.0
	return clampf(1.0 - GameState.wave_time_left / duration, 0.0, 1.0)


func _wave_kind(wave: int) -> StringName:
	if wave == Balance.WAVE_COUNT:
		return &"boss"
	return GameState.special_waves.get(wave, &"")


func _skull_color(kind: StringName, passed: bool) -> Color:
	if passed:
		return SKULL_PASSED
	if kind == &"horde":
		return SKULL_HORDE
	if kind == &"boss":
		return SKULL_BOSS
	return SKULL_ELITE


func _draw_skull(center_x: float, kind: StringName, passed: bool, ticks: int) -> void:
	var boss: bool = kind == &"boss"
	var px: int = BOSS_SCALE if boss else 1
	var top: float = BOSS_TOP if boss else SKULL_TOP
	var left: float = floorf(center_x - float(7 * px) * 0.5)
	var color: Color = _skull_color(kind, passed)
	if boss and not passed:
		color = Color(color.r, color.g, color.b, 0.65 + 0.35 * sin(ticks * 0.01))
	for row: int in SKULL_ROWS.size():
		var line: String = SKULL_ROWS[row]
		for col: int in line.length():
			if line.substr(col, 1) != "1":
				continue
			draw_rect(Rect2(left + float(col * px), top + float(row * px), float(px), float(px)), color)
