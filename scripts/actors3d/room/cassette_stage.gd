class_name CassetteStage
extends Node

const REPLAY: Shader = preload("res://assets/shaders/tv_replay.gdshader")

var view: RoomView = null
var danger: int = 0
var blinking: bool = false
var asking: bool = false
var jammed: bool = false
var pan: float = 0.0
var seated: float = 0.0
var push: float = 0.0

var _tapes: Array[Dictionary] = []
var _spills: Array[Node3D] = []
var _glow: Array[RoomKit] = []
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


func put_tape(index: int, offset: Vector2, texture: Texture2D, chosen: bool, shade: Color) -> void:
	while _tapes.size() <= index:
		_tapes.append({"spin": 0.0, "chosen": false})
	var tape: Dictionary = _tapes[index]
	var model: TapeModel = view.room.shelf.tapes[index]
	model.paint(texture, shade)
	if chosen and not tape["chosen"]:
		tape["spin"] = 1.0
	tape["chosen"] = chosen
	var depth: float = Balance.SHELF_Z + (Balance.PICK_LIFT if chosen else 0.0)
	var near: float = (Balance.SHELF_EYE.z - depth) / (Balance.SHELF_EYE.z - Balance.SHELF_Z)
	var home: Vector3 = CassetteShelf.spot(CassetteShelf.cell(index) + CassetteShelf.cell_size() * 0.5 + offset, depth)
	var size: float = near * (Balance.PICK_GROW if chosen else 1.0)
	var rest: Vector3 = CassetteShelf.rest(index)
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


func skull_board(box: Rect2, niches: Array[float]) -> void:
	var px: float = CassetteShelf.unit(Balance.SHELF_Z) / RoomKit.PX
	var middle: Vector2 = box.get_center()
	var back: RoomKit = _kit(CassetteShelf.spot(middle, Balance.SHELF_Z - Balance.BOARD_BACK))
	var wide: float = box.size.x * px
	var tall: float = box.size.y * px
	back.slab(0.0, 0.0, wide, tall, RoomKit.WOOD, 0.0, 10.0)
	for edge: float in [-0.5, 0.5]:
		back.slab(0.0, edge * tall, wide + 4.0 * px, 2.5 * px, RoomKit.WOOD_DARK, 8.0, 6.0)
		back.slab(edge * wide, 0.0, 2.5 * px, tall + 4.0 * px, RoomKit.WOOD_DARK, 8.0, 6.0)
	for at: float in niches:
		back.slab((at - middle.x) * px, 0.0, 23.0 * px, (box.size.y - 5.0) * px, RoomKit.DARK, 7.0, 3.0)
	var frame: RoomKit = _kit(CassetteShelf.spot(middle, Balance.SHELF_Z - Balance.BOARD_BACK))
	for edge: float in [-0.5, 0.5]:
		frame.slab(0.0, edge * (tall + 5.0 * px), wide + 8.0 * px, 1.8 * px, RoomKit.YELLOW, 10.0, 4.0, 0.0, {"glow": 1.0}, 0)
		frame.slab(edge * (wide + 6.0 * px), 0.0, 1.8 * px, tall + 7.0 * px, RoomKit.YELLOW, 10.0, 4.0, 0.0, {"glow": 1.0}, 0)
	_glow.append(frame)


func skull(at: Vector2, radius: float, locked: bool) -> void:
	var size: float = radius * CassetteShelf.unit(Balance.SHELF_Z) / (10.0 * RoomKit.PX)
	var looks: Array[RoomKit] = []
	for lit: bool in [false, true]:
		var kit: RoomKit = _kit(CassetteShelf.spot(at, Balance.SHELF_Z))
		var bone: Color = RoomKit.BONE if lit else (RoomKit.DARK.lightened(0.06) if locked else RoomKit.BONE.darkened(0.55))
		kit.blob(0.0, -2.0, 18.0, 16.0, bone, 0.0, 12.0)
		kit.slab(0.0, 7.0, 10.0, 7.0, bone, 0.0, 8.0)
		for side: float in [-1.0, 1.0]:
			kit.blob(side * 4.0, -2.0, 6.0, 6.0 if side < 0.0 else 7.5, RoomKit.RED if lit else RoomKit.DARK, 6.0, 3.0, {"glow": 1.0} if lit else {}, 0)
		for tooth: float in [-2.5, 2.5]:
			kit.slab(tooth, 8.0, 1.2, 5.0, RoomKit.DARK, 4.5, 1.0, 0.0, {}, 0)
		looks.append(kit)
	_skulls.append({"looks": looks, "size": size})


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
	for frame: RoomKit in _glow:
		frame.visible = asking and int(_time * Balance.BOARD_BLINK) % 2 == 0
	for index: int in _skulls.size():
		var skull_look: Dictionary = _skulls[index]
		var lit: bool = index <= danger and not (blinking and int(_time * 10.0 + index) % 2 == 0)
		var looks: Array = skull_look["looks"]
		for state: int in looks.size():
			var kit: RoomKit = looks[state]
			kit.visible = (state == 1) == lit
			kit.scale = Vector3.ONE * float(skull_look["size"]) * (1.25 + 0.08 * sin(_time * 7.0) if index == danger else 1.0)
	var blood: Vector3 = Vector3.ONE.lerp(Balance.PICK_FEAR_TONE, fear)
	view.room.mood(blood * Balance.PICK_ROOM_LIGHT * (Balance.PICK_ASK_ROOM if asking else 1.0))
	tv.mood(blood)
	_screen.set_shader_parameter(&"wash", blood)
	_screen.set_shader_parameter(&"clock", _time)
	_screen.set_shader_parameter(&"tear", clampf(lerpf(Balance.PICK_STATIC.x, Balance.PICK_STATIC.y, fear) + push, 0.0, 1.0))
	_aim()


func _aim() -> void:
	var away: float = smoothstep(0.0, 1.0, pan) * (1.0 - smoothstep(Balance.PICK_LEAVE.x, Balance.PICK_LEAVE.y, seated))
	var peek: float = smoothstep(Balance.PICK_PEEK.x, Balance.PICK_PEEK.y, seated)
	var shelf: Vector3 = Vector3(Balance.SHELF_EYE.x, Balance.SHELF_EYE.y, Balance.SHELF_Z)
	var look: Vector3 = Vector3.ZERO.lerp(shelf, away)
	var place: Vector3 = Vector3(0.0, 0.0, view.fit).lerp(Balance.SHELF_EYE, away)
	var deck: Vector3 = TvSet.deck_at()
	look = look.lerp(deck, peek)
	place = place.lerp(deck + Balance.PICK_DECK_EYE, peek)
	var dive: float = smoothstep(0.0, 1.0, push)
	var middle: Vector2 = Balance.TV_MAIN_RECT.get_center()
	var screen: Vector3 = TvSet.at(middle.x, middle.y, -0.3)
	var close: float = Balance.TV_MAIN_RECT.size.y * TvSet.PX * Balance.PICK_ZOOM_FILL * 0.5 / tan(deg_to_rad(Balance.LAUNCH_FOV) * 0.5)
	view.camera.position = place.lerp(screen + Vector3(0.0, 0.0, close), dive)
	view.camera.look_at(look.lerp(screen, dive))
