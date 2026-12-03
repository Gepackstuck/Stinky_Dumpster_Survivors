class_name ActorPortrait
extends Sprite2D

const BOSS_SKIPPED: Array[String] = ["walk", "idle", "hurt", "death", "dash"]

var yaw: float = Balance.ACTOR_REST_YAW
var keep_alive: bool = false
var running: bool = true
var _view: ActorView
var _detail: float = 1.0
var _calm: String = "idle"
var _anim: String = "idle"
var _time: float = 0.0
var _acts: Array[String] = []


static func create(id: StringName, height: float, live: bool = true, width: float = 0.0) -> ActorPortrait:
	if not ActorBook.has(id):
		return null
	var made: ActorPortrait = ActorPortrait.new()
	made.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	made.process_mode = Node.PROCESS_MODE_ALWAYS
	made._view = ActorView.create(made, id, Balance.ACTOR_PORTRAIT_DETAIL if live else 0.0)
	made._detail = Balance.ACTOR_PORTRAIT_DETAIL if made._view.stage != null else 1.0
	var box: Array = made._view.page["box"]
	var fit: float = height / float(box[3])
	if width > 0.0:
		fit = minf(fit, width / float(box[2]))
	made.scale = Vector2.ONE * fit / made._detail
	made.play("idle" if made._view.has_anim("idle") else "walk")
	for anim: String in made._view.page["anims"]:
		if not anim in BOSS_SKIPPED:
			made._acts.append(anim)
	return made


func play(anim: String) -> void:
	if not _view.has_anim(anim):
		return
	_calm = anim
	_anim = anim
	_time = 0.0
	_view.show(self, anim, 0.0, yaw)


func stay() -> void:
	_acts.clear()


func freeze() -> void:
	running = false
	if _view.stage != null:
		_view.stage.render_target_update_mode = SubViewport.UPDATE_ONCE


func resume() -> void:
	running = true
	if _view.stage != null:
		_view.stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS


func crop() -> AtlasTexture:
	var box: Array = _view.page["box"]
	var cut: AtlasTexture = AtlasTexture.new()
	cut.atlas = _view.stage.get_texture()
	cut.region = Rect2(_view.stage.pivot + Vector2(box[0], box[1]) * _detail, Vector2(box[2], box[3]) * _detail).grow(Balance.ACTOR_PORTRAIT_MARGIN)
	return cut


func _process(delta: float) -> void:
	var shown: bool = keep_alive or is_visible_in_tree()
	if _view.stage != null and _view.stage.render_target_update_mode != SubViewport.UPDATE_ONCE:
		_view.stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS if shown and running else SubViewport.UPDATE_DISABLED
	if not shown or not running:
		return
	var length: float = _view.length_of(_anim)
	_time += delta
	if _time >= length:
		_time = fmod(_time, length)
		if _anim == _calm and not _acts.is_empty() and randf() < Balance.ACTOR_PORTRAIT_ACT_CHANCE:
			_anim = _acts.pick_random()
			_time = 0.0
		else:
			_anim = _calm
		length = _view.length_of(_anim)
	_view.show(self, _anim, _time / length, yaw)
