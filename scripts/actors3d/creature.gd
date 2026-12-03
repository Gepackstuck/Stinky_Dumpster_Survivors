extends "res://scripts/actors3d/rig.gd"

var _body: Node3D
var _pool: MeshInstance3D
var _pool_color: Color = Color(0.42, 0.02, 0.06)
var _pool_width: float = 0.5
var _rest: Vector3 = Vector3.ZERO


func build() -> void:
	prepare()
	_body = joint(self, _rest)
	_dress()
	_pool = tube(self, _pool_color, Vector3(0.0, 0.006, 0.0), _pool_width, _pool_width * 1.05, 0.012, {}, Vector3.ZERO, 1)


func pose(anim: String, time: float, length: float) -> void:
	var t: float = time / length
	_body.position = _rest
	_body.rotation = Vector3.ZERO
	_body.scale = Vector3.ONE
	_pool.visible = false
	flash(0.0)
	_reset(anim, t, time)
	_act(anim, t, time)


func _dress() -> void:
	pass


func _reset(_anim: String, _t: float, _time: float) -> void:
	pass


func _act(_anim: String, _t: float, _time: float) -> void:
	pass


func knock(t: float) -> float:
	var hit: float = 1.0 - ease_out(t)
	flash(1.0 if t < 0.12 or (t > 0.24 and t < 0.31) else 0.0)
	_body.position = _rest + Vector3(sin(t * 60.0) * 0.07 * hit, 0.0, -0.3 * hit)
	_body.rotation = Vector3(-0.45 * hit, sin(t * 26.0) * 0.25 * hit, sin(t * 33.0) * 0.18 * hit)
	_body.scale = Vector3(1.0 + 0.18 * hit, 1.0 - 0.2 * hit, 1.0)
	return hit


func spill(time: float, from: float, at: Vector3 = Vector3.ZERO) -> void:
	var grown: float = ease_out((time - from) / 1.0)
	_pool.visible = grown > 0.0
	_pool.scale = Vector3(grown * 1.2, 1.0, grown)
	_pool.position = at + Vector3(0.0, 0.006, 0.0)


static func lunge(t: float, strike: float = 0.45) -> Vector2:
	var wind: float = ease_out(t / strike) * (1.0 - gate(strike, t))
	var hit: float = sin(clampf((t - strike) / (1.0 - strike), 0.0, 1.0) * PI)
	return Vector2(wind, hit)
