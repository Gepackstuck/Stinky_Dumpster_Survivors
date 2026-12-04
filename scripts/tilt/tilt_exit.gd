class_name TiltExit
extends Node3D

const VICTORY: String = "res://scenes/ui/victory.tscn"
const CASSETTES: String = "res://scenes/ui/cassette_select.tscn"

static var frames: Array[Texture2D] = []

var thicket: TiltThicket = null
var beyond: Array[Node3D] = []
var player: PlayerController = null
var gate: Vector2 = Vector2.ZERO

var _time: float = 0.0
var _shot_left: float = 0.0
var _eyes: TiltEyes = TiltEyes.new()
var _stepped: int = 0
var _done: bool = false
var _taking: bool = false


static func screen_rect(window: Vector2) -> Rect2:
	var aspect: float = maxf(window.aspect(), Balance.SAFE_BASE_SIZE.aspect())
	var fitted: Vector2 = Vector2(minf(window.x, window.y * aspect), minf(window.y, window.x / aspect))
	var scale: float = fitted.y / maxf(Balance.TV_BODY_SIZE.y, Balance.TV_BODY_SIZE.x / aspect)
	return Rect2(window * 0.5 + (Balance.TV_MAIN_RECT.position - Balance.TV_BODY_SIZE * 0.5) * scale, Balance.TV_MAIN_RECT.size * scale)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	frames = []
	player.set_physics_process(false)
	var hud: CanvasLayer = get_tree().current_scene.find_child("Hud", true, false)
	if hud != null:
		hud.visible = false
	add_child(_eyes)
	_eyes.build(Balance.EXIT_EYES)
	_raze()
	thicket.overgrow(gate.x)
	var hint: CanvasItem = get_tree().current_scene.find_child("WinHint", true, false)
	if hint != null:
		hint.hide()


func _process(delta: float) -> void:
	if _done:
		return
	var step: float = minf(delta, Balance.LAUNCH_MAX_DELTA)
	_time += step
	var aside: float = clampf((gate.x - player.global_position.x) * Balance.EXIT_STEER, -Balance.EXIT_WALK_SPEED, Balance.EXIT_WALK_SPEED)
	player.velocity = Vector2(aside, Balance.EXIT_WALK_SPEED)
	player.global_position += player.velocity * step
	while _stepped < Balance.EXIT_SOUNDS.size() and _time >= Balance.EXIT_SOUND_AT[_stepped]:
		AudioManager.play_sfx(Balance.EXIT_SOUNDS[_stepped], 0.0)
		_stepped += 1
	_shot_left -= delta
	if _shot_left <= 0.0 and not _taking:
		_shot_left = Balance.EXIT_SHOT_SEC
		_take()
	if _time >= Balance.EXIT_WALK_SEC + Balance.EXIT_RISE_SEC + Balance.EXIT_HOLD_SEC:
		_leave(VICTORY)


func _input(event: InputEvent) -> void:
	if _done or event is InputEventMouseMotion or event is InputEventJoypadMotion:
		return
	get_viewport().set_input_as_handled()
	if event.is_pressed() and not event.is_echo() and _time >= Balance.LAUNCH_ARM_SEC:
		_leave(CASSETTES)


func pose(camera: Camera3D, environment: Environment) -> void:
	var hero: Vector2 = player.global_position
	var middle: float = Balance.ARENA_SIZE * 0.5
	var rise: float = smoothstep(0.0, 1.0, clampf((_time - Balance.EXIT_WALK_SEC) / Balance.EXIT_RISE_SEC, 0.0, 1.0))
	var low: Vector3 = TiltEyes.ground(Vector2(hero.x, middle), Vector3(Balance.EXIT_LOW.x, Balance.EXIT_LOW.y, hero.y + Balance.EXIT_LOW.z))
	var high: Vector3 = TiltEyes.ground(Vector2(hero.x, middle), Vector3(Balance.EXIT_HIGH.x, Balance.EXIT_HIGH.y, Balance.ARENA_SIZE + Balance.EXIT_HIGH.z))
	var near_look: Vector3 = TiltEyes.ground(hero, Vector3(0.0, Balance.EXIT_LOOK_HEIGHT, hero.y))
	var far_look: Vector3 = TiltEyes.ground(Vector2(hero.x, middle), Vector3(0.0, 0.0, Balance.ARENA_SIZE + Balance.EXIT_FAR_LOOK))
	camera.position = low.lerp(high, rise)
	camera.look_at(near_look.lerp(far_look, rise))
	camera.h_offset = 0.0
	camera.v_offset = 0.0
	var reach: float = lerpf(1.0, Balance.EXIT_FOG_REACH, rise)
	environment.fog_depth_begin *= reach
	environment.fog_depth_end *= reach
	thicket.material.set_shader_parameter(&"clear_near", Balance.INTRO_CLEAR_NEAR * (1.0 - rise))
	_eyes.blink(_time, camera.position, 1.0)


func _raze() -> void:
	var inside: Rect2 = Rect2(0.0, 0.0, Balance.ARENA_SIZE, Balance.ARENA_SIZE).grow(Balance.EXIT_KEEP_BAND)
	for holder: Node3D in beyond:
		for node: Node in holder.find_children("*", "GeometryInstance3D", true, false):
			var shape: GeometryInstance3D = node
			var bounds: AABB = shape.global_transform * shape.get_aabb()
			var middle: Vector3 = bounds.get_center()
			var tall: bool = bounds.end.y > Balance.EXIT_FLAT * Balance.TILT_UNIT
			var outside: bool = not inside.has_point(Vector2(middle.x, middle.z) / Balance.TILT_UNIT)
			if tall and outside:
				shape.visible = false


func _take() -> void:
	_taking = true
	await RenderingServer.frame_post_draw
	var image: Image = get_tree().root.get_texture().get_image()
	if image != null and not image.is_empty():
		var cut: Image = image.get_region(Rect2i(screen_rect(Vector2(image.get_size()))))
		cut.resize(Balance.EXIT_SHOT_SIZE.x, Balance.EXIT_SHOT_SIZE.y, Image.INTERPOLATE_NEAREST)
		frames.append(ImageTexture.create_from_image(cut))
	_taking = false


func _leave(path: String) -> void:
	_done = true
	player.velocity = Vector2.ZERO
	SceneFlow.from_arena = true
	SceneFlow.return_kind = &"win"
	SceneFlow.go(path, Vector2.ZERO)
