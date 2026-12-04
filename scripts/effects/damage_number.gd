class_name DamageNumber
extends Label

const FONT_THEME: Theme = preload("res://assets/ui/theme.tres")
const BURST: Texture2D = preload("res://assets/hd/ui/crit_burst.png")

static var _live: Array[DamageNumber] = []

var _total: float = 0.0
var backdrop: int = 0

var _crit: bool = false
var _born_ms: int = 0
var _anchor: Vector2 = Vector2.ZERO
var _tween: Tween = null


static func spawn(tree: SceneTree, at: Vector2, damage: float, crit: bool) -> DamageNumber:
	var reach: float = Balance.DMG_NUMBER_CRIT_CLUSTER if crit else Balance.DMG_NUMBER_CLUSTER
	for other: DamageNumber in _live:
		if (other.is_crit() or not crit) and other._anchor.distance_to(at) < reach and other.merge(other._anchor, damage, crit):
			return other
	var same: int = _live.reduce(func(total: int, other: DamageNumber) -> int:
		return total + (1 if other.is_crit() == crit else 0)
	, 0)
	if same >= (Balance.DMG_NUMBER_MAX_CRIT if crit else Balance.DMG_NUMBER_MAX):
		return null
	var made: DamageNumber = DamageNumber.new()
	made.theme = FONT_THEME
	made.mouse_filter = Control.MOUSE_FILTER_IGNORE
	made.z_index = 30
	made.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	made.add_theme_constant_override(&"outline_size", Balance.DMG_NUMBER_OUTLINE)
	tree.current_scene.add_child(made)
	made._born_ms = Time.get_ticks_msec()
	made.backdrop = randi() % (Balance.DMG_NUMBER_BURST_GRID.x * Balance.DMG_NUMBER_BURST_GRID.y)
	made._show(at + Vector2(randf_range(-Balance.DMG_NUMBER_SPREAD, Balance.DMG_NUMBER_SPREAD), 0.0), damage, crit)
	return made


func is_crit() -> bool:
	return _crit


func merge(at: Vector2, damage: float, crit: bool) -> bool:
	if is_queued_for_deletion() or Time.get_ticks_msec() - _born_ms > Balance.DMG_NUMBER_MERGE_MS:
		return false
	_show(at, damage, crit)
	return true


func _enter_tree() -> void:
	_live.append(self)


func _exit_tree() -> void:
	_live.erase(self)


func _show(at: Vector2, damage: float, crit: bool) -> void:
	_total += damage
	_anchor = at
	_crit = _crit or crit
	add_theme_color_override(&"font_color", Balance.DMG_NUMBER_CRIT_COLOR if _crit else Balance.DMG_NUMBER_COLOR)
	add_theme_color_override(&"font_outline_color", Balance.DMG_NUMBER_CRIT_OUTLINE if _crit else Color.BLACK)
	add_theme_font_size_override(&"font_size", Balance.DMG_NUMBER_CRIT_SIZE if _crit else Balance.DMG_NUMBER_SIZE)
	text = str(maxi(roundi(_total), 1))
	reset_size()
	pivot_offset = size * 0.5
	global_position = (at - size * 0.5).round()
	modulate.a = Balance.DMG_NUMBER_CRIT_ALPHA if _crit else Balance.DMG_NUMBER_ALPHA
	scale = Vector2.ONE * (Balance.DMG_NUMBER_CRIT_POP if _crit else Balance.DMG_NUMBER_POP)
	if _tween != null:
		_tween.kill()
	var life: float = Balance.DMG_NUMBER_CRIT_SEC if _crit else Balance.DMG_NUMBER_SEC
	_tween = create_tween().set_parallel(true)
	_tween.tween_property(self, "scale", Vector2.ONE, Balance.DMG_NUMBER_POP_SEC).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_tween.tween_property(self, "global_position:y", global_position.y - Balance.DMG_NUMBER_RISE, life).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_tween.tween_property(self, "modulate:a", 0.0, life * 0.35).set_delay(life * 0.65)
	_tween.chain().tween_callback(queue_free)
