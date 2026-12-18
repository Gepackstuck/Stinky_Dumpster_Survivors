class_name TiltActors
extends Node

const GROUPS: Array[StringName] = [&"enemies", &"neutrals"]

var _player: Node2D
var _view: TiltView = null
var _hero: ActorBody = null
var _bodies: Dictionary[int, ActorBody] = {}
var _expired: Array[int] = []
var _shoe_parts: Array[Node] = []


func setup(player: Node2D, view: TiltView = null) -> void:
	process_priority = 95
	_player = player
	_view = view
	_request_sheets()
	if player is PlayerController:
		_hero = ActorBody.new()
		_hero.setup(self, player)
		var controller: PlayerController = player
		controller.cued.connect(_hero.cue)
		EventBus.player_died.connect(_hero.fall)
		EventBus.items_changed.connect(_hero.dress_items)
		EventBus.items_changed.connect(_refresh_parts)
		EventBus.run_started.connect(_hero.dress_items)
		EventBus.run_started.connect(_refresh_parts)
		_refresh_parts()


func _refresh_parts() -> void:
	_shoe_parts.clear()
	for part: Node in _player.find_children("*", "Sprite2D", true, false):
		if part.get_parent() is HeroShoes:
			_shoe_parts.append(part)


func set_paused(frozen: bool) -> void:
	if _hero != null:
		_hero.set_frozen(frozen)
	for id: int in _bodies:
		var body: ActorBody = _bodies[id]
		body.set_frozen(frozen)


func drop_hero() -> void:
	if _hero == null:
		return
	var hero: ActorBody = _hero
	hero.lift = Balance.ARRIVE_DROP
	var fall: Tween = create_tween()
	fall.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	AudioManager.play_sfx(&"tape_load", 0.0)
	fall.tween_property(hero, "lift", 0.0, Balance.ARRIVE_DROP_SEC).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	fall.tween_callback(func() -> void:
		if not is_instance_valid(_player):
			return
		HitFx.dust(get_tree(), _player.global_position, 14, true)
		EventBus.shake_requested.emit(Balance.SHAKE_BOSS_SLAM))


func _process(delta: float) -> void:
	var turn_k: float = 1.0 - exp(-Balance.ACTOR_TURN_SPEED * delta)
	if _hero != null and is_instance_valid(_player):
		_hero.step(delta, _player, turn_k)
		for part: Node in _shoe_parts:
			if is_instance_valid(part):
				var sprite: Sprite2D = part
				_hero.hide_part(sprite)
	for group: StringName in GROUPS:
		for node: Node in get_tree().get_nodes_in_group(group):
			if not node is EnemyBase:
				continue
			var id: int = node.get_instance_id()
			if not _bodies.has(id):
				var body: ActorBody = ActorBody.new()
				body.setup(self, node)
				_bodies[id] = body
			var enemy: EnemyBase = node
			if not enemy.is_alive() or not enemy.visible:
				continue
			if _view != null and not _view.in_view(enemy.global_position, Balance.TILT_OFFSCREEN_MARGIN):
				continue
			_bodies[id].step(delta, _player, turn_k)
	for node: Node in get_tree().get_nodes_in_group(ActorBody.COMPANIONS):
		var id: int = node.get_instance_id()
		if not _bodies.has(id):
			var body: ActorBody = ActorBody.new()
			body.setup(self, node)
			_bodies[id] = body
		var companion: Node2D = node
		if not companion.visible:
			continue
		if _view != null and not _view.in_view(companion.global_position, Balance.TILT_OFFSCREEN_MARGIN):
			continue
		_bodies[id].step(delta, _player, turn_k)
	for id: int in _bodies:
		if not is_instance_valid(_bodies[id].node):
			_expired.append(id)
	for id: int in _expired:
		_bodies[id].drop()
		_bodies.erase(id)
	_expired.clear()


func _request_sheets() -> void:
	for key: String in ActorBook.all():
		if ActorBook.group_of(key) in ActorBook.BAKED_GROUPS:
			ResourceLoader.load_threaded_request(ActorBook.sheet_path(key))
