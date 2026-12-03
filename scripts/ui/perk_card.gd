class_name PerkCard
extends TextureButton
## Карточка перка на экране повышения уровня.

signal chosen(perk_id: StringName)

@onready var _arrow: TextureRect = $Arrow
@onready var _icon: TextureRect = $Icon
@onready var _hotkey: Label = $Hotkey
@onready var _title: Label = $Title
@onready var _description: Label = $Description
@onready var _price: Label = $Price

const FRAMES: Texture2D = preload("res://assets/ui/card_frames.png")
const FRAME_SIZE: Vector2 = Vector2(112.0, 150.0)
const ARROW_BASE_Y: float = 156.0
const FRAME_VARIANTS: int = 16  # столько рамок в листе card_frames.png (8 колонок, 2 набора по 2 ряда: обычная и выбранная)
const FRAME_COLS: int = 8
const TITLE_TOP: float = 56.0
const TITLE_TOP_BIG: float = 64.0
const BIG_ICON_MIN: int = 48
const PRICE_TOP: float = 126.0

var _perk_id: StringName = &""
var _stripe: int = 0
var _title_top: float = TITLE_TOP
var _lock: TextureRect  # значок замка справа сверху: предмет заморожен


func _ready() -> void:
	ignore_texture_size = true   # рамка нарисована в высоком разрешении, размер карточки задаёт сцена
	stretch_mode = TextureButton.STRETCH_SCALE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_lock = TextureRect.new()
	_lock.texture = preload("res://assets/ui/lock_icon.png")
	_lock.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_lock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lock.position = Vector2(FRAME_SIZE.x - 20.0, 8.0)
	_lock.hide()
	add_child(_lock)
	pressed.connect(func() -> void: chosen.emit(_perk_id))
	focus_entered.connect(_refresh_highlight)
	focus_exited.connect(_refresh_highlight)
	_refresh_highlight()


func setup(perk_id: StringName, hotkey_index: int, frame_variant: int) -> void:
	_stripe = frame_variant
	queue_redraw()
	_perk_id = perk_id
	_price.hide()
	_lock.hide()
	_icon.texture = PerkLibrary.icon(perk_id)
	_place_icon()
	_hotkey.text = str(hotkey_index)
	_title.text = PerkLibrary.title(perk_id)
	_title.add_theme_color_override(&"font_color", OsdStyle.HILITE)
	var stacks: int = GameState.get_perk_stacks(perk_id)
	_description.text = PerkLibrary.description(perk_id)
	if stacks > 0:
		_description.text += "\n(х%d)" % (stacks + 1)
	_fit_text(false)


## Карточка товара Ларька: цена, тир (цветом), заморозка.
func setup_offer(offer: Dictionary, hotkey_index: int, frame_variant: int) -> void:
	_stripe = frame_variant
	queue_redraw()
	_perk_id = offer["id"]
	_icon.texture = ShopLibrary.icon(offer)
	_place_icon()
	_hotkey.text = str(hotkey_index)
	_title.text = ShopLibrary.title(offer) + "\nТИР " + StatLibrary.TIER_NAMES[offer["tier"] - 1]
	_title.add_theme_color_override(&"font_color", StatLibrary.tier_color(offer["tier"]))
	if offer["kind"] == &"item" and ItemLibrary.is_cursed(offer["id"]):
		_title.add_theme_color_override(&"font_color", Color(0.75, 0.2, 1.0))   # проклятое - фиолетовое
	_description.text = ShopLibrary.description(offer)
	_apply_price(offer)
	_lock.visible = offer.get("locked", false)
	_fit_text(true)


func refresh_offer(offer: Dictionary) -> void:
	_apply_price(offer)
	_lock.visible = offer.get("locked", false)


func _apply_price(offer: Dictionary) -> void:
	var affordable: bool = GameState.coins >= offer["price"]
	_price.text = "%d ГОВНА" % offer["price"]
	_price.add_theme_color_override(&"font_color", OsdStyle.HILITE if affordable else Color(1.0, 0.1, 0.2))
	_price.show()
	var why: String = ShopLibrary.why_not(offer) if not offer.get("sold", false) else ""
	if why != "" and affordable:   # деньги есть, а купить нельзя: пишем почему прямо на карточке
		_price.text = "МЕСТА НЕТ" if offer["kind"] == &"weapon" else "МАКСИМУМ"
		_price.add_theme_color_override(&"font_color", Color(1.0, 0.5, 0.1))


func setup_prize(item_id: StringName, hotkey_index: int, frame_variant: int) -> void:
	setup_offer({"kind": &"item", "id": item_id, "tier": ItemLibrary.tier(item_id), "price": 0, "sold": true, "locked": false}, hotkey_index, frame_variant)
	_price.text = "ДАРОМ"
	_price.add_theme_color_override(&"font_color", OsdStyle.HILITE)


## Карточка стата: иконка, название цветом тира, «ТИР I..IV» и описание.
func setup_stat(stat_id: StringName, tier: int, hotkey_index: int, frame_variant: int) -> void:
	_stripe = frame_variant
	queue_redraw()
	_perk_id = stat_id
	_price.hide()
	_lock.hide()
	_icon.texture = StatLibrary.icon(stat_id)
	_place_icon()
	_hotkey.text = str(hotkey_index)
	_title.text = StatLibrary.title(stat_id) + "\nТИР " + StatLibrary.TIER_NAMES[tier - 1]
	_title.add_theme_color_override(&"font_color", StatLibrary.tier_color(tier))
	_description.text = StatLibrary.description(stat_id, tier)
	_fit_text(false)


## Текст не налезает друг на друга: описание стоит сразу под названием и не заходит на цену.
## Не влезает - сначала убираем строку «ТИР» (тир и так виден цветом названия), потом обрезаем с «...» (в пиксельном шрифте нет «…»).
func _fit_text(has_price: bool) -> void:
	var bottom: float = (PRICE_TOP - 1.0) if has_price else (FRAME_SIZE.y - 8.0)
	var lh: float = _line_h(_title)
	_description.max_lines_visible = -1
	var avail: int = 1
	for attempt: int in 2:
		var title_h: float = _title.get_line_count() * lh
		_title.position.y = _title_top
		_title.size.y = title_h
		_description.position.y = _title_top + title_h + 3.0
		avail = maxi(int((bottom - _description.position.y) / lh), 1)
		if _description.get_line_count() <= avail or not _title.text.contains("\n"):
			break
		_title.text = _title.text.get_slice("\n", 0)   # без «ТИР ...» - тир и так виден цветом названия
	var text: String = _description.text.replace("\n\n", "\n")   # пустые строки - роскошь
	_description.text = text
	_description.remove_theme_font_size_override(&"font_size")
	var base_size: int = _description.get_theme_font_size(&"font_size")
	for shrink: int in [1, 2, 3]:   # не влезает - мельчаем шрифт (сначала весь текст, потом обрезка): нужно видеть, что покупаешь
		if _description.get_line_count() <= avail:
			break
		_description.add_theme_font_size_override(&"font_size", maxi(base_size - shrink * 2, 6))
		avail = maxi(int((bottom - _description.position.y) / _line_h(_description)), 1)
		lh = _line_h(_description)
	if _description.get_line_count() > avail:
		var words: PackedStringArray = text.replace("\n", " \n ").split(" ", false)
		while words.size() > 1 and _description.get_line_count() > avail:
			words.remove_at(words.size() - 1)
			_description.text = " ".join(words).replace(" \n ", "\n").strip_edges() + "..."
	_description.max_lines_visible = avail
	_description.size.y = avail * lh


func _place_icon() -> void:
	var big: bool = _icon.texture != null and _icon.texture.get_width() >= BIG_ICON_MIN
	_title_top = TITLE_TOP_BIG if big else TITLE_TOP
	_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED if big else TextureRect.STRETCH_KEEP_CENTERED
	_icon.offset_left = 28.0 if big else 40.0
	_icon.offset_top = 6.0 if big else 10.0
	_icon.offset_right = 84.0 if big else 72.0
	_icon.offset_bottom = 62.0 if big else 50.0


func _line_h(l: Label) -> float:
	return l.get_line_height() + l.get_theme_constant(&"line_spacing")


func _draw() -> void:
	var lit: bool = has_focus()
	var line: Color = OsdStyle.HILITE if lit else OsdStyle.LINE
	draw_style_box(OsdStyle.box(Color(OsdStyle.BG.r, OsdStyle.BG.g, OsdStyle.BG.b, 1.0), line, 2), Rect2(Vector2.ZERO, size))
	draw_rect(Rect2(Vector2(2.0, 2.0), Vector2(size.x - 4.0, 3.0)), OsdStyle.BARS[_stripe % OsdStyle.BARS.size()])
	if not lit:
		return
	var t: float = Time.get_ticks_msec() * 0.001
	var arm: float = 9.0 + 2.0 * sin(t * 8.0)
	for corner: Vector2 in [Vector2(2, 2), Vector2(size.x - 2.0, 2), Vector2(2, size.y - 2.0), Vector2(size.x - 2.0, size.y - 2.0)]:
		var sx: float = 1.0 if corner.x < 10.0 else -1.0
		var sy: float = 1.0 if corner.y < 10.0 else -1.0
		draw_line(corner, corner + Vector2(arm * sx, 0.0), Color.WHITE, 1.5)
		draw_line(corner, corner + Vector2(0.0, arm * sy), Color.WHITE, 1.5)


func _process(_delta: float) -> void:
	if has_focus():
		queue_redraw()
		_arrow.position.y = ARROW_BASE_Y + roundf(2.0 * sin(Time.get_ticks_msec() * 0.01))  # стрелка покачивается
		# выбранная карточка пульсирует тёплым жёлтым
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.012)
		modulate = Color(1.0, 1.0, 1.0).lerp(Color(1.0, 1.0, 0.45), pulse * 0.6)


## Невыбранные карточки затемнены, выбранная яркая и мигает — сразу видно, на какой стоишь.
func _refresh_highlight() -> void:
	modulate = Color.WHITE   # без наведения карточка такая же яркая; наведение добавляет пульс, рост и свечение
	pivot_offset = size * 0.5
	scale = Vector2.ONE * (1.07 if has_focus() else 1.0)
	z_index = 2 if has_focus() else 0
	_arrow.visible = false
