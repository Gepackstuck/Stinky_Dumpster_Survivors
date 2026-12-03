class_name XpPickup
extends Area2D
## Пиксель XP (слизь). Лежит, пока магнит игрока не позовёт; потом летит к игроку и подбирается.
## Создаётся через PoolManager; после add_child() нужно вызвать setup().

const TEX_PATH: String = "res://assets/sprites/xp_pixel.png"
const PIXEL_FRAMES: int = 2

var _value: int = 0
var _target: Node2D = null
var _speed: float = 0.0
var _phase: float = 0.0
var _k: float = 1.0   # масштаб текселя (детальный стиль)
var _arc_side: Vector2 = Vector2.ZERO
var _arc_left: float = 0.0
var _age: float = 0.0
var _delayed: bool = false
var _rush: bool = false
@onready var _sprite: Sprite2D = $Sprite2D


func _ready() -> void:
	add_to_group(&"pickups")
	_phase = randf() * TAU
	set_physics_process(false)
	if ArtStyle.has_hd(TEX_PATH):   # детальный стиль: светящийся сгусток, виден и во тьме
		_k = ArtStyle.apply(_sprite, TEX_PATH)
		_k *= Balance.XP_PICKUP_SCALE
		_sprite.scale = Vector2.ONE * _k
		var glow: CanvasItemMaterial = CanvasItemMaterial.new()
		glow.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
		_sprite.material = glow
		ArtStyle.add_halo(_sprite, Balance.XP_HALO_COLOR, Balance.XP_HALO_SIZE)
		get_node(^"FrameAnimator").set_process(false)


func _process(_delta: float) -> void:
	var t: float = Time.get_ticks_msec() * 0.001 * 4.0 + _phase
	_sprite.position.y = roundf(sin(t) * 1.5)
	if _sprite.hframes <= PIXEL_FRAMES:
		_sprite.scale.x = snappedf(0.65 + 0.35 * absf(cos(t * 0.8)), 0.1) * _k


func setup(at: Vector2, value: int) -> void:
	global_position = at
	reset_physics_interpolation()
	if _sprite.hframes > PIXEL_FRAMES:
		_sprite.frame = randi() % _sprite.hframes
	_value = value
	_target = null
	_speed = 0.0
	_arc_left = 0.0
	_delayed = false
	_rush = false
	set_physics_process(false)


func amount() -> int:
	return _value


func rush(target: Node2D) -> void:
	_rush = true
	attract(target)
	_speed = maxf(_speed, Balance.XP_RUSH_START_SPEED)
	_arc_left = 0.0


## Начать лететь к цели (вызывает магнит игрока). delay - для цепи в конце волны: пикапы летят очередью.
func attract(target: Node2D, delay: float = 0.0) -> void:
	if _target != null or target == null:
		return
	if delay > 0.0:
		if _delayed:
			return
		_delayed = true
		get_tree().create_timer(delay).timeout.connect(func() -> void:
			_delayed = false
			if is_instance_valid(self) and is_instance_valid(target):
				attract(target))
		return
	_target = target
	_speed = Balance.XP_PICKUP_START_SPEED
	_age = 0.0
	var to_target: Vector2 = target.global_position - global_position
	_arc_side = to_target.orthogonal().normalized() * (1.0 if randf() < 0.5 else -1.0)
	_arc_left = 1.0
	set_physics_process(true)


func _physics_process(delta: float) -> void:
	if not is_instance_valid(_target):
		_target = null
		set_physics_process(false)
		return
	_speed += (Balance.XP_RUSH_ACCELERATION if _rush else Balance.XP_PICKUP_ACCELERATION) * delta
	_age += delta
	_arc_left = maxf(_arc_left - delta * 2.6, 0.0)
	var to_target: Vector2 = _target.global_position - global_position
	var distance: float = to_target.length()
	if distance <= Balance.XP_COLLECT_DISTANCE:
		_collect()
		return
	var dir: Vector2 = to_target / distance
	var arc: Vector2 = _arc_side * _speed * Balance.PICKUP_ARC_STRENGTH * _arc_left
	var step: Vector2 = (dir * _speed + arc) * delta
	if step.length() > distance:
		step = step.normalized() * distance
	global_position += step


func _collect() -> void:
	_target = null
	set_physics_process(false)
	EventBus.xp_collected.emit(_value)
	PoolManager.release(self)
