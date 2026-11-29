class_name RoomProps
extends CanvasLayer

const TEX: GDScript = preload("res://scripts/systems/tex.gd")

const PX_PER_UNIT: float = 4.0 / 3.0
const FLOOR_Y: float = 190.0
const CONSOLE_FRAMES: int = 6
const GLOW_ALPHA: float = 0.8

const CONSOLE_W: float = 108.0
const CONSOLE_H: float = 96.0
const CRATE_W: float = 96.0
const CRATE_H: float = 84.0
const REMOTE_W: float = 45.0
const REMOTE_H: float = 21.0
const LAMP_W: float = 54.0
const LAMP_H: float = 86.0
const BULB_Y: float = 80.0
const JAR_W: float = 24.0
const JAR_H: float = 33.0
const SLIPPER_W: float = 39.0
const SLIPPER_H: float = 18.0
const JUNK_W: float = 96.0
const JUNK_H: float = 44.0
const MATTRESS_W: float = 64.0
const MATTRESS_H: float = 16.0
const TAPE_W: float = 50.0
const TAPE_H: float = 14.0
const CASSETTE_SCALE: float = 0.5

const MIN_GROUP_SCALE: float = 0.4
const LEFT_GROUP_W: float = 216.0
const RIGHT_GROUP_W: float = 70.0

var _left: Node2D
var _right: Node2D
var _console_node: Node2D
var _console: Sprite2D
var _diode: Sprite2D
var _lamp_pivot: Node2D
var _lamp: Sprite2D
var _glow: Sprite2D
var _flies: Sprite2D
var _flies_center: Vector2 = Vector2.ZERO
var _console_state: StringName = &"idle"
var _time: float = 0.0
var _hum: AudioStreamPlayer
var _prop_alpha: float = 1.0


func _ready() -> void:
	layer = Balance.ROOM_PROPS_LAYER
	process_mode = Node.PROCESS_MODE_ALWAYS
	_left = Node2D.new()
	_right = Node2D.new()
	add_child(_left)
	add_child(_right)
	_build_left()
	_build_right()
	_hum = AudioStreamPlayer.new()
	var hum_stream: AudioStreamWAV = load("res://assets/sfx/tv_hum.wav")
	hum_stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	hum_stream.loop_end = hum_stream.data.size() / (4 if hum_stream.stereo else 2)
	_hum.stream = hum_stream
	_hum.volume_db = Balance.TV_HUM_DB
	add_child(_hum)


func _process(delta: float) -> void:
	_time += delta
	var full_view: bool = ArtStyle.tv_view_rect().size.x >= Balance.TV_BODY_SIZE.x * 0.98 and ArtStyle.docked() == &""
	_prop_alpha = move_toward(_prop_alpha, 1.0 if full_view else 0.0, delta * 2.5)
	_left.modulate.a = _prop_alpha
	_right.modulate.a = _prop_alpha
	_relayout()
	_update_hum()
	if not _left.visible and not _right.visible:
		return
	_animate_console()
	_animate_lamp()
	_animate_flies()


func set_console_state(state: StringName) -> void:
	if state == _console_state:
		return
	_console_state = state
	match state:
		&"loading":
			AudioManager.play_sfx(&"tape_load", 0.0)
		&"chew":
			AudioManager.play_sfx(&"tape_chew", 0.0)


func _update_hum() -> void:
	var want: bool = props_visible() and Settings.sfx_volume > 0.0 and not Profile.sandbox
	if want and not _hum.playing:
		_hum.volume_db = Balance.TV_HUM_DB + linear_to_db(Settings.sfx_volume)
		_hum.play()
	elif not want and _hum.playing:
		_hum.stop()


func props_visible() -> bool:
	return _left.visible or _right.visible


func _build_left() -> void:
	_console_node = Node2D.new()
	_console = _sprite("res://assets/hd/ui/room/console.png", CONSOLE_FRAMES, 3)
	_console_node.add_child(_console)
	_diode = Sprite2D.new()
	_diode.texture = _diode_tex()
	_diode.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_diode.scale = Vector2.ONE * 0.55
	_diode.position = Vector2(21.0, 21.0)
	_console_node.add_child(_diode)
	_left.add_child(_console_node)

	var crate: Sprite2D = _sprite("res://assets/hd/ui/room/crate.png", 1, 1)
	crate.position = Vector2(Balance.ROOM_PROPS_MARGIN + CONSOLE_W + 6.0, FLOOR_Y - CRATE_H)
	_left.add_child(crate)

	var junk: Sprite2D = _sprite("res://assets/hd/ui/room/junk.png", 1, 1)
	junk.position = Vector2(Balance.ROOM_PROPS_MARGIN, FLOOR_Y - JUNK_H)
	junk.z_index = 2
	_left.add_child(junk)

	var remote: Sprite2D = _sprite("res://assets/hd/ui/room/remote.png", 1, 1)
	remote.position = Vector2(Balance.ROOM_PROPS_MARGIN, FLOOR_Y - REMOTE_H)
	remote.z_index = 3
	_left.add_child(remote)

	var tape: Sprite2D = _sprite("res://assets/hd/ui/room/tape.png", 1, 1)
	tape.position = Vector2(Balance.ROOM_PROPS_MARGIN + CONSOLE_W + 6.0, FLOOR_Y - TAPE_H)
	tape.z_index = 2
	_left.add_child(tape)

	for i: int in 3:
		var cs: Sprite2D = _cassette_sprite(["hobo", "clerk", "squid"][i])
		cs.position = Vector2(132.0 + i * 26.0, FLOOR_Y - 21.0)
		cs.z_index = 3
		_left.add_child(cs)


func _build_right() -> void:
	_lamp_pivot = Node2D.new()
	_lamp_pivot.position = Vector2(-(Balance.ROOM_PROPS_MARGIN + 27.0), 0.0)
	_lamp = _sprite("res://assets/hd/ui/room/lamp.png", 1, 1)
	_lamp.position = Vector2(-LAMP_W * 0.5, 0.0)
	_lamp_pivot.add_child(_lamp)
	_glow = _sprite("res://assets/hd/ui/room/lamp_glow.png", 1, 1)
	_glow.centered = true
	_glow.position = Vector2(0.0, BULB_Y)
	var mat: CanvasItemMaterial = CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	mat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	_glow.material = mat
	_lamp_pivot.add_child(_glow)
	_right.add_child(_lamp_pivot)

	var mattress: Sprite2D = _sprite("res://assets/hd/ui/room/mattress.png", 1, 1)
	mattress.position = Vector2(-(Balance.ROOM_PROPS_MARGIN + MATTRESS_W), FLOOR_Y - MATTRESS_H)
	_right.add_child(mattress)

	var jar: Sprite2D = _sprite("res://assets/hd/ui/room/jar.png", 1, 1)
	jar.position = Vector2(-(Balance.ROOM_PROPS_MARGIN + MATTRESS_W) + 6.0, FLOOR_Y - JAR_H)
	jar.z_index = 1
	_right.add_child(jar)

	var slipper: Sprite2D = _sprite("res://assets/hd/ui/room/slipper.png", 1, 1)
	slipper.position = Vector2(-(Balance.ROOM_PROPS_MARGIN + MATTRESS_W) + 30.0, FLOOR_Y - SLIPPER_H)
	slipper.z_index = 1
	_right.add_child(slipper)

	var cs: Sprite2D = _cassette_sprite("pigeon")
	cs.position = Vector2(-(Balance.ROOM_PROPS_MARGIN + 40.0), FLOOR_Y - 21.0)
	_right.add_child(cs)

	_flies = _sprite("res://assets/hd/ui/room/flies.png", 4, 1)
	_flies_center = Vector2(-(Balance.ROOM_PROPS_MARGIN + 27.0), 150.0)
	_flies.position = _flies_center
	_flies.z_index = 3
	_right.add_child(_flies)


func _sprite(path: String, hframes: int, vframes: int) -> Sprite2D:
	var sp: Sprite2D = Sprite2D.new()
	sp.texture = TEX.load_tex(path)
	sp.hframes = hframes
	sp.vframes = vframes
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sp.centered = false
	sp.scale = Vector2.ONE / PX_PER_UNIT
	return sp


func _cassette_sprite(pid: String) -> Sprite2D:
	var sp: Sprite2D = Sprite2D.new()
	sp.texture = TEX.load_tex("res://assets/hd/ui/cassettes/cassette_%s.png" % pid)
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sp.centered = false
	sp.scale = Vector2.ONE * CASSETTE_SCALE / PX_PER_UNIT
	return sp


func _relayout() -> void:
	var in_arena: bool = ArtStyle.is_tv_scene()
	var vp: Vector2 = get_viewport().get_visible_rect().size
	var win: Vector2 = Vector2(get_window().size)
	var s: float = minf(win.x / Balance.TV_BODY_SIZE.x, win.y / Balance.TV_BODY_SIZE.y)
	var body_w_px: float = Balance.TV_BODY_SIZE.x * s
	var side: float = (win.x - body_w_px) * 0.5 * (vp.x / win.x)
	var left_k: float = clampf((side - Balance.ROOM_PROPS_MARGIN) / LEFT_GROUP_W, 0.0, 1.0)
	var right_k: float = clampf((side - Balance.ROOM_PROPS_MARGIN) / RIGHT_GROUP_W, 0.0, 1.0)
	_left.visible = in_arena and left_k >= MIN_GROUP_SCALE and _prop_alpha > 0.01
	_right.visible = in_arena and right_k >= MIN_GROUP_SCALE and _prop_alpha > 0.01
	_left.scale = Vector2.ONE * left_k
	_left.position = Vector2(0.0, FLOOR_Y * (1.0 - left_k))
	_right.scale = Vector2.ONE * right_k
	_right.position = Vector2(vp.x, FLOOR_Y * (1.0 - right_k))


func _animate_console() -> void:
	match _console_state:
		&"idle":
			_console.frame = 0
			_console_node.position = Vector2(Balance.ROOM_PROPS_MARGIN, FLOOR_Y - CONSOLE_H)
			_diode.visible = true
			_diode.modulate = Color(1.0, 0.22, 0.2)
		&"loading":
			_console.frame = CONSOLE_FRAMES + posmod(int(_time * 8.0), 4)
			var shake: Vector2 = Vector2(randf() - 0.5, randf() - 0.5) * 0.8
			_console_node.position = Vector2(Balance.ROOM_PROPS_MARGIN, FLOOR_Y - CONSOLE_H) + shake
			_diode.visible = true
			_diode.modulate = Color(0.2, 1.0, 0.3) if int(_time * 4.0) % 2 == 0 else Color(0.08, 0.35, 0.1)
		&"chew":
			_console.frame = CONSOLE_FRAMES * 2 + posmod(int(_time * 10.0), 6)
			_console_node.position = Vector2(Balance.ROOM_PROPS_MARGIN, FLOOR_Y - CONSOLE_H)
			_diode.visible = true
			_diode.modulate = Color(1.0, 0.22, 0.2)


func _animate_lamp() -> void:
	var ang: float = deg_to_rad(Balance.ROOM_LAMP_SWING_DEG) * sin(TAU * _time / Balance.ROOM_LAMP_PERIOD)
	_lamp_pivot.rotation = ang
	_glow.modulate.a = GLOW_ALPHA * (1.0 + 0.1 * sin(TAU * _time / 2.0))


func _animate_flies() -> void:
	_flies.frame = posmod(int(_time * 8.0), 4)
	var a: float = TAU * _time / 6.0
	_flies.position = _flies_center + Vector2.from_angle(a) * 20.0


func _diode_tex() -> Texture2D:
	var img: Image = Image.create(16, 16, false, Image.FORMAT_RGBA8)
	for y: int in 16:
		for x: int in 16:
			var d: float = Vector2(x - 7.5, y - 7.5).length()
			var a: float = clampf(1.0 - d / 7.0, 0.0, 1.0)
			img.set_pixel(x, y, Color(1.0, 1.0, 1.0, a * a))
	return ImageTexture.create_from_image(img)
