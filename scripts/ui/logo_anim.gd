class_name LogoAnim
extends Control

const TEX: GDScript = preload("res://scripts/systems/tex.gd")
const DIR: String = "res://assets/hd/ui/logo/"
const LOGO_SIZE: Vector2 = Vector2(236.0, 84.0)
const DRIP_SLOTS: int = 5
const WAVE_SPEED: float = 2.4
const WAVE_LAG: float = 0.55
const RIBBON_SPEED: float = 14.0

var _time: float = 0.0
var _letters: Array[TextureRect] = []
var _flicker: Array[float] = []
var _sub: TextureRect = null
var _chroma: Array[TextureRect] = []
var _ribbon: Sprite2D = null
var _ribbon_x: float = 0.0
var _drips: Array[Dictionary] = []
var _glitch_left: float = 0.0
var _next_glitch: float = 2.5


func _ready() -> void:
	custom_minimum_size = LOGO_SIZE
	size = LOGO_SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_build_ribbon()
	_build_subtitle()
	_build_letters()
	_build_drips()


func _tex(name: String) -> Texture2D:
	return TEX.load_tex(DIR + name)


func _rect(texture: Texture2D, pos: Vector2) -> TextureRect:
	var rect: TextureRect = TextureRect.new()
	rect.texture = texture
	rect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.position = pos
	add_child(rect)
	return rect


func _build_ribbon() -> void:
	var texture: Texture2D = _tex("ribbon.png")
	if texture == null:
		return
	_ribbon = Sprite2D.new()
	_ribbon.texture = texture
	_ribbon.centered = false
	_ribbon.region_enabled = true
	_ribbon.region_rect = Rect2(0.0, 0.0, LOGO_SIZE.x, float(LogoLayout.RIBBON_H))
	_ribbon.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_ribbon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_ribbon.position = Vector2(0.0, float(LogoLayout.RIBBON_Y))
	add_child(_ribbon)


func _build_subtitle() -> void:
	var texture: Texture2D = _tex("subtitle.png")
	if texture == null:
		return
	var glow: CanvasItemMaterial = CanvasItemMaterial.new()
	glow.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	for tint: Color in [Color(0.0, 1.0, 1.0, 0.55), Color(1.0, 0.0, 0.4, 0.55)]:
		var ghost: TextureRect = _rect(texture, LogoLayout.SUBTITLE)
		ghost.modulate = tint
		ghost.material = glow
		ghost.visible = false
		_chroma.append(ghost)
	_sub = _rect(texture, LogoLayout.SUBTITLE)


func _build_letters() -> void:
	for info: Dictionary in LogoLayout.LETTERS:
		var texture: Texture2D = _tex(info["file"])
		if texture == null:
			continue
		_letters.append(_rect(texture, Vector2(float(info["x"]), float(info["y"]))))
		_flicker.append(0.0)


func _build_drips() -> void:
	var texture: Texture2D = _tex("drop.png")
	if texture == null:
		return
	for i: int in DRIP_SLOTS:
		var sprite: Sprite2D = Sprite2D.new()
		sprite.texture = texture
		sprite.centered = false
		sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		sprite.visible = false
		add_child(sprite)
		_drips.append({"sprite": sprite, "state": 0, "wait": randf_range(0.2, 2.5) + i * 0.4, "life": 0.0, "speed": 0.0, "origin": Vector2.ZERO})


func _process(delta: float) -> void:
	_time += delta
	_update_letters(delta)
	_update_ribbon(delta)
	_update_glitch(delta)
	_update_drips(delta)


func _update_letters(delta: float) -> void:
	for i: int in _letters.size():
		var base: Vector2 = Vector2(float(LogoLayout.LETTERS[i]["x"]), float(LogoLayout.LETTERS[i]["y"]))
		var bob: float = roundf(sin(_time * WAVE_SPEED - i * WAVE_LAG) * 1.6)
		var jolt: float = 0.0
		if _glitch_left > 0.0:
			jolt = float(randi_range(-2, 2))
		_letters[i].position = Vector2(base.x + jolt, base.y + bob)
		if _flicker[i] > 0.0:
			_flicker[i] -= delta
			_letters[i].modulate = Color(0.35, 0.35, 0.4, 1.0) if int(_flicker[i] * 30.0) % 2 == 0 else Color.WHITE
		else:
			_letters[i].modulate = Color.WHITE
			if randf() < 0.12 * delta:
				_flicker[i] = randf_range(0.12, 0.3)


func _update_ribbon(delta: float) -> void:
	if _ribbon == null:
		return
	_ribbon_x = fposmod(_ribbon_x + delta * RIBBON_SPEED, float(LogoLayout.RIBBON_W))
	_ribbon.region_rect = Rect2(floorf(_ribbon_x), 0.0, LOGO_SIZE.x, float(LogoLayout.RIBBON_H))


func _update_glitch(delta: float) -> void:
	if _sub == null:
		return
	if _glitch_left > 0.0:
		_glitch_left -= delta
		var shift: float = float(randi_range(-3, 3))
		_sub.position = LogoLayout.SUBTITLE + Vector2(shift, 0.0)
		_chroma[0].position = LogoLayout.SUBTITLE + Vector2(shift - 2.0, 0.0)
		_chroma[1].position = LogoLayout.SUBTITLE + Vector2(shift + 2.0, float(randi_range(-1, 1)))
		for ghost: TextureRect in _chroma:
			ghost.visible = true
		return
	_sub.position = LogoLayout.SUBTITLE
	for ghost: TextureRect in _chroma:
		ghost.visible = false
	_next_glitch -= delta
	if _next_glitch <= 0.0:
		_glitch_left = randf_range(0.12, 0.28)
		_next_glitch = randf_range(2.5, 6.0)


func _update_drips(delta: float) -> void:
	for slot: Dictionary in _drips:
		var sprite: Sprite2D = slot["sprite"]
		match int(slot["state"]):
			0:
				slot["wait"] = float(slot["wait"]) - delta
				if float(slot["wait"]) <= 0.0:
					var origin: Vector2 = LogoLayout.DRIPS[randi() % LogoLayout.DRIPS.size()]
					slot["origin"] = origin + Vector2(float(randi_range(-6, 6)), 0.0)
					slot["state"] = 1
					slot["life"] = 0.0
					sprite.visible = true
					sprite.modulate = Color.WHITE
			1:
				slot["life"] = float(slot["life"]) + delta
				var grow: float = clampf(float(slot["life"]) / 0.9, 0.0, 1.0)
				sprite.scale = Vector2(1.0, 0.25 + 0.75 * grow)
				sprite.position = (slot["origin"] as Vector2).round()
				if grow >= 1.0:
					slot["state"] = 2
					slot["speed"] = 8.0
			2:
				slot["speed"] = float(slot["speed"]) + 120.0 * delta
				var pos: Vector2 = slot["origin"]
				pos.y += float(slot["speed"]) * delta
				slot["origin"] = pos
				sprite.position = pos.round()
				sprite.modulate.a = clampf(1.0 - (pos.y - 50.0) / 30.0, 0.0, 1.0)
				if pos.y > LOGO_SIZE.y - 6.0 or sprite.modulate.a <= 0.0:
					sprite.visible = false
					slot["state"] = 0
					slot["wait"] = randf_range(0.4, 2.2)
