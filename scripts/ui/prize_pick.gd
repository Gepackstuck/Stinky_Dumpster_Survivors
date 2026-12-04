class_name PrizePick
extends CanvasLayer

signal done

const CARD: PackedScene = preload("res://scenes/ui/perk_card.tscn")
const FONT_THEME: Theme = preload("res://assets/ui/theme.tres")

var _cards: Array[PerkCard] = []
var _items: Array[StringName] = []
var _heading: String = ""
var _armed_at: float = 0.0
var _selected: int = 0


static func queue(heading: String) -> bool:
	if roll_choices(GameState.wave).is_empty():
		return false
	GameState.pending_prizes.append(heading)
	return true


static func open_next(tree: SceneTree) -> PrizePick:
	while not GameState.pending_prizes.is_empty():
		var heading: String = GameState.pending_prizes.pop_front()
		var items: Array[StringName] = roll_choices(GameState.wave)
		if items.is_empty():
			continue
		var made: PrizePick = PrizePick.new()
		made._items = items
		made._heading = heading
		tree.current_scene.add_child(made)
		return made
	return null


static func roll_choices(wave: int) -> Array[StringName]:
	var found: Array[StringName] = []
	for attempt: int in Balance.PRIZE_ROLL_TRIES:
		if found.size() >= Balance.PRIZE_CHOICES:
			break
		var tier: int = mini(ShopLibrary.roll_tier(wave + Balance.PRIZE_WAVE_BONUS) + Balance.PRIZE_TIER_BONUS, Balance.PRIZE_TIER_MAX)
		var pool: Array[StringName] = ItemLibrary.pool(tier)
		if pool.is_empty():
			pool = ItemLibrary.pool(Balance.PRIZE_TIER_BONUS)
		if pool.is_empty():
			continue
		var item_id: StringName = pool.pick_random()
		if not item_id in found:
			found.append(item_id)
	return found


func _ready() -> void:
	layer = Balance.PRIZE_LAYER
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_to_group(&"prize_pick")
	get_tree().paused = true
	var root: Control = Control.new()
	root.theme = FONT_THEME
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(root)
	SafeFrame.attach(root)
	var shade: ColorRect = ColorRect.new()
	shade.color = Balance.PRIZE_SHADE
	shade.position = Vector2(-120.0, -40.0)
	shade.size = Vector2(720.0, 350.0)
	root.add_child(shade)
	var header: Control = Control.new()
	header.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(header)
	OsdStyle.header(header, "", "CH 12", 0.0, 360.0)
	_label(root, tr(_heading), 22.0, 16, OsdStyle.HILITE)
	_label(root, tr("БЕРИ ОДНО. ОСТАЛЬНОЕ СОЖРУТ КРЫСЫ"), 44.0, 8, OsdStyle.TEXT)
	var row: HBoxContainer = HBoxContainer.new()
	row.add_theme_constant_override(&"separation", Balance.PRIZE_CARD_GAP)
	var width: float = _items.size() * PerkCard.FRAME_SIZE.x + (_items.size() - 1) * Balance.PRIZE_CARD_GAP
	row.position = Vector2((480.0 - width) * 0.5, 60.0)
	root.add_child(row)
	for index: int in _items.size():
		var card: PerkCard = CARD.instantiate()
		row.add_child(card)
		card.setup_prize(_items[index], index + 1, index)
		card.pressed.connect(choose.bind(index))
		card.mouse_entered.connect(_select.bind(index))
		_cards.append(card)
	_armed_at = Time.get_ticks_msec() / 1000.0 + Balance.PRIZE_ARM_SEC
	_select(0)
	AudioManager.play_sfx(&"level_up")


func _label(root: Control, text: String, y: float, size: int, color: Color) -> void:
	var made: Label = Label.new()
	made.text = text
	made.position = Vector2(0.0, y)
	made.size = Vector2(480.0, 12.0)
	made.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	made.add_theme_font_size_override(&"font_size", size)
	made.add_theme_color_override(&"font_color", color)
	made.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	root.add_child(made)


func _select(index: int) -> void:
	_selected = posmod(index, _cards.size())
	_cards[_selected].grab_focus()


func _input(event: InputEvent) -> void:
	var pressed: bool = (event is InputEventKey or event is InputEventJoypadButton or event is InputEventMouseButton) and event.is_pressed()
	if pressed and Time.get_ticks_msec() / 1000.0 < _armed_at:
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed(&"move_left"):
		get_viewport().set_input_as_handled()
		_select(_selected - 1)
	elif event.is_action_pressed(&"move_right"):
		get_viewport().set_input_as_handled()
		_select(_selected + 1)
	elif event.is_action_pressed(&"ui_accept"):
		get_viewport().set_input_as_handled()
		choose(_selected)


func choose(index: int) -> void:
	if is_queued_for_deletion():
		return
	GameState.add_item(_items[clampi(index, 0, _items.size() - 1)])
	AudioManager.play_sfx(&"combo")
	get_tree().paused = false
	done.emit()
	queue_free()
