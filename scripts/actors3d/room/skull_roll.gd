class_name SkullRoll
extends SubViewport

var _skulls: Dictionary = {}
var _level: int = -1
var _open: int = 0
var _zap: float = 0.0


func build(open: int) -> void:
	_open = open
	size = Vector2i(Balance.SKULL_VIEW)
	own_world_3d = true
	transparent_bg = true
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var camera: Camera3D = Camera3D.new()
	camera.fov = Balance.LAUNCH_FOV
	camera.position = Vector3(0.0, 0.0, Balance.SKULL_EYE)
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(camera)


func show_level(level: int) -> void:
	if level == _level:
		return
	_level = level
	_zap = 1.0
	for near: int in [level - 1, level, level + 1]:
		_summon(near)


func _summon(level: int) -> void:
	if level < 0 or level >= Balance.DANGER_LEVELS.size() or _skulls.has(level):
		return
	var made: DangerSkull = DangerSkull.create(level, level > _open)
	made.visible = false
	add_child(made)
	_skulls[level] = made


func _process(delta: float) -> void:
	_zap = maxf(_zap - delta / Balance.SKULL_ZAP_SEC, 0.0)
	var follow: float = 1.0 - exp(-delta * Balance.SKULL_SLIDE_SPEED)
	for key: int in _skulls:
		var skull: DangerSkull = _skulls[key]
		var off: int = key - _level
		var near: bool = absi(off) <= 1
		var place: Vector3 = Balance.SKULL_AT + Vector3(clampf(off, -1.5, 1.5) * Balance.SKULL_SIDE_X, 0.0, 0.0 if off == 0 else -Balance.SKULL_SIDE_BACK)
		var grown: float = Balance.SKULL_SIZES[key] * (1.0 if off == 0 else Balance.SKULL_SIDE_SCALE)
		if near and not skull.visible:
			skull.position = place
			skull.scale = Vector3.ONE * grown
		skull.visible = near
		skull.centre = off == 0
		skull.position = skull.position.lerp(place, follow)
		var pop: float = _zap * 0.35 if off == 0 else 0.0
		skull.scale = skull.scale.lerp(Vector3(1.0 + pop, 1.0 - pop, 1.0) * grown, follow)
