class_name EnemyProjectile
extends Area2D
## Снаряд врага/босса: бьёт игрока (HurtboxComponent) или, если задан landing_hazard,
## долетает до точки и оставляет там зону урона. Берётся из PoolManager.

const ORB: Texture2D = preload("res://assets/hd/sprites/shot_orb.png")

@onready var _sprite: Sprite2D = $Sprite2D

var _letter: Sprite2D = Sprite2D.new()
var _size: float = 1.0
var _pulse: float = 0.0

var _direction: Vector2 = Vector2.ZERO
var _speed: float = 0.0
var _damage: float = 0.0
var _life_left: float = 0.0
var _spin: float = 0.0
var _landing_hazard: PackedScene = null
var _active: bool = false
var _ricochet: bool = false
var _bounces_left: int = 0
var source_id: StringName = &""


const GROUP: StringName = &"enemy_shots"


func _ready() -> void:
	add_to_group(GROUP)
	if ArtStyle.is_hd():
		ArtStyle.add_halo(_sprite, Balance.ENEMY_SHOT_HALO, Balance.ENEMY_SHOT_HALO_SIZE)
	_letter.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_letter.z_index = 1
	_sprite.add_child(_letter)
	for part: Sprite2D in [_sprite, _letter]:
		part.set_meta(TiltMirror.TOP, true)
		part.set_meta(TiltMirror.BRIGHT, true)
	area_entered.connect(_on_area_entered)


func launch(from: Vector2, direction: Vector2, damage: float, speed: float, lifetime_sec: float,
		texture: Texture2D, spin_rad: float = 0.0, landing_hazard: PackedScene = null) -> void:
	global_position = from
	reset_physics_interpolation()
	_direction = direction
	_damage = damage
	_speed = speed
	_life_left = lifetime_sec
	_spin = spin_rad
	_landing_hazard = landing_hazard
	_ricochet = landing_hazard == null
	_bounces_left = Balance.ENEMY_SHOT_BOUNCES
	_wear(texture)
	rotation = 0.0
	_active = true
	set_physics_process(true)
	_drop_oldest()


func _physics_process(delta: float) -> void:
	if not _active:
		return
	global_position += _direction * _speed * delta
	rotation += _spin * delta
	_pulse += delta
	_sprite.scale = Vector2.ONE * _size * (1.0 + Balance.ENEMY_SHOT_PULSE * sin(_pulse * TAU * Balance.ENEMY_SHOT_PULSE_HZ))
	if _ricochet:
		_bounce_off_walls()
		return
	_life_left -= delta
	if _life_left <= 0.0:
		_finish(true)


func _wear(texture: Texture2D) -> void:
	var lettered: bool = texture.resource_path.get_file().begins_with(Balance.ENEMY_SHOT_LETTER_PREFIX)
	_size = Balance.ENEMY_SHOT_LETTER_ORB if lettered else 1.0
	_pulse = 0.0
	_sprite.texture = ORB
	_sprite.scale = Vector2.ONE * _size
	_letter.visible = lettered
	_letter.texture = texture if lettered else null
	_letter.scale = Vector2.ONE / _size


func _bounce_off_walls() -> void:
	var edge: float = Balance.ARENA_SIZE
	var hit_x: bool = (global_position.x < 0.0 and _direction.x < 0.0) or (global_position.x > edge and _direction.x > 0.0)
	var hit_y: bool = (global_position.y < 0.0 and _direction.y < 0.0) or (global_position.y > edge and _direction.y > 0.0)
	if not hit_x and not hit_y:
		return
	if _bounces_left <= 0:
		_finish(false)
		return
	_bounces_left -= 1
	if hit_x:
		_direction.x = -_direction.x
	if hit_y:
		_direction.y = -_direction.y
	global_position = global_position.clamp(Vector2.ZERO, Vector2(edge, edge))
	HitFx.burst(get_tree(), global_position, Balance.ENEMY_SHOT_BOUNCE_COLOR, Balance.ENEMY_SHOT_BOUNCE_SPARKS, 50.0, 2.0, 0.25, true)


func _drop_oldest() -> void:
	var flying: Array = get_tree().get_nodes_in_group(GROUP).reduce(func(found: Array, node: Node) -> Array:
		var shot: EnemyProjectile = node as EnemyProjectile
		if shot != self and shot._active:
			found.append(shot)
		return found
	, [])
	for i: int in flying.size() + 1 - Balance.ENEMY_SHOT_MAX:
		var oldest: EnemyProjectile = flying[i]
		oldest._finish(false)


func _on_area_entered(area: Area2D) -> void:
	if not _active or _damage <= 0.0:
		return
	if area is HurtboxComponent:
		if (area as HurtboxComponent).receive_hit(_damage):
			GameState.last_damage_source = source_id
		_finish(false)


func _finish(landed: bool) -> void:
	_active = false
	set_physics_process(false)
	if landed and _landing_hazard != null:
		_spawn_hazard.call_deferred(_landing_hazard, global_position, source_id)
	PoolManager.release(self)


static func _spawn_hazard(scene: PackedScene, at: Vector2, source: StringName = &"") -> void:
	var tree: SceneTree = Engine.get_main_loop() as SceneTree
	if tree == null or tree.current_scene == null:
		return
	var hazard: TimedHazard = scene.instantiate() as TimedHazard
	tree.current_scene.add_child(hazard)
	hazard.source_id = source
	hazard.setup(at, Balance.MINION_PUDDLE_RADIUS, Balance.MINION_PUDDLE_DAMAGE, Balance.MINION_PUDDLE_LIFETIME_SEC)
