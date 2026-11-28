class_name MenuShowcase
extends Control

const TEX: GDScript = preload("res://scripts/systems/tex.gd")
const LOGO_PATH: String = "res://assets/hd/ui/logo.png"
const GROUND: Texture2D = preload("res://assets/sprites/ground_tile.png")
const HERO_SCALE: float = 1.3
const ENEMY_SCALE: float = 1.4
const BOSS_SCALE: float = 0.55
const BOSS_CHANCE: float = 0.06
const ENEMY_CHANCE: float = 0.26
const GROUND_H: float = 20.0

var _sprite: Sprite2D = null
var _row: int = 0
var _frames: int = 1
var _fps: float = 10.0
var _time: float = 0.0
var _hframes: int = 1


func setup(rect: Rect2) -> void:
	position = rect.position
	size = rect.size
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var frame: Panel = Panel.new()
	frame.add_theme_stylebox_override(&"panel", OsdStyle.box(OsdStyle.BG_DARK, OsdStyle.LINE, 2))
	frame.size = size
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(frame)
	var logo: Texture2D = TEX.load_tex(LOGO_PATH)
	if logo != null:
		var logo_rect: TextureRect = TextureRect.new()
		logo_rect.texture = logo
		logo_rect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		logo_rect.position = Vector2(roundf((size.x - logo.get_width()) * 0.5), 8.0)
		logo_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(logo_rect)
	var ground_y: float = size.y - 8.0
	var ground: TextureRect = TextureRect.new()
	ground.texture = GROUND
	ground.stretch_mode = TextureRect.STRETCH_TILE
	ground.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	ground.modulate = Color(0.5, 0.45, 0.4)
	ground.position = Vector2(4.0, ground_y - GROUND_H + 6.0)
	ground.size = Vector2(size.x - 8.0, GROUND_H)
	ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ground)
	_spawn(ground_y)


func _pick() -> Dictionary:
	var roll: float = randf()
	if roll < BOSS_CHANCE:
		var pool: Array[StringName] = []
		pool.append_array(Balance.FINAL_BOSS_POOL)
		pool.append_array(Balance.ELITE_POOL)
		return {"path": "res://assets/sprites/enemy_%s.png" % pool[randi() % pool.size()], "kind": &"boss"}
	if roll < BOSS_CHANCE + ENEMY_CHANCE:
		var ids: Array[StringName] = []
		for id: StringName in Balance.ENEMIES:
			if not String(id).begins_with("boss_") and id != &"trash_bin":
				ids.append(id)
		return {"path": "res://assets/sprites/enemy_%s.png" % ids[randi() % ids.size()], "kind": &"enemy"}
	var heroes: Array[StringName] = Balance.CHARACTER_ORDER
	return {"path": "res://assets/sprites/player_%s.png" % heroes[randi() % heroes.size()], "kind": &"hero"}


func _spawn(ground_y: float) -> void:
	var pick: Dictionary = _pick()
	var path: String = pick["path"]
	var kind: StringName = pick["kind"]
	var info: Dictionary = ArtStyle.info(path)
	if info.is_empty():
		return
	_sprite = Sprite2D.new()
	ArtStyle.apply(_sprite, path)
	var k: float = HERO_SCALE
	if kind == &"enemy":
		k = ENEMY_SCALE
	elif kind == &"boss":
		k = BOSS_SCALE
	var texel: float = float(info.get("scale", 1.0))
	var foot_px: float = float(info.get("foot", 20.0)) / maxf(texel, 0.0001)
	_sprite.scale = Vector2.ONE * k
	_sprite.position = Vector2(size.x * 0.5, ground_y - foot_px * k)
	var rows: Dictionary = info.get("rows", {})
	var row_name: String = "idle_front" if kind == &"hero" else "walk"
	if not rows.has(row_name):
		row_name = String(rows.keys()[0])
	_row = int(rows[row_name][0])
	_frames = int(rows[row_name][1])
	_fps = float(info.get("fps", 10)) * 0.6
	_hframes = int(info.get("h", 1))
	add_child(_sprite)


func _process(delta: float) -> void:
	if _sprite == null:
		return
	_time += delta
	var col: int = int(_time * _fps) % maxi(_frames, 1)
	_sprite.frame = _row * _hframes + col
