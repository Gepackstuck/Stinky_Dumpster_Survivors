class_name HeldWeapon
extends Node2D
## Оружие в руках героя, как в Brotato: маленький спрайт стоит на кольце вокруг тела (у каждого слота свое место),
## разворачивается на ближайшего врага (8 направлений) и показывает атаку: ствол отдаёт назад, швабра машет,
## носок раздувается. Верхние оружия рисуются за телом, нижние перед ним, чтобы не закрывать героя.
## Висит ребёнком узла оружия (там же сигнал `fired`).

const OUTLINE: GDScript = preload("res://scripts/systems/outline_fx.gd")
const TRACK_SEC: float = 0.12       # как часто искать цель для поворота
const KICK_DECAY: float = 5.0
const RECOIL_PX: float = 3.0
const SWING_RAD: float = 1.3
const SNAP_RAD: float = PI / 4.0    # поворот шагом 45 градусов (дёрганый пиксель-арт)
const HELD_SCALE: float = 0.62      # спрайты 26x26, в руках делаем компактнее
const FLASH: Texture2D = preload("res://assets/sprites/fx_muzzle.png")
const CASING: Texture2D = preload("res://assets/sprites/fx_casing.png")
const CASING_WEAPONS: Array[StringName] = [&"pipe_gun", &"mosin"]   # гильзы только у порохового оружия
const HEAVY_SMOKE: Array[StringName] = [&"pipe_gun", &"mosin", &"tin_bomb", &"slipper"]
const KICK_LIFT: float = 0.35       # ствол задирается при выстреле (рад)
const ANIM_STEP_SEC: float = 0.14   # смена кадров анимации (лист из 4 кадров)

var _held_scale: float = HELD_SCALE   # у картинки нового стиля другой размер: мировой размер оружия остаётся прежним
var slot_index: int = 0
var slot_count: int = 1

var _sprite: Sprite2D
var _weapon_id: StringName = &""
var _home: Vector2 = Vector2.ZERO
var _target: Node2D = null
var _hold_left: float = 0.0
static var _ring_angle: float = 0.5
static var _ring_frame: int = -1
var _aim: Vector2 = Vector2.RIGHT
var _kick: float = 0.0
var _track_left: float = 0.0
var _range_sq: float = 0.0
var _frames: Array[Texture2D] = []
var _anim_clock: float = 0.0
var _frame_idx: int = 0
var _smoke_cd: float = 0.0


func _ready() -> void:
	_weapon_id = get_parent().weapon_id
	_range_sq = Balance.WEAPON_TARGET_RANGE * Balance.WEAPON_TARGET_RANGE
	_home = Vector2.from_angle(_ring_angle + TAU * float(slot_index) / float(maxi(slot_count, 1))) * Balance.HELD_RING_RADIUS
	_aim = _home.normalized()
	_sprite = Sprite2D.new()
	var held_path: String = "res://assets/sprites/held_%s.png" % _weapon_id
	var held_tex: Texture2D = _load_texture(held_path)
	_held_scale = HELD_SCALE
	if ArtStyle.is_hd() and ArtStyle.has_hd(held_path) and held_tex != null:
		var hd_tex: Texture2D = ArtStyle.tex(held_path)
		_held_scale = HELD_SCALE * float(held_tex.get_height()) / float(hd_tex.get_height())
		held_tex = hd_tex
		if ArtStyle.info(held_path).get("paint", false):
			_held_scale = Balance.HD_HELD_SCALE
	_build_frames(held_tex, get_parent().tier)
	_sprite.texture = _frames[0] if not _frames.is_empty() else null
	_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_sprite.set_meta(ActorBody.SKIP, true)
	add_child(_sprite)
	if get_parent().has_signal(&"fired"):
		get_parent().connect(&"fired", _on_fired)
	_place()


## Где сейчас оружие в руках (мировые координаты): отсюда вылетают снаряды.
func sprite_global() -> Vector2:
	return _sprite.global_position if _sprite != null else get_parent().global_position


func _on_fired(direction: Vector2) -> void:
	if get_parent() is WeaponBase:
		var base: WeaponBase = get_parent()
		if is_instance_valid(base.aimed_at):
			_target = base.aimed_at
			_aim = (base.aimed_at.global_position - sprite_global()).normalized()
			_hold_left = Balance.HELD_AIM_HOLD
	elif direction != Vector2.ZERO:
		_aim = direction
		_hold_left = Balance.HELD_AIM_HOLD
	_kick = 1.0
	if _weapon_id in [&"mop", &"frying_pan", &"rolling_pin", &"plunger", &"shiv", &"shovel", &"sock", &"rotten_cheese"]:
		return
	match _weapon_id:
		&"pipe_gun", &"mosin":
			_muzzle_flash()
		&"crossbow", &"slingshot", &"bottle":
			_mech_puff()
		&"syringe":
			_needle_glint()
		&"lighter", &"spray_can", &"blowtorch":
			_flame_puff()
	if _weapon_id in CASING_WEAPONS:
		_eject_casing()
		if _weapon_id == &"pipe_gun":   # дробовик выплёвывает две гильзы
			_eject_casing()
	if _weapon_id in HEAVY_SMOKE and Settings.impact >= 2 and _smoke_cd <= 0.0:
		_smoke_cd = 0.09
		HitFx.burst(get_tree(), sprite_global() + _aim * 4.0, Color(0.42, 0.4, 0.38, 0.7), 4, 28.0, 3.0, 0.5, true, true)


## Вспышка-звезда у дула: 3 кадра за 0.07 с.
func _muzzle_flash() -> void:
	var flash: Sprite2D = Sprite2D.new()
	flash.texture = FLASH
	flash.hframes = 3
	flash.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	flash.z_index = 6
	get_tree().current_scene.add_child(flash)
	flash.global_position = (sprite_global() + _aim * 7.0).round()
	var tw: Tween = flash.create_tween()
	tw.tween_property(flash, "frame", 2, 0.07)
	tw.tween_callback(flash.queue_free)


## Рогатка/арбалет/бутылка: никакой пороховой звезды, только пыль и щелчок.
func _mech_puff() -> void:
	HitFx.dust(get_tree(), sprite_global() + _aim * 3.0, 2)
	HitFx.burst(get_tree(), sprite_global() + _aim * 3.0, Color(0.65, 0.55, 0.4), 2, 28.0, 1.5, 0.2, true, true)


## Шприц: короткий блик на игле.
func _needle_glint() -> void:
	HitFx.burst(get_tree(), sprite_global() + _aim * 4.0, Color(0.85, 1.0, 0.95), 2, 40.0, 1.2, 0.12, true, true)


## Огонь: язык пламени из ствола, без звёздочки.
func _flame_puff() -> void:
	HitFx.burst(get_tree(), sprite_global() + _aim * 4.0, Color(1.0, 0.5, 0.05), 3, 45.0, 2.0, 0.2, true, true)
	HitFx.burst(get_tree(), sprite_global() + _aim * 5.0, Color(1.0, 0.85, 0.2), 1, 30.0, 1.5, 0.16, true, true)


## Гильза: вылетает вбок-вверх, падает, подпрыгивает и тает на полу.
func _eject_casing() -> void:
	var casing: Sprite2D = Sprite2D.new()
	casing.texture = CASING
	casing.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	casing.z_index = -1
	get_tree().current_scene.add_child(casing)
	var start: Vector2 = sprite_global()
	casing.global_position = start
	var side: Vector2 = _aim.orthogonal() * (1.0 if randf() < 0.5 else -1.0)
	var land: Vector2 = start + side * randf_range(6.0, 10.0) - _aim * 4.0 + Vector2(0.0, 6.0)
	var tw: Tween = casing.create_tween()
	tw.tween_property(casing, "global_position", start + side * 4.0 + Vector2(0.0, -6.0), 0.08)
	tw.parallel().tween_property(casing, "rotation", randf_range(4.0, 8.0), 0.25)
	tw.tween_property(casing, "global_position", land, 0.14).set_ease(Tween.EASE_IN)
	tw.tween_property(casing, "global_position", land + side * 2.0 + Vector2(0.0, -2.0), 0.05)
	tw.tween_property(casing, "global_position", land + side * 3.0, 0.05)
	tw.tween_interval(0.8)
	tw.tween_property(casing, "modulate:a", 0.0, 0.4)
	tw.tween_callback(casing.queue_free)


func _process(delta: float) -> void:
	_smoke_cd = maxf(_smoke_cd - delta, 0.0)
	if _frames.size() > 1:
		_anim_clock += delta
		var idx: int = int(_anim_clock / ANIM_STEP_SEC) % _frames.size()
		if idx != _frame_idx:
			_frame_idx = idx
			_sprite.texture = _frames[idx]
	_kick = maxf(_kick - delta * KICK_DECAY, 0.0)
	_hold_left -= delta
	_spin_ring(delta)
	var angle: float = _ring_angle + TAU * float(slot_index) / float(maxi(slot_count, 1))
	_home = Vector2.from_angle(angle) * Balance.HELD_RING_RADIUS
	_track_left -= delta
	if _track_left <= 0.0:
		_track_left = TRACK_SEC
		_target = _pick_target()
	_turn_to_target(delta)
	_place()


func _spin_ring(delta: float) -> void:
	var frame: int = Engine.get_process_frames()
	if frame == _ring_frame:
		return
	_ring_frame = frame
	var hero: Node2D = get_parent().get_parent()
	var best_sq: float = _range_sq
	var found: Vector2 = Vector2.ZERO
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		var enemy: Node2D = node
		var d: float = hero.global_position.distance_squared_to(enemy.global_position)
		if d < best_sq:
			best_sq = d
			found = enemy.global_position - hero.global_position
	if found != Vector2.ZERO:
		_ring_angle = lerp_angle(_ring_angle, found.angle(), 1.0 - exp(-Balance.HELD_RING_TURN * delta))


func _pick_target() -> Node2D:
	if get_parent().has_method(&"preview_target"):
		return get_parent().preview_target()
	return null


func _turn_to_target(delta: float) -> void:
	if _hold_left > 0.0:
		return
	var goal: Vector2 = _home.normalized()
	if is_instance_valid(_target) and _target.is_inside_tree():
		var hero: Node2D = get_parent().get_parent()
		goal = (_target.global_position - hero.global_position - _home).normalized()
	_aim = Vector2.from_angle(lerp_angle(_aim.angle(), goal.angle(), 1.0 - exp(-Balance.HELD_AIM_TURN * delta)))


func ground_offset() -> Vector2:
	var hero: Node2D = get_parent().get_parent()
	return sprite_global() - hero.global_position


func facing() -> Vector2:
	if get_parent() is MeleeWeapon and _kick > 0.0:
		return _aim.rotated(-0.9 + 1.8 * (1.0 - _kick))
	return _aim


func kick() -> float:
	return _kick


func lunge() -> float:
	if not get_parent() is MeleeWeapon:
		return 0.0
	var blade: MeleeWeapon = get_parent()
	return blade.lunge() * sin(_kick * PI)


func weapon_id() -> StringName:
	return _weapon_id


func tier() -> int:
	return get_parent().tier


func _place() -> void:
	var angle: float = snappedf(_aim.angle(), SNAP_RAD)
	var offset: Vector2 = Vector2.ZERO
	_sprite.scale = Vector2.ONE * _held_scale
	_sprite.rotation = angle
	_sprite.flip_v = absf(angle) > PI * 0.5 + 0.01    # чтобы смотря влево, не быть вверх ногами
	match _weapon_id:
		&"mop", &"frying_pan", &"rolling_pin", &"plunger", &"shiv", &"shovel":
			var side: float = -1.0 if _sprite.flip_v else 1.0
			_sprite.rotation = angle + side * (-0.5 + SWING_RAD * sin(_kick * PI))   # взмах
			offset = _aim * lunge()
		&"sock", &"rotten_cheese":
			_sprite.scale = Vector2.ONE * _held_scale * (1.0 + 0.4 * _kick)                          # раздувается при вони
			offset = Vector2(roundf(sin(_kick * 40.0)), 0.0)
		_:   # отдача: резкий толчок назад вдоль выстрела, ствол задирается, плавный возврат
			var k: float = _kick * _kick
			offset = -_aim * RECOIL_PX * 1.6 * k
			var lift: float = -1.0 if not _sprite.flip_v else 1.0
			_sprite.rotation = angle + lift * KICK_LIFT * k
			_sprite.scale = Vector2(_held_scale * (1.0 - 0.12 * k), _held_scale * (1.0 + 0.12 * k))
	_sprite.z_index = -1 if _home.y < -1.0 else 0
	_sprite.position = _home + offset


## Лист из кадров (квадраты шириной = высоте) режем на текстуры, каждая получает обводку тира.
func _build_frames(sheet: Texture2D, tier: int) -> void:
	_frames.clear()
	if sheet == null:
		return
	var img: Image = sheet.get_image()
	var h: int = img.get_height()
	var count: int = maxi(img.get_width() / h, 1)
	for i: int in count:
		var part: Image = img.get_region(Rect2i(i * h, 0, h, h)) if count > 1 else img
		_frames.append(OUTLINE.outlined(ImageTexture.create_from_image(part), tier))


## Обычная загрузка; если редактор ещё не импортировал новый PNG - читаем файл напрямую (удобно для тестов).
static func _load_texture(path: String) -> Texture2D:
	if ResourceLoader.exists(path):
		return load(path) as Texture2D
	var image: Image = Image.load_from_file(ProjectSettings.globalize_path(path))
	return ImageTexture.create_from_image(image) if image != null else null
