class_name ActorView
extends RefCounted

var id: StringName = &""
var page: Dictionary = {}
var stage: ActorStage = null
var sheet: Texture2D = null
var _drawn_sprite: Sprite2D = null
var _drawn_anim: String = ""
var _drawn_index: int = -1
var _last_anim: String = ""
var _last_record: Dictionary = {}


static func create(host: Node, actor_id: StringName, detail: float = 0.0) -> ActorView:
	var made: ActorView = ActorView.new()
	made.id = actor_id
	made.page = ActorBook.page(actor_id)
	if detail <= 0.0 and ActorBook.group_of(actor_id) in ActorBook.BAKED_GROUPS:
		made.sheet = load(ActorBook.sheet_path(actor_id))
	else:
		made.stage = ActorStage.from_page(actor_id, maxf(detail, 1.0))
		host.add_child(made.stage)
	return made


func has_anim(anim: String) -> bool:
	return page["anims"].has(anim)


func length_of(anim: String) -> float:
	return ActorBook.length_of(page, anim)


func show(sprite: Sprite2D, anim: String, share: float, yaw: float) -> void:
	if stage != null:
		var length: float = length_of(anim)
		stage.show_pose(anim, share * length, length, yaw)
		var texture: Texture2D = stage.get_texture()
		if sprite.texture != texture:
			sprite.texture = texture
			sprite.region_enabled = false
			sprite.offset = Vector2(stage.size) * 0.5 - stage.pivot
		return
	if anim != _last_anim:
		_last_anim = anim
		_last_record = page["anims"][anim]
	var record: Dictionary = _last_record
	var count: int = int(record["count"])
	var yaws: int = int(record["yaws"])
	var index: int = mini(int(share * count), count - 1)
	var frame_index: int = posmod(roundi(yaw / (360.0 / yaws)), yaws) * count + index
	if sprite == _drawn_sprite and anim == _drawn_anim and frame_index == _drawn_index and sprite.texture == sheet:
		return
	_drawn_sprite = sprite
	_drawn_anim = anim
	_drawn_index = frame_index
	var cut: Array = record["frames"][frame_index]
	var region: Rect2 = Rect2(cut[0], cut[1], cut[2], cut[3])
	if sprite.texture != sheet or sprite.region_rect != region:
		sprite.texture = sheet
		sprite.region_enabled = true
		sprite.region_rect = region
		sprite.offset = Vector2(region.size.x * 0.5 - cut[4], region.size.y * 0.5 - cut[5])


func free_stage() -> void:
	if stage != null:
		stage.queue_free()
		stage = null
