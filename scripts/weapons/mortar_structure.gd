extends SlipperWeapon
## Тележка-миномёт: стоит на месте и навесом закидывает врагов банками (удар по площади, далеко).

var _sprite: Sprite2D = null
var _look: Vector2 = Vector2.ZERO
var _flash: float = 0.0


signal cued(anim: StringName)


func actor_id() -> StringName:
	return &"structure_mortar"


func actor_calm() -> String:
	return "idle"


func actor_aim() -> Vector2:
	return _look


func _ready() -> void:
	weapon_id = &"cart_mortar"
	super._ready()
	_sprite = Sprite2D.new()
	_sprite.texture = TEX.load_tex("res://assets/sprites/structure_mortar.png")
	_sprite.hframes = 4
	_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_sprite.position = Vector2(0.0, -4.0)
	_sprite.name = "Sprite2D"
	add_child(_sprite)
	add_to_group(ActorBody.COMPANIONS)


func _physics_process(delta: float) -> void:
	super._physics_process(delta)
	_flash = maxf(_flash - delta * 4.0, 0.0)
	if _flash > 0.6:
		_sprite.frame = 2
	elif _flash > 0.0:
		_sprite.frame = 3
	else:
		_sprite.frame = int(Time.get_ticks_msec() * 0.002) % 2


func _fire(target: Node2D) -> void:
	_flash = 1.0
	_look = global_position.direction_to(target.global_position)
	cued.emit(&"attack")
	super._fire(target)
