extends Node

const CAST: Array[Dictionary] = [
	{"id": "squid", "title": "КАЛЬМАР", "group": "heroes", "height": 1.85},
	{"id": "hobo", "title": "ВАСЯ-БОМЖ", "group": "heroes", "height": 1.85},
	{"id": "clerk", "title": "ПЛАНКТОН", "group": "heroes", "height": 1.85},
	{"id": "janitor", "title": "ПАЛЫЧ", "group": "heroes", "height": 1.85},
	{"id": "uncle_vitya", "title": "ДЯДЯ ВИТЯ", "group": "heroes", "height": 1.85},
	{"id": "blogger", "title": "БЛОГЕР", "group": "heroes", "height": 1.85},
	{"id": "granny", "title": "БАБКА", "group": "heroes", "height": 1.85},
	{"id": "courier", "title": "КУРЬЕР", "group": "heroes", "height": 1.95},
	{"id": "pigeon", "title": "ГОЛУБЬ", "group": "heroes", "height": 1.7},
	{"id": "punk", "title": "КРЫС-ПАНК", "group": "heroes", "height": 1.9},
	{"id": "shawarma", "title": "ЭДИК", "group": "heroes", "height": 2.05},
	{"id": "guard", "title": "САНЫЧ", "group": "heroes", "height": 1.9},
	{"id": "student", "title": "СТУДЕНТ", "group": "heroes", "height": 1.9},
	{"id": "plumber", "title": "ВАЛЕРА", "group": "heroes", "height": 2.05},
	{"id": "dacha", "title": "ЗИНА", "group": "heroes", "height": 1.95},
	{"id": "skater", "title": "СКЕЙТЕР", "group": "heroes", "height": 1.95},
	{"id": "gopnik_jock", "title": "КАЧОК", "group": "heroes", "height": 2.0},
	{"id": "cat", "title": "КОТ", "group": "heroes", "height": 1.85},
	{"id": "slime", "title": "СЛИЗЬ", "group": "heroes", "height": 1.9},
	{"id": "bruiser", "title": "АМБАЛ", "group": "enemies", "height": 2.05},
	{"id": "chaser", "title": "МУХА", "group": "enemies", "height": 1.7},
	{"id": "squid_gopnik", "title": "КАЛЬМАР-ВРАГ", "group": "enemies", "height": 1.9},
	{"id": "npc_bot", "title": "БОТ", "group": "enemies", "height": 2.0},
	{"id": "looter", "title": "КРЫСА-ВОР", "group": "enemies", "height": 1.9},
	{"id": "healer", "title": "МЕДБРАТ", "group": "enemies", "height": 2.0},
	{"id": "blinker", "title": "ГЛЮК", "group": "enemies", "height": 1.9},
	{"id": "thief", "title": "КАРМАННИК", "group": "enemies", "height": 1.8},
	{"id": "shield_bearer", "title": "ЩИТОНОСЕЦ", "group": "enemies", "height": 1.9},
	{"id": "mamka", "title": "МАМКА", "group": "enemies", "height": 2.1},
	{"id": "microbe", "title": "МИКРОБ", "group": "enemies", "height": 1.65},
	{"id": "cockroach", "title": "ТАРАКАН", "group": "enemies", "height": 1.5},
	{"id": "wifi_ghost", "title": "WIFI-ДУХ", "group": "enemies", "height": 1.9},
	{"id": "charger", "title": "ТЕЛЕЖКА", "group": "enemies", "height": 1.75},
	{"id": "spitter", "title": "ПЛЕВУН", "group": "enemies", "height": 1.8},
	{"id": "mirror", "title": "ТРЮМО", "group": "enemies", "height": 2.0},
	{"id": "egg", "title": "ЯЙЦО", "group": "enemies", "height": 1.6},
	{"id": "glutton", "title": "ОБЖОРА", "group": "enemies", "height": 1.95},
	{"id": "trash_bin", "title": "БАК", "group": "enemies", "height": 1.75},
	{"id": "boss_mega_hamster", "title": "МЕГА-ХОМЯК", "group": "bosses", "height": 2.75},
	{"id": "boss_zakhar", "title": "ЗАХАР", "group": "bosses", "height": 2.4},
	{"id": "boss_minion", "title": "МИНЬОН", "group": "bosses", "height": 2.2},
	{"id": "boss_mother_in_law", "title": "ТЁЩА", "group": "bosses", "height": 2.4},
	{"id": "boss_roach_king", "title": "ТАРАКАН-КАЧОК", "group": "bosses", "height": 2.3},
	{"id": "boss_trash_golem", "title": "ГОЛЕМ", "group": "bosses", "height": 2.7},
	{"id": "boss_pigeon_papa", "title": "ГОЛУБИНЫЙ-ПАПА", "group": "bosses", "height": 2.6},
	{"id": "boss_rat_queen", "title": "КОРОЛЕВА-КРЫС", "group": "bosses", "height": 2.5},
	{"id": "boss_blue_whale", "title": "СИНИЙ-КИТ", "group": "bosses", "height": 2.5},
	{"id": "boss_uk", "title": "УК", "group": "bosses", "height": 2.9},
]
const SOURCE: String = "res://scripts/actors3d/%s/%s.gd"
const VIEW: Vector2i = Vector2i(220, 200)
const OUT: String = "res://tools/_preview/char3d"
const FPS: float = 20.0
const PITCH_DEG: float = 26.0
const DEFAULT_YAW: float = 18.0
const TURN_FRAMES: int = 48

var _view: SubViewport
var _camera: Camera3D
var _stage: Node3D
var _actor: Node3D
var _label: Label
var _who: int = 0
var _anim: int = 0
var _time: float = 0.0
var _yaw: float = DEFAULT_YAW
var _auto: bool = false


func _ready() -> void:
	Profile.sandbox = true
	_auto = OS.get_environment("SHOTS") != ""
	_build_stage()
	_cast_actor()
	if _auto:
		_capture.call_deferred()


func _build_stage() -> void:
	_view = SubViewport.new()
	_view.size = VIEW
	_view.own_world_3d = true
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_view)
	var environment: Environment = Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.1, 0.055, 0.15)
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = environment
	_view.add_child(world)
	_camera = Camera3D.new()
	_camera.fov = 28.0
	_view.add_child(_camera)
	_stage = Node3D.new()
	_stage.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_view.add_child(_stage)
	_disc(1.35, Color(0.3, 0.22, 0.42), -0.03)
	_disc(0.95, Color(0.4, 0.28, 0.52), -0.02)
	_disc(0.6, Color(0.22, 0.14, 0.32), -0.012)
	var layer: CanvasLayer = CanvasLayer.new()
	add_child(layer)
	var screen: TextureRect = TextureRect.new()
	screen.texture = _view.get_texture()
	screen.set_anchors_preset(Control.PRESET_FULL_RECT)
	screen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	screen.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	screen.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	layer.add_child(screen)
	_label = Label.new()
	_label.position = Vector2(6.0, 4.0)
	_label.add_theme_font_size_override(&"font_size", 8)
	_label.visible = not _auto
	layer.add_child(_label)


func _disc(radius: float, color: Color, height: float) -> void:
	var mesh: CylinderMesh = CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = 0.01
	mesh.radial_segments = 40
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	var made: MeshInstance3D = MeshInstance3D.new()
	made.mesh = mesh
	made.material_override = material
	made.position.y = height
	_stage.add_child(made)


func _cast_actor() -> void:
	if _actor != null:
		_actor.free()
	var source: GDScript = load(SOURCE % [CAST[_who]["group"], CAST[_who]["id"]])
	if not source.can_instantiate():
		push_error("BROKEN %s" % CAST[_who]["id"])
		_actor = null
		get_tree().quit(1)
		return
	_actor = source.new()
	_stage.add_child(_actor)
	_actor.build()
	var middle: Vector3 = Vector3(0.0, CAST[_who]["height"] * 0.41, 0.0)
	var angle: float = deg_to_rad(PITCH_DEG)
	_camera.position = middle + Vector3(0.0, sin(angle), cos(angle)) * CAST[_who]["height"] * 2.65
	_camera.rotation = Vector3(-angle, 0.0, 0.0)
	_anim = 0
	_time = 0.0


func _show(time: float) -> void:
	var entry: Dictionary = _actor.ANIMS[_anim]
	_actor.rotation_degrees.y = _yaw + float(entry.get("turn", 0.0))
	_actor.pose(entry["id"], time, entry["length"])


func _process(delta: float) -> void:
	if _auto:
		return
	var entry: Dictionary = _actor.ANIMS[_anim]
	_time += delta
	var once: bool = entry["id"] == "death"
	if _time > entry["length"] + (0.8 if once else 0.0):
		_time = 0.0
	_yaw += Input.get_axis(&"ui_left", &"ui_right") * delta * 120.0
	_show(minf(_time, entry["length"]) if once else fmod(_time, entry["length"]))
	_label.text = "%s: %s\nПРОБЕЛ - следующая анимация   C - другой персонаж   A/D - крутить   Esc - выход" % [CAST[_who]["title"], entry["title"]]


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	var key: InputEventKey = event
	if key.physical_keycode == KEY_SPACE:
		_anim = (_anim + 1) % _actor.ANIMS.size()
		_time = 0.0
	elif key.physical_keycode == KEY_C:
		_who = (_who + 1) % CAST.size()
		_cast_actor()
	elif key.physical_keycode == KEY_ESCAPE:
		get_tree().quit()


func _capture() -> void:
	var wanted: PackedStringArray = OS.get_environment("SHOTS").split(",")
	for who: int in CAST.size():
		if wanted[0] != "1" and not CAST[who]["id"] in wanted:
			continue
		_who = who
		_cast_actor()
		if _actor == null:
			return
		for index: int in _actor.ANIMS.size():
			_anim = index
			var entry: Dictionary = _actor.ANIMS[index]
			var frames: int = int(entry["length"] * FPS)
			for frame: int in frames:
				_show(float(frame) / FPS)
				await _save("%s_%s_%03d" % [CAST[who]["id"], entry["id"], frame])
		_anim = 0
		for frame: int in TURN_FRAMES:
			_yaw = DEFAULT_YAW + 360.0 * frame / TURN_FRAMES
			_show(fmod(frame / FPS, _actor.ANIMS[0]["length"]))
			await _save("%s_turn_%03d" % [CAST[who]["id"], frame])
		_yaw = DEFAULT_YAW
		print("CAPTURED ", CAST[who]["id"])
	get_tree().quit()


func _save(name: String) -> void:
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	_view.get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s.png" % [OUT, name]))
