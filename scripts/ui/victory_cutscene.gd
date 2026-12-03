extends Control
## Ролик победы (идея 19): герой выходит из ворот арены и идёт по дороге домой, на кладбище (оно на горизонте),
## а камера показывает, что вокруг - помойка до горизонта: арена была только её краем (тизер бесконечности).
## ~8 с, любая кнопка - пропустить. Выключается в настройках (Settings.victory_cutscene). Дальше - кладбище.

const CASSETTES: String = "res://scenes/ui/cassette_select.tscn"
const SKY: Texture2D = preload("res://assets/ui/victory_sky.png")
const FAR: Texture2D = preload("res://assets/ui/victory_far.png")
const NEAR: Texture2D = preload("res://assets/ui/victory_near.png")
const ROAD: Texture2D = preload("res://assets/ui/victory_road.png")
const YARD: Texture2D = preload("res://assets/ui/victory_yard.png")
const LENGTH_SEC: float = 8.0

const HERO_HEIGHT: float = 108.0
const HERO_FROM_Y: float = 306.0
const HERO_TO_Y: float = 190.0
const HERO_FAR_SCALE: float = 0.33

var _hero_scale: Vector2 = Vector2.ONE
var _arrived: bool = false
var _t: float = 0.0
var _far: TextureRect
var _near: TextureRect
var _hero: ActorPortrait
var _lines: Array[Label] = []
var _leaving: bool = false


func _ready() -> void:
	size = Vector2(480.0, 270.0)
	SafeFrame.attach(self)
	_layer(SKY, Vector2.ZERO)
	_far = _layer(FAR, Vector2(0.0, 120.0))
	_layer(YARD, Vector2(180.0, 140.0))   # кладбище посреди помойки: ближние кучи его частично закрывают
	_near = _layer(NEAR, Vector2(0.0, 140.0))
	_layer(ROAD, Vector2(0.0, 180.0))
	_hero = ActorPortrait.create(GameState.character, HERO_HEIGHT)
	_hero.yaw = 180.0
	_hero.play("walk")
	_hero.stay()
	_hero.position = Vector2(240.0, HERO_FROM_Y)
	add_child(_hero)
	_hero_scale = _hero.scale
	var texts: Array[String] = [tr("ТЫ ВЫБРАЛСЯ..."), tr("...КАССЕТА ПЕРЕМОТАНА."), tr("А ВОКРУГ ПОМОЙКА ДО ГОРИЗОНТА. ЭТО ТОЛЬКО НАЧАЛО.")]
	var colors: Array[Color] = [OsdStyle.HILITE, OsdStyle.TEXT, OsdStyle.LINE]
	OsdStyle.header(self, "", "REW <<", 0.0, 480.0)
	for i: int in texts.size():
		var l: Label = Label.new()
		l.text = texts[i]
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.size = Vector2(240.0, 12.0)
		l.scale = Vector2(2.0, 2.0) if i < 2 else Vector2.ONE
		l.position = Vector2(0.0, 30.0 + i * 26.0) if i < 2 else Vector2(120.0, 84.0)
		if i == 2:
			l.size = Vector2(240.0, 12.0)
		l.add_theme_color_override(&"font_color", colors[i])
		l.add_theme_color_override(&"font_shadow_color", Color.BLACK)
		l.add_theme_constant_override(&"shadow_offset_x", 1)
		l.add_theme_constant_override(&"shadow_offset_y", 1)
		l.modulate.a = 0.0
		add_child(l)
		_lines.append(l)
	var skip: Label = Label.new()
	skip.text = InputMode.hint(tr("ЛЮБАЯ КНОПКА - ПРОПУСТИТЬ"), tr("ЛЮБАЯ КНОПКА - ПРОПУСТИТЬ"))
	skip.position = Vector2(0.0, 256.0)
	skip.size = Vector2(472.0, 10.0)
	skip.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	skip.add_theme_color_override(&"font_color", Color(0.75, 0.75, 0.8))
	skip.add_theme_color_override(&"font_shadow_color", Color.BLACK)
	add_child(skip)


func _layer(tex: Texture2D, pos: Vector2) -> TextureRect:
	var r: TextureRect = TextureRect.new()
	r.texture = tex
	r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	r.position = pos
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	return r


func _process(delta: float) -> void:
	_t += delta
	var k: float = clampf(_t / LENGTH_SEC, 0.0, 1.0)
	_far.position.x = roundf(-k * 120.0)    # параллакс: дальнее ползёт медленно, ближнее быстрее
	_near.position.x = roundf(-k * 160.0)
	var walk: float = clampf(_t / 5.0, 0.0, 1.0)   # герой уходит по дороге вдаль и уменьшается
	_hero.position = Vector2(240.0, lerpf(HERO_FROM_Y, HERO_TO_Y, walk)).round()   # к воротам кладбища на горизонте
	_hero.scale = _hero_scale * lerpf(1.0, HERO_FAR_SCALE, walk)
	if walk >= 1.0 and not _arrived:
		_arrived = true
		_hero.play("idle")
	var starts: Array[float] = [1.2, 3.0, 4.8]
	for i: int in _lines.size():
		_lines[i].modulate.a = clampf((_t - starts[i]) * 2.0, 0.0, 1.0)
	if _t >= LENGTH_SEC:
		_leave()


func _input(event: InputEvent) -> void:
	if _t < 0.5:
		return
	if (event is InputEventKey or event is InputEventJoypadButton or event is InputEventMouseButton) and event.is_pressed():
		get_viewport().set_input_as_handled()
		_leave()


func _leave() -> void:
	if _leaving:
		return
	_leaving = true
	SceneFlow.from_arena = true
	SceneFlow.return_kind = &"win"
	SceneFlow.go(CASSETTES, Vector2.DOWN)
