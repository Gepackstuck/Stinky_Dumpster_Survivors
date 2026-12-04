class_name BossIntro
extends CanvasLayer
## Выход босса: чёрные полосы кино, замедление, спрайт босса крупно, имя с трясущимся зумом и подпись. Длится ~2 секунды реального времени.

const HOLD_SEC: float = 3.4

var _root: Control = null


func show_bosses(ids: Array[StringName]) -> void:
	if ArtStyle.dock_busy():
		await ArtStyle.dock_released
	get_tree().paused = true
	layer = 60
	process_mode = Node.PROCESS_MODE_ALWAYS
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	SafeFrame.attach(_root)
	var vignette: ColorRect = ColorRect.new()
	vignette.color = Color(0.25, 0.0, 0.04, 0.0)
	vignette.set_anchors_preset(Control.PRESET_FULL_RECT)
	vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(vignette)
	var top: ColorRect = _bar(-40.0)
	var bottom: ColorRect = _bar(270.0)
	var duel: bool = ids.size() > 1
	var tw: Tween = create_tween().set_parallel(true)
	tw.tween_property(top, "position:y", 0.0, 0.25)
	tw.tween_property(bottom, "position:y", 270.0 - 40.0, 0.25)
	tw.tween_property(vignette, "color:a", 0.45, 0.4)
	for index: int in ids.size():
		var middle: float = Balance.BOSS_INTRO_DUEL_X[index] if duel else Balance.BOSS_INTRO_SOLO_X
		var yaw: float = Balance.BOSS_INTRO_DUEL_YAW[index] if duel else Balance.ACTOR_REST_YAW
		_portrait(tw, ids[index], middle, yaw, duel)
		_caption(tw, ids[index], middle, duel)
	AudioManager.play_sfx(&"boss_roar", 0.0)
	EventBus.shake_requested.emit(Balance.SHAKE_BOSS_SLAM)
	await get_tree().create_timer(HOLD_SEC, true, false, true).timeout
	get_tree().paused = false
	var out: Tween = create_tween().set_parallel(true)
	out.tween_property(_root, "modulate:a", 0.0, 0.3)
	await out.finished
	queue_free()


func _portrait(tw: Tween, boss_id: StringName, middle: float, yaw: float, duel: bool) -> void:
	var sprite: ActorPortrait = ActorPortrait.create(boss_id, Balance.BOSS_INTRO_DUEL_HEIGHT if duel else Balance.BOSS_INTRO_HEIGHT, true, Balance.BOSS_INTRO_DUEL_WIDTH if duel else 0.0)
	if sprite == null:
		return
	sprite.yaw = yaw
	sprite.play("idle")
	sprite.position = Vector2(middle, Balance.BOSS_INTRO_DUEL_FEET_Y if duel else Balance.BOSS_INTRO_FEET_Y)
	var full: Vector2 = sprite.scale
	sprite.scale = full * Balance.BOSS_INTRO_GROW_FROM
	sprite.modulate = Color(0.1, 0.1, 0.1)
	_root.add_child(sprite)
	tw.tween_property(sprite, "modulate", Color.WHITE, 0.5).set_delay(0.1)
	tw.tween_property(sprite, "scale", full, 3.0).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _caption(tw: Tween, boss_id: StringName, middle: float, duel: bool) -> void:
	var wide: float = Balance.BOSS_INTRO_DUEL_WIDTH if duel else Balance.SAFE_BASE_SIZE.x
	var title: Label = Label.new()
	title.text = String(Balance.BOSS_NAMES.get(boss_id, "???")).to_upper()
	title.position = Vector2(middle - wide * 0.5, 182.0 if duel else 178.0)
	title.size = Vector2(wide, 24.0)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.pivot_offset = Vector2(wide * 0.5, 12.0)
	title.scale = Vector2.ONE * 3.0
	title.modulate.a = 0.0
	title.add_theme_color_override(&"font_color", Color(1.0, 0.1, 0.2))
	title.add_theme_color_override(&"font_outline_color", Color.BLACK)
	title.add_theme_constant_override(&"outline_size", 3)
	_root.add_child(title)
	var sub: Label = Label.new()
	sub.text = FlavorText.boss_tagline(boss_id)
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub.custom_minimum_size = Vector2(wide, 0.0)
	sub.position = Vector2(middle - wide * 0.5, 208.0 if duel else 212.0)
	sub.size = Vector2(wide, 12.0)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.modulate.a = 0.0
	sub.add_theme_color_override(&"font_color", Color(1.0, 0.95, 0.4))
	sub.add_theme_color_override(&"font_outline_color", Color.BLACK)
	sub.add_theme_constant_override(&"outline_size", 3)
	_root.add_child(sub)
	tw.tween_property(title, "modulate:a", 1.0, 0.25).set_delay(0.2)
	tw.tween_property(title, "scale", Vector2.ONE * (Balance.BOSS_INTRO_DUEL_TITLE if duel else Balance.BOSS_INTRO_SOLO_TITLE), 0.35).set_delay(0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(sub, "modulate:a", 1.0, 0.3).set_delay(0.6)


func _bar(y: float) -> ColorRect:
	var r: ColorRect = ColorRect.new()
	r.color = Color.BLACK
	r.position = Vector2(0.0, y)
	r.size = Vector2(480.0, 40.0)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(r)
	return r
