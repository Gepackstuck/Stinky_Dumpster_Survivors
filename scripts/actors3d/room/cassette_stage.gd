class_name CassetteStage
extends Node

const REPLAY: Shader = preload("res://assets/shaders/tv_replay.gdshader")

var view: RoomView = null
var danger: int = 0
var unlocked: int = 0
var ask: float = 0.0
var blinking: bool = false
var jammed: bool = false
var pan: float = 0.0
var seated: float = 0.0
var push: float = 0.0

var _tapes: Array[Dictionary] = []
var _spills: Array[Node3D] = []
var _shown_level: int = -1
var _zap: float = 0.0
var _skulls: Dictionary = {}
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
	_hang_tape(model, home, size, rest)


func screen_area() -> Rect2:
	var body: Vector2 = Balance.TV_BODY_SIZE
	var scale: float = Balance.SAFE_BASE_SIZE.y / maxf(body.y, body.x / view.aspect)
	var screen: Rect2 = Balance.TV_MAIN_RECT
	return Rect2(Balance.SAFE_BASE_SIZE * 0.5 + (screen.position - body * 0.5) * scale, screen.size * scale)


func _hang_tape(model: TapeModel, home: Vector3, size: float, rest: Vector3) -> void:
	var share: float = smoothstep(0.0, 1.0, ask)
	var hover: Vector3 = TvSet.deck_at() + Balance.PICK_HOVER + Vector3(0.0, sin(_time * 2.4) * 0.08, 0.0)
	var arc: Vector3 = Vector3(0.0, Balance.PICK_ARC, Balance.PICK_ARC) * sin(share * PI)
	var flight: float = smoothstep(0.0, 1.0, clampf(seated / Balance.PICK_FLIGHT_END, 0.0, 1.0))
	var slide: float = smoothstep(0.0, 1.0, clampf((seated - Balance.PICK_FLIGHT_END) / (Balance.PICK_SLIDE_END - Balance.PICK_FLIGHT_END), 0.0, 1.0))
	var mouth: Vector3 = TvSet.deck_at() + Vector3(0.0, 0.0, Balance.PICK_MOUTH)
	var inside: Vector3 = TvSet.deck_at() + Vector3(0.0, 0.0, Balance.PICK_INSIDE)
	var held: Vector3 = home.lerp(hover, share) + arc
	var docked: float = Balance.PICK_DECK_WIDE / model.wide
	var held_size: float = lerpf(size, docked * Balance.PICK_HOVER_SIZE, share)
	var held_turn: Vector3 = rest.lerp(Vector3(0.0, 360.0 * roundf(rest.y / 360.0) + sin(_time * 1.6) * 18.0, 0.0), share)
	model.position = held.lerp(mouth, flight).lerp(inside, slide) + arc * 0.0 + Vector3(0.0, 0.0, sin(flight * PI) * Balance.PICK_ARC * (1.0 - share))
	model.scale = Vector3.ONE * lerpf(held_size, docked, flight)
	model.rotation_degrees = held_turn.lerp(Vector3(-90.0, 360.0 * roundf(held_turn.y / 360.0), 0.0), flight)
	model.visible = seated < Balance.PICK_SLIDE_END


func _drive_skull(delta: float) -> void:
	var want: bool = ask > Balance.SKULL_APPEARS and push < Balance.SKULL_GONE
	var level: int = danger if want else -1
	if level != _shown_level:
		_shown_level = level
		_zap = 1.0
		if want and not _skulls.has(level):
			var made: DangerSkull = DangerSkull.create(level, level > unlocked)
			view.room.add_child(made)
			_skulls[level] = made
	_zap = maxf(_zap - delta / Balance.SKULL_ZAP_SEC, 0.0)
	var middle: Vector2 = Balance.TV_MAIN_RECT.get_center()
	for key: int in _skulls:
		var skull: DangerSkull = _skulls[key]
		skull.visible = key == _shown_level
		skull.position = TvSet.at(middle.x, middle.y, 0.0) + Balance.SKULL_AT
		skull.scale = Vector3(1.0 + _zap * 0.5, maxf(1.0 - _zap, 0.05), 1.0) * Balance.SKULL_SIZES[key]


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
	var fear: float = float(danger) / maxf(Balance.DANGER_LEVELS.size() - 1, 1.0) * smoothstep(0.0, 1.0, ask)
	var tv: TvSet = view.room.tv
	var open: float = smoothstep(Balance.PICK_DOOR.x, Balance.PICK_DOOR.y, seated) - smoothstep(Balance.PICK_DOOR.z, Balance.PICK_DOOR.w, seated)
	tv.door(maxf(open, Balance.PICK_JAM_DOOR if jammed else 0.0))
	tv.deck.visible = seated >= Balance.PICK_SLIDE_END
	tv.deck.position.x = tv.deck_home.x + (sin(_time * 53.0) * 0.07 if jammed else 0.0)
	for index: int in _spills.size():
		_spills[index].visible = jammed and index == int(_time * 9.0) % 2
	_drive_skull(delta)
	var blood: Vector3 = Vector3.ONE.lerp(Balance.PICK_FEAR_TONE, fear)
	view.room.mood(blood * Balance.PICK_ROOM_LIGHT * lerpf(1.0, Balance.PICK_ASK_ROOM, ask))
	tv.mood(blood)
	_screen.set_shader_parameter(&"wash", blood)
	_screen.set_shader_parameter(&"clock", _time)
	_screen.set_shader_parameter(&"tear", clampf(lerpf(Balance.PICK_STATIC.x, Balance.PICK_STATIC.y, fear * 0.6) + _zap * 0.8 + push, 0.0, 1.0))
	_aim()


func _aim() -> void:
	var away: float = smoothstep(0.0, 1.0, pan) * (1.0 - smoothstep(0.0, 1.0, ask)) * (1.0 - smoothstep(Balance.PICK_LEAVE.x, Balance.PICK_LEAVE.y, seated))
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
