class_name CassetteStage
extends Node

const REPLAY: Shader = preload("res://assets/shaders/tv_replay.gdshader")

var view: RoomView = null
var danger: int = 0
var blinking: bool = false
var jammed: bool = false
var pan: float = 0.0
var seated: float = 0.0
var push: float = 0.0

var _tapes: Array[Dictionary] = []
var _spills: Array[Node3D] = []
var _knob: Node3D = null
var _skulls: Array[Dictionary] = []
var _screen: ShaderMaterial = ShaderMaterial.new()
var _time: float = 0.0


func build(host: CanvasLayer) -> void:
	view = RoomView.new()
	view.build(Vector2(get_window().size))
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	host.add_child(view)
	_screen.shader = REPLAY
	_screen.set_shader_parameter(&"cover", Vector2.ONE * Balance.TV_BODY_SIZE.y / Balance.TV_MAIN_RECT.size)
	var dark: Image = Image.create(2, 2, false, Image.FORMAT_RGB8)
	dark.fill(Balance.PICK_SCREEN_COLOR)
	_screen.set_shader_parameter(&"picture", ImageTexture.create_from_image(dark))
	view.room.tv.glass(0, -0.3, _screen)
	view.room.tv.deck.visible = false
	for step: int in 2:
		_spills.append(view.room.tv.chew(step))


func cabinet(box: Rect2, shelves: Array[float]) -> void:
	var unit: float = _unit(Balance.PICK_DEPTH)
	var px: float = unit / RoomKit.PX
	var back: RoomKit = _kit(world(box.get_center(), Balance.PICK_DEPTH - Balance.PICK_BACK))
	var wide: float = box.size.x * px
	var tall: float = box.size.y * px
	back.slab(0.0, 0.0, wide, tall, RoomKit.WOOD_DARK.darkened(0.3), 0.0, 8.0)
	for side: float in [-0.5, 0.5]:
		back.slab(side * wide, 0.0, 9.0 * px, tall + 9.0 * px, RoomKit.WOOD, 14.0, 34.0)
	back.slab(0.0, -tall * 0.5, wide + 20.0 * px, 8.0 * px, RoomKit.WOOD, 16.0, 40.0)
	for line: float in shelves:
		var board: RoomKit = _kit(world(Vector2(box.get_center().x, line), Balance.PICK_DEPTH - Balance.PICK_BOARD))
		board.slab(0.0, 0.0, wide - 4.0 * px, 3.5 * px, RoomKit.WOOD, 0.0, 26.0)
	var low: RoomKit = _kit(world(Vector2(box.get_center().x, box.end.y + Balance.PICK_DRAWER * 0.5), Balance.PICK_DEPTH - Balance.PICK_BACK))
	low.slab(0.0, 0.0, wide + 14.0 * px, Balance.PICK_DRAWER * px, RoomKit.WOOD.darkened(0.2), 8.0, 36.0)
	var foot: Vector3 = world(Vector2(box.get_center().x, box.end.y + Balance.PICK_DRAWER), Balance.PICK_DEPTH - Balance.PICK_BACK)
	var drop: float = (foot.y - Balance.LAUNCH_FLOOR_Y) / RoomKit.PX
	for side: float in [-0.46, 0.46]:
		low.slab(side * wide, Balance.PICK_DRAWER * 0.5 * px + drop * 0.5, 12.0 * px, drop, RoomKit.WOOD_DARK, 8.0, 30.0)


func add_tape(size: Vector2) -> void:
	var model: TapeModel = TapeModel.create(size * _unit(Balance.PICK_DEPTH))
	view.room.add_child(model)
	var turn: float = sin(_tapes.size() * 7.31) * Balance.PICK_TURN_DEG
	_tapes.append({"node": model, "turn": turn, "spin": 0.0, "chosen": false})


func put_tape(index: int, at: Vector2, texture: Texture2D, chosen: bool, shade: Color) -> void:
	var tape: Dictionary = _tapes[index]
	var model: TapeModel = tape["node"]
	model.paint(texture, shade)
	if chosen and not tape["chosen"]:
		tape["spin"] = 1.0
	tape["chosen"] = chosen
	var depth: float = Balance.PICK_DEPTH + (Balance.PICK_LIFT if chosen else 0.0)
	var near: float = (view.fit - depth) / (view.fit - Balance.PICK_DEPTH)
	var home: Vector3 = world(at, depth)
	var size: float = near * (Balance.PICK_GROW if chosen else 1.0)
	var rest: Vector3 = Vector3(-Balance.PICK_LEAN_DEG, float(tape["turn"]), 0.0)
	if not chosen:
		model.position = home
		model.scale = Vector3.ONE * size
		model.rotation_degrees = rest
		model.visible = true
		return
	var spin: float = tape["spin"]
	rest = Vector3(-Balance.PICK_LEAN_DEG * 0.4, sin(_time * Balance.PICK_SWING_SPEED) * Balance.PICK_SWING_DEG + 360.0 * smoothstep(0.0, 1.0, 1.0 - spin), 0.0)
	var flight: float = smoothstep(0.0, 1.0, clampf(seated / Balance.PICK_FLIGHT_END, 0.0, 1.0))
	var slide: float = smoothstep(0.0, 1.0, clampf((seated - Balance.PICK_FLIGHT_END) / (Balance.PICK_SLIDE_END - Balance.PICK_FLIGHT_END), 0.0, 1.0))
	var mouth: Vector3 = TvSet.deck_at() + Vector3(0.0, 0.0, Balance.PICK_MOUTH)
	var inside: Vector3 = TvSet.deck_at() + Vector3(0.0, 0.0, Balance.PICK_INSIDE)
	var arc: Vector3 = Vector3(0.0, Balance.PICK_ARC, Balance.PICK_ARC) * sin(flight * PI)
	model.position = home.lerp(mouth, flight).lerp(inside, slide) + arc
	model.scale = Vector3.ONE * lerpf(size, Balance.PICK_DECK_WIDE / model.wide, flight)
	model.rotation_degrees = rest.lerp(Vector3(-90.0, 360.0 * roundf(rest.y / 360.0), 0.0), flight)
	model.visible = seated < Balance.PICK_SLIDE_END


func knob(at: Vector2, radius: float) -> void:
	var size: float = radius * _unit(Balance.PICK_DEPTH) / (10.0 * RoomKit.PX)
	var base: RoomKit = _kit(world(at, Balance.PICK_DEPTH))
	base.scale = Vector3.ONE * size
	base.rod(0.0, 0.0, 12.0, 12.0, 4.0, RoomKit.METAL.darkened(0.3), -2.0, Vector3(90.0, 0.0, 0.0))
	var cap: RoomKit = _kit(world(at, Balance.PICK_DEPTH))
	cap.scale = Vector3.ONE * size
	cap.rod(0.0, 0.0, 8.0, 9.0, 6.0, RoomKit.RED, 3.0, Vector3(90.0, 0.0, 0.0))
	cap.slab(0.0, -5.0, 3.0, 9.0, RoomKit.BONE, 7.0, 2.0)
	_knob = cap


func skull(at: Vector2, radius: float, locked: bool) -> void:
	var size: float = radius * _unit(Balance.PICK_DEPTH) / (10.0 * RoomKit.PX)
	var looks: Array[RoomKit] = []
	for lit: bool in [false, true]:
		var kit: RoomKit = _kit(world(at, Balance.PICK_DEPTH))
		var bone: Color = RoomKit.BONE if lit else (RoomKit.DARK.lightened(0.06) if locked else RoomKit.BONE.darkened(0.55))
		kit.blob(0.0, -2.0, 18.0, 16.0, bone, 0.0, 12.0)
		kit.slab(0.0, 7.0, 10.0, 7.0, bone, 0.0, 8.0)
		for side: float in [-1.0, 1.0]:
			kit.blob(side * 4.0, -2.0, 6.0, 6.0 if side < 0.0 else 7.5, RoomKit.RED if lit else RoomKit.DARK, 6.0, 3.0, {"glow": 1.0} if lit else {}, 0)
		for tooth: float in [-2.5, 2.5]:
			kit.slab(tooth, 8.0, 1.2, 5.0, RoomKit.DARK, 4.5, 1.0, 0.0, {}, 0)
		looks.append(kit)
	_skulls.append({"looks": looks, "size": size})


func world(at: Vector2, depth: float) -> Vector3:
	var base: Vector2 = Balance.SAFE_BASE_SIZE
	var span: float = _span(depth)
	return Vector3(Balance.PICK_CAMERA_X + (at.x - base.x * 0.5) / base.y * span, (0.5 - at.y / base.y) * span, depth)


func _span(depth: float) -> float:
	return 2.0 * (view.fit - depth) * tan(deg_to_rad(Balance.LAUNCH_FOV) * 0.5)


func _unit(depth: float) -> float:
	return _span(depth) / Balance.SAFE_BASE_SIZE.y


func _kit(at: Vector3) -> RoomKit:
	var kit: RoomKit = RoomKit.new()
	kit.tone = Balance.PICK_TONE
	view.room.add_child(kit)
	kit.position = at
	return kit


func _process(delta: float) -> void:
	_time += delta
	for tape: Dictionary in _tapes:
		tape["spin"] = maxf(float(tape["spin"]) - delta / Balance.PICK_SPIN_SEC, 0.0)
	var fear: float = float(danger) / maxf(Balance.DANGER_LEVELS.size() - 1, 1.0)
	var tv: TvSet = view.room.tv
	var open: float = smoothstep(Balance.PICK_DOOR.x, Balance.PICK_DOOR.y, seated) - smoothstep(Balance.PICK_DOOR.z, Balance.PICK_DOOR.w, seated)
	tv.door(maxf(open, Balance.PICK_JAM_DOOR if jammed else 0.0))
	tv.deck.visible = seated >= Balance.PICK_SLIDE_END
	tv.deck.position.x = tv.deck_home.x + (sin(_time * 53.0) * 0.07 if jammed else 0.0)
	for index: int in _spills.size():
		_spills[index].visible = jammed and index == int(_time * 9.0) % 2
	if _knob != null:
		_knob.rotation.z = lerp_angle(_knob.rotation.z, deg_to_rad(lerpf(Balance.PICK_KNOB_SWEEP, -Balance.PICK_KNOB_SWEEP, fear)), 1.0 - exp(-delta * Balance.PICK_KNOB_SPEED))
	for index: int in _skulls.size():
		var skull_look: Dictionary = _skulls[index]
		var lit: bool = index <= danger and not (blinking and int(_time * 10.0 + index) % 2 == 0)
		var looks: Array = skull_look["looks"]
		for state: int in looks.size():
			var kit: RoomKit = looks[state]
			kit.visible = (state == 1) == lit
			kit.scale = Vector3.ONE * float(skull_look["size"]) * (1.25 + 0.08 * sin(_time * 7.0) if index == danger else 1.0)
	var blood: Vector3 = Vector3.ONE.lerp(Balance.PICK_FEAR_TONE, fear)
	view.room.mood(blood * Balance.PICK_ROOM_LIGHT)
	tv.mood(blood)
	_screen.set_shader_parameter(&"wash", blood)
	_screen.set_shader_parameter(&"clock", _time)
	_screen.set_shader_parameter(&"tear", clampf(lerpf(Balance.PICK_STATIC.x, Balance.PICK_STATIC.y, fear) + push, 0.0, 1.0))
	_aim()


func _aim() -> void:
	var away: float = smoothstep(0.0, 1.0, pan) * (1.0 - smoothstep(Balance.PICK_LEAVE.x, Balance.PICK_LEAVE.y, seated))
	var peek: float = smoothstep(Balance.PICK_PEEK.x, Balance.PICK_PEEK.y, seated)
	var shelf: Vector3 = Vector3(Balance.PICK_CAMERA_X, 0.0, 0.0)
	var look: Vector3 = Vector3.ZERO.lerp(shelf, away)
	var place: Vector3 = Vector3(0.0, 0.0, view.fit).lerp(shelf + Vector3(0.0, 0.0, view.fit), away)
	var deck: Vector3 = TvSet.deck_at()
	look = look.lerp(deck, peek)
	place = place.lerp(deck + Balance.PICK_DECK_EYE, peek)
	var dive: float = smoothstep(0.0, 1.0, push)
	var middle: Vector2 = Balance.TV_MAIN_RECT.get_center()
	var screen: Vector3 = TvSet.at(middle.x, middle.y, -0.3)
	var close: float = Balance.TV_MAIN_RECT.size.y * TvSet.PX * Balance.PICK_ZOOM_FILL * 0.5 / tan(deg_to_rad(Balance.LAUNCH_FOV) * 0.5)
	view.camera.position = place.lerp(screen + Vector3(0.0, 0.0, close), dive)
	view.camera.look_at(look.lerp(screen, dive))
