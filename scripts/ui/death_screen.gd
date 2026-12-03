class_name DeathScreen
extends CanvasLayer
## Экран смерти: случайная фраза, статистика, кнопка «Ещё раз».

const HINTS: GDScript = preload("res://scripts/systems/unlock_hints.gd")
const BORDER_DECOR: Texture2D = preload("res://assets/sprites/arena_border.png")
const GROUND_DECALS: Texture2D = preload("res://assets/sprites/ground_decals.png")
const PANELS: Texture2D = preload("res://assets/ui/death_panels.png")
const PANEL_SIZE: Vector2 = Vector2(360.0, 160.0)
const PANEL_VARIANTS: int = 8
const PANEL_COLS: int = 4
const DECOR_SIZE: Vector2 = Vector2(48.0, 32.0)
const DECOR_COUNT: int = 16
const DECAL_COUNT: int = 40
const DECAL_CELL: float = 24.0
const SCREEN: Vector2 = Vector2(480.0, 270.0)
const PANEL_RECT: Rect2 = Rect2(60.0, 55.0, 360.0, 160.0)

@onready var _decor: Node2D = $Root/Decor
@onready var _panel: Panel = $Root/Panel
@onready var _root: Control = $Root
@onready var _title: Label = $Root/Title
@onready var _stats: Label = $Root/Stats
@onready var _retry: Button = $Root/RetryButton

const BUTTON_W: float = 80.0
const BUTTON_GAP: float = 8.0
const KILLER_POS: Vector2 = Vector2(92.0, 126.0)
const SOURCE_ICONS: Dictionary = {&"pets": "item_dead_rat", &"structures": "item_bucket_turret", &"thorns": "item_barbed_wire",
		&"items": "item_diarrhea", &"turret": "item_bucket_turret", &"stink_lamp": "item_stink_lamp", &"cart_mortar": "item_cart_mortar"}
const SOURCE_TITLES: Dictionary = {&"ult": "УЛЬТА", &"parry": "ОТБИТОЕ", &"pets": "ПИТОМЦЫ", &"structures": "ПОСТРОЙКИ", &"thorns": "ШИПЫ", &"items": "ПРЕДМЕТЫ", &"dash": "РЫВОК", &"other": "ПРОЧЕЕ"}
const BAR_UNDER: Texture2D = preload("res://assets/ui/hp_bar_under.png")
const BAR_FILL: Texture2D = preload("res://assets/ui/hp_bar_fill.png")
const DASH_ICON: Texture2D = preload("res://assets/ui/hud_dash_full.png")
const KILLER_MAX_SIZE: float = 30.0
var _extra_label: Label = null
const KILLER_FRAME_SEC: float = 0.25
const WIRE_TEXTURE: Texture2D = preload("res://assets/sprites/arena_wire.png")

var _hint_label: Label = null
var _killer_sprite: Sprite2D = null
var _killer_actor: ActorPortrait = null
var _killer_label: Label = null
var _killer_id: StringName = &""
var _killer_time: float = 0.0
var _graph: HpGraph = null
var _graph_label: Label = null
var _damage_box: VBoxContainer = null
var _won: bool = false
var _endless_button: Button = null
var _cassettes_button: Button = null
var _menu_button: Button = null
var _leaving: bool = false
var _header_died: int = -1


func _ready() -> void:
	SafeFrame.attach(_root)
	_panel.add_theme_stylebox_override(&"panel", OsdStyle.panel())
	preload("res://scripts/ui/ui_buttons.gd").skin(_retry, 1)
	_root.hide()
	_retry.pressed.connect(_on_retry)
	_build_killer()
	_graph_label = Label.new()
	_graph_label.text = "ТВОИ ХП ЗА ЗАБЕГ:"
	_graph_label.position = Vector2(76.0, 140.0)
	_graph_label.add_theme_color_override(&"font_color", OsdStyle.LINE)
	_graph_label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_root.add_child(_graph_label)
	_graph = HpGraph.new()
	_graph.position = Vector2(76.0, 151.0)
	_graph.size = Vector2(158.0, 28.0)
	_root.add_child(_graph)
	_endless_button = Button.new()
	_endless_button.text = "БЕСКОНЕЧНО"
	_endless_button.position = Vector2(300.0, 184.0)
	_endless_button.size = Vector2(100.0, 22.0)
	preload("res://scripts/ui/ui_buttons.gd").skin(_endless_button, 4)
	_endless_button.visible = false
	_endless_button.pressed.connect(func() -> void:
		_won = false
		_root.hide()
		EventBus.endless_requested.emit())
	_root.add_child(_endless_button)
	_cassettes_button = _extra_button(tr("DEATH_CASSETTES"), 1, _on_cassettes)
	_menu_button = _extra_button(tr("DEATH_MENU"), 3, _on_menu)
	_damage_box = VBoxContainer.new()
	_damage_box.position = Vector2(246.0, 110.0)
	_damage_box.add_theme_constant_override(&"separation", 1)
	_root.add_child(_damage_box)
	_hint_label = Label.new()
	_hint_label.position = Vector2(20.0, 220.0)
	_extra_label = Label.new()
	_extra_label.position = Vector2(282.0, 184.0)   # справа от кнопки «ЕЩЁ РАЗ», внутри панели
	_extra_label.size = Vector2(124.0, 18.0)
	_extra_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	_extra_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_extra_label.add_theme_color_override(&"font_color", OsdStyle.LINE)
	_extra_label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_extra_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_extra_label)
	_hint_label.size = Vector2(440.0, 40.0)
	_hint_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint_label.add_theme_color_override(&"font_color", OsdStyle.HILITE)
	_hint_label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_hint_label.add_theme_constant_override(&"shadow_offset_x", 1)
	_hint_label.add_theme_constant_override(&"shadow_offset_y", 1)
	_hint_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_root.add_child(_hint_label)
	EventBus.player_died.connect(_on_player_died)
	EventBus.run_won.connect(_on_run_won)


func _build_killer() -> void:
	_killer_sprite = Sprite2D.new()
	_killer_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_killer_sprite.position = KILLER_POS
	_killer_sprite.hide()
	_root.add_child(_killer_sprite)
	_killer_label = Label.new()
	_killer_label.position = Vector2(KILLER_POS.x + 18.0, KILLER_POS.y - 10.0)
	_killer_label.size = Vector2(130.0, 20.0)
	_killer_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_killer_label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_killer_label.hide()
	_root.add_child(_killer_label)


## Иконка и имя убийцы: спрайт крутит свои 2 кадра, цвет имени зависит от серьёзности (босс - пульсирует).
func _show_killer(enemy_id: StringName) -> void:
	_killer_id = enemy_id
	_killer_time = 0.0
	if _killer_actor != null:
		_killer_actor.queue_free()
		_killer_actor = null
	_killer_actor = ActorPortrait.create(enemy_id, KILLER_MAX_SIZE)
	_killer_sprite.visible = _killer_actor == null
	_killer_label.show()
	_killer_label.text = "УБИЛ ТЕБЯ:\n%s" % EnemyNames.title(enemy_id)
	_killer_label.add_theme_color_override(&"font_color", EnemyNames.color(enemy_id))
	if enemy_id == &"garbage_truck" or Balance.WAVE_MOD_DATA.has(enemy_id) or enemy_id in [&"thunder", &"airdrop"]:
		var icon_id: String = {&"thunder": "thunder", &"airdrop": "airdrop"}.get(enemy_id, String(enemy_id))
		_killer_sprite.texture = load("res://assets/sprites/garbage_truck.png") as Texture2D if enemy_id == &"garbage_truck" else ArtStyle.mod_icon(icon_id)
		_killer_sprite.hframes = 2 if enemy_id == &"garbage_truck" else 1
		_killer_sprite.vframes = 1
		_killer_sprite.frame = 0
	elif _killer_actor != null:
		_killer_actor.position = KILLER_POS + Vector2(0.0, KILLER_MAX_SIZE * 0.5)
		_root.add_child(_killer_actor)
		return
	elif enemy_id == &"bottle":
		_killer_sprite.texture = load("res://assets/sprites/bottle_grenade.png") as Texture2D
		_killer_sprite.hframes = 2
		_killer_sprite.vframes = 1
		_killer_sprite.frame = 0
	elif enemy_id == &"wire":
		var cell: AtlasTexture = AtlasTexture.new()
		cell.atlas = WIRE_TEXTURE
		cell.region = Rect2(Vector2(5.0 * 48.0, 0.0), Vector2(48.0, 16.0))
		_killer_sprite.texture = cell
		_killer_sprite.hframes = 1
		_killer_sprite.vframes = 1
	else:
		var killer_path: String = "res://assets/sprites/enemy_%s.png" % enemy_id
		var killer_hd: Dictionary = ArtStyle.info(killer_path)
		if killer_hd.is_empty():
			_killer_sprite.texture = load(killer_path) as Texture2D
			_killer_sprite.hframes = 4
			_killer_sprite.vframes = int(Balance.ENEMIES[enemy_id].get("anim_rows", 1))
		else:   # новый стиль: своя сетка листа (колонки - кадры, ряды - действия), крутим первый ряд
			_killer_sprite.texture = ArtStyle.tex(killer_path)
			_killer_sprite.hframes = int(killer_hd.get("h", 1))
			_killer_sprite.vframes = int(killer_hd.get("v", 1))
		_killer_sprite.frame = 0
	var size: Vector2 = _killer_sprite.texture.get_size() / Vector2(float(_killer_sprite.hframes), float(_killer_sprite.vframes))
	var k: float = minf(2.0, KILLER_MAX_SIZE / maxf(size.x, size.y))
	_killer_sprite.scale = Vector2.ONE * (floorf(k) if k >= 1.0 else k)


func _process(delta: float) -> void:
	if not _root.visible or _killer_id == &"" or not _killer_sprite.visible:
		return
	_killer_time += delta
	if _killer_sprite.hframes > 1:
		_killer_sprite.frame = int(_killer_time / KILLER_FRAME_SEC) % _killer_sprite.hframes
	if EnemyNames.threat(_killer_id) >= 3:
		_killer_label.modulate.a = 0.65 + 0.35 * sin(_killer_time * 6.0)   # боссов имя мигает
	else:
		_killer_label.modulate.a = 1.0


func _unhandled_input(event: InputEvent) -> void:
	if _root.visible and event.is_action_pressed(&"ui_accept"):
		var focused: Control = get_viewport().gui_get_focus_owner()
		if focused != null and focused != _retry and focused is Button:
			return
		get_viewport().set_input_as_handled()
		_on_retry()


func _on_player_died() -> void:
	if GameState.mode == &"duel":
		return   # Н31: итог раунда показывает DuelScreen
	await ArtStyle.play_death_fx(randi() % 2 == 0)
	_show_result(FlavorText.random_death(), true)
	ArtStyle.play_power_on()


func _on_run_won() -> void:
	_won = true
	_show_result(FlavorText.random_win(), false)   # итоги; кнопка ведёт обратно на арену к воротам


func _show_result(title: String, died: bool = false) -> void:
	_title.text = title
	_fit_title()
	var secs: int = GameState.hp_history.size()
	_stats.text = "УБИТО %d   УР. %d   ВОЛНА %d/%d   %d:%02d   %s" % [GameState.kills, GameState.level, GameState.wave, Balance.WAVE_COUNT,
			secs / 60, secs % 60, WaveRules.danger_v("name")]
	var extra: PackedStringArray = []   # режим и сид - отдельной строкой внизу панели (в строку итогов не влезают)
	if GameState.mode != &"":
		extra.append(tr({&"endless": "БЕСКОНЕЧНАЯ ПОМОЙКА", &"closed": "ЛАРЁК ЗАКРЫТ"}.get(GameState.mode, "")))
	if GameState.seed_word != "":
		extra.append(tr("СИД: %s") % GameState.seed_word)
	_extra_label.text = "\n".join(extra)   # режим и сид - отдельными строками, не в одну длинную
	_graph.died = died
	_graph.queue_redraw()
	_fill_damage()
	_retry.text = "К ВОРОТАМ" if _won else "ЕЩЁ РАЗ"
	_layout_buttons(died)
	if GameState.daily or GameState.endless:
		var best: int = int(Profile.daily_best.get(str(GameState.daily_seed), 0)) if GameState.daily else Profile.endless_best
		_stats.text += "   ОЧКИ %d (РЕКОРД %d)" % [GameState.run_score(_won), maxi(best, GameState.run_score(_won))] if GameState.daily else "   РЕКОРД ВОЛНЫ %d" % maxi(best, GameState.wave)
	_killer_id = &""
	_killer_sprite.hide()
	_killer_label.hide()
	if died and GameState.last_damage_source != &"":
		_show_killer(GameState.last_damage_source)
	var lines: Array[String] = []
	var why: String = BuildAdvisor.top()
	if died and why != "":
		lines.append("ПОЧЕМУ СДОХ: " + why)
	if died:
		lines.append_array(HINTS.death_lines())
	_hint_label.text = "\n".join(lines.slice(0, 3))
	_show_header(died)
	_scatter_decor()
	_root.show()
	_retry.grab_focus()
	get_tree().paused = true


func _show_header(died: bool) -> void:
	var state: int = 1 if died else 0
	if state == _header_died:
		return
	_header_died = state
	for child: Node in _panel.get_children():
		_panel.remove_child(child)
		child.queue_free()
	var line: Color = OsdStyle.DANGER_LINE if died else OsdStyle.HILITE
	var stripe: Panel = Panel.new()
	stripe.add_theme_stylebox_override(&"panel", OsdStyle.box(line, line, 0))
	stripe.position = Vector2.ZERO
	stripe.size = Vector2(_panel.size.x, 3.0)
	stripe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(stripe)
	OsdStyle.header(_panel, "", "NO SIGNAL" if died else "STOP", 3.0, _panel.size.x)


## Урон по источникам: топ-5 полосками с иконками (кто реально тащил забег).
func _fill_damage() -> void:
	for child: Node in _damage_box.get_children():
		child.queue_free()
	var head: Label = Label.new()
	head.text = "КТО ТАЩИЛ (УРОН):"
	head.add_theme_color_override(&"font_color", OsdStyle.LINE)
	head.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	_damage_box.add_child(head)
	var src: Dictionary = GameState.damage_by_source
	var keys: Array = src.keys()
	keys.sort_custom(func(a: StringName, b: StringName) -> bool: return src[a] > src[b])
	var top: float = float(src[keys[0]]) if not keys.is_empty() else 1.0
	for key: StringName in keys.slice(0, 5):
		var row: HBoxContainer = HBoxContainer.new()
		row.add_theme_constant_override(&"separation", 3)
		var icon: TextureRect = TextureRect.new()
		icon.custom_minimum_size = Vector2(16.0, 16.0)
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.texture = _source_icon(key)
		row.add_child(icon)
		var bar: TextureProgressBar = TextureProgressBar.new()
		bar.texture_under = BAR_UNDER
		bar.texture_progress = BAR_FILL
		bar.texture_progress_offset = Vector2(2, 2)
		var bar_holder: Control = Control.new()
		bar_holder.custom_minimum_size = Vector2(72.0, 10.0)
		var hd_under: Texture2D = Hud.hires_tex("hud_xp_under") if ArtStyle.is_hd() else null
		if hd_under != null:
			bar.texture_under = hd_under
			bar.texture_progress = Hud.hires_tex("hud_xp_fill")
			var kk: float = hd_under.get_width() / 72.0
			bar.texture_progress_offset = Vector2(2, 2) * kk
			bar.scale = Vector2.ONE / kk
			bar.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		bar.max_value = top
		bar.value = float(src[key])
		bar.tint_progress = Color(0.2235, 1.0, 0.0784)
		bar_holder.add_child(bar)
		row.add_child(bar_holder)
		var num: Label = Label.new()
		num.text = "%d %s" % [roundi(src[key]), _source_title(key)]
		num.add_theme_color_override(&"font_color", OsdStyle.TEXT)
		num.add_theme_color_override(&"font_shadow_color", Color.BLACK)
		row.add_child(num)
		_damage_box.add_child(row)


func _source_icon(key: StringName) -> Texture2D:
	if key == &"dash" or key == &"parry":
		return DASH_ICON
	if key == &"ult":
		return preload("res://assets/ui/hud_ult_full.png")
	if SOURCE_ICONS.has(key):
		return load("res://assets/ui/%s_s.png" % SOURCE_ICONS[key]) as Texture2D
	if Balance.WEAPONS.has(key):
		return PerkLibrary.icon(ShopLibrary.perk_id_of(key)) if ArtStyle.is_hd() else PerkLibrary.icon_small(ShopLibrary.perk_id_of(key))
	return load("res://assets/ui/item_poop_wallet_s.png") as Texture2D


func _source_title(key: StringName) -> String:
	if SOURCE_TITLES.has(key):
		return SOURCE_TITLES[key]
	if Balance.WEAPONS.has(key) and not Balance.WEAPONS[key].get("structure", false):
		return PerkLibrary.title(ShopLibrary.perk_id_of(key))
	return "ПОСТРОЙКИ"


func _extra_button(text: String, variant: int, action: Callable) -> Button:
	var button: Button = Button.new()
	button.text = text
	button.size = Vector2(BUTTON_W, 22.0)
	preload("res://scripts/ui/ui_buttons.gd").skin(button, variant)
	button.pressed.connect(action)
	_root.add_child(button)
	return button


func _layout_buttons(died: bool) -> void:
	var row: Array[Button] = []
	row.append(_retry)
	if not died and not GameState.endless:
		row.append(_endless_button)
	row.append(_cassettes_button)
	row.append(_menu_button)
	_endless_button.visible = not died and not GameState.endless
	var total: float = row.size() * BUTTON_W + (row.size() - 1) * BUTTON_GAP
	var x: float = PANEL_RECT.position.x + (PANEL_RECT.size.x - total) * 0.5
	for button: Button in row:
		button.size = Vector2(BUTTON_W, 22.0)
		button.position = Vector2(roundf(x), 190.0)
		button.visible = true
		x += BUTTON_W + BUTTON_GAP
	_retry.focus_neighbor_left = NodePath("")
	for i: int in row.size():
		if i > 0:
			row[i].focus_neighbor_left = row[i].get_path_to(row[i - 1])
		if i < row.size() - 1:
			row[i].focus_neighbor_right = row[i].get_path_to(row[i + 1])


func _on_cassettes() -> void:
	if _leaving:
		return
	_leaving = true
	_won = false
	get_tree().paused = false
	SceneFlow.from_arena = true
	SceneFlow.return_kind = &"death"
	SceneFlow.go("res://scenes/ui/cassette_select.tscn", Vector2.DOWN)


func _on_menu() -> void:
	if _leaving:
		return
	_leaving = true
	_won = false
	get_tree().paused = false
	SceneFlow.go("res://scenes/ui/main_menu.tscn", Vector2.UP)


func _on_retry() -> void:
	if _leaving:
		return
	if _won:   # победа: панель убираем, герой идёт к воротам сам
		_won = false
		_root.hide()
		get_tree().paused = false
		return
	_leaving = true
	get_tree().paused = false
	get_tree().reload_current_scene()


## Каждая смерть — новый фон: случайные декорации с границы арены, кроме зоны панели.
func _scatter_decor() -> void:
	for child: Node in _decor.get_children():
		child.queue_free()
	if ArtStyle.is_hd():
		return
	var decal_kinds: int = int(GROUND_DECALS.get_width() / DECAL_CELL)
	for i: int in DECAL_COUNT:
		var decal_pos: Vector2 = _random_point_outside_panel()
		_add_sprite(GROUND_DECALS, Rect2(Vector2(randi_range(0, decal_kinds - 1) * DECAL_CELL, 0.0), Vector2(DECAL_CELL, DECAL_CELL)), decal_pos, 1.0)
	var kinds: int = int(BORDER_DECOR.get_width() / (DECOR_SIZE.x * 4.0))
	for i: int in DECOR_COUNT:
		var pos: Vector2 = _random_point_outside_panel()
		_add_sprite(BORDER_DECOR, Rect2(Vector2(randi_range(0, kinds - 1) * DECOR_SIZE.x * 4.0, 0.0), DECOR_SIZE), pos, 2.0)


func _random_point_outside_panel() -> Vector2:
	for attempt: int in 20:
		var point: Vector2 = Vector2(randf_range(0.0, SCREEN.x), randf_range(0.0, SCREEN.y))
		if not PANEL_RECT.grow(8.0).has_point(point):
			return point.round()
	return Vector2(24.0, 24.0)


func _add_sprite(texture: Texture2D, region: Rect2, pos: Vector2, scale_factor: float) -> void:
	var sprite: Sprite2D = Sprite2D.new()
	sprite.texture = texture
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sprite.region_enabled = true
	sprite.region_rect = region
	sprite.flip_h = randf() < 0.5
	sprite.scale = Vector2.ONE * scale_factor  # целый масштаб — пиксели остаются квадратными
	sprite.position = pos
	_decor.add_child(sprite)


## Заголовок крупно и только целым масштабом (x2), иначе пиксельный шрифт рвётся; длинная фраза - x1.
func _fit_title() -> void:
	var panel_left: float = 66.0
	var panel_right: float = 414.0
	var font: Font = _title.get_theme_font(&"font")
	var width: float = font.get_string_size(_title.text, HORIZONTAL_ALIGNMENT_LEFT, -1, _title.get_theme_font_size(&"font_size")).x
	var k: float = 2.0 if width * 2.0 <= panel_right - panel_left else 1.0
	_title.scale = Vector2(k, k)
	_title.clip_text = false
	_title.size = Vector2((panel_right - panel_left) / k, 11.0)
	_title.position = Vector2(panel_left, 74.0 - 5.5 * k).round()
