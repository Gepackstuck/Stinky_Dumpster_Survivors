class_name Hud
extends CanvasLayer
## HUD: HP и XP полоски с цифрами и «грязным» цветом, значок уровня, таймер, волна.
## Обновляется только при изменении значений.

const TEX: GDScript = preload("res://scripts/systems/tex.gd")
const URINE: Color = Color(1.0, 0.93, 0.0)       # мало HP — ярко-жёлтый, как моча
const HP_CURVE: float = 2.0                      # >1: жёлтый держится дольше, красный только у почти полного HP
const HP_FULL: Color = Color(1.0, 0.0, 0.2)      # много HP — красный
const POOP: Color = Color(0.58, 0.34, 0.12)      # мало опыта — цвет дерьма
const XP_FULL: Color = Color(0.2235, 1.0, 0.0784)  # много опыта — кислотно-зелёный
const XP_CURVE: float = 2.2                      # >1: дерьмовый цвет XP держится дольше

@onready var _heart: TextureRect = $Root/Heart
@onready var _hp_bar: TextureProgressBar = $Root/HpBar
@onready var _hp_label: Label = $Root/HpLabel
@onready var _xp_bar: TextureProgressBar = $Root/XpBar
@onready var _xp_label: Label = $Root/XpLabel
@onready var _level_label: Label = $Root/LevelBadge/LevelLabel
@onready var _timer_label: Label = $Root/TimerLabel
@onready var _wave_label: Label = $Root/WaveLabel

var _last_hp: float = -1.0
var _last_max_hp: float = -1.0
var _last_level: int = -1
var _last_xp: int = -1
var _last_xp_max: int = -1
var _last_second: int = -1
var _last_wave: int = -1
var _boss_bars: Array = []   # [{root, fill, label}]
var _boss_scan: float = 0.0
var _beat_clock: float = 0.0
var _chain_label: Label = null
var _chain_timer: float = 0.0


## Новый стиль: полоски, сердце и значок уровня в высоком разрешении (x4 от игровых единиц), сжимаются под экран.
func _apply_hires() -> void:
	_hires_bar(_hp_bar, "hud_hp_under", "hud_hp_fill", Vector2(72.0, 10.0), Vector2(2.0, 2.0))
	_hires_bar(_xp_bar, "hud_xp_under", "hud_xp_fill", Vector2(72.0, 10.0), Vector2(2.0, 2.0))
	_hires_rect(_heart, "hud_heart")
	_hires_rect($Root/LevelBadge as TextureRect, "hud_badge")


static func hires_tex(name: String) -> Texture2D:
	return TEX.load_tex("res://assets/hd/ui/%s.png" % name)


func _hires_bar(bar: TextureProgressBar, under: String, fill: String, units: Vector2, fill_offset: Vector2) -> void:
	var under_tex: Texture2D = hires_tex(under)
	if under_tex == null:
		return
	var k: float = under_tex.get_width() / units.x
	bar.texture_under = under_tex
	bar.texture_progress = hires_tex(fill)
	bar.texture_progress_offset = fill_offset * k
	bar.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	bar.scale = Vector2.ONE / k


func _hires_rect(rect: TextureRect, name: String) -> void:
	var tex: Texture2D = hires_tex(name)
	if tex == null:
		return
	rect.texture = tex
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.stretch_mode = TextureRect.STRETCH_SCALE
	rect.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func _process(delta: float) -> void:
	_beat(delta)
	if _chain_timer > 0.0:
		_chain_timer -= delta
		if _chain_timer <= 0.0 and _chain_label != null:
			_chain_label.visible = false
	if GameState.hp != _last_hp or GameState.max_hp != _last_max_hp:
		_last_hp = GameState.hp
		_last_max_hp = GameState.max_hp
		_hp_bar.max_value = maxf(GameState.max_hp, 1.0)
		_hp_bar.value = GameState.hp
		_hp_bar.tint_progress = URINE.lerp(HP_FULL, pow(clampf(GameState.hp / maxf(GameState.max_hp, 1.0), 0.0, 1.0), HP_CURVE))
		_hp_label.text = "%d/%d" % [mini(ceili(GameState.hp), ceili(GameState.max_hp)), ceili(GameState.max_hp)]
	if GameState.xp != _last_xp or GameState.xp_to_next != _last_xp_max:
		_last_xp = GameState.xp
		_last_xp_max = GameState.xp_to_next
		_xp_bar.max_value = maxf(GameState.xp_to_next, 1)
		_xp_bar.value = GameState.xp
		_xp_bar.tint_progress = POOP.lerp(XP_FULL, pow(clampf(float(GameState.xp) / maxf(GameState.xp_to_next, 1), 0.0, 1.0), XP_CURVE))
		_xp_label.text = "%d/%d" % [GameState.xp, GameState.xp_to_next]
	if GameState.level != _last_level:
		_last_level = GameState.level
		_level_label.text = str(GameState.level)
	var second: int = ceili(GameState.wave_time_left)
	if second != _last_second:
		_last_second = second
		_timer_label.text = str(second)
	if GameState.wave != _last_wave:
		_last_wave = GameState.wave
		_wave_label.text = ("ВОЛНА %d: БЕСКОНЕЧНО" % GameState.wave if GameState.endless else "ВОЛНА %d/%d" % [GameState.wave, Balance.WAVE_COUNT]) + ("  %s" % WaveRules.danger_v("name") if GameState.danger > 0 else "")


## Серия убийств: одна надпись в HUD, а не пачка всплывашек над каждым трупом.
## Вехи 3/5/8/12/20/30 задают текст, остальные убийства только продлевают надпись.
func _on_kill_chain(count: int, at: Vector2) -> void:
	if Settings.impact <= 0 or _chain_label == null:
		return
	if count < 5:
		return
	var tier: int = GameState.chain_tier()
	var colors: Array[Color] = [Color(0.97, 1.0, 0.0), Color(1.0, 0.55, 0.05), Color(1.0, 0.08, 0.1), Color(1.0, 0.2, 0.9)]
	var color: Color = colors[clampi(tier, 0, colors.size() - 1)]
	# постоянная панель: что даёт серия и чем за это платишь; пока не получил урон, она держится
	var text: String = "СЕРИЯ %d" % count
	if tier > 0:
		text += "   УРОН +%d%%   ГОВНО +%d%%   ВРАГИ +%d%%" % [roundi(GameState.chain_value(1) * 100.0), roundi(GameState.chain_value(2) * 100.0), roundi(GameState.chain_value(3) * 100.0)]
	var milestone: String = FlavorText.kill_chain_text(count)
	if milestone != "":
		text = milestone
	_chain_label.text = text
	_chain_label.add_theme_color_override(&"font_color", color)
	_chain_label.visible = true
	_chain_label.pivot_offset = _chain_label.size * 0.5
	_chain_label.scale = Vector2.ONE * (1.35 if milestone != "" else 1.08)
	_chain_label.create_tween().tween_property(_chain_label, "scale", Vector2.ONE, 0.18)
	_chain_timer = Balance.KILL_CHAIN_WINDOW
	if milestone != "":
		HitFx.burst(get_tree(), at, color, 8 if Settings.impact >= 2 else 4, 85.0, 3.0, 0.45, true, true)
		EventBus.shake_requested.emit(2.2 if Settings.impact >= 2 else 1.2)
		AudioManager.play_sfx(&"combo", 0.0, 1.0)


func _on_kill_chain_broken(count: int) -> void:
	if _chain_label == null:
		return
	_chain_label.text = "%s  (БЫЛО %d)" % [TranslationServer.translate("CHAIN_BROKEN"), count]
	_chain_label.add_theme_color_override(&"font_color", Color(0.6, 0.85, 1.0))
	_chain_label.visible = true
	_chain_timer = 2.0


## Сердечко стучит: двойной удар «тук-тук», чем меньше HP, тем чаще.
func _beat(delta: float) -> void:
	var ratio: float = clampf(GameState.hp / maxf(GameState.max_hp, 1.0), 0.0, 1.0)
	var period: float = lerpf(0.42, 1.1, ratio)
	_beat_clock = fmod(_beat_clock + delta, period)
	var t: float = _beat_clock / period
	var pulse: float = maxf(_thump(t, 0.0), 0.7 * _thump(t, 0.22))
	_heart.pivot_offset = _heart.size * 0.5
	_heart.scale = Vector2.ONE * (1.0 + 0.3 * pulse)


static func _thump(t: float, at: float) -> float:
	var d: float = t - at
	return exp(-d * 18.0) * clampf(d * 40.0, 0.0, 1.0) if d >= 0.0 else 0.0


func _ready() -> void:
	SafeFrame.attach($Root)
	add_child(HitVignette.new())
	EventBus.kill_chain.connect(_on_kill_chain)
	EventBus.kill_chain_broken.connect(_on_kill_chain_broken)
	_chain_label = Label.new()
	_chain_label.theme = preload("res://assets/ui/theme.tres")
	_chain_label.position = Vector2(0.0, 64.0)
	_chain_label.size = Vector2(480.0, 14.0)
	_chain_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_chain_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_chain_label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_chain_label.add_theme_color_override(&"font_outline_color", Color.BLACK)
	_chain_label.add_theme_constant_override(&"outline_size", 3)
	_chain_label.visible = false
	$Root.add_child(_chain_label)
	EventBus.run_started.connect(func() -> void: _chain_label.visible = false)
	EventBus.player_died.connect(func() -> void: _chain_label.visible = false)
	EventBus.run_won.connect(func() -> void: _chain_label.visible = false)
	EventBus.wave_ended.connect(func(_w: int) -> void: _chain_label.visible = false)
	if ArtStyle.is_hd():
		_apply_hires()
	for i: int in 2:
		var root: Control = Control.new()
		root.position = Vector2(80.0, 236.0 - 17.0 * i)
		root.size = Vector2(320.0, 14.0)
		root.mouse_filter = Control.MOUSE_FILTER_IGNORE
		root.visible = false
		var back: ColorRect = ColorRect.new()
		back.color = Color(0.0, 0.0, 0.0, 0.85)
		back.size = Vector2(320.0, 14.0)
		root.add_child(back)
		var fill: Control = ColorRect.new()
		fill.color = Color(0.72, 0.03, 0.06) if ArtStyle.is_hd() else Color(0.85, 0.1, 0.9)   # новая рисовка: полоса босса - густая кровь, а не кислотный пурпур
		fill.position = Vector2(2.0, 2.0)
		fill.size = Vector2(316.0, 10.0)
		root.add_child(fill)
		if ArtStyle.is_hd() and hires_tex("hud_boss_under") != null:   # полоса босса в неоновой рамке с кровавой заливкой
			back.queue_free()
			fill.queue_free()
			var back_tex: TextureRect = TextureRect.new()
			back_tex.texture = hires_tex("hud_boss_under")
			back_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			back_tex.stretch_mode = TextureRect.STRETCH_SCALE
			back_tex.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			back_tex.size = Vector2(320.0, 14.0)
			root.add_child(back_tex)
			root.move_child(back_tex, 0)
			var fill_tex: TextureRect = TextureRect.new()
			fill_tex.texture = hires_tex("hud_boss_fill")
			fill_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			fill_tex.stretch_mode = TextureRect.STRETCH_SCALE
			fill_tex.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			fill_tex.modulate = Color(1.0, 0.18, 0.22)
			fill_tex.position = Vector2(2.0, 2.0)
			fill_tex.size = Vector2(316.0, 10.0)
			root.add_child(fill_tex)
			root.move_child(fill_tex, 1)
			fill = fill_tex
		var label: Label = Label.new()
		label.theme = preload("res://assets/ui/theme.tres")
		label.add_theme_color_override(&"font_color", Color.WHITE)
		label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
		label.add_theme_constant_override(&"outline_size", 2)
		label.add_theme_color_override(&"font_outline_color", Color.BLACK)
		label.size = Vector2(320.0, 14.0)
		label.position = Vector2(0.0, -1.0)
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		root.add_child(label)
		$Root.add_child(root)
		_boss_bars.append({"root": root, "fill": fill, "label": label})


func _physics_process(delta: float) -> void:
	_boss_scan -= delta
	if _boss_scan > 0.0:
		return
	_boss_scan = 0.1
	var found: Array = []
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var enemy: EnemyBase = node as EnemyBase
		if enemy == null or not enemy.is_alive():
			continue
		if Balance.ELITE_POOL.has(enemy.enemy_id) or Balance.FINAL_BOSS_POOL.has(enemy.enemy_id):
			found.append(enemy)
	for i: int in _boss_bars.size():
		var bar: Dictionary = _boss_bars[i]
		var root: Control = bar["root"]
		if i >= found.size():
			root.visible = false
			continue
		var enemy: EnemyBase = found[i]
		var pair: Vector2 = enemy.health_pair()
		var ratio: float = clampf(pair.x / maxf(pair.y, 1.0), 0.0, 1.0)
		root.visible = true
		(bar["fill"] as Control).size.x = 316.0 * ratio
		var title: String = EnemyNames.title(enemy.enemy_id).to_upper()
		(bar["label"] as Label).text = "%s  %d/%d" % [title, ceili(pair.x), ceili(pair.y)]
