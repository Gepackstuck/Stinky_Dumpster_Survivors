extends Node

const TEX: GDScript = preload("res://scripts/systems/tex.gd")
## Стиль рисовки: «pixel» (как было) или «real» (детальная мрачная отрисовка из assets/hd/).
## Картинка нового стиля лежит по тому же пути под assets/hd/ и описана в assets/hd/manifest.json:
## {"sprites/enemy_x.png": {"h": 12, "v": 1, "scale": 0.25, "fps": 12, "rows": {...}}}.
## Нет картинки нового стиля - берётся пиксельная. Autoload: ArtStyle. Смена стиля применяется при загрузке сцены.

const ROOT: String = "res://assets/"
const HD_ROOT: String = "res://assets/hd/"
const HD_THEME: String = "res://assets/hd/ui/theme_hd.tres"
const MANIFEST: String = "res://assets/hd/manifest.json"
const ARENA_SCENE: String = "res://scenes/levels/main.tscn"
const ROOM_SCENES: Array[String] = ["res://scenes/ui/cassette_select.tscn"]
const TV_SCENES: Array[String] = [ARENA_SCENE, "res://scenes/ui/main_menu.tscn", "res://scenes/ui/cassette_select.tscn", "res://scenes/ui/victory.tscn", "res://scenes/ui/danger_select.tscn"]

var _manifest: Dictionary = {}
var _jelly: Jelly = Jelly.new()
var _grade_mat: ShaderMaterial = null
var _pending: Array[WeakRef] = []
var _grade: CanvasLayer = null
var _crt_flat: float = 1.0
var _barrel: float = 0.0
var _frame_flat: float = 1.0
var _frame_scene: String = ""
var _arriving: bool = false
var _arrive_time: float = 0.0
var _arrive_from: Rect2 = Rect2()
var _landed: bool = false
var _arrive_held: bool = false
var _pixel_theme: Theme = null   # копия пиксельной темы, чтобы вернуть её при переключении
var _cache: Dictionary[String, Texture2D] = {}
var sheet_suffix: String = "d64"
var _requested: Dictionary = {}
var _wide: float = 1.0
var _mon_top: SubViewport = null
var _mon_bottom: SubViewport = null
var _scale_view: SubViewport = null
var _room_tex: Texture2D = null
var _room_props: RoomProps = null
var _power: float = 1.0
var _power_tween: Tween = null
var _body_tex: Texture2D = null
var _frozen_tex: Texture2D = null
var _view_rect: Rect2 = Rect2(0.0, 0.0, 1936.0, 928.0)
var _live_target: int = 0
var _dock: StringName = &""
var dock_in_sandbox: bool = false
var _dock_closing: bool = false
signal dock_released
signal arrived
signal landing
enum DockPhase { IDLE, OPENING, DOCKED, CLOSING }
var _dock_phase: int = DockPhase.IDLE
var _dock_gen: int = 0
var _dock_tween: Tween = null
var _dock_scene: String = ""
var _held_pause: bool = false
var _ui_frozen_tex: Texture2D = null


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_window().window_input.connect(_on_window_input)
	add_child(IconSpin.new())
	if FileAccess.file_exists(MANIFEST):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(MANIFEST))
		if parsed is Dictionary:
			_manifest = parsed
	apply_ui()
	get_tree().node_added.connect(_on_node_added)
	Settings.changed.connect(_apply_crt_params)
	get_window().size_changed.connect(_sync_wide)


## Шрифт и цвета интерфейса текущего стиля (вызывать после смены стиля в настройках). Меняем саму тему проекта:
## тема на корневом окне не доходит до элементов внутри CanvasLayer.
func apply_ui() -> void:
	var theme: Theme = ThemeDB.get_project_theme()
	if theme == null:
		return
	if _pixel_theme == null:
		_pixel_theme = theme.duplicate() as Theme
	var from: Theme = load(HD_THEME) as Theme   # новый шрифт - во всей игре, в обоих стилях
	theme.default_font = from.default_font
	for key: StringName in [&"font_color", &"font_shadow_color"]:
		theme.set_color(key, &"Label", from.get_color(key, &"Label"))
	get_tree().root.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR   # гладкий шрифт; спрайты сами ставят NEAREST
	_apply_grade()


## Мрачная цветокоррекция всего экрана (игра и интерфейс) в новом стиле; в классике убирается.
## Мягкий ореол вокруг спрайта (снаряд, XP, вспышка): радиальное пятно со сложением цвета, без динамического света.
func add_halo(host: Sprite2D, color: Color, size: float) -> void:
	if host.get_node_or_null(^"Halo") != null:
		return
	var halo: Sprite2D = Sprite2D.new()
	halo.name = "Halo"
	halo.texture = HdAtmosphere.light_texture()
	halo.show_behind_parent = true
	halo.scale = Vector2.ONE * size / 8.0
	var mat: CanvasItemMaterial = CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	mat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	halo.material = mat
	halo.modulate = Color(color, Balance.HD_HALO_ALPHA)
	host.add_child(halo)


## Светящееся кольцо под ногами героя: в толпе сразу видно, где он.
func add_hero_ring(host: Node2D, foot: float, width: float) -> void:
	if host.get_node_or_null(^"HeroRing") != null:
		return
	var img: Image = Image.create(64, 32, false, Image.FORMAT_RGBA8)
	for y: int in 32:
		for x: int in 64:
			var r: float = sqrt(pow((x - 31.5) / 32.0, 2.0) + pow((y - 15.5) / 16.0, 2.0))
			var ring: float = clampf(1.0 - absf(r - 0.86) / 0.13, 0.0, 1.0)
			var fill: float = clampf(1.0 - r, 0.0, 1.0) * 0.18
			img.set_pixel(x, y, Color(1.0, 1.0, 1.0, clampf(ring + fill, 0.0, 1.0)))
	var ring_sprite: Sprite2D = Sprite2D.new()
	ring_sprite.name = "HeroRing"
	ring_sprite.texture = ImageTexture.create_from_image(img)
	ring_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	ring_sprite.z_as_relative = false   # кольцо лежит на земле: враги, стоящие на герое, закрывают его
	ring_sprite.z_index = Balance.HD_HERO_RING_Z
	ring_sprite.position = Vector2(0.0, foot - 1.0)
	ring_sprite.scale = Vector2.ONE * width / 64.0
	var mat: CanvasItemMaterial = CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	mat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	ring_sprite.material = mat
	ring_sprite.modulate = Color(Balance.HD_HERO_RING_COLOR, Balance.HD_HERO_RING_ALPHA)
	host.add_child(ring_sprite)
	host.move_child(ring_sprite, 0)
	var aura: Sprite2D = Sprite2D.new()
	aura.name = "HeroAura"
	aura.texture = HdAtmosphere.light_texture()
	aura.show_behind_parent = true
	aura.position = Vector2(0.0, foot * 0.2)
	aura.scale = Vector2.ONE * Balance.HD_HERO_AURA_SIZE / 256.0
	aura.material = mat
	aura.modulate = Color(Balance.HD_HERO_RING_COLOR, Balance.HD_HERO_AURA_ALPHA)
	host.add_child(aura)
	host.move_child(aura, 0)
	var tw: Tween = ring_sprite.create_tween().set_loops()
	tw.tween_property(ring_sprite, "modulate:a", Balance.HD_HERO_RING_ALPHA * 0.55, 0.6)
	tw.tween_property(ring_sprite, "modulate:a", Balance.HD_HERO_RING_ALPHA, 0.6)


## Короткая хроматическая вспышка всего кадра (урон по герою, взрыв).
func pulse_aberration(amount: float) -> void:
	if _grade_mat == null:
		return
	var tw: Tween = create_tween()
	tw.tween_method(func(v: float) -> void: _grade_mat.set_shader_parameter(&"aberration", v), amount, 0.0005, 0.28)


func power() -> float:
	return _power


func play_power_on() -> void:
	AudioManager.play_sfx(&"tv_on", 0.0)
	if _grade_mat == null:
		return
	if _power_tween != null and _power_tween.is_valid():
		_power_tween.kill()
	_power = 0.0
	var snow: float = 1.0 if Settings.fx_quality > 0 else 0.0
	_grade_mat.set_shader_parameter(&"power", 0.0)
	_grade_mat.set_shader_parameter(&"power_noise", snow)
	_power_tween = create_tween()
	_power_tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_power_tween.set_parallel(true)
	_power_tween.tween_method(_apply_power, 0.0, 1.0, Balance.TV_POWER_ON_SEC)
	_power_tween.tween_method(_apply_power_noise, snow, 0.0, Balance.TV_POWER_ON_SEC)


func play_death_fx(chew: bool) -> void:
	if _grade_mat == null or Profile.sandbox:
		return
	if _power_tween != null and _power_tween.is_valid():
		_power_tween.kill()
	var tw: Tween = create_tween()
	tw.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	if chew:
		AudioManager.play_sfx(&"tape_chew", 0.0)
		pulse_aberration(0.012)
		tw.tween_method(_apply_power_noise, 0.0, 1.0, Balance.TV_DEATH_CHEW_SEC)
	else:
		AudioManager.play_sfx(&"tv_off", 0.0)
		tw.tween_method(_apply_power, 1.0, 0.0, Balance.TV_DEATH_OFF_SEC)
	tw.tween_interval(Balance.TV_DEATH_HOLD_SEC)
	_power_tween = tw
	await tw.finished


func _apply_power(value: float) -> void:
	_power = value
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"power", value)


func _apply_power_noise(value: float) -> void:
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"power_noise", value)


func _build_monitors() -> void:
	if _mon_top != null:
		return
	_mon_top = _make_monitor_viewport(MonitorTop.new())
	_mon_bottom = _make_monitor_viewport(MonitorBottom.new())
	_set_monitor(_mon_top, false)
	_set_monitor(_mon_bottom, false)
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"mon_top_tex", _mon_top.get_texture())
		_grade_mat.set_shader_parameter(&"mon_bottom_tex", _mon_bottom.get_texture())
	_scale_view = _make_monitor_viewport(ChannelScale.new(), Balance.TV_SCALE_VIEW)
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"scale_tex", _scale_view.get_texture())
		_grade_mat.set_shader_parameter(&"rect_scale", _rect4(Balance.TV_SCALE_RECT))
		_grade_mat.set_shader_parameter(&"use_scale", true)


func _make_monitor_viewport(content: Control, view_size: Vector2i = Balance.TV_MONITOR_VIEW) -> SubViewport:
	var vp: SubViewport = SubViewport.new()
	vp.size = view_size
	vp.transparent_bg = false
	vp.disable_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	vp.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(vp)
	vp.add_child(content)
	return vp


func _set_monitor(vp: SubViewport, on: bool) -> void:
	if vp == null:
		return
	var mode: SubViewport.UpdateMode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	if vp.render_target_update_mode == mode:
		return
	vp.render_target_update_mode = mode
	vp.process_mode = Node.PROCESS_MODE_ALWAYS if on else Node.PROCESS_MODE_DISABLED


func _apply_grade() -> void:
	if is_hd() and _grade == null:
		_grade = CanvasLayer.new()
		_grade.layer = 120
		_grade.process_mode = Node.PROCESS_MODE_ALWAYS
		var rect: ColorRect = ColorRect.new()
		rect.set_anchors_preset(Control.PRESET_FULL_RECT)
		rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var mat: ShaderMaterial = ShaderMaterial.new()
		mat.shader = load("res://assets/shaders/horror_grade.gdshader") as Shader
		rect.material = mat
		_grade_mat = mat
		_grade.add_child(rect)
		_build_monitors.call_deferred()
		get_tree().root.add_child.call_deferred(_grade)
		_apply_crt_params()
		if _room_props == null:
			_room_props = RoomProps.new()
			get_tree().root.add_child.call_deferred(_room_props)
	elif not is_hd() and _grade != null:
		_grade.queue_free()
		_grade = null
		if _room_props != null:
			_room_props.queue_free()
			_room_props = null


func _apply_crt_params() -> void:
	if _grade_mat == null:
		return
	_grade_mat.set_shader_parameter(&"scan_lines", Balance.CRT_SCAN_LINES)
	_grade_mat.set_shader_parameter(&"roll_period", Balance.CRT_ROLL_PERIOD)
	_grade_mat.set_shader_parameter(&"roll_sec", Balance.CRT_ROLL_SEC)
	_grade_mat.set_shader_parameter(&"rect_main", _rect4(Balance.TV_MAIN_RECT))
	_grade_mat.set_shader_parameter(&"rect_top", _rect4(Balance.TV_TOP_RECT))
	_grade_mat.set_shader_parameter(&"rect_bottom", _rect4(Balance.TV_BOTTOM_RECT))
	_grade_mat.set_shader_parameter(&"body_size", Balance.TV_BODY_SIZE)
	_grade_mat.set_shader_parameter(&"view_rect", _rect4(_view_rect))
	_grade_mat.set_shader_parameter(&"barrel_free", Balance.CRT_BARREL_FREE)
	_grade_mat.set_shader_parameter(&"barrel_gain", Balance.CRT_BARREL_GAIN)
	_grade_mat.set_shader_parameter(&"barrel_gain_flat", Balance.CRT_BARREL_GAIN_FLAT)
	_grade_mat.set_shader_parameter(&"live_target", _live_target)
	_grade_mat.set_shader_parameter(&"monitor_idle", 1.0)
	if _body_tex == null:
		_body_tex = TEX.load_tex("res://assets/hd/ui/tv_body.png")
	_grade_mat.set_shader_parameter(&"body_tex", _body_tex)
	_grade_mat.set_shader_parameter(&"use_frozen", _frozen_tex != null)
	if _frozen_tex != null:
		_grade_mat.set_shader_parameter(&"frozen_tex", _frozen_tex)
	if _room_tex == null:
		_room_tex = TEX.load_tex("res://assets/hd/ui/room.png")
	_grade_mat.set_shader_parameter(&"room_tex", _room_tex)
	_grade_mat.set_shader_parameter(&"use_room", _room_tex != null)
	_grade_mat.set_shader_parameter(&"room_margin", Balance.ROOM_IMAGE_MARGIN)
	_grade_mat.set_shader_parameter(&"room_aspect", Balance.ROOM_IMAGE_SIZE.aspect())
	match Settings.fx_quality:
		0:
			_grade_mat.set_shader_parameter(&"barrel", 0.0)
			_barrel = 0.0
			_grade_mat.set_shader_parameter(&"scan", 0.0)
			_grade_mat.set_shader_parameter(&"roll", 0.0)
			_grade_mat.set_shader_parameter(&"flicker", 0.0)
			_grade_mat.set_shader_parameter(&"glare", 0.0)
		1:
			_grade_mat.set_shader_parameter(&"barrel", Balance.CRT_BARREL)
			_barrel = Balance.CRT_BARREL
			_grade_mat.set_shader_parameter(&"scan", Balance.CRT_SCAN_ALPHA)
			_grade_mat.set_shader_parameter(&"roll", 0.0)
			_grade_mat.set_shader_parameter(&"flicker", 0.0)
			_grade_mat.set_shader_parameter(&"glare", Balance.CRT_GLARE)
		2:
			_grade_mat.set_shader_parameter(&"barrel", Balance.CRT_BARREL)
			_barrel = Balance.CRT_BARREL
			_grade_mat.set_shader_parameter(&"scan", Balance.CRT_SCAN_ALPHA)
			_grade_mat.set_shader_parameter(&"roll", 1.0)
			_grade_mat.set_shader_parameter(&"flicker", Balance.CRT_FLICKER)
			_grade_mat.set_shader_parameter(&"glare", Balance.CRT_GLARE)


static func _rect4(r: Rect2) -> Vector4:
	return Vector4(r.position.x, r.position.y, r.size.x, r.size.y)


func tv_view_rect() -> Rect2:
	return _view_rect


func set_tv_view(rect: Rect2) -> void:
	_view_rect = rect
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"view_rect", _rect4(rect))


func _monitor_view(rect: Rect2) -> Rect2:
	var center: Vector2 = rect.get_center()
	var aspect: float = rect.size.x / rect.size.y
	var size: Vector2 = Vector2(rect.size.y * 16.0 / 9.0, rect.size.y) if aspect < 16.0 / 9.0 else Vector2(rect.size.x, rect.size.x * 9.0 / 16.0)
	size *= 1.04
	return Rect2(center - size * 0.5, size)


func _set_live_target(target: int) -> void:
	_live_target = target
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"live_target", target)


func tv_zoom(target: StringName, sec: float = -1.0) -> Tween:
	var dur: float = sec if sec >= 0.0 else Balance.TV_ZOOM_SEC
	var from: Rect2 = _view_rect
	var to: Rect2 = from
	var live: int = _live_target
	if target == &"main":
		to = Rect2(Vector2.ZERO, Balance.TV_BODY_SIZE)
		live = 0
	elif target == &"top":
		to = _monitor_view(Balance.TV_TOP_RECT)
		live = 1
	elif target == &"bottom":
		to = _monitor_view(Balance.TV_BOTTOM_RECT)
		live = 2
	if live != 0:
		_set_live_target(live)
	var tw: Tween = create_tween()
	tw.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw.tween_method(func(t: float) -> void: set_tv_view(Rect2(from.position.lerp(to.position, t), from.size.lerp(to.size, t))), 0.0, 1.0, dur).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	if target == &"main":
		tw.tween_callback(func() -> void: _set_live_target(0))
	return tw


func _dock_enabled() -> bool:
	return _grade_mat != null and _frame_goal() < 0.5 and not (Profile.sandbox and not dock_in_sandbox)


func _set_monitor_fade(value: float) -> void:
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"monitor_fade", value)


func _set_ui_frozen(on: bool) -> void:
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"use_frozen_ui", on)


func _capture_ui_frame() -> void:
	var image: Image = get_viewport().get_texture().get_image()
	_ui_frozen_tex = ImageTexture.create_from_image(image)
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"frozen_ui_tex", _ui_frozen_tex)
		_grade_mat.set_shader_parameter(&"frozen_ui_view", _rect4(_view_rect))


func _start_dock_zoom(to: Rect2, delay: float, power_on: bool) -> void:
	_dock_gen += 1
	var gen: int = _dock_gen
	if _dock_tween != null and _dock_tween.is_valid():
		_dock_tween.kill()
	var from: Rect2 = _view_rect
	var tw: Tween = create_tween()
	tw.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	if power_on:
		tw.tween_method(_set_monitor_fade, 0.0, 1.0, delay)
	elif delay > 0.0:
		tw.tween_interval(delay)
	tw.tween_method(func(t: float) -> void: set_tv_view(Rect2(from.position.lerp(to.position, t), from.size.lerp(to.size, t))), 0.0, 1.0, Balance.TV_ZOOM_SEC).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(func() -> void:
		if gen == _dock_gen and _dock_phase == DockPhase.OPENING:
			_dock_phase = DockPhase.DOCKED)
	_dock_tween = tw


func _frame_goal() -> float:
	return 0.0 if is_tv_scene() and not ROOM_SCENES.has(_scene_path()) else 1.0


func set_tune(value: float) -> void:
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"tune", value)


func dive_into_screen(sec: float) -> void:
	if _grade_mat == null:
		return
	var tall: float = Balance.TV_MAIN_RECT.size.y * Balance.PICK_ZOOM_FILL
	var close: Vector2 = Vector2(tall * Vector2(get_window().size).aspect(), tall)
	var to: Rect2 = Rect2(Balance.TV_MAIN_RECT.get_center() - close * 0.5, close)
	var from: Rect2 = _view_rect
	var tw: Tween = create_tween()
	tw.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw.set_parallel(true)
	tw.tween_method(func(t: float) -> void: set_tv_view(Rect2(from.position.lerp(to.position, t), from.size.lerp(to.size, t))), 0.0, 1.0, sec).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_method(set_tune, 0.0, 1.0, sec * Balance.TUNE_RISE_SHARE)
	await tw.finished


func arriving() -> bool:
	return _arriving


func arrive_from_screen() -> void:
	if _grade_mat == null:
		return
	_arriving = true
	_arrive_held = true
	_frame_flat = 0.0
	_frame_scene = _scene_path()
	_grade_mat.set_shader_parameter(&"frame_flat", 0.0)
	var tall: float = Balance.TV_MAIN_RECT.size.y * Balance.PICK_ZOOM_FILL
	var close: Vector2 = Vector2(tall * Vector2(get_window().size).aspect(), tall)
	_arrive_from = Rect2(Balance.TV_MAIN_RECT.get_center() - close * 0.5, close)
	_arrive_time = 0.0
	_landed = false
	set_tv_view(_arrive_from)
	if _power_tween != null and _power_tween.is_valid():
		_power_tween.kill()
	_apply_power(1.0)
	_apply_power_noise(0.0)
	set_tune(1.0)


func release_arrival() -> void:
	_arrive_held = false


func _drive_arrival(delta: float) -> void:
	if _arrive_held:
		return
	_arrive_time += minf(delta, Balance.LAUNCH_MAX_DELTA)
	var share: float = smoothstep(0.0, 1.0, clampf((_arrive_time - Balance.ARRIVE_HOLD_SEC) / Balance.ARRIVE_SEC, 0.0, 1.0))
	set_tv_view(Rect2(_arrive_from.position.lerp(Vector2.ZERO, share), _arrive_from.size.lerp(Balance.TV_BODY_SIZE, share)))
	set_tune(1.0 - smoothstep(0.0, Balance.ARRIVE_CLEAR_SEC, _arrive_time))
	if share >= 1.0 and not _landed:
		_landed = true
		landing.emit()
	if _arrive_time >= Balance.ARRIVE_HOLD_SEC + Balance.ARRIVE_SEC + (0.0 if TiltIntro.active != null else Balance.ARRIVE_LAND_SEC):
		_arriving = false
		arrived.emit()


func dock_open(target: StringName) -> void:
	if not _dock_enabled():
		return
	_dock_closing = false
	var started: bool = false
	var index: int = 1 if target == &"top" else 2
	var to: Rect2 = _monitor_view(Balance.TV_TOP_RECT if target == &"top" else Balance.TV_BOTTOM_RECT)
	if _dock_phase == DockPhase.IDLE:
		freeze_frame()
		_dock_scene = _scene_path()
		_held_pause = false
		_set_live_target(index)
		_set_ui_frozen(false)
		_set_monitor_fade(0.0)
		_start_dock_zoom(to, Balance.TV_DOCK_DELAY_SEC, true)
		started = true
	elif _dock_phase == DockPhase.CLOSING:
		_set_ui_frozen(false)
		_set_live_target(index)
		_set_monitor_fade(1.0)
		_start_dock_zoom(to, 0.0, false)
		started = true
	elif _dock != target:
		_set_live_target(index)
		_set_monitor_fade(1.0)
		_start_dock_zoom(to, 0.0, false)
		started = true
	_dock = target
	if started:
		_dock_phase = DockPhase.OPENING


func dock_close() -> void:
	if _dock_phase == DockPhase.IDLE or _dock_phase == DockPhase.CLOSING or not _dock_enabled():
		return
	_dock_closing = true
	_capture_ui_frame()
	_finish_dock_close.call_deferred()


func _finish_dock_close() -> void:
	if not _dock_closing or _dock_phase == DockPhase.IDLE:
		return
	_dock_closing = false
	_dock_phase = DockPhase.CLOSING
	_dock_gen += 1
	var gen: int = _dock_gen
	if _dock_tween != null and _dock_tween.is_valid():
		_dock_tween.kill()
	_set_ui_frozen(true)
	_set_monitor_fade(1.0)
	if not get_tree().paused:
		get_tree().paused = true
		_held_pause = true
	var from: Rect2 = _view_rect
	var to: Rect2 = Rect2(Vector2.ZERO, Balance.TV_BODY_SIZE)
	var tw: Tween = create_tween()
	tw.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw.tween_method(func(t: float) -> void: set_tv_view(Rect2(from.position.lerp(to.position, t), from.size.lerp(to.size, t))), 0.0, 1.0, Balance.TV_ZOOM_SEC).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_interval(Balance.TV_DOCK_HOLD_SEC)
	tw.tween_method(_set_monitor_fade, 1.0, 0.0, Balance.TV_MONITOR_OFF_SEC)
	tw.tween_callback(func() -> void: _finish_dock_closed(gen))
	_dock_tween = tw


func _finish_dock_closed(gen: int) -> void:
	if gen != _dock_gen:
		return
	_reset_dock()


func _reset_dock() -> void:
	if _dock_tween != null and _dock_tween.is_valid():
		_dock_tween.kill()
	_dock_gen += 1
	set_tv_view(Rect2(Vector2.ZERO, Balance.TV_BODY_SIZE))
	_set_ui_frozen(false)
	_set_live_target(0)
	_set_monitor_fade(1.0)
	unfreeze()
	_dock = &""
	_dock_phase = DockPhase.IDLE
	_dock_closing = false
	if _held_pause:
		_held_pause = false
		get_tree().paused = false
	dock_released.emit()


func _scene_path() -> String:
	var scene: Node = get_tree().current_scene
	return scene.scene_file_path if scene != null else ""


func dock_settled() -> bool:
	return not _dock_enabled() or _dock_phase == DockPhase.DOCKED


func dock_busy() -> bool:
	return _dock_phase != DockPhase.IDLE


func docked() -> StringName:
	return _dock


func freeze_frame() -> void:
	var image: Image = get_viewport().get_texture().get_image()
	_frozen_tex = ImageTexture.create_from_image(image)
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"frozen_tex", _frozen_tex)
		_grade_mat.set_shader_parameter(&"use_frozen", true)


func unfreeze() -> void:
	_frozen_tex = null
	if _grade_mat != null:
		_grade_mat.set_shader_parameter(&"use_frozen", false)


func frame_flat() -> float:
	return _frame_flat


func mouse_to_view(p: Vector2) -> Vector2:
	var win: Vector2 = Vector2(get_window().size)
	var vp: Vector2 = get_viewport().get_visible_rect().size
	var win_aspect: float = win.x / win.y
	var wide: float = maxf(win_aspect / (16.0 / 9.0), 1.0)
	var view_aspect: float = _view_rect.size.x / _view_rect.size.y
	var vs: float = (win.y / _view_rect.size.y) if win_aspect > view_aspect else (win.x / _view_rect.size.x)
	var view_px: Vector2 = Vector2(_view_rect.size.x * vs, _view_rect.size.y * vs)
	var view_off: Vector2 = Vector2((win.x - view_px.x) * 0.5, (win.y - view_px.y) * 0.5)
	var bp: Vector2 = _view_rect.position + (p - view_off) / vs
	var rect: Rect2 = Balance.TV_MAIN_RECT
	if _live_target == 1:
		rect = Balance.TV_TOP_RECT
	elif _live_target == 2:
		rect = Balance.TV_BOTTOM_RECT
	var lp: Vector2 = (bp - rect.position) / rect.size
	if lp.x < 0.0 or lp.x > 1.0 or lp.y < 0.0 or lp.y > 1.0:
		return Vector2(-1000.0, -1000.0)
	var gain: float = lerpf(Balance.CRT_BARREL_GAIN, Balance.CRT_BARREL_GAIN_FLAT, _crt_flat) if _live_target == 0 else Balance.CRT_BARREL_GAIN
	var bulge: float = _barrel * gain
	var q: Vector2 = (lp - Vector2(0.5, 0.5)) * 2.0
	var f: float = (1.0 + bulge * q.length_squared()) / (1.0 + bulge)
	lp = q * f * 0.5 + Vector2(0.5, 0.5)
	return Vector2(((lp.x - 0.5) / wide + 0.5) * vp.x, lp.y * vp.y)


func _on_window_input(event: InputEvent) -> void:
	if _frame_flat >= 0.5:
		return
	if event is InputEventMouse:
		var mouse: InputEventMouse = event
		var mapped: Vector2 = get_viewport().get_final_transform() * mouse_to_view(mouse.position)
		mouse.position = mapped
		mouse.global_position = mapped


func crt_flat() -> float:
	return _crt_flat


func wide() -> float:
	return _wide


func room_props() -> RoomProps:
	return _room_props


func is_tv_scene() -> bool:
	var scene: Node = get_tree().current_scene
	return scene != null and TV_SCENES.has(scene.scene_file_path)


func _sync_wide() -> void:
	var win: Window = get_window()
	var aspect: float = win.size.aspect() if win.size.y > 0 else (16.0 / 9.0)
	var expand: bool = is_tv_scene() and aspect > (16.0 / 9.0) + Balance.WIDE_ASPECT_EPS
	var mode: int = Window.CONTENT_SCALE_ASPECT_EXPAND if expand else Window.CONTENT_SCALE_ASPECT_KEEP
	if win.content_scale_aspect != mode:
		win.content_scale_aspect = mode
	_wide = maxf(aspect / (16.0 / 9.0), 1.0)


## Подмена картинок в новом стиле «на лету»: любой узел с текстурой, у которой есть версия в assets/hd/, получает её.
## Так интерфейс, оружие в руках и снаряды меняются без правки сцен (картинка - тот же путь внутри assets/hd/).
func _on_node_added(n: Node) -> void:
	if not is_hd():
		return
	if n is TextureRect or n is TextureProgressBar or n is Sprite2D or n is NinePatchRect:
		_pending.append(weakref(n))


func _drive_jelly(delta: float, scene: Node) -> void:
	var goal: Vector2 = Vector2.ZERO
	var in_arena: bool = scene != null and scene.scene_file_path == ARENA_SCENE
	if Settings.jelly and in_arena and not get_tree().paused:
		var player: PlayerController = get_tree().get_first_node_in_group(&"player")
		if player != null:
			goal = -(player.velocity / Balance.PLAYER_MOVE_SPEED).limit_length(Balance.JELLY_LIMIT)
	var offset: Vector2 = _jelly.step(delta, goal)
	_grade_mat.set_shader_parameter(&"jelly", offset)
	if not in_arena:
		return
	for path: NodePath in Balance.JELLY_LAYERS:
		var layer: CanvasLayer = scene.get_node_or_null(path)
		if layer != null:
			layer.offset = offset * Balance.JELLY_HUD


func _process(delta: float) -> void:
	var between: bool = get_tree().current_scene == null
	if not between:
		_sync_wide()
	if _arriving:
		_drive_arrival(delta)
	if _dock_phase != DockPhase.IDLE and _scene_path() != _dock_scene:
		_reset_dock()
	if _grade_mat != null and not between:
		var target: float = 1.0
		var scene: Node = get_tree().current_scene
		if get_tree().paused == false and scene != null and scene.scene_file_path == ARENA_SCENE:
			target = 0.0
		_crt_flat = move_toward(_crt_flat, target, delta / Balance.CRT_FLAT_SEC)
		_grade_mat.set_shader_parameter(&"crt_flat", _crt_flat)
		var in_arena: bool = scene != null and scene.scene_file_path == ARENA_SCENE
		_grade_mat.set_shader_parameter(&"mon_active", 1.0 if in_arena else 0.0)
		_set_monitor(_mon_top, in_arena and _live_target != 1)
		_set_monitor(_mon_bottom, in_arena and _live_target != 2)
		_drive_jelly(delta, scene)
		var path: String = _scene_path()
		var cut: bool = path != _frame_scene and (ROOM_SCENES.has(path) or ROOM_SCENES.has(_frame_scene))
		_frame_scene = path
		_frame_flat = _frame_goal() if cut else move_toward(_frame_flat, _frame_goal(), delta / Balance.CRT_FLAT_SEC)
		_grade_mat.set_shader_parameter(&"frame_flat", _frame_flat)
	if _pending.is_empty():
		return
	var batch: Array[WeakRef] = _pending
	_pending = []
	for ref: WeakRef in batch:
		var obj: Object = ref.get_ref()
		if obj != null:
			_reskin(obj as Node)


func _reskin(n: Node) -> void:
	var cur: Texture2D = n.get(&"texture") if not (n is TextureProgressBar) else null
	if n is TextureProgressBar:
		var bar: TextureProgressBar = n as TextureProgressBar
		bar.texture_under = _swap(bar.texture_under)
		bar.texture_progress = _swap(bar.texture_progress)
		bar.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		return
	if cur != null:
		var swapped: Texture2D = _swap(cur)
		if swapped != cur or cur is AtlasTexture:
			if n is Sprite2D and swapped != cur and cur.resource_path.get_file().begins_with("player_"):
				_fit_hero_sheet(n as Sprite2D, cur, swapped)
			n.set(&"texture", swapped)
			(n as CanvasItem).texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


## Лист героя в меню, кладбище, комментаторе и заставках режется под пиксельную сетку (4x3). У нового листа своя сетка:
## ставим её, берём кадр «стоит, лицом» и подгоняем масштаб, чтобы герой был того же роста, что и раньше.
## Кадр героя по ряду (0 бок, 1 спина, 2 лицом) и номеру шага: у старых листов 4 колонки, у Paint-листов 8.
static func hero_frame(sp: Sprite2D, row: int, step: int) -> int:
	return row * sp.hframes + posmod(step, maxi(sp.hframes, 1))


## Лист героя в нужной сетке и размере: карточка, могила, комментатор (после смены героя сетку сам хук не поправляет).
func show_hero(sp: Sprite2D, id: StringName, base_scale: float) -> void:
	var path: String = "res://assets/sprites/player_%s.png" % id
	var old_tex: Texture2D = load(path) as Texture2D if ResourceLoader.exists(path) else null
	if not has_hd(path) or old_tex == null:
		return
	var d: Dictionary = info(path)
	var new_tex: Texture2D = tex(path)
	var old_cell_h: float = float(old_tex.get_height()) / 3.0
	var new_cell_h: float = float(new_tex.get_height()) / float(maxi(int(d.get("v", 1)), 1))
	sp.texture = new_tex
	sp.hframes = int(d.get("h", 1))
	sp.vframes = int(d.get("v", 1))
	sp.scale = Vector2.ONE * base_scale * old_cell_h / new_cell_h
	sp.frame = hero_frame(sp, 2, 0)


func _fit_hero_sheet(sp: Sprite2D, old_tex: Texture2D, new_tex: Texture2D) -> void:
	var d: Dictionary = info(old_tex.resource_path)
	var hf: int = int(d.get("h", 1))
	var vf: int = int(d.get("v", 1))
	var old_cell_h: float = float(old_tex.get_height()) / float(maxi(sp.vframes, 1))
	var new_cell_h: float = float(new_tex.get_height()) / float(maxi(vf, 1))
	var rows: Dictionary = d.get("rows", {})
	var row: int = int(rows.get("idle_front", rows.get("front", [0, 1]))[0])
	sp.hframes = hf
	sp.vframes = vf
	sp.frame = row * hf
	sp.scale *= old_cell_h / new_cell_h


func _swap(t: Texture2D) -> Texture2D:
	if t == null:
		return null
	if t is AtlasTexture:
		var at: AtlasTexture = t as AtlasTexture
		var repl: Texture2D = _swap(at.atlas)
		if repl != at.atlas:
			at.atlas = repl
		return t
	var path: String = t.resource_path
	if path.begins_with(ROOT) and has_hd(path):
		return tex(path)
	return t


func is_hd() -> bool:
	return Settings.art_style == "new"


func big_icon(name: String) -> Texture2D:
	if not is_hd():
		return null
	var turned: AtlasTexture = IconBook.still(name)
	if turned != null:
		return turned
	var path: String = "res://assets/hd/icons/%s.png" % name
	if not ResourceLoader.exists(path) and not FileAccess.file_exists(path):
		return null
	return TEX.load_tex(path)


func mod_icon(mod: String, small: bool = false) -> Texture2D:
	var turned: Texture2D = big_icon("mod_%s" % mod)
	if turned != null:
		return turned
	return load("res://assets/ui/mod_%s%s.png" % [mod, "_s" if small else ""])


func variant(path: String) -> String:
	if sheet_suffix.is_empty():
		return path
	var candidate: String = path.trim_suffix(".png") + "_" + sheet_suffix + ".png"
	return candidate if _manifest.has(candidate.trim_prefix(ROOT)) else path


## Описание картинки нового стиля ({} - её нет или включён пиксельный стиль).
func info(path: String) -> Dictionary:
	if not is_hd():
		return {}
	return _manifest.get(variant(path).trim_prefix(ROOT), {})


func has_hd(path: String) -> bool:
	return not info(path).is_empty()


func prewarm_wave(wave: int, kinds: Array[StringName]) -> void:
	if not is_hd():
		return
	var pool: Array[StringName] = WaveRules.enemy_pool(1, wave + Balance.PREWARM_WAVES_AHEAD)
	for kind: StringName in kinds:
		if kind == &"elite":
			for id: StringName in Balance.ELITE_POOL:
				if not pool.has(id):
					pool.append(id)
		elif kind == &"boss":
			for id: StringName in Balance.FINAL_BOSS_POOL:
				if not pool.has(id):
					pool.append(id)
	for id: StringName in pool:
		var path: String = "res://assets/sprites/enemy_%s.png" % id
		var d: Dictionary = info(path)
		if d.is_empty():
			continue
		var real: String = HD_ROOT + variant(path).trim_prefix(ROOT)
		if _requested.has(real):
			continue
		_requested[real] = true
		ResourceLoader.load_threaded_request(real)
		if d.get("n", false):
			ResourceLoader.load_threaded_request(real.replace(".png", "_n.png"))


## Текстура по пути пиксельной картинки: в новом стиле - её детальная версия, если нарисована.
## Если у детальной есть карта нормалей (<имя>_n.png, "n" в описании) - отдаётся CanvasTexture: свет ложится рельефно.
func tex(path: String) -> Texture2D:
	var vpath: String = variant(path)
	var d: Dictionary = info(vpath)
	var real: String = HD_ROOT + vpath.trim_prefix(ROOT) if not d.is_empty() else vpath
	if not _cache.has(real):
		var base: Texture2D = load(real) as Texture2D
		if d.get("n", false):
			var ct: CanvasTexture = CanvasTexture.new()
			ct.diffuse_texture = base
			ct.normal_texture = load(real.replace(".png", "_n.png")) as Texture2D
			ct.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if d.get("pixel", true) else CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			if d.get("repeat", false):
				ct.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
			base = ct
		_cache[real] = base
	return _cache[real]


## Мягкая тень под существом детального стиля (width - ширина тела, foot - от центра до подошвы; мировые единицы).
func shadow(host: Node2D, width: float, foot: float, cx: float = 0.0) -> Sprite2D:
	var sh: Sprite2D = host.get_node_or_null(^"HdShadow") as Sprite2D
	if sh == null:
		sh = Sprite2D.new()
		sh.name = "HdShadow"
		sh.texture = _shadow_tex()
		sh.show_behind_parent = true
		sh.z_index = -1
		host.add_child(sh)
		host.move_child(sh, 0)
	sh.visible = true
	sh.position = Vector2(cx, foot - width * 0.04)
	sh.scale = Vector2(width * Balance.HD_SHADOW_WIDTH / 64.0, width * Balance.HD_SHADOW_WIDTH * 0.42 / 64.0)
	return sh


var _shadow: GradientTexture2D = null


func _shadow_tex() -> Texture2D:
	if _shadow == null:
		var grad: Gradient = Gradient.new()
		grad.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
		grad.colors = PackedColorArray([Color(0, 0, 0, Balance.HD_SHADOW_ALPHA), Color(0, 0, 0, Balance.HD_SHADOW_ALPHA * 0.7), Color(0, 0, 0, 0)])
		_shadow = GradientTexture2D.new()
		_shadow.gradient = grad
		_shadow.fill = GradientTexture2D.FILL_RADIAL
		_shadow.fill_from = Vector2(0.5, 0.5)
		_shadow.fill_to = Vector2(1.0, 0.5)
		_shadow.width = 64
		_shadow.height = 64
	return _shadow


## Поставить спрайту картинку в текущем стиле: текстура, сетка кадров, сглаживание.
## Возвращает масштаб текселя (1.0 у пиксельной; у детальной - доля мировой единицы на тексель).
func apply(sprite: Sprite2D, path: String) -> float:
	var d: Dictionary = info(path)
	sprite.texture = tex(path)
	if d.is_empty():
		sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		return 1.0
	sprite.frame = 0
	sprite.hframes = int(d.get("h", 1))
	sprite.vframes = int(d.get("v", 1))
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if d.get("pixel", true) else CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	return float(d.get("scale", 0.25))
