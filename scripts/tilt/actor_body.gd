class_name ActorBody
extends RefCounted

const SKIP: StringName = &"tilt_skip"
const BODY: StringName = &"tilt_body"
const FOOT: StringName = &"tilt_foot"
const COMPANIONS: StringName = &"actor_companions"

var node: Node2D
var view: ActorView = null
var proxy: Sprite2D = null
var _wardrobe: ActorWardrobe = null
var _held: HeldModels = null
var _host: Node
var _source: Sprite2D
var _enemy: EnemyBase = null
var _is_hero_node: bool = false
var _boss_rows: Array = []
var _anims: Dictionary = {}
var _inv_nominal: float = 1.0
var _world_size: float = 1.0
var _foot: float = 0.0
var _anim_len: float = 1.0
var _turn_k: float = 0.0
var _yaw: float = 0.0
var _anim: String = ""
var _share: float = 0.0
var _span: float = 1.0
var _clock: float = 0.0
var _cue: String = ""
var _cue_time: float = 0.0
var _cue_span: float = 1.0
var _row: int = -1
var lift: float = 0.0
var _rest: float = 0.0
var _gesture_in: float = 0.0
var _was: Vector2 = Vector2.ZERO


func setup(host: Node, owner_node: Node2D) -> void:
	_host = host
	node = owner_node
	_source = node.get_node(^"Sprite2D")
	_source.set_meta(SKIP, true)
	proxy = Sprite2D.new()
	proxy.name = "ActorSprite"
	proxy.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	node.set_meta(BODY, proxy)
	node.add_child(proxy)
	_yaw = Balance.ACTOR_REST_YAW
	_clock = randf() * 4.0
	_gesture_in = randf_range(HeroIdle.ACT_MIN_SEC, HeroIdle.ACT_MAX_SEC)
	if node is EnemyBase:
		var enemy: EnemyBase = node
		_enemy = enemy
		enemy.cued.connect(_on_cued)
		enemy.fell.connect(_on_fell)
	elif node is PlayerController:
		_is_hero_node = true
	elif node.is_in_group(COMPANIONS):
		_was = node.global_position
		node.connect(&"cued", _on_cued)


func step(delta: float, player: Node2D, turn_k: float = 0.0) -> void:
	_turn_k = turn_k if turn_k > 0.0 else 1.0 - exp(-Balance.ACTOR_TURN_SPEED * delta)
	var wanted: StringName = _id()
	if view == null or view.id != wanted:
		_dress(wanted)
	if view == null:
		return
	_clock += delta
	if _enemy != null:
		_step_enemy(delta, player)
	elif _is_hero_node:
		_step_hero(delta)
	else:
		_step_companion(delta)
	_follow()
	if _held != null:
		_held.sync(delta, node, proxy.position.y - _source.position.y, _cue != "death")
	view.show(proxy, _anim, _share, _yaw)


func hide_part(part: CanvasItem) -> void:
	if not part.has_meta(SKIP):
		part.set_meta(SKIP, true)


func drop() -> void:
	if view != null:
		view.free_stage()


func set_frozen(frozen: bool) -> void:
	if view != null and view.stage != null:
		view.stage.render_target_update_mode = SubViewport.UPDATE_DISABLED if frozen else SubViewport.UPDATE_ALWAYS


func _id() -> StringName:
	if _enemy != null:
		return _enemy.enemy_id
	if _is_hero_node:
		return GameState.character
	return node.call(&"actor_id")


func _dress(wanted: StringName) -> void:
	if view != null:
		view.free_stage()
	view = ActorView.create(_host, wanted) if ActorBook.has(wanted) else null
	_wardrobe = null
	_held = null
	_boss_rows = []
	_anims = {}
	if view != null:
		var page: Dictionary = view.page
		_anims = page["anims"]
		_inv_nominal = 1.0 / float(page["nominal"])
		_world_size = float(page["world"])
		_foot = float(page["foot"])
		_boss_rows = Balance.ACTOR_BOSS_ROWS.get(wanted, [])
		if _is_hero_node:
			_wardrobe = ActorWardrobe.new(view.stage.actor)
			_held = HeldModels.new(view.stage, view.page)
			dress_items()
	_cue = ""
	_row = -1
	_anim = ""
	_anim_len = 1.0


func _follow() -> void:
	var ratio: Vector2 = _source.scale.abs() * _inv_nominal
	var size: Vector2 = ratio * _world_size
	var place: Vector2 = Vector2(0.0, _foot * ratio.y) + _source.position - Vector2(0.0, lift)
	if _enemy == null and not _is_hero_node:
		proxy.set_meta(FOOT, _foot * ratio.y)
		proxy.modulate = _source.modulate
	if proxy.scale != size:
		proxy.scale = size
	if proxy.position != place:
		proxy.position = place
	if proxy.visible != _source.visible:
		proxy.visible = _source.visible
	if proxy.self_modulate != _source.self_modulate:
		proxy.self_modulate = _source.self_modulate
	if proxy.material != _source.material:
		proxy.material = _source.material
		for parameter: StringName in [&"hue_shift", &"sat_mul", &"val_mul"]:
			proxy.set_instance_shader_parameter(parameter, _source.get_instance_shader_parameter(parameter))


func _face(direction: Vector2) -> void:
	if direction == Vector2.ZERO:
		return
	var goal: float = rad_to_deg(atan2(direction.x, direction.y))
	_yaw += wrapf(goal - _yaw, -180.0, 180.0) * _turn_k


func _loop(anim: String, delta: float, speed: float = 1.0) -> void:
	if anim != _anim:
		_anim = anim
		_anim_len = maxf(view.length_of(anim), 0.001)
		_share = fmod(_clock / _anim_len, 1.0)
		return
	_share = fmod(_share + delta * speed / _anim_len, 1.0)


func _once(anim: String, span: float, delta: float) -> void:
	if anim != _anim:
		_anim = anim
		_share = 0.0
		_span = span
		return
	_share = minf(_share + delta / maxf(_span, 0.05), Balance.ACTOR_LAST_SHARE)


func _step_enemy(delta: float, player: Node2D) -> void:
	var enemy: EnemyBase = _enemy
	var speed_now: float = enemy.velocity.length()
	var moving: bool = speed_now > Balance.ACTOR_WALK_SPEED
	var action: String = enemy.actor_action()
	if not _boss_rows.is_empty():
		var rows: Array = _boss_rows
		var row: int = enemy.anim_row()
		var cast: String = rows[clampi(row, 0, rows.size() - 1)]
		if cast != "walk" and cast != "rage":
			if row != _row:
				_anim = ""
			action = cast
		elif action == "":
			action = cast
		_row = row
	var aim: Vector2 = enemy.velocity if moving else Vector2.ZERO
	if (not moving or _cue != "" or action != "") and is_instance_valid(player) and not action in Balance.ACTOR_HEADING_ACTIONS:
		aim = player.global_position - enemy.global_position
	_face(aim)
	if action != "" and _anims.has(action):
		_cue = ""
		if action in Balance.ACTOR_LOOP_ACTIONS:
			_loop(action, delta)
		else:
			_once(action, enemy.action_seconds(view.length_of(action)), delta)
		return
	if _cue != "":
		_cue_time += delta
		if _cue_time < _cue_span:
			_once(_cue, _cue_span, delta)
			return
		_cue = ""
	var calm: String = "walk" if moving or not _anims.has("idle") else "idle"
	if not _anims.has(calm):
		calm = "idle"
	_loop(calm, delta, clampf(speed_now / Balance.ACTOR_WALK_PACE, 0.7, 1.7) if calm == "walk" else 1.0)


func _step_hero(delta: float) -> void:
	var hero: PlayerController = node
	var moving: bool = hero.velocity.length() > Balance.ACTOR_WALK_SPEED
	if moving:
		_face(hero.velocity)
		_rest = 0.0
		if _cue != "hurt":
			_cue = ""
	if _cue != "":
		_cue_time += delta
		if _cue_time < _cue_span or _cue == "death":
			if _cue != "hurt":
				_face(Vector2.from_angle(deg_to_rad(90.0 - Balance.ACTOR_REST_YAW)))
			_once(_cue, _cue_span, delta)
			return
		_cue = ""
	if hero.is_dashing():
		_once("dash", Balance.ACTOR_DASH_SEC, delta)
		return
	if moving:
		_loop("walk", delta, clampf(hero.velocity.length() / Balance.PLAYER_MOVE_SPEED, Balance.ACTOR_HERO_PACE.x, Balance.ACTOR_HERO_PACE.y) * Balance.ACTOR_HERO_STRIDE)
		return
	_loop("idle", delta)
	_rest += delta
	if _rest < _gesture_in:
		return
	_rest = 0.0
	_gesture_in = randf_range(HeroIdle.ACT_MIN_SEC, HeroIdle.ACT_MAX_SEC)
	var gestures: Array = _anims.keys().filter(func(anim: String) -> bool: return not anim in Balance.ACTOR_HERO_BASE)
	if not gestures.is_empty():
		var chosen: String = gestures.pick_random()
		_start(chosen, view.length_of(chosen))


func _step_companion(delta: float) -> void:
	var moved: Vector2 = node.global_position - _was
	_was = node.global_position
	var aim: Vector2 = node.call(&"actor_aim")
	if aim == Vector2.ZERO and moved.length() > Balance.ACTOR_COMPANION_STEP:
		aim = moved
	_face(aim)
	if _cue != "":
		_cue_time += delta
		if _cue_time < _cue_span:
			_once(_cue, _cue_span, delta)
			return
		_cue = ""
	var calm: String = node.call(&"actor_calm")
	_loop(calm if _anims.has(calm) else "idle", delta)


func dress_items() -> void:
	if _wardrobe != null and view != null:
		var chosen: Array[StringName] = ActorWardrobe.chosen()
		_wardrobe.wear(chosen[0], chosen[1])


func cue(anim: String) -> void:
	_on_cued(anim)


func fall() -> void:
	if view == null or not view.has_anim("death"):
		return
	_cue = "death"
	_cue_time = 0.0
	_cue_span = view.length_of("death")


func _start(anim: String, span: float) -> void:
	_cue = anim
	_cue_time = 0.0
	_cue_span = span
	_anim = anim
	_span = span
	_share = 0.0


func _on_cued(anim: StringName) -> void:
	var name: String = anim
	if view == null or not view.has_anim(name):
		return
	if name == "hurt":
		if _cue != "" or (node is EnemyBase and Balance.ACTOR_BOSS_ROWS.has(view.id)):
			return
		_start(name, Balance.ACTOR_HURT_SEC)
		return
	_start(name, Balance.ACTOR_CUE_SEC.get(name, view.length_of(name)))


func _on_fell(push: Vector2) -> void:
	if view == null or not view.has_anim("death"):
		return
	ActorCorpse.spawn(node.get_parent(), proxy, node.global_position, view, _yaw, push)
	view = null
	proxy.texture = null
