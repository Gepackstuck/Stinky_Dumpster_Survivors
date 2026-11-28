class_name BossIntro
extends CanvasLayer
## Выход босса: чёрные полосы кино, замедление, спрайт босса крупно, имя с трясущимся зумом и подпись. Длится ~2 секунды реального времени.

const SLOW_SCALE: float = 0.2
const HOLD_SEC: float = 4.8

var _root: Control = null


func show_boss(boss_id: StringName) -> void:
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
	var path: String = "res://assets/sprites/enemy_%s.png" % boss_id
	var hd: Dictionary = ArtStyle.info(path)
	var sprite: Sprite2D = null
	if not hd.is_empty():
		sprite = Sprite2D.new()
		sprite.texture = ArtStyle.tex(path)
		sprite.hframes = int(hd.get("h", 1))
		sprite.vframes = int(hd.get("v", 1))
		sprite.frame = 0
		sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		var cell_h: float = float(sprite.texture.get_height()) / float(sprite.vframes)
		var k: float = 120.0 / cell_h
		sprite.scale = Vector2.ONE * k * 0.4
		sprite.position = Vector2(240.0, 140.0)
		sprite.modulate = Color(0.1, 0.1, 0.1)
		_root.add_child(sprite)
	var title: Label = Label.new()
	title.text = String(Balance.BOSS_NAMES.get(boss_id, "???")).to_upper()
	title.set_anchors_preset(Control.PRESET_TOP_WIDE)
	title.position = Vector2(0.0, 178.0)
	title.size = Vector2(480.0, 24.0)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.pivot_offset = Vector2(240.0, 12.0)
	title.scale = Vector2.ONE * 3.0
	title.modulate.a = 0.0
	title.add_theme_color_override(&"font_color", Color(1.0, 0.1, 0.2))
	title.add_theme_color_override(&"font_outline_color", Color.BLACK)
	title.add_theme_constant_override(&"outline_size", 3)
	_root.add_child(title)
	var sub: Label = Label.new()
	sub.text = FlavorText.boss_tagline(boss_id)
	sub.position = Vector2(0.0, 214.0)
	sub.size = Vector2(480.0, 12.0)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.modulate.a = 0.0
	sub.add_theme_color_override(&"font_color", Color(1.0, 0.95, 0.4))
	_root.add_child(sub)
	AudioManager.play_sfx(&"boss_roar", 0.0)
	EventBus.shake_requested.emit(Balance.SHAKE_BOSS_SLAM)
	var prev_scale: float = Engine.time_scale
	Engine.time_scale = SLOW_SCALE
	var tw: Tween = create_tween().set_parallel(true)
	tw.tween_property(top, "position:y", 0.0, 0.25)
	tw.tween_property(bottom, "position:y", 270.0 - 40.0, 0.25)
	tw.tween_property(vignette, "color:a", 0.45, 0.4)
	tw.tween_property(title, "modulate:a", 1.0, 0.25).set_delay(0.2)
	tw.tween_property(title, "scale", Vector2.ONE * 1.6, 0.35).set_delay(0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(sub, "modulate:a", 1.0, 0.3).set_delay(0.6)
	if sprite != null:
		tw.tween_property(sprite, "modulate", Color.WHITE, 0.5).set_delay(0.1)
		tw.tween_property(sprite, "scale", sprite.scale * 2.6, 3.0).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	await get_tree().create_timer(HOLD_SEC, true, false, true).timeout
	if is_equal_approx(Engine.time_scale, SLOW_SCALE):
		Engine.time_scale = prev_scale
	var out: Tween = create_tween().set_parallel(true)
	out.tween_property(_root, "modulate:a", 0.0, 0.3)
	await out.finished
	queue_free()


func _bar(y: float) -> ColorRect:
	var r: ColorRect = ColorRect.new()
	r.color = Color.BLACK
	r.position = Vector2(0.0, y)
	r.size = Vector2(480.0, 40.0)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(r)
	return r
