class_name MenuShowcase
extends Control

const HEIGHTS: Dictionary = {&"hero": 66.0, &"enemy": 54.0, &"boss": 88.0}
const GROUND: Texture2D = preload("res://assets/sprites/ground_tile.png")
const BOSS_CHANCE: float = 0.06
const ENEMY_CHANCE: float = 0.26
const GROUND_H: float = 20.0



func setup(rect: Rect2) -> void:
	position = rect.position
	size = rect.size
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var frame: Panel = Panel.new()
	frame.add_theme_stylebox_override(&"panel", OsdStyle.box(OsdStyle.BG_DARK, OsdStyle.LINE, 2))
	frame.size = size
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(frame)
	var logo: LogoAnim = LogoAnim.new()
	logo.position = Vector2(roundf((size.x - LogoAnim.LOGO_SIZE.x) * 0.5), 8.0)
	add_child(logo)
	var ground_y: float = size.y - 14.0
	var ground: TextureRect = TextureRect.new()
	ground.texture = GROUND
	ground.stretch_mode = TextureRect.STRETCH_TILE
	ground.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	ground.modulate = Color(0.5, 0.45, 0.4)
	ground.position = Vector2(4.0, size.y - 4.0 - GROUND_H)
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
	var kind: StringName = pick["kind"]
	var id: StringName = StringName(String(pick["path"]).get_file().get_basename().trim_prefix("player_").trim_prefix("enemy_"))
	var height: float = HEIGHTS[kind]
	var actor: ActorPortrait = ActorPortrait.create(id, height, true, size.x - 16.0)
	if actor == null:
		return
	actor.position = Vector2(size.x * 0.5, ground_y)
	if kind != &"hero":
		actor.play("walk")
	add_child(actor)
