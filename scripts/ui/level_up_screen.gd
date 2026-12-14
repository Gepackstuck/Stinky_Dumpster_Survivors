class_name LevelUpScreen
extends CanvasLayer
## Экран между волнами. Сначала карточки статов за каждый новый уровень (4 карточки, тиры I-IV, реролл),
## потом Ларёк: 4 товара за говно (оружие и перки), заморозка, реролл, шесть слотов оружия со скрещиванием и переработкой.
## В начале забега — выбор стартового оружия. Управление: A/D, W/S, пробел/E, цифры 1-4, F (заморозить), R (реролл).

@onready var _cards: Array[PerkCard] = [$Root/Cards/Card1, $Root/Cards/Card2, $Root/Cards/Card3, $Root/Cards/Card4]
@onready var _root: Control = $Root
@onready var _title: Label = $Root/Title
@onready var _counter: Label = $Root/Counter
@onready var _toast_label: Label = $Root/Empty
@onready var _next_button: Button = $Root/NextButton
@onready var _reroll_button: Button = $Root/RerollButton
@onready var _coins: Label = $Root/Coins
@onready var _hint: Label = $Root/Hint
@onready var _slots_box: HBoxContainer = $Root/Slots
@onready var _slot_info: Label = $Root/SlotInfo
@onready var _backdrop: TextureRect = $Root/Backdrop

const HINT_CARDS: String = "A/D - ВЫБОР   ПРОБЕЛ/E - ВЗЯТЬ   1-4 - БЫСТРО   R - РЕРОЛЛ"
const HINT_START: String = "A/D - ВЫБОР   ПРОБЕЛ/E - ВЗЯТЬ   1-4 - БЫСТРО"
const HINT_SHOP: String = "A/D - ВЫБОР   ПРОБЕЛ - КУПИТЬ   F - ЗАМОРОЗИТЬ   R - РЕРОЛЛ   S - СЛОТЫ/В БОЙ"
const PAD_CARDS: String = "СТРЕЛКИ - ВЫБОР   A - ВЗЯТЬ   Y - РЕРОЛЛ"
const PAD_START: String = "СТРЕЛКИ - ВЫБОР   A - ВЗЯТЬ"
const PAD_SHOP: String = "СТРЕЛКИ - ВЫБОР   A - КУПИТЬ   X - ЗАМОРОЗИТЬ   Y - РЕРОЛЛ   ВНИЗ - СЛОТЫ/В БОЙ"

var _armed_at: float = 0.0
var _queue: Array[int] = []            # уровни, за которые ещё не выбран стат
var _stat_offers: Array[Dictionary] = []
var _selected: int = 0                 # позиция среди видимых карточек
var _zone: int = 0                     # 0 — карточки, 1 — нижний ряд (реролл, «в бой», слоты оружия)
var _bottom_index: int = 0
var _start_mode: bool = false
var _shop_mode: bool = false
var _slot_buttons: Array[Button] = []
var _toast_id: int = 0
var _menu: PanelContainer = null        # контекстное меню слота оружия
var _menu_buttons: Array[Button] = []   # [объединить, переработать, назад]
var _menu_slot: int = -1
const COUNTER_COLOR: Color = OsdStyle.TEXT  # подпись под заголовком (после remove override она становилась тёмной)
const BACKDROP_SHOP: Color = Color(0.32, 0.28, 0.3)
const BACKDROP_LEVEL: Color = Color(0.3, 0.1, 0.34)
var _counter_base: String = ""
var _header: Control = null
var _stats_button: Button = null
var _stats_panel: WaveStatsPanel = null
const STATS_BUTTON_RECT: Rect2 = Rect2(319.0, 246.0, 31.0, 20.0)
var _item_grid: GridContainer = null     # рюкзак предметов (слева внизу в Ларьке)
const ITEM_GRID_COLUMNS: int = 7
const ITEM_GRID_MAX: int = 14


func _ready() -> void:
	SafeFrame.attach(_root)
	_root.hide()
	_root.visibility_changed.connect(_on_root_visibility)
	_header = Control.new()
	_header.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_header)
	for i: int in _cards.size():
		_cards[i].pressed.connect(_on_card_pressed.bind(i))
		_cards[i].mouse_entered.connect(_select_card.bind(i))  # мышь — запасной вариант
	_build_slot_buttons()
	_build_item_grid()
	_build_slot_menu()
	_build_stats_button()
	OsdStyle.skin_button(_next_button)
	OsdStyle.skin_button(_reroll_button)
	_next_button.pressed.connect(_on_next_pressed)
	_reroll_button.pressed.connect(_on_reroll_pressed)
	EventBus.player_leveled_up.connect(_on_leveled_up)
	EventBus.wave_ended.connect(_on_wave_ended)
	EventBus.run_won.connect(func() -> void: _root.hide())
	EventBus.player_died.connect(_on_player_died)
	InputMode.changed.connect(func(_pad: bool) -> void:
		if _root.visible:
			_refresh_shop())
	EventBus.item_combo.connect(func(combo_id: StringName) -> void:
		_refresh_items()
		_toast("КОМБО! %s. %s" % [ItemLibrary.title(combo_id), ItemLibrary.description(combo_id).replace("\n", ", ")]))
	_show_start_choice.call_deferred()


func _build_slot_menu() -> void:
	_menu = PanelContainer.new()
	var panel_box: StyleBoxFlat = OsdStyle.panel()
	panel_box.set_content_margin_all(4.0)
	_menu.add_theme_stylebox_override(&"panel", panel_box)
	_menu.z_index = 20
	_menu.hide()
	var column: VBoxContainer = VBoxContainer.new()
	column.add_theme_constant_override(&"separation", 2)
	_menu.add_child(column)
	for index: int in 3:
		var button: Button = Button.new()
		button.custom_minimum_size = Vector2(130.0, 14.0)
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.add_theme_color_override(&"font_color", OsdStyle.HILITE)
		button.add_theme_color_override(&"font_hover_color", OsdStyle.HILITE)
		button.add_theme_color_override(&"font_focus_color", OsdStyle.HILITE)
		button.add_theme_color_override(&"font_pressed_color", OsdStyle.HILITE)
		button.add_theme_color_override(&"font_disabled_color", Color(0.28, 0.28, 0.3))  # недоступно — тёмная надпись
		for state: StringName in [&"normal", &"hover", &"pressed", &"disabled", &"focus"]:
			var focused: bool = state == &"focus"
			var box: StyleBoxFlat = OsdStyle.box(OsdStyle.BG_DARK, OsdStyle.HILITE if focused else OsdStyle.LINE, 2 if focused else 1)
			box.set_content_margin_all(2.0)
			button.add_theme_stylebox_override(state, box)
		button.pressed.connect(_on_menu_pressed.bind(index))
		column.add_child(button)
		_menu_buttons.append(button)
	_root.add_child(_menu)


func _build_stats_button() -> void:
	_stats_button = Button.new()
	_stats_button.position = STATS_BUTTON_RECT.position
	_stats_button.size = STATS_BUTTON_RECT.size
	OsdStyle.skin_button(_stats_button)
	_stats_button.pressed.connect(_open_stats)
	_stats_button.focus_entered.connect(func() -> void:
		_zone = 1
		_bottom_index = maxi(_bottom_items().find(_stats_button), 0)
		_slot_info.text = tr("MON_DMG_WAVE"))
	_stats_button.hide()
	_root.add_child(_stats_button)


func _open_stats() -> void:
	if _stats_panel != null:
		return
	_stats_panel = WaveStatsPanel.new()
	_stats_panel.closed.connect(_close_stats)
	_root.add_child(_stats_panel)


func _close_stats() -> void:
	_stats_panel.queue_free()
	_stats_panel = null
	_stats_button.grab_focus()


func _draw_header(channel: String) -> void:
	for child: Node in _header.get_children():
		child.queue_free()
	OsdStyle.header(_header, "", channel, 0.0, 360.0)


func _build_item_grid() -> void:
	_item_grid = GridContainer.new()
	_item_grid.columns = ITEM_GRID_COLUMNS
	_item_grid.position = Vector2(8.0, 233.0)
	_item_grid.add_theme_constant_override(&"h_separation", 0)
	_item_grid.add_theme_constant_override(&"v_separation", 0)
	_item_grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_item_grid)


## Рюкзак: иконка каждого предмета, число штук справа внизу, рамка цветом тира.
func _refresh_items() -> void:
	for child: Node in _item_grid.get_children():
		child.queue_free()
	_item_grid.visible = _shop_mode
	var shown: int = 0
	for item_id: StringName in GameState.items:
		if shown >= ITEM_GRID_MAX:
			break
		shown += 1
		var cell: Control = Control.new()
		cell.custom_minimum_size = Vector2(16.0, 16.0)
		cell.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var icon: TextureRect = TextureRect.new()
		icon.texture = ItemLibrary.icon_ui(item_id)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		icon.size = Vector2(16.0, 16.0)
		icon.modulate = Color.WHITE.lerp(StatLibrary.tier_color(ItemLibrary.tier(item_id)), 0.25)
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		cell.add_child(icon)
		var count: int = GameState.items[item_id]
		if count > 1:
			var label: Label = Label.new()
			label.text = str(count)
			label.position = Vector2(8.0, 6.0)
			label.add_theme_color_override(&"font_color", OsdStyle.HILITE)
			label.add_theme_color_override(&"font_shadow_color", Color.BLACK)
			label.mouse_filter = Control.MOUSE_FILTER_IGNORE
			cell.add_child(label)
		_item_grid.add_child(cell)


func _build_slot_buttons() -> void:
	for i: int in Balance.WEAPON_SLOTS:
		var button: Button = Button.new()
		button.custom_minimum_size = Vector2(19.0, 19.0)
		button.expand_icon = false
		button.focus_entered.connect(_update_slot_info.bind(i))
		button.pressed.connect(_on_slot_pressed.bind(i))
		_slots_box.add_child(button)
		_slot_buttons.append(button)


func _input(event: InputEvent) -> void:
	if not _root.visible or _stats_panel != null:
		return
	if _input_blocked(event):
		get_viewport().set_input_as_handled()
		return
	if _menu.visible:
		_menu_input(event)
		return
	if event.is_action_pressed(&"move_left"):
		get_viewport().set_input_as_handled()
		_move_sideways(-1)
	elif event.is_action_pressed(&"move_right"):
		get_viewport().set_input_as_handled()
		_move_sideways(1)
	elif event.is_action_pressed(&"move_down") and not _start_mode:
		get_viewport().set_input_as_handled()
		if _zone == 0:
			_focus_bottom(0)
		elif _zone == 2:
			_zone = 0
			_select(_selected)
	elif event.is_action_pressed(&"move_up") and not _start_mode:
		get_viewport().set_input_as_handled()
		if _zone == 1 and not _visible_cards().is_empty():
			_zone = 0
			_select(_selected)
		elif _zone == 1 or _zone == 0:
			_focus_top()
	elif event.is_action_pressed(&"shop_reroll") and not _start_mode:
		get_viewport().set_input_as_handled()
		_on_reroll_pressed()
	elif event.is_action_pressed(&"shop_lock") and _shop_mode and _zone == 0:
		get_viewport().set_input_as_handled()
		_toggle_lock()
	for i: int in _cards.size():
		if event.is_action_pressed(StringName("pick_card_%d" % (i + 1))) and _cards[i].visible:
			get_viewport().set_input_as_handled()
			_on_card_pressed(i)
			return


## Меню слота: W/S между доступными пунктами, Esc или «Назад» — закрыть. Остальное не пускаем.
func _menu_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"ui_cancel"):
		get_viewport().set_input_as_handled()
		_close_menu()
	elif event.is_action_pressed(&"move_up") or event.is_action_pressed(&"move_down"):
		get_viewport().set_input_as_handled()
		var enabled: Array[Button] = []
		for button: Button in _menu_buttons:
			if not button.disabled:
				enabled.append(button)
		var current: int = 0
		for i: int in enabled.size():
			if enabled[i].has_focus():
				current = i
		var step: int = -1 if event.is_action_pressed(&"move_up") else 1
		enabled[posmod(current + step, enabled.size())].grab_focus()
	elif event.is_action_pressed(&"move_left") or event.is_action_pressed(&"move_right") or event is InputEventKey and event.pressed and not event.echo:
		if not event.is_action_pressed(&"ui_accept") and not event.is_action_pressed(&"ui_cancel"):
			get_viewport().set_input_as_handled()


func _process(_delta: float) -> void:
	if not _root.visible:
		return
	var now: float = Time.get_ticks_msec() / 1000.0
	if not ArtStyle.dock_settled():
		_armed_at = 0.0
	elif _armed_at <= 0.0:
		_armed_at = now + Balance.UI_INPUT_GRACE_SEC


func _input_blocked(event: InputEvent) -> bool:
	var pressed: bool = (event is InputEventKey and event.pressed and not event.echo) or (event is InputEventJoypadButton and event.pressed) or (event is InputEventMouseButton and event.pressed)
	if not pressed:
		return false
	return _armed_at <= 0.0 or Time.get_ticks_msec() / 1000.0 < _armed_at


func _on_root_visibility() -> void:
	_armed_at = 0.0
	if _root.visible:
		ArtStyle.dock_open(&"bottom")
	else:
		ArtStyle.dock_close()


func _open_menu(slot: int) -> void:
	_menu_slot = slot
	var entry: Dictionary = GameState.weapons[slot]
	var can_merge: bool = GameState.find_merge_partner(slot) >= 0
	var can_recycle: bool = GameState.weapons.size() > 1
	_menu_buttons[0].text = "ОБЪЕДИНИТЬ: ТИР %s" % StatLibrary.TIER_NAMES[mini(entry["tier"], 3)] if can_merge else "ОБЪЕДИНИТЬ"
	_menu_buttons[0].disabled = not can_merge
	_menu_buttons[1].text = "ПЕРЕРАБОТАТЬ: +%d" % GameState.weapon_recycle_value(slot)
	_menu_buttons[1].disabled = not can_recycle
	_menu_buttons[2].text = "НАЗАД"
	_menu.show()
	var slot_rect: Rect2 = _slot_buttons[slot].get_global_rect()
	_menu.reset_size()
	_menu.position = Vector2(clampf(slot_rect.position.x - 100.0, 6.0, 480.0 - _menu.size.x - 6.0), slot_rect.position.y - _menu.size.y - 4.0)
	for button: Button in _menu_buttons:
		if not button.disabled:
			button.grab_focus()
			break


func _close_menu() -> void:
	_menu.hide()
	_menu_slot = -1
	_refresh_shop()
	_focus_bottom(_bottom_index)


func _on_menu_pressed(index: int) -> void:
	var slot: int = _menu_slot
	if index == 0 and slot >= 0:
		EventBus.shop_action.emit(&"merge", GameState.weapons[slot]["id"], 0)
		GameState.merge_weapons(slot)
		_toast("ОБЪЕДИНИЛ. ПОЛУЧИЛОСЬ ЗЛЕЕ.")
	elif index == 1 and slot >= 0:
		var wid: StringName = GameState.weapons[slot]["id"]
		var got: int = GameState.recycle_weapon(slot)
		EventBus.shop_action.emit(&"recycle", wid, -got)
		_toast("ПЕРЕРАБОТАЛ: +%d ГОВНА." % got)
	_menu.hide()
	_menu_slot = -1
	_refresh_shop()
	_focus_bottom(_bottom_index)


func _move_sideways(step: int) -> void:
	if _zone == 0:
		_select(_selected + step)
	elif _zone == 1:
		_focus_bottom(_bottom_index + step)


## Как в Brotato: уровни копятся во время волны, выбор — после её конца.
func _on_leveled_up(new_level: int) -> void:
	_queue.append(new_level)


func _on_wave_ended(_wave: int) -> void:
	var prize: PrizePick = PrizePick.open_next(get_tree())
	while prize != null:
		await prize.done
		prize = PrizePick.open_next(get_tree())
	GameState.reroll_count = 0
	GameState.shop_offers = ShopLibrary.fill_offers(GameState.shop_offers, GameState.wave + 1)
	var kind: StringName = WaveEvent.roll()
	if kind != &"":   # событие между волнами: сначала выбор, потом Ларёк
		get_tree().paused = true
		var ev: WaveEvent = WaveEvent.new()
		ev.process_mode = Node.PROCESS_MODE_ALWAYS
		_root.get_parent().add_child(ev)
		ev.setup(kind)
		await ev.done
	var card_fired: bool = GameState.card_open_shop()
	if card_fired:
		ShopLibrary.reprice(GameState.shop_offers, GameState.wave + 1)
	var lottery: String = GameState.scratch_tickets()
	if not GameState.last_tickets.is_empty():   # Н12: билеты стираются по-настоящему, по одному
		get_tree().paused = true
		var sp: ScratchPanel = ScratchPanel.new()
		_root.get_parent().add_child(sp)
		sp.setup(GameState.last_tickets)
		await sp.done
		lottery = ""   # итог уже видели на билетах
	_show_choices()
	var notes: PackedStringArray = []   # итоги события, лотереи и карты - одной строкой и подольше, чтобы успеть прочитать
	if GameState.last_event_note != "":
		notes.append(GameState.last_event_note)
		GameState.last_event_note = ""
	if lottery != "":
		notes.append(lottery)
	if card_fired:
		notes.append(tr("КАРТА «ПОМОЙКА+» ПОЛНАЯ: РЕРОЛЛ БЕСПЛАТНО, ВСЁ -10%"))
	if GameState.last_leftover_percent > 0:
		notes.append("ОСТАТОК ВОЛНЫ: ДОБРАНО %d%%" % GameState.last_leftover_percent)
		GameState.last_leftover_percent = 0
	_toast_seq(notes)
	if GameState.last_bet_result != 0:
		_toast("ПАРИ ВЫИГРАНО! +ГОВНО И ПРЕДМЕТ" if GameState.last_bet_result > 0 else "ПАРИ ПРОДУЛ. ТАК ТЕБЕ И НАДО")
		GameState.last_bet_result = 0


## В начале забега: выбор стартового оружия из 4.
func _show_start_choice() -> void:
	if not GameState.weapons.is_empty():
		return  # у персонажа оружие уже выдано
	if ArtStyle.arriving():
		await ArtStyle.arrived
	_start_mode = true
	_show_choices()


func _show_choices() -> void:
	_zone = 0
	_stat_offers.clear()
	_shop_mode = not _start_mode and _queue.is_empty()
	if _shop_mode and GameState.mode == &"closed":   # Н33: Ларёк закрыт - сразу в бой
		_root.hide()
		get_tree().paused = false
		EventBus.next_wave_requested.emit.call_deferred()
		return
	var frames: Array[int] = []
	for v: int in PerkCard.FRAME_VARIANTS:
		frames.append(v)
	frames.shuffle()  # у каждой карточки своя случайная рамка
	for i: int in _cards.size():
		_cards[i].visible = false
	if _start_mode:
		for i: int in PerkLibrary.START_WEAPONS.size():
			_cards[i].visible = true
			_cards[i].setup(PerkLibrary.START_WEAPONS[i], i + 1, frames[i])
	elif not _shop_mode:
		_stat_offers = StatLibrary.pick_offers(Balance.LEVEL_UP_CHOICES, _queue[0])
		for i: int in _stat_offers.size():
			_cards[i].visible = true
			_cards[i].setup_stat(_stat_offers[i]["id"], _stat_offers[i]["tier"], i + 1, frames[i])
	else:
		for i: int in mini(GameState.shop_offers.size(), _cards.size()):
			var offer: Dictionary = GameState.shop_offers[i]
			if offer["sold"]:
				continue
			_cards[i].visible = true
			_cards[i].setup_offer(offer, i + 1, frames[i])
	_refresh_shop()
	_root.show()
	get_tree().paused = true
	if _visible_cards().is_empty():
		_focus_bottom(0)
	else:
		_select(0)


func _visible_cards() -> Array[int]:
	var result: Array[int] = []
	for i: int in _cards.size():
		if _cards[i].visible:
			result.append(i)
	return result


## Счётчик говна + штампы карты «Помойка+» (Н13).
func _coins_text() -> String:
	var text: String = "ГОВНА: %d" % GameState.coins
	if not _start_mode:
		text += "   " + tr("ПОМОЙКА+ %d/%d") % [GameState.card_stamps, Balance.CARD_STAMPS]
	return text


func _reroll_cost() -> int:
	if GameState.free_rerolls > 0:
		return 0   # Н13: бесплатный реролл с карты «Помойка+»
	return Balance.REROLL_BASE_COST + int(GameState.wave * Balance.REROLL_WAVE_FACTOR) + GameState.reroll_count * Balance.REROLL_STEP_COST


## Заголовок, счётчики, кнопки и слоты оружия под текущий режим.
func _refresh_shop() -> void:
	_coins.text = _coins_text()
	_coins.visible = not _start_mode
	_toast_label.text = ""
	_counter.add_theme_color_override(&"font_color", COUNTER_COLOR)
	_draw_header("CH 11" if _shop_mode else "CH 10")
	_refresh_slots()
	_refresh_items()
	_refresh_offer_cards()
	_stats_button.visible = _shop_mode and not _start_mode
	_stats_button.text = tr("SHOP_DMG_SHORT")
	if _start_mode:
		_title.text = "ВЫБЕРИ СВОЙ ХЛАМ"
		_title.add_theme_color_override(&"font_color", OsdStyle.HILITE)
		_backdrop.modulate = BACKDROP_SHOP
		_counter_base = "ЭТИМ ТЫ БУДЕШЬ УБИВАТЬ"
		_counter.text = _counter_base
		_hint.text = InputMode.hint(HINT_START, PAD_START)
		_next_button.hide()
		_reroll_button.hide()
		_slots_box.hide()
		_slot_info.text = _sets_text()
		return
	_next_button.visible = _shop_mode
	_reroll_button.show()
	_reroll_button.text = "РЕРОЛЛ %d" % _reroll_cost()
	_reroll_button.disabled = GameState.coins < _reroll_cost()
	_slots_box.visible = _shop_mode
	_slot_info.text = _sets_text()
	var next_wave: int = GameState.wave + 1
	var kind: StringName = GameState.special_waves.get(next_wave, &"normal")
	var label: String = {&"elite": ": ЭЛИТА!", &"horde": ": ОРДА!", &"boss": ": БОССЫ!"}.get(kind, "")
	if _shop_mode:
		_title.text = "ЛАРЁК"
		_title.add_theme_color_override(&"font_color", OsdStyle.HILITE)
		_backdrop.modulate = BACKDROP_SHOP
		_counter_base = "ВОЛНА %d ПРОЙДЕНА. ТРАТЬ ГОВНО, ПОКА ЖИВОЙ" % GameState.wave
		var advice: String = BuildAdvisor.top()
		if advice != "":
			_counter_base = "СОВЕТ: " + advice
		if GameState.last_clean_bonus > 0:
			_counter_base = "ЧИСТАЯ ВОЛНА +%d ГОВНА. %s" % [GameState.last_clean_bonus, FlavorText.random_clean()]
		_hint.text = InputMode.hint(HINT_SHOP, PAD_SHOP)
		_next_button.text = "В БОЙ: ВОЛНА %d%s" % [next_wave, label]
		_next_button.disabled = false
	else:
		_title.text = "УРОВЕНЬ %d!" % _queue[0]
		_title.add_theme_color_override(&"font_color", OsdStyle.HILITE)
		_backdrop.modulate = BACKDROP_LEVEL
		_counter_base = "ВЫБЕРИ УЛУЧШЕНИЕ. ВСЕГО ВЫБОРОВ: %d" % _queue.size()
		_hint.text = InputMode.hint(HINT_CARDS, PAD_CARDS)
		_next_button.text = "ВОЛНА %d%s" % [next_wave, label]
		_next_button.disabled = true
	_counter.text = _counter_base


func _refresh_offer_cards() -> void:
	if not _shop_mode:
		return
	for i: int in mini(GameState.shop_offers.size(), _cards.size()):
		var offer: Dictionary = GameState.shop_offers[i]
		if _cards[i].visible and not offer["sold"]:
			_cards[i].refresh_offer(offer)


func _refresh_slots() -> void:
	for i: int in _slot_buttons.size():
		var button: Button = _slot_buttons[i]
		var filled: bool = i < GameState.weapons.size()
		button.disabled = not filled
		button.focus_mode = Control.FOCUS_ALL if filled else Control.FOCUS_NONE
		var border: Color = OsdStyle.LINE
		if filled:
			var entry: Dictionary = GameState.weapons[i]
			button.icon = PerkLibrary.icon_ui(ShopLibrary.perk_id_of(entry["id"]))
			button.expand_icon = true
			button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
			border = StatLibrary.tier_color(entry["tier"])
		else:
			button.icon = null
		for state: StringName in [&"normal", &"hover", &"pressed", &"disabled", &"focus"]:
			var focused: bool = state == &"focus"
			var box: StyleBoxFlat = OsdStyle.box(OsdStyle.BG_DARK, OsdStyle.HILITE if focused else border, 2 if focused else 1)
			box.set_content_margin_all(0.0)
			button.add_theme_stylebox_override(state, box)


func _bottom_items() -> Array[Control]:
	var items: Array[Control] = []
	if _next_button.visible and not _next_button.disabled:
		items.append(_next_button)
	if _stats_button.visible:
		items.append(_stats_button)
	if _slots_box.visible:
		for i: int in GameState.weapons.size():
			items.append(_slot_buttons[i])
	return items


## Реролл вынесен наверх (W с карточек), чтобы не перепутать его с «В бой».
func _focus_top() -> void:
	if _reroll_button.visible and not _reroll_button.disabled:
		_zone = 2
		_reroll_button.grab_focus()
		_slot_info.text = _sets_text()
	elif _reroll_button.visible:
		_on_reroll_pressed()  # не хватает говна: тряска и сообщение


func _focus_bottom(index: int) -> void:
	var items: Array[Control] = _bottom_items()
	if items.is_empty():
		return
	_zone = 1
	_bottom_index = posmod(index, items.size())
	items[_bottom_index].grab_focus()
	if not (items[_bottom_index] in _slot_buttons) and items[_bottom_index] != _stats_button:
		_slot_info.text = _sets_text()


func _update_slot_info(i: int) -> void:
	if i >= GameState.weapons.size():
		_slot_info.text = _sets_text()
		return
	var entry: Dictionary = GameState.weapons[i]
	var class_names: Array[String] = []
	for class_id: StringName in WeaponLibrary.classes(entry["id"]):
		class_names.append(WeaponLibrary.class_title(class_id))
	var total_dmg: float = 0.0
	for v: Variant in GameState.damage_by_source.values():
		total_dmg += float(v)
	var dealt_dmg: float = float(GameState.damage_by_source.get(entry["id"], 0.0))
	_slot_info.text = "%s ТИР %s (%s). УРОН ЗА ЗАБЕГ: %d%%. E: МЕНЮ" % [WeaponLibrary.display_name(entry["id"], entry["tier"]), StatLibrary.TIER_NAMES[entry["tier"] - 1], ", ".join(class_names), roundi(100.0 * dealt_dmg / maxf(total_dmg, 1.0))]


## Активные наборы оружия (в Ларьке, когда фокус не на слоте).
func _sets_text() -> String:
	if not _shop_mode:
		return ""
	var counts: Dictionary = WeaponLibrary.class_counts(GameState.weapons, true)
	var owned: Array[String] = []
	for class_id: StringName in WeaponLibrary.CLASS_TITLES:
		var count: int = int(counts.get(class_id, 0))
		if count > 0:
			owned.append("%s %d" % [WeaponLibrary.CLASS_SHORT[class_id], count])
	if owned.is_empty():
		return "КЛАССОВ НЕТ. 2 ВЕЩИ ОДНОГО КЛАССА = БОНУС"
	var text: String = "ТВОИ КЛАССЫ: " + "  ".join(owned)
	var lines: Array[String] = WeaponLibrary.active_sets_lines(true)
	if not lines.is_empty() and (text + "   " + lines[0]).length() <= 84:
		text += "   " + lines[0]
	return text


func _on_next_pressed() -> void:
	_shop_mode = false
	_root.hide()
	get_tree().paused = false
	await get_tree().process_frame
	if ArtStyle.dock_busy():
		await ArtStyle.dock_released
	EventBus.next_wave_requested.emit()


func _on_reroll_pressed() -> void:
	if _start_mode or not _reroll_button.visible:
		return
	if _reroll_button.disabled:
		_toast("НА РЕРОЛЛ НЕ ХВАТАЕТ ГОВНА, БОМЖ.")
		_shake_node(_reroll_button, 4.0)
		_flash_coins()
		return
	var cost: int = _reroll_cost()
	GameState.coins -= cost
	GameState.card_spend(cost)
	EventBus.shop_action.emit(&"reroll", &"", cost)
	if cost == 0:
		GameState.free_rerolls -= 1
	GameState.reroll_count += 1
	if _shop_mode:
		GameState.shop_offers = ShopLibrary.fill_offers(GameState.shop_offers, GameState.wave + 1)
	_show_choices()
	_zone = 0  # после реролла возвращаемся на карточки, чтобы не промахнуться и не крутить повторно
	_select(0)


func _on_card_pressed(index: int) -> void:
	if _start_mode:
		GameState.apply_perk(PerkLibrary.START_WEAPONS[index])
		_start_mode = false
		_root.hide()
		get_tree().paused = false
		return
	if _shop_mode:
		var offer: Dictionary = GameState.shop_offers[index]
		var reason: String = ShopLibrary.why_not(offer)
		if reason != "":
			_toast(reason)
			_shake_node(_cards[index], 5.0)
			if GameState.coins < offer["price"]:
				_flash_coins()
			return
		ShopLibrary.buy(offer)
		EventBus.shop_action.emit(&"buy", offer["id"], offer["price"])
		var kept: int = _selected
		_show_choices()
		_select(mini(kept, maxi(_visible_cards().size() - 1, 0)))
		_toast("КУПИЛ: %s. ГОРДИСЬ." % ShopLibrary.title(offer))
		return
	var stat: Dictionary = _stat_offers[index]
	GameState.apply_stat(stat["id"], stat["tier"])
	_queue.pop_front()
	_show_choices()


func _toggle_lock() -> void:
	var visible_cards: Array[int] = _visible_cards()
	if visible_cards.is_empty():
		return
	var index: int = visible_cards[_selected]
	var offer: Dictionary = GameState.shop_offers[index]
	offer["locked"] = not offer["locked"]
	EventBus.shop_action.emit(&"lock" if offer["locked"] else &"unlock", offer["id"], offer["price"])
	_cards[index].setup_offer(offer, index + 1, randi() % PerkCard.FRAME_VARIANTS)
	_toast("ЗАМОРОЖЕНО. ПЕРЕЖИВЁТ ВОЛНУ." if offer["locked"] else "РАЗМОРОЗИЛ.")


func _on_slot_pressed(i: int) -> void:
	if i < GameState.weapons.size():
		_open_menu(i)


func _on_player_died() -> void:
	_queue.clear()
	_root.hide()


## Короткое сообщение под заголовком (жёсткая фраза); само гаснет.
## Несколько сообщений подряд (итоги события, лотереи, карты): каждое по 3 с, чтобы успеть прочитать.
func _toast_seq(notes: PackedStringArray) -> void:
	for n: String in notes:
		_toast(n, 3.0)
		await get_tree().create_timer(3.0, true).timeout
		if not _root.visible:
			return


func _toast(text: String, sec: float = 1.8) -> void:
	_toast_id += 1
	var my_id: int = _toast_id
	_counter.text = text
	_counter.add_theme_color_override(&"font_color", Color(1.0, 0.1, 0.2))
	_coins.text = _coins_text()
	await get_tree().create_timer(sec, true).timeout
	if my_id == _toast_id:
		_counter.text = _counter_base
		_counter.add_theme_color_override(&"font_color", COUNTER_COLOR)


## Подсветить карточку по позиции среди видимых (A/D). Пробел/E берёт её — это делает сама кнопка в фокусе.
func _select(position: int) -> void:
	var visible_cards: Array[int] = _visible_cards()
	if visible_cards.is_empty():
		return
	_selected = posmod(position, visible_cards.size())
	_cards[visible_cards[_selected]].grab_focus()


func _select_card(card_index: int) -> void:
	var position: int = _visible_cards().find(card_index)
	if position >= 0 and _zone == 0:
		_select(position)


## Тряска ноды по горизонтали (отказ покупки). Исходную позицию помним, чтобы повторные тряски не уводили её.
func _shake_node(node: Control, amplitude: float = 4.0) -> void:
	if not node.has_meta(&"shake_x"):
		node.set_meta(&"shake_x", node.position.x)
	var origin: float = node.get_meta(&"shake_x")
	var tween: Tween = create_tween()
	for i: int in 8:
		tween.tween_property(node, "position:x", origin + (amplitude if i % 2 == 0 else -amplitude), 0.045)
	tween.tween_property(node, "position:x", origin, 0.045)
	tween.tween_callback(node.remove_meta.bind(&"shake_x"))


## Говно мигает красным и трясётся секунду: «тебе не хватает».
func _flash_coins() -> void:
	_shake_node(_coins, 3.0)
	var tween: Tween = create_tween()
	for i: int in 4:
		tween.tween_callback(_coins.add_theme_color_override.bind(&"font_color", Color(1.0, 0.1, 0.2)))
		tween.tween_interval(0.13)
		tween.tween_callback(_coins.add_theme_color_override.bind(&"font_color", OsdStyle.HILITE))
		tween.tween_interval(0.12)
