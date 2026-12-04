extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const PICKUP: PackedScene = preload("res://scenes/pickups/xp_pickup.tscn")
const ENEMIES: Array[StringName] = [&"squid_gopnik", &"chaser", &"microbe", &"cockroach", &"spitter", &"charger", &"bruiser", &"looter", &"healer", &"blinker", &"shield_bearer", &"mamka", &"glutton"]
const COUNT: int = 130
const SETTLE_SEC: float = 1.0
const MEASURE_SEC: float = 3.0

var _level: Node
var _probe: Array[Dictionary] = []
var _clock: float = 0.0
var _hurt: HurtboxComponent


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _process(delta: float) -> void:
	_clock += delta
	for entry: Dictionary in _probe:
		var enemy: Node2D = entry["enemy"]
		var actor: Node3D = entry["actor"]
		if is_instance_valid(enemy):
			actor.position = TiltSprite.ground_point(enemy.global_position)
			actor.pose("walk", fmod(_clock + entry["shift"], 0.8), 0.8)
	if _level != null and OS.has_environment("MOD"):
		GameState.wave_mod = StringName(OS.get_environment("MOD"))
		GameState.wave_time_left = 30.0
	if _hurt != null:
		_hurt.grant_invulnerability(1.0)
		GameState.xp = 0


func _run() -> void:
	seed(7)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	GameState.character = &"guard"
	_level = MAIN.instantiate()
	get_tree().root.add_child(_level)
	get_tree().current_scene = _level
	_level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.4).timeout
	get_tree().paused = false
	GameState.weapons.clear()
	for w: Array in [[&"mosin", 2], [&"pipe_gun", 2], [&"mop", 3], [&"crossbow", 2], [&"lighter", 2]]:
		GameState.add_weapon(w[0], w[1])
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	_hurt = player.get_node(^"Hurtbox")
	var count: int = int(OS.get_environment("COUNT")) if OS.has_environment("COUNT") else COUNT
	for k: int in count:
		EnemyBase.spawn_enemy(_level.get_node(^"Enemies"), player, ENEMIES[k % ENEMIES.size()], player.global_position + Vector2.from_angle(k * 0.47) * randf_range(60.0, 320.0), 400.0)
	for k: int in int(OS.get_environment("PICKUPS")):
		var pickup: XpPickup = PoolManager.acquire(PICKUP) as XpPickup
		_level.add_child(pickup)
		pickup.setup(player.global_position + Vector2.from_angle(k * 2.4) * randf_range(60.0, 300.0), 1)
	var root: Viewport = get_viewport()
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	print("SIZE window=%s screen=%s scale=%.2f" % [get_tree().root.size, DisplayServer.screen_get_size(), DisplayServer.screen_get_scale()])
	await _measure("base")
	for mode: String in OS.get_environment("BENCH").split(",", false):
		_toggle(mode, true)
		await _measure(mode)
		_toggle(mode, false)
	await _measure("base_again")
	get_tree().quit()


func _measure(label: String) -> void:
	await get_tree().create_timer(SETTLE_SEC).timeout
	var frames: int = Engine.get_frames_drawn()
	var began: int = Time.get_ticks_usec()
	var samples: int = 0
	var process: float = 0.0
	var physics: float = 0.0
	var cpu: float = 0.0
	var gpu: float = 0.0
	var rid: RID = get_viewport().get_viewport_rid()
	var window: float = float(OS.get_environment("MEASURE")) if OS.has_environment("MEASURE") else MEASURE_SEC
	while Time.get_ticks_usec() - began < int(window * 1000000.0):
		await get_tree().process_frame
		samples += 1
		process += Performance.get_monitor(Performance.TIME_PROCESS)
		physics += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(rid)
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(rid)
	var seconds: float = float(Time.get_ticks_usec() - began) / 1000000.0
	var n: float = maxf(samples, 1.0)
	print("BENCH %-12s fps=%6.1f frame=%5.1f process=%5.1f physics=%5.1f rcpu=%5.1f rgpu=%5.1f draws=%d nodes=%d" % [label, float(Engine.get_frames_drawn() - frames) / seconds, seconds * 1000.0 / n, process / n * 1000.0, physics / n * 1000.0, cpu / n, gpu / n, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)), get_tree().get_node_count()])


func _toggle(mode: String, off: bool) -> void:
	var tilt: TiltView = TiltView.active
	match mode:
		"bigscreen":
			get_viewport().scaling_3d_scale = 1.86 if off else 1.0
		"scale3d":
			get_viewport().scaling_3d_scale = 0.5 if off else 1.0
		"post":
			for node: Node in _find(_level, "HdAtmosphere"):
				for child: Node in node.get_children():
					if child is CanvasLayer:
						child.visible = not off
		"grade":
			ArtStyle.set(&"visible", true)
			ArtStyle._grade.visible = not off
		"world3d":
			get_viewport().disable_3d = off
		"mirror":
			tilt._mirror.process_mode = Node.PROCESS_MODE_DISABLED if off else Node.PROCESS_MODE_INHERIT
		"fxlayers":
			for layer: TiltLayer in [tilt._ground_layer, tilt._air_layer]:
				layer._view.render_target_update_mode = SubViewport.UPDATE_DISABLED if off else SubViewport.UPDATE_ALWAYS
		"lights":
			for node: Node in tilt.find_children("*", "OmniLight3D", true, false):
				var light: OmniLight3D = node
				light.light_cull_mask = 0 if off else 0xFFFFF
		"stink", "thicket", "dressing", "lightsystem", "standins":
			var wanted: String = {"stink": "TiltStink", "thicket": "TiltThicket", "dressing": "TiltDressing", "lightsystem": "TiltLights", "standins": "TiltStandins"}[mode]
			for node: Node in _find(tilt, wanted):
				node.visible = not off
				node.process_mode = Node.PROCESS_MODE_DISABLED if off else Node.PROCESS_MODE_INHERIT
		"outskirts":
			for node: Node in _find(tilt, "TiltOutskirts"):
				node.visible = not off
		"arena":
			for node: Node in _find(tilt, "TiltArena"):
				node.process_mode = Node.PROCESS_MODE_DISABLED if off else Node.PROCESS_MODE_INHERIT
		"monitors":
			for vp: SubViewport in [ArtStyle._mon_top, ArtStyle._mon_bottom, ArtStyle._scale_view]:
				vp.render_target_update_mode = SubViewport.UPDATE_DISABLED if off else SubViewport.UPDATE_ALWAYS
		"actors3d":
			for node: Node in get_tree().get_nodes_in_group(&"enemies"):
				if off and node is EnemyBase:
					var enemy: EnemyBase = node
					var path: String = "res://scripts/actors3d/enemies/%s.gd" % enemy.enemy_id
					if ResourceLoader.exists(path):
						var source: GDScript = load(path)
						var actor: Node3D = source.new()
						actor.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
						tilt.add_child(actor)
						actor.build()
						actor.scale = Vector3.ONE * 0.26
						_probe.append({"enemy": enemy, "actor": actor, "shift": randf()})
			if off:
				print("PROBE actors=", _probe.size())
			else:
				for entry: Dictionary in _probe:
					entry["actor"].queue_free()
				_probe.clear()
		"enemies":
			_level.get_node(^"Enemies").process_mode = Node.PROCESS_MODE_DISABLED if off else Node.PROCESS_MODE_INHERIT


func _find(from: Node, class_label: String) -> Array[Node]:
	var found: Array[Node] = []
	for child: Node in from.get_children():
		var script: Script = child.get_script()
		if script != null and script.get_global_name() == class_label:
			found.append(child)
	return found
