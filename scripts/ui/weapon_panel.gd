class_name WeaponPanel
extends Control
## Панель оружия в HUD (правый верх): 6 слотов, рамка цвета тира, иконка и полоска перезарядки под каждым.
## Набор слотов - из GameState.weapons (сигнал weapons_changed), перезарядка - у узлов группы weapon_nodes (meta "slot").

const FRAME: Texture2D = preload("res://assets/ui/hud_weapon_slot.png")
const CD_UNDER: Texture2D = preload("res://assets/ui/hud_cd_under.png")
const CD_FILL: Texture2D = preload("res://assets/ui/hud_cd_fill.png")
const SLOT_SIZE: Vector2 = Vector2(20.0, 20.0)
const STEP: float = 21.0
const READY_FLASH: Color = Color(1.0, 1.0, 0.6)

var _frames: Array[TextureRect] = []
var _icons: Array[TextureRect] = []
var _bars: Array[TextureProgressBar] = []


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i: int in Balance.WEAPON_SLOTS:
		var frame: TextureRect = TextureRect.new()
		frame.texture = FRAME
		if ArtStyle.is_hd():   # рамка слота в высоком разрешении, иконки оружия - большие, сжатые с мипмапами
			var hd_slot: Texture2D = Hud.hires_tex("hud_slot_0")
			if hd_slot != null:
				frame.texture = hd_slot
				frame.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
				frame.stretch_mode = TextureRect.STRETCH_SCALE
				frame.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		frame.position = Vector2(i * STEP, 0.0)
		frame.size = SLOT_SIZE
		frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(frame)
		_frames.append(frame)
		var icon: TextureRect = TextureRect.new()
		var inset: float = 3.0 if ArtStyle.is_hd() else 2.0   # у круглых и зубчатых рамок внутри меньше места
		icon.position = Vector2(i * STEP + inset, inset)
		icon.size = Vector2(SLOT_SIZE.x - inset * 2.0, SLOT_SIZE.y - inset * 2.0)
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		if ArtStyle.is_hd():
			icon.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		add_child(icon)
		_icons.append(icon)
		var bar: TextureProgressBar = TextureProgressBar.new()
		bar.texture_under = CD_UNDER
		bar.texture_progress = CD_FILL
		bar.max_value = 1.0
		bar.step = 0.0
		bar.position = Vector2(i * STEP + 1.0, SLOT_SIZE.y + 1.0)
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(bar)
		_bars.append(bar)
	EventBus.weapons_changed.connect(_rebuild)
	EventBus.run_started.connect(_rebuild)
	_rebuild()


func _rebuild() -> void:
	for i: int in _frames.size():
		var filled: bool = i < GameState.weapons.size()
		_frames[i].visible = filled
		_icons[i].visible = filled
		_bars[i].visible = filled
		if not filled:
			continue
		var entry: Dictionary = GameState.weapons[i]
		var tint: Color = StatLibrary.tier_color(entry["tier"])
		_frames[i].modulate = tint
		if ArtStyle.is_hd():   # у каждого слота своя форма рамки (6 разных): от героя, номера слота и оружия, но не меняются на глазах
			var variant: int = absi(hash("%s_%d_%s" % [GameState.character, i, entry["id"]]))
			var base_tex: Texture2D = Hud.hires_tex("hud_slot_%d" % (variant % 6))
			if base_tex != null:
				_frames[i].texture = base_tex
		var perk: StringName = ShopLibrary.perk_id_of(entry["id"])
		_icons[i].texture = PerkLibrary.icon(perk) if ArtStyle.is_hd() else PerkLibrary.icon_small(perk)
		_bars[i].tint_progress = tint


func _process(_delta: float) -> void:
	for node: Node in get_tree().get_nodes_in_group(&"weapon_nodes"):
		if not node.has_method(&"cooldown_ratio") or not node.has_meta(&"slot"):
			continue
		var slot: int = node.get_meta(&"slot")
		if slot < 0 or slot >= _bars.size():
			continue
		var ratio: float = node.call(&"cooldown_ratio")
		_bars[slot].value = ratio
		_icons[slot].modulate = READY_FLASH if ratio >= 1.0 else Color.WHITE
