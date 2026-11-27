class_name HeroIdle
extends Node

const ACT_MIN_SEC: float = 2.0
const ACT_MAX_SEC: float = 4.5

var _animator: FrameAnimatorComponent = null
var _rows: Dictionary = {}
var _still: float = 0.0
var _next_act: float = 0.0


func setup(animator: FrameAnimatorComponent, rows: Dictionary) -> void:
	_animator = animator
	_rows = rows
	_next_act = randf_range(ACT_MIN_SEC, ACT_MAX_SEC)


func supported() -> bool:
	return _animator != null and _rows.has("idle_side")


func interrupt() -> void:
	_still = 0.0
	if _animator != null:
		_animator.cancel_once()


func tick(delta: float, moving: bool, view: StringName) -> void:
	if not supported():
		return
	_animator.active = true
	if moving:
		interrupt()
		_use_row(String(view))
		return
	if _animator.is_playing_once():
		return
	_use_row("idle_" + String(view))
	_still += delta
	if _still < _next_act:
		return
	_still = 0.0
	_next_act = randf_range(ACT_MIN_SEC, ACT_MAX_SEC)
	var prefix: String = "act_%s_" % String(view)
	var acts: Array[String] = []
	for key: String in _rows:
		if key.begins_with(prefix):
			acts.append(key)
	if acts.is_empty():
		return
	var info: Array = _rows[acts.pick_random()]
	_animator.play_once(int(info[0]), int(info[1]))


func _use_row(name: String) -> void:
	var info: Array = _rows.get(name, [])
	if info.is_empty():
		return
	_animator.row = int(info[0])
	_animator.row_frames = int(info[1])
